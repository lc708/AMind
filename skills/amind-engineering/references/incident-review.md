# Review a completed change

The [Agent SDK incident tutorial](https://platform.claude.com/cookbook/claude-agent-sdk-03-the-site-reliability-agent) separates investigation, remediation and recovery checks. The [Managed Agents example](https://platform.claude.com/cookbook/managed-agents-sre-incident-responder) brings in a team runbook and review before merge. Both use simulated infrastructure. [Session review](https://platform.claude.com/cookbook/managed-agents-cma-agent-security-review) grounds each quote in a recorded event and routes conflicting evidence for review.

Run `python3 scripts/incident_review.py assets/incident-review.json` from this package. This local format covers one revision of one change. It assumes the supplied event order is chronological. Keep separate records for revised proposals. Remove sensitive content before exporting events.

1. Record a read-only diagnosis and its runbook. Identify the proposed revision.
2. Require a human decision for that particular revision before the change. Retain the issued decision separately from the model's recommendation.
3. Check the same revision against an agreed health criterion after rollout. State the observation window. Write a postmortem and assign follow-up.
4. Cite the event ID and literal text supporting each step. Reconcile missing or conflicting evidence with the record owner. Do not retry a change based on this report.

Exit 0 indicates a consistent record, 1 requests review and 2 indicates invalid input. This local checklist is deliberately stricter than a single tutorial. It checks strings, order and supplied attestations. It cannot authenticate signers, verify truth, enforce production permissions or prevent an action that already happened.
