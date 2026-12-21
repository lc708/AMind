# Comparing repeated samples

Reviewed December 21, 2026. [Chen and coauthors](https://arxiv.org/abs/2107.03374v2) distinguish functional correctness at different sampling budgets. [BIG-bench](https://arxiv.org/abs/2206.04615v3) illustrates why task composition and the human baseline belong with the score. Jared Kaplan is a coauthor of both studies. Preserve the actual task population and budget when applying their findings.

## Run an offline check

Use the [synthetic example](../assets/sample-budget.json) from this directory.

```bash
python3 scripts/sample_budget.py assets/sample-budget.json
```

Declare unique tasks, a fixed number of attempts per task and the same values of `k` for all variants. Record results in chronological order. Each attempted sample has exactly one outcome of `pass`, `fail`, `error` or `unscored`. Use a shorter list for missing trailing attempts. Keep an explicit placeholder for an unresolved attempt in the middle. Keep the prompt, task version, grading rule, model and tool environment with the original run.

- **First-attempt rate** averages the first outcome for each task.
- **pass@k** estimates the chance of at least one success in a uniformly selected subset of k distinct attempts. With n completed attempts and c correct, use 1 − C(n−c,k)/C(n,k), then average across tasks. Even pass@1 can differ from observed first-attempt success.
- **Incomplete runs** retain task-level counts. Any missing attempt, error or unscored sample suppresses that variant's aggregate and blocks a complete comparison. Exit 1 indicates incomplete evidence and exit 2 invalid input.

In the example, first-attempt success falls from 50% to 0% while pass@3 stays at 100% for both variants. Report added latency, sample costs and the mechanism for choosing a correct answer. If a later attempt uses feedback from an earlier one, evaluate the ordered retry policy as one workflow. The subset estimate alone cannot predict that policy's success.

Keep evaluator disagreement and operational failures separate. Audit the reference solution or test suite before classifying a new failure. For a promotion decision return to the [paired workflow](hillclimb.md) with independent tasks, measured uncertainty and an untouched final split.
