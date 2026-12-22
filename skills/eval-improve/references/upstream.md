# Provenance and adaptation

## December 22 supplement · 0.10.0

[Edition review](edition-review.md) links three public dataset descriptions and the original study. The check for matched editions, exposed cases and prediction timing is local to AMind. The upstream source inventory is unchanged.

## December 22 review · 0.9.0

The [paired latency guide](paired-latency.md) connects the official Cookbook examples, the December alignment evaluation report and Jan Leike's personal essay to a local paired comparison. The 117-file upstream inventory was rechecked at the same December 4 revision. No live target or judge was run.

## December 21 review · 0.8.0

The same seven upstream evaluation files and full 117-file inventory were checked against the December 4 tree. [Sample budgets](sample-budget.md) applies the joint [code generation paper](https://arxiv.org/abs/2107.03374v2) and [BIG-bench](https://arxiv.org/abs/2206.04615v3) to local evaluation records. This helper is an AMind implementation. No live target or judge was run.

## December 20 review · 0.7.0

The current [evaluation sources](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/evals) were checked on December 20. All seven files belong to the same December 4 tree reviewed on December 7. Five changed relative to the October engineering inventory. The lite reporter remains byte-identical. The scripts for complete-pair final-request comparison and within-case variation are locally authored.

The current workflow links evaluation design to candidate selection, treats cache health as a condition at every model or effort setting, separates request and task time, and preserves structured retry decisions and failed-attempt costs. The [field evaluation workflow](field-evaluation.md) adds current examples. The [platform lifecycle](platform-lifecycle.md) records completed shutdowns and the distinction between an in-session evaluator and independent validation.

## Original adaptation

Original source material comes from Anthropic's `claude-api` skill in [anthropics/skills](https://github.com/anthropics/skills/tree/8a1541c4a3ffa5a20a5a91de0dcf3f0bab1d1ef4/skills/claude-api), inspected 2026-09-30.

The original pin was `8a1541c4a3ffa5a20a5a91de0dcf3f0bab1d1ef4` (2026-09-29).

The workflows are adapted from `shared/evals/build-eval.md`, `eval-audit.md`, `eval-hillclimb.md`, `cost-hillclimb.md`, and the report schema/runner scaffold. Their published context is [Automating eval design and hillclimbing with Claude](https://claude.dev/blog/automating-eval-design-and-hillclimbing/) (2026-09-28).

`scripts/build-report.mjs` is an unchanged copy of upstream `shared/evals/report/build-report-lite.mjs`, SHA-256 `af79ca5fa5f06747dbcaa1d40017c8c8e81e0aa11cb8e32b848043893cdb03c7`. The Apache 2.0 license is retained in `LICENSE.txt`. The upstream tree contains no NOTICE file for this skill at the pinned revision.

This adaptation changes the following:

- Routes tasks through a standalone `eval-improve` skill and the current agent's tools.
- Preserves existing model providers and supplies a provider-neutral process runner with project-specific adapters; it does not install a Claude SDK or force a model choice.
- Uses project-local `.eval-improve/` output by default, with explicit paths to the installed reporter.
- Separates validation used for candidate selection from an untouched final test, and discloses unblinded or undersized studies.
- Carries existing authorization forward; adds no repeated approval for already authorized reversible work. Additional model spend still requires an established scope and budget.
- Adds `compare_runs.py` for deterministic, complete-pair case-bootstrap comparisons. This helper is locally authored and does not replace a statistical or evaluation-design audit.
- Documents the limits of the upstream lite report rather than claiming the full viewer's features.

This module is maintained in AMind's `skills/eval-improve` directory, retaining its existing invocation name. The companion `amind-engineering` skill covers prompt auditing, cost optimization, model/API migration, SDK upgrades, state migration and agent implementation using Codex/OpenAI contracts. The two modules cover the source skill's eight workflow intentions without claiming identical provider features.

Version 0.2.0 adds AMind series metadata, Codex response collection (`scripts/collect_codex.py`), and repository-maintained installation and offline tests. The collector plans by default, uses bounded fresh CLI runs when explicitly executed, records failures/native usage, and leaves outputs ungraded until a real grader processes them. Python helpers are locally authored. The lite reporter remains unchanged.

Updates should compare a pinned upstream revision, preserve local host/provider adaptations, validate executable helpers, and record actual behavioral testing separately from file/format checks.

## Validation at creation

The initial standalone version passed nine offline tests on 2026-09-30. The repository suite at `scripts/test_amind_app_skills.py` retains those comparison/report checks and adds synthetic CLI collection and installation checks. These do not constitute a live model evaluation or an independent behavioral trial of either skill. Run the current suite to verify the current version; no model invocation is required.

## Capability core 0.3.0

Adds a complete application/grader runner, bounded process deadlines/output/concurrency, classified retries with application-output reuse for judge retries, all-attempt cost, target and measurement identities, case/group contracts, frozen baseline outputs, resume and explicit crash reconciliation. The strict comparator verifies identities, averages repetitions within cases, resamples independent groups and supports registered objective/guardrail gates. Final tests require a selection certificate. Calibration, rate-card pricing and a full report complement the unchanged upstream lite viewer.

The independent cost-search workflow preserves upstream staged search, mechanism gates, unchanged-build controls, full-traffic routing measurement and joint confirmation. These are retained upstream strengths, not AMind inventions. Native additions and selected runner-contract improvements are tested offline in the repository. See the dated verification report and behavioral acceptance plan; no general live-model or autonomous-skill superiority is asserted.

## October refresh 0.4.0

Locally authored additions bind price events to exact provider/interface/model/tier/region/context scopes, with explicit normalized text/input-only/extra-unit adapters and declared cache-write accounting. Legacy text price cards remain usable. Judge calibration now exposes clean-negative denominators, false positives/negatives, prevalence scenarios, paired judge comparisons, drift and unmeasured checks. Runner additions enforce declared workflow stage coverage, persist failure ceilings through retries/reconciliation/resume, pin optional application/judge billing scope and bind each result to its measurement/treatment/case identity.

The [accounting reference](accounting-calibration.md) links official Decisions, pricing and cache-diagnostics pages checked 2026-10-18; [platform lifecycle](platform-lifecycle.md) records current Evals export/migration guidance and the Agent Builder migration path. These current operational references do not replace or silently repin the original attributed Anthropic workflow. Synthetic accounting fixtures and repository tests exercise the public helpers without model calls. They establish local contracts, not live provider parity or improved model quality.

## October 30 refresh 0.5.0

Locally authored billing normalizers and request checks follow the October 20 Responses cache and October 22 Decisions GA documentation. Responses supports documented 30m/12h counters; Decisions retains its separate 30m contract. The runner accepts the resulting exact cache-policy identity, preserves unknown spend and records uncertain process-group cleanup independently from the primary failure. These additions do not change the original Anthropic workflow pin or lite-reporter bytes. The developer-blog backfill adds source coverage while preserving AMind's validation/final-test separation. Offline regression evidence is recorded in the October 30 update report; no live target/judge API or general superiority claim is implied.

## October 30 upstream verification and documentation corrections

On 2026-10-30, compared the original attribution pin with the latest upstream commit, `ca45fc496a3436251f191354091d557da31c15b5` (2026-10-28). The [complete diff](https://github.com/anthropics/skills/compare/8a1541c4a3ffa5a20a5a91de0dcf3f0bab1d1ef4...ca45fc496a3436251f191354091d557da31c15b5) changes three of the seven files under `shared/evals`, with no additions or deletions:

| Upstream file | Change and local disposition |
|---|---|
| `build-eval.md` | Updates the Claude judge example and requests a short explanation. Existing model choice and [concise rationale guidance](build-eval.md#3-choose-the-smallest-valid-grader) are retained. |
| `cost-hillclimb.md` | Clarifies that harness cost ledgers can differ from API cache billing. Existing [cost accounting](cost-search.md#measurement-first) already requires explicit billing identities, native usage normalization and account-report reconciliation. |
| `eval-hillclimb.md` | Clarifies background timeouts and one-shot versus persistent host sessions. [Host execution guidance](../SKILL.md#work-in-the-current-environment) now addresses waiting, documented job survival and recovery within original budgets; Claude-specific tool flags and timeout values are not copied. |

`eval-audit.md` is unchanged (Git blob `bc277162f32f11c98639621d94c4a3b90ce6d33d`). The entire `report/` subtree is unchanged (Git tree `3c6903e8c3f24d6c81c0b84d397e4210948a29e5`), including its schema, lite reporter and runner scaffold. The local lite reporter still matches the latest upstream file and the SHA-256 recorded above. Eval/hillclimb routing in the upstream entry point is unchanged.

The review also found a local documentation inconsistency: [baseline guidance](build-eval.md#5-run-and-inspect-a-baseline) now describes attempted termination and unconfirmed process-group cleanup, matching the existing [runner contract](runner.md). This correction does not change cancellation or retry code. Version 0.5.1 labels this documentation-only update; original attribution, executable helpers and local enhancements are retained; the review does not establish new live compatibility or model-quality results.

## December 7 review · 0.6.0

[Five of seven eval files changed](https://github.com/anthropics/skills/compare/ca45fc496a3436251f191354091d557da31c15b5...c82f95bc9d46711013adb11f692bcd915f559ce0) across build, audit, cost, hillclimb and the runner scaffold. The lite reporter still matches the hash above. [Timing and retries](timing.md) separates successful-request measurements from runner elapsed time. The local runner retains explicit adapter classification, retry safety, and accounting for all attempts. The cost guide now requires cache checks at each effort change. The original attribution pin remains intact.
