---
name: 7dejv-customer-case-triage
description: "Triage customer inquiries and draft fact-checked answers for human review, including safety or complaint escalation."
---

# 7dejv-customer-case-triage

Status: HOLD — authored candidate; not installed.

## Inputs
Customer request, channel, allowed order context, verified product documentation and policy source.

## Procedure
1. Classify order issue, return, product use, complaint or safety concern; request only minimum necessary missing context.
2. Verify facts from authorized sources; separate observed facts from proposed explanation.
3. Draft a concise response with actionable next step; escalate adverse effects, uncertain dosing or legal commitments to responsible owner.
4. Record reason, evidence and status; avoid copying unnecessary customer data to reports.

## Output
Case type, urgency, evidence, response draft, escalation decision and open questions.

## Limits
Draft only; no sending, refunds, unsupported claims or advice to dose without safety prerequisites.

## Acceptance cases (not executed)
- Customer reports fish distress: escalate rather than recommend unverified chemical treatment.
- Missing order access: do not invent status.
- Refund request: do not promise approval.

## References
- https://github.com/alirezarezvani/claude-skills/tree/main/business-operations
