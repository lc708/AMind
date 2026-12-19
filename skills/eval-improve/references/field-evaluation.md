# From customer work to a repeatable evaluation

[Sara Mote's six-team account](https://claude.com/resources/articles/how-teams-evaluate-new-models) was published on December 17. The following workflow adapts those examples for a local application. Report each team's observations in its own context.

1. **Select work.** Start with real deliverables and the context available at decision time. Collect normal traffic and expensive exceptions separately. Ask domain experts for the expected end state, permissible alternatives, forbidden actions and the evidence needed to distinguish them. Isolate related cases in the same split and group.
2. **Run the actual path.** Keep versions of the application, harness, tool policy, reference and grader. When model changes are in scope, retest relevant effort settings with the same population. Alternate arms under matched load. Verify usage counters and cold versus warm cache behavior in each cell. Keep attempts that failed or incurred spend.
3. **Check quality and stability.** Use the same planned repetitions for both arms. Compare distributions and inspect within-case changes. For detection tasks, match predictions to labeled positives once and record missed positives, false alarms and true negatives separately. A case without a reference cannot establish a true negative.
4. **Challenge the evaluation.** Investigate unexpected answers before changing a label. Preserve the original reference and decision record. A corrected reference or grader requires rescoring both arms. Add harder cases to a new version when a benchmark saturates, keeping the earlier suite for regressions. Reserve unseen work until selection is frozen.

## Verify the measurement before a decision

Apply [Building strong safety evaluations](https://www.anthropic.com/research/building-strong-safety-evaluations) to sensitive evaluations. Before running, state what harm the test can detect, who can inspect the data, which realistic interaction patterns it covers and when to stop. Freeze the scoring rule and reporting plan. Include both acceptable and unacceptable outcomes in grader calibration. Check that the grader reads the resulting state when the risk involves an action. Report the denominator, variability, coverage gaps and limitations for each scenario. Preserve a restricted review path for sensitive examples.

## Interpret a run

The JSON and HTML reports include `repeatability` per grade metric. The planned unit is the case. At least two repetitions are needed. Only cases with every expected repetition, successful status and usable grade enter the variation calculation. Incomplete IDs remain visible. A single repetition yields `not_measured`. A binary change means that the same case both passed and failed. For numerical scores, any difference is counted and the mean within-case range shows its magnitude. This describes the combination of application, environment and grader. Use a fixed-output grader replay to isolate grader noise.

For example, one case scores 1 and 0, a second scores 1 twice, and a third has a missing attempt. The report lists two complete cases out of three. One changed, giving 1/2 among complete cases. The result remains incomplete. A mean over available rows alone would hide the missing repetition. Inspect the affected cases and the separate [request and task timings](timing.md) before choosing an intervention.

For an agent review task, classify both incorrect escalations and missed exceptions. Keep human acceptance, measured end state and later fixes distinct. The [code review study](https://claude.dev/blog/our-prs-doubled-every-45-days/) illustrates why an uncounted forward fix can matter. The [harness article](https://claude.dev/blog/unhobbling-agent-harnesses/) motivates testing inherited scaffolds one at a time. Freeze authorization and operating controls across the comparison.
