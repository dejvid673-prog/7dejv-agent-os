# 7DEJV Workspace Pilot / Work + Codex

Status: test-only, HOLD for runtime activation. Generated from the existing code-first candidate, not a second canonical skill. No new MCP server, hooks, service, network listener, credentials, Docker or model API. Use only supported execution tools and authorized files.

## Start in ChatGPT Work Desktop
Open this generated folder in Work Local if available. Grant access only to this pilot folder; no account or production data needed. Read START-WORK.md, the bundled skill, and the fixture JSON files. If a supported code tool can run Python, run the packaged batch helper once using relative paths within this folder. Otherwise use supported file/data analysis tools; report that script execution is unavailable. Do not try to use a graphical terminal to bypass Computer Use restrictions. Work Web/Cloud needs uploaded fixtures/package; local files are not automatically available there.

Test command (from the pilot folder, with Python 3.11+):
```
python plugins/7dejv-workspace-pilot/skills/7dejv-code-first-execution/scripts/workspace_batch.py --root fixtures --files sample-0.json sample-1.json sample-2.json sample-3.json sample-4.json sample-5.json sample-6.json sample-7.json sample-8.json sample-9.json --fields id price
```
Expected 10 files, 250 rows, only id and price per record. Report actual observed output, tool calls, errors, elapsed time and token/credit usage only if observable. Do not claim lower subscription usage without measurement.

## Codex
Open the same pilot folder as an isolated project. The repo-local marketplace is defined in .agents/plugins/marketplace.json. Discover the pilot using the plugin UI, if supported. The candidate must remain test-only until runtime discovery and behavior eval pass. Do not alter global plugin settings. Alternatively execute the above command natively without plugin installation.

## Next gates
1. Validate Work Local fixture task, then Codex native command; compare tool calls and successful task time.
2. Test the plugin via supported Plugin Creator/local marketplace or ZIP upload if account permits. Standalone ChatGPT Skills availability is plan-dependent. Do not publish, install globally or enable hooks.
3. For real tasks use domain-specific approved APIs, existing scripts or the supported browser interface. Only then add browser batching and isolated profiles, after baseline and permission checks.
4. Production server requires verified SSH access; audit installed software before choosing AIO Sandbox or code-server. No duplicate control-plane or queue.
5. Rollback: stop using this generated folder / disable test plugin through supported UI, leave prior tool configurations intact.

Official references checked 2026-12-02:
- https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex
- https://help.openai.com/en/articles/20001256-plugins-in-chatgpt
- https://help.openai.com/en/articles/20001066-skills-in-chatgpt
- https://developers.openai.com/plugins/build/plugins

A local package smoke test is not a Work runtime test. No evidence yet of automatic discovery or reduced OpenAI credits.

## Browser pilot (v0.1.2)

The bundle includes scripts/browser_batch.mjs, templates/browser and docs/architecture/BROWSER_BATCH.md under its skill directory. Use an existing reviewed Node/Playwright runtime if the host supports it. Test offline extract, selftest, bench and workflow; public demo is explicitly restricted to Books to Scrape. No arbitrary live website, authentication, CDP attachment or global browser setting change is included. Work must use supported tools; the package does not change its built-in browser or limits.
