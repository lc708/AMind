# Compare waits under a quality floor

1. Decide what counts as success before collecting timings. Use a deterministic verifier for a crisp criterion. For subjective judgments, label examples independently, compare disagreements and audit a sample of automated passes. Similar models can share blind spots.
2. Freeze the cases, repeated trial identifiers, budgets, harness, grader and cost unit. Count one end-to-end wait per user request including retries, errors and timeouts. Record the actual wait for a timeout. Separate first-token measurements when that is the meaningful user experience.
3. Run `python3 scripts/latency_frontier.py assets/paired-latency.json` from this skill. The sample is a two-case smoke test. Its nearest-rank p95 is just the maximum. A larger paired holdout is needed to characterize the tail.
4. The local rule requires a lower p95, no accuracy loss or extra errors, a met quality floor and complete costs with no increase. Inspect individual lost passes even when aggregate accuracy improves. A missing cost yields a hold. Report tradeoffs explicitly when the objective allows increased cost or reduced accuracy.
5. Exit 0 identifies a candidate for follow-up validation, 1 a hold and 2 invalid data. The helper makes no API calls. The thresholds and decision rule are local choices. The examples establish no production SLA or statistical confidence.

## Method references

- [Jan Leike on crisp and fuzzy tasks](https://aligned.substack.com/p/crisp-and-fuzzy-tasks) is a personal essay about evaluability.
- [Alignment evaluations](https://alignment.anthropic.com/training/evaluations/) discusses complementary evidence and correlated errors.
- The Cookbook examples on [latency](https://platform.claude.com/cookbook/latency-optimization-latency-optimization) and [benchmark reproduction](https://platform.claude.com/cookbook/evals-agentic-search-reproduce-agentic-search-benchmarks) motivate choosing the user-facing measure and fixing the harness.
