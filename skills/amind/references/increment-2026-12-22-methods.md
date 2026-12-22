# December 22 method supplement · 1.9.1

Six public selections add 22 machine-checked claims to the [December 22 edition](increment-2026-12-22.md). The four other catalog entries have no indexed text. The corpus contains no test answers or executable examples from this supplement.

**[BioMysteryBench (full set)](https://huggingface.co/datasets/Anthropic/BioMysteryBench-full)** · `nuwa1-claim-b97f39219ca57b09f762f483`
Keep 99 with the April study. The July v11 review removed 9 and edited 24, leaving 90. The revision day is unconfirmed. The old count leaves current answers at the start of July, and v11 is eligible by month end.

**[BioMysteryBench (preview)](https://huggingface.co/datasets/Anthropic/BioMysteryBench-preview)** · `nuwa1-claim-12f0d5d65ebc09298c6ad8ca`
The five preview items overlap the full set. Sample identity and edition both matter.

**[ShellFold predictions](https://huggingface.co/datasets/Anthropic/shellfold-predictions)** · `nuwa1-claim-61b7bb33067a19708f736ba3`
Separate 160 locked forecasts from retrospective results. Include incorrect predictions. Check timestamps, denominator and missing outcomes.

**[The site reliability agent](https://platform.claude.com/cookbook/claude-agent-sdk-03-the-site-reliability-agent)** · `nuwa1-claim-661e69ebbd3230b4395b70fe`
Separate read-only investigation and approval. Recheck the result and preserve a postmortem.

**[Review your agents' sessions for security issues with Claude](https://platform.claude.com/cookbook/managed-agents-cma-agent-security-review)** · `nuwa1-claim-d66c4f267519a790d296f024`
Verify each quote against the referenced event. Escalate contradictory evidence. Retrospective review cannot block an earlier action.

**[Build an SRE incident response agent with Claude Managed Agents](https://platform.claude.com/cookbook/managed-agents-sre-incident-responder)** · `nuwa1-claim-1742d20fff856f300901eed1`
Consult the runbook, seek approval on the proposed revision, and retain its trace. Simulated examples give design ideas only.

Use `python3 scripts/query.py show nuwa1-claim-5d326c75306c571d05fbc5c7 --as-of 2026-04-30 --passage` to inspect the historical count. Use `show` with an identifier above to check the selected passage. Observation establishes availability by December 22 for undated cards.
