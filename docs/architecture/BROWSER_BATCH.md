# Browser batch / Code-first pilot

Status: locally tested, HOLD for host activation. Existing Code-first candidate and Workspace Pilot v0.1.2, not a second Skill or browser MCP.

## Use

Prefer official API or native web extraction if sufficient. Use DOM projection when browser structure is needed. Use approved host/browser sessions and group deterministic actions in a single supported code call; do not loop through model-mediated per-field reads. For stateful pagination wait for the next page identity, expected rows and unique IDs. For visual tasks use screenshots when required, not as the default. Do not replay ambiguous writes.

The CLI supports:
- node scripts/browser_batch.mjs extract templates/browser browser-plan.json — read a bounded plan and inert local HTML snapshots, all page requests denied.
- node scripts/browser_batch.mjs selftest — actual Chrome, input checks, missing fields, bounds and disabled page scripts.
- node scripts/browser_batch.mjs bench — reference sequential locator reads versus batch evaluateAll, equal outputs.
- node scripts/browser_batch.mjs workflow — trusted generated dynamic pagination fixture with explicit state waits.
- node scripts/browser_batch.mjs demo — exactly two public Books to Scrape sandbox pages. Anonymous GET, no redirects, no page JS, no account connection. Resource filtering is demo-specific.

Run from repository root or bundled skill folder. Requires already reviewed Node and Playwright >=1.48 (observed 1.62.1); use the normal local module or set SEV_PLAYWRIGHT_MODULE to the explicitly reviewed installed package path. Optional SEV_BROWSER_CHANNEL selects an installed Chrome/Edge channel. No auto-download. Do not copy private machine paths to public Git. On this Windows pilot both existing Hermes and Codex runtime installations contain Playwright 1.62.1; tested with Chrome 158.0.8127.38 using the Codex dependency. No global setting changed.

## Reuse in an authorized Playwright procedure

Import project from scripts/browser_batch.mjs using the existing supported Node execution environment. Pass the already authorized page and a reviewed CSS projection specification. For example:
```js
import { project } from './scripts/browser_batch.mjs';
const result = await project(page, {
  row: 'article.product',
  minRows: 10,
  fields: [
    {name: 'title', selector: 'h3'},
    {name: 'price', selector: '.price'}
  ]
});
```
The caller owns navigation, authentication scope, data sensitivity, readiness and page identity. The helper does not grant authorization or validate the page's full completeness; minRows is a lower bound. On a real site confirm the result count, fields, selectors and pagination against independent evidence. Do not expose PII, tokens or secrets as projected fields. CSS values are parameters, not executable scripts. Missing/empty/oversized fields or row/output limit failures return HOLD; do not silently truncate or guess. Each page at most 200 rows and 8 fields; local batch at most 8 pages; 4 MiB per HTML input, 256 KiB output. Values capped at 1024 characters. A single browser is reused for each batch, and closed at its end. No persistent cross-task session.

Codex: use native sandboxed Node/terminal where supported. Hermes: prefer existing web_extract and browser_exec where available; if authorized terminal supports Node/Playwright, call the same helper or use equivalent native DOM projection with measured results. Work: use supported browser/code/file tools; a local bundle does not change the built-in browser. No GUI terminal workaround, unrestricted proxy, shared credentials or CDP exposure.

## Observed local results (2026-12-02)

Chrome 158.0.8127.38, Playwright 1.62.1. 60 synthetic rows, 3 fields, 5 paired repetitions after warmup. Each pair verified equal. Sequential reference median 252.22 ms, p95 293.99 ms; batch median 7.91 ms, p95 8.08 ms. Sequential samples 263.71, 252.22, 240.29, 239.56, 293.99 ms; batch 8, 7.63, 8.08, 7.91, 6.85 ms. 31.89x median speedup on warm DOM projection, 182 vs 2 explicitly counted Playwright calls (not model tool calls), full HTML 51151 bytes vs selected JSON 2681 bytes (-94.76%). Full HTML vs projection is a payload comparison, not equal serialized content; no measured model token saving. Chrome startup in that run 240 ms, excluded from comparison. The sequential method is a benchmark reference, not a trace of a deployed agent.

Public demo: 2 pages, 40 rows, per-page time including navigation, batch extraction and sequential verification: 908 and 773 ms, plus browser launch 530 ms. Both projections exactly matched sequential extraction. Dynamic fixture: 3 pages, 60 unique rows, 2 clicks, 659 ms excluding Chrome startup (340 ms). Explicit page-state waits; no external actions. Local offline plan: 1 page, 2 rows. Actual outcomes do not show speed improvement in Work, Codex or Hermes end-to-end. No model used in these runs.

## Review and next tests

- Compare representative authorized browser tasks in each host using identical input, successful results, actual tool/model turns, tokens if observable, elapsed time, retries and peak RAM; include startup/network.
- For real authenticated workflows reuse the platform-supported isolated session only after authorization and scope review. No access to existing user Chrome profiles.
- Do not use page request interception as a security perimeter; separate egress controls are needed for a future broader public runner. Current online CLI deliberately hardcodes the public demo. Browser request routing disables HTTP cache. Do not assume GET is universally free of side effects.
- Review real dynamic-site readiness (pagination, expected results, stale DOM) and resource-filtering per domain before deployment.
- No production configuration changes, no activation, no generic gateway. Rollback: stop using the pilot and retain previous runtime.

Sources checked 2026-12-02: https://playwright.dev/docs/api/class-locator ; https://playwright.dev/docs/api/class-browsercontext ; https://playwright.dev/docs/network ; https://developer.chrome.com/blog/remote-debugging-port ; https://books.toscrape.com/ .
