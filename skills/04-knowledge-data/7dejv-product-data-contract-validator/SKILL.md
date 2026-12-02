---
name: 7dejv-product-data-contract-validator
description: Validate STAW EXPERT product-pipeline records at data handoffs and approval gates.
---

# Product data contract validator

## Procedure
1. Resolve the product workflow owner and actual schema revision from target instructions. The historical schema exists in 7dejv-skills-prompts at commit ff02d30d5f3772b8c883b1edc339fd1f8a2471d0, path 04_workflows/staw-expert-product-pipeline/data-contract.schema.json. This is a reference, not proof it is still the target contract. Do not copy it or assume it exists in Agent OS.
2. Use the existing target JSON Schema validator with Draft 2020-12 and format checking where specified. If the schema/validator cannot be located, return HOLD and identify the missing dependency; do not simulate validation with prose.
3. Validate once per new input or changed output at the relevant handoff; avoid revalidating unchanged records. Preserve unknowns, evidence, approval, risks and source IDs. Do not silently coerce invalid values.
4. Check semantic transitions, required approval and version compatibility separately from JSON shape. Report errors with JSON pointers.

## Output
Schema revision, validation evidence, valid flag, errors, warnings, and PASS/HOLD/ERROR. Do not claim approval or data authenticity from schema validation.

## Limits
No automatic external writes, unapproved schema migrations or loss of risk/uncertainty fields.
