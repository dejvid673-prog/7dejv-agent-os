#!/usr/bin/env python3
"""Deterministic static validation for the canonical 7DEJV agent OS repository.

The validator checks the current tree; historical source bodies are absent.
It uses only the Python standard library so it can run on a clean GitHub Actions runner.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []
WARNINGS: list[str] = []

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SECRET_PATTERNS = {
    "private-key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "github-token": re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{30,}\b"),
    "openai-key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
}
TEXT_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".py", ".txt", ".toml"}
SKIP_DIRS = {".git", "__pycache__"}


def error(message: str) -> None:
    ERRORS.append(message)


def warning(message: str) -> None:
    WARNINGS.append(message)


def load_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        error(f"missing required file: {path.relative_to(ROOT)}")
    except json.JSONDecodeError as exc:
        error(f"invalid JSON in {path.relative_to(ROOT)}: {exc}")
    return {}


def validate_repository_registry() -> None:
    path = ROOT / "registry" / "repositories.json"
    data = load_json(path)
    if not isinstance(data, dict):
        error("repository registry root must be an object")
        return

    required_root = {"schema_version", "snapshot_date", "owner", "repositories"}
    missing_root = required_root - data.keys()
    if missing_root:
        error(f"repository registry missing fields: {sorted(missing_root)}")

    repositories = data.get("repositories", [])
    if not isinstance(repositories, list) or not repositories:
        error("repository registry must contain a non-empty repositories array")
        return

    valid_visibility = {"public", "private", "internal"}
    valid_status = {"active", "review", "empty", "archived"}
    valid_classification = {
        "canonical-control-plane",
        "primary-migration-source",
        "product-or-domain-repository",
        "reference-low-signal",
        "empty",
    }

    seen: set[str] = set()
    for index, repo in enumerate(repositories):
        if not isinstance(repo, dict):
            error(f"repository registry item {index} must be an object")
            continue
        required = {"name", "visibility", "status", "classification", "default_branch"}
        missing = required - repo.keys()
        if missing:
            error(f"repository item {index} missing fields: {sorted(missing)}")
            continue
        name = repo["name"]
        if not isinstance(name, str) or not name:
            error(f"repository item {index} has invalid name")
            continue
        if name in seen:
            error(f"duplicate repository name in registry: {name}")
        seen.add(name)
        if repo["visibility"] not in valid_visibility:
            error(f"{name}: invalid visibility {repo['visibility']!r}")
        if repo["status"] not in valid_status:
            error(f"{name}: invalid status {repo['status']!r}")
        if repo["classification"] not in valid_classification:
            error(f"{name}: invalid classification {repo['classification']!r}")
        if repo["classification"] == "empty" and repo["status"] != "empty":
            error(f"{name}: empty classification requires empty status")

    canonical = [r for r in repositories if isinstance(r, dict) and r.get("classification") == "canonical-control-plane"]
    if len(canonical) != 1 or canonical[0].get("name") != "7dejv-agent-os":
        error("exactly one canonical-control-plane repository is required: 7dejv-agent-os")

    index_path = ROOT / "inventory" / "repositories-index.md"
    try:
        index_text = index_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        error("missing inventory/repositories-index.md")
        return
    for name in sorted(seen):
        if f"`{name}`" not in index_text:
            error(f"repository registry/index mismatch: {name} missing from Markdown index")


def parse_frontmatter(text: str, path: Path) -> dict[str, str]:
    """Bounded metadata reader for the repository's scalar/indented YAML subset.

    Not a general YAML parser; runtime-specific validation is still required.
    """
    rel = path.relative_to(ROOT)
    if not text.startswith("---\n"):
        error(f"{rel}: missing YAML frontmatter start")
        return {}
    try:
        end = text.index("\n---\n", 4)
    except ValueError:
        error(f"{rel}: missing YAML frontmatter end")
        return {}
    values: dict[str, str] = {}
    blocks: dict[str, list[str]] = {}
    active = None
    for raw in text[4:end].splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw[0].isspace():
            if active in blocks:
                blocks[active].append(raw.strip())
            elif active in ("name", "description") or active is None:
                error(f"{rel}: unsupported indentation in required metadata")
            # Other fields (e.g. nested metadata) are not interpreted here.
            continue
        match = re.fullmatch(r"([a-zA-Z][a-zA-Z0-9_-]*):[ \t]*(.*)", raw)
        if not match:
            error(f"{rel}: unsupported top-level frontmatter line")
            active = None
            continue
        key, value = match.groups()
        active = key
        if key in values:
            error(f"{rel}: duplicate top-level metadata key {key}")
            active = None
            continue
        values[key] = value.strip()
        if values[key] in (">", ">-", ">+", "|", "|-", "|+"):
            blocks[key] = []
    for key, lines in blocks.items():
        values[key] = (" " if values[key].startswith(">") else "\n").join(lines).strip()
    for key in ("name", "description"):
        value = values.get(key, "")
        if len(value) >= 2 and value[0] in ("'", '"') and value[-1] == value[0]:
            values[key] = value[1:-1].strip()
        elif value.startswith(("'", '"')):
            error(f"{rel}: unclosed quoted metadata value for {key}")
    return values


def validate_skills() -> dict:
    skills_root = ROOT / "skills"
    if not skills_root.is_dir():
        error("missing skills directory")
        return {}
    seen_names: dict[str, Path] = {}
    seen_descriptions: dict[str, Path] = {}
    metrics = {"skills": 0, "metadata_description_chars": 0,
               "descriptions_over_200_chars": 0, "normalized_body_bytes": 0}
    skill_files = sorted(skills_root.rglob("SKILL.md"))
    if not skill_files:
        error("no canonical skills found")
        return metrics

    for path in skill_files:
        text = path.read_text(encoding="utf-8")
        frontmatter = parse_frontmatter(text, path)
        name = frontmatter.get("name", "")
        description = frontmatter.get("description", "")
        rel = path.relative_to(ROOT)
        metrics["skills"] += 1
        metrics["metadata_description_chars"] += len(description)
        metrics["descriptions_over_200_chars"] += int(len(description) > 200)
        parts = text.split("\n---\n", 1)
        if len(parts) == 2:
            metrics["normalized_body_bytes"] += len(parts[1].encode("utf-8"))
        if not name:
            error(f"{rel}: missing frontmatter name")
        elif len(name) > 64 or not NAME_RE.fullmatch(name):
            error(f"{rel}: invalid skill name")
        elif name in seen_names:
            error(f"duplicate canonical skill name: {rel} and {seen_names[name].relative_to(ROOT)}")
        else:
            seen_names[name] = path
        if not description or description in ("null", "~", "[]", "{}"):
            error(f"{rel}: missing frontmatter description")
        elif len(description) > 1024:
            error(f"{rel}: description exceeds 1024 characters")
        else:
            normalized = " ".join(description.casefold().split())
            if normalized in seen_descriptions:
                warning(f"{rel}: exact duplicate description with {seen_descriptions[normalized].relative_to(ROOT)}")
            else:
                seen_descriptions[normalized] = path
        if name and path.parent.name != name:
            error(f"{rel}: folder name differs from skill name")
    return metrics


def validate_required_paths() -> None:
    required = [
        "AGENTS.md",
        "README.md",
        "SOURCE_OF_TRUTH.md",
        "agents",
        "skills",
        "workflows",
        "registry",
        "schemas",
        "scripts",
        "inventory",
        "docs",
        "docs/archive/source-manifest.json",
        "candidates",
        "tests",
        "registry/capabilities.json",
        "docs/archive/skill-path-migration-2026-12-02.json",
    ]
    for rel in required:
        if not (ROOT / rel).exists():
            error(f"missing required canonical path: {rel}")


def scan_high_confidence_secrets() -> None:
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for rule, pattern in SECRET_PATTERNS.items():
            if pattern.search(text):
                error(f"potential high-confidence secret ({rule}) in {path.relative_to(ROOT)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-only", action="store_true", help="metadata checks and size metrics only")
    args = parser.parse_args()
    if not args.skills_only:
        validate_required_paths()
        validate_repository_registry()
    metrics = validate_skills()
    if not args.skills_only:
        scan_high_confidence_secrets()

    for item in WARNINGS:
        print(f"WARNING: {item}")
    for item in ERRORS:
        print(f"ERROR: {item}")

    print(
        json.dumps(
            {
                "status": "PASS" if not ERRORS else "BLOCKED",
                "errors": len(ERRORS),
                "warnings": len(WARNINGS),
                "scope": "skills_metadata_only" if args.skills_only else "repository",
                "skill_metrics": metrics,
            },
            sort_keys=True,
        )
    )
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
