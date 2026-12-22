# AMind skill series

AMind has one knowledge skill and three application skills for enterprise delivery, engineering and evaluation. All run without a Claude account or runtime. The engineering and evaluation packages retain the attribution and Apache-2.0 notices for their adapted `claude-api` workflows.

| Skill | Version | Purpose |
|---|---|---|
| [`amind`](skills/amind/SKILL.md) | 1.9.1 | Source-grounded judgment from public evidence observed through 2026-12-22, with dated eligibility and retained history |
| [`amind-fde`](skills/amind-fde/SKILL.md) | 0.5.0 | Customer discovery, pilot readiness and economics, launch, handoff and FDE teams. Reviewed 2026-12-22 with 45 sources and 101 attributed summaries |
| [`amind-engineering`](skills/amind-engineering/SKILL.md) | 0.9.0 | Prompt and harness audits, latency, migration, multi-agent workflows, 13 templates, thread recovery, vision coordinates, MCP skill, rollout and incident checks |
| [`eval-improve`](skills/eval-improve/SKILL.md) | 0.10.0 | Application and grader evaluation, paired tail latency, request and task timing, sampling budgets, within-case variation, billing, judge calibration, edition matching and prospective records |

The evidence release and application skills have independent versions. Engineering instructions are not new evidence about Anthropic's public position. `eval-improve` keeps its existing invocation name and appears as **AMind Eval Improve** in skill UI metadata.

The knowledge [manifest](skills/amind/data/manifest.json), `query.py summary` and `stats --json` define the current packaged counts and observation boundary. `--current` prioritizes eligible recent evidence within that boundary; `--as-of YYYY-MM-DD` applies recorded publication/correction/effective dates, while `--include-history` exposes inactive or future-effective records with labels. These are offline retrieval controls, not a live model/policy registry or recurring refresh. Original v1 and the [September 1.2.1 increment](release/amind-v1-increment-2026-09-08/reports/update.zh-CN.md) remain historical snapshots.

## Install from this checkout

Materialize the knowledge index with `git lfs pull` after cloning; see the bilingual README for prerequisites and the payload verification command. The installer handles the three application skills by default. Add `--with-knowledge` to validate and install all four together with one rollback backup. Python 3.9+ is needed for the local helpers; Node.js 18+ is needed only for the retained upstream lite reporter and its tests. The new full reporter uses Python alone. Actual Codex collection additionally needs a compatible Codex CLI and an existing working login. No extra package or model call is needed for installation, comparison or report generation.

```bash
python3 scripts/install_amind_series.py
python3 scripts/install_amind_series.py --apply --replace
```

The first command previews. The second installs to `$CODEX_HOME/skills` (default `~/.codex/skills`), backs up differing existing copies under the adjacent `skill-backups/` directory, verifies hashes and leaves identical copies untouched. Backups are outside skill discovery to avoid duplicate names. Use `--dest /your/skill-directory` for another destination. If a running client does not refresh skills automatically, start a new session or reload it.

The source directories are independently installable. FDE includes its own offline evidence and needs no knowledge index. Maintain changes here, run checks, then reinstall.

## Use / 使用

```text
用 $amind-fde 梳理 Anthropic 公开谈过的 FDE 选客标准，区分团队访谈、官方文章和你的推断。
用 $amind-fde 复盘售后退换货流程，设计只读试点、验收标准和回退方案。
用 $amind-engineering prompt-audit 检查这个项目的提示词和工具说明，给出问题与修改建议。
用 $amind-engineering cost-optimize 分析当前应用的开销，并在质量达标的前提下优化。
用 $amind-engineering migrate 把指定集成迁移到我选定的 OpenAI 模型和 API。
用 $amind-engineering upgrade 升级本项目的 SDK，修复兼容问题并验证。
用 $amind-engineering context-migrate 检查多轮状态、工具结果与上下文压缩。
用 $amind-engineering agent-build 为这个任务实现可运行的 Agent。
用 $amind-engineering agent-onboard contract-tracker 生成可提交配置和 dry-run，再验证本地分阶段工作流。
用 $eval-improve build 为这个应用建立真实任务评测。
用 $eval-improve improve 根据已有评测迭代，并保留最终测试集。
用 $eval-improve cost-search 在质量约束下搜索成本更低的配置，验证节省机制与组合效果。
```

`$amind-engineering build-eval` and `hillclimb` also route to `eval-improve`. These words select workflows; they are not separately billed API endpoints. Running a skill uses the active agent's normal usage path. Real target/judge model calls may consume additional subscription capacity or API spend. The optional Codex collector shows a plan first and requires `--execute` to run.

Engineering's template planner also plans by default. Its explicit local write produces an application configuration contract and workflow specification; it does not deploy a hosted agent, attach credentials or enable a schedule. The staged journal persists item/aggregate outcomes, original budgets, cancellation and unknown effects. A final summary cannot replace missing worker evidence. Read [onboarding](skills/amind-engineering/references/onboarding.md), [13 task routes](skills/amind-engineering/references/templates.md) and [workflow execution/recovery](skills/amind-engineering/references/workflow-recipes.md).

## Check and maintain

```bash
python3 -B scripts/test_amind_fde.py
python3 -B scripts/test_amind_december_apps.py
python3 -B scripts/test_amind_method_apps.py
python3 -B scripts/test_amind_app_skills.py
python3 -B scripts/test_amind_capability_kernel.py
python3 -B scripts/test_amind_behavior_regressions.py
python3 -B scripts/test_amind_eval_reporting.py
python3 -B scripts/check_amind_capability_map.py
python3 -B scripts/verify_amind_application_skills.py --output .codex-tmp/application-checks.json
```

The [December 22 supplement](release/amind-v1-increment-2026-12-22-methods/reports/update.zh-CN.md) and [verification record](reviews/2026-12-22-methods/validation/final.json) cover the knowledge release, all three application skills and installed examples. Tests use local fixtures and make no live model calls.

The current engineering [source map](skills/amind-engineering/references/capability-map.md) covers 117 files and 1,305 Markdown headings at `c82f95bc9d46711013adb11f692bcd915f559ce0`. The checker validates metadata and local resources by default. Add `--upstream /path/to/skills/claude-api` to either verification script to check file contents and heading locations against the pinned checkout. The map retains links to the 81-file and 96-file historical inventories. File coverage alone cannot establish hosted feature compatibility.

Read the current [runner and offline demo](skills/eval-improve/references/runner.md), [accounting and calibration](skills/eval-improve/references/accounting-calibration.md), and [platform lifecycle/export guidance](skills/eval-improve/references/platform-lifecycle.md). Historical comparison evidence remains in the [September verification report](reviews/2026-09-30-capability-core-verification.zh-CN.md), [pre-registered behavior plan](reviews/2026-09-30-behavioral-acceptance-plan.zh-CN.md) and [completed paired results](reviews/2026-09-30-behavioral-acceptance-results.zh-CN.md).

In the September comparison, 24 authorized independent executions completed: ten task pairs tied, and two engineering pairs showed narrow advantages on symmetric reviewer follow-up probes. All six evaluation pairs tied, so the preregistered overall-superiority criterion was **not met**. That repair produced Engineering 0.2.1 and 84 passing local checks. The initial October 0.3.0/0.4.0 refresh added local contracts and checks. The subsequent [October 18 comparison](reviews/2026-10-18-comparison/report.zh-CN.md) records measured knowledge/timeliness and helper-contract gains, followed by the current patch repairs. Skill-guided model engineering and evaluation tasks tied: 24 CLI task executions covered 12 paired tasks, with one repetition per task and version. These bounded results do not establish general superiority or overwrite the September findings.

Three repetitions on work-like projects found one gateway-contract difference and ties on the other engineering and evaluation tasks after semantic grader corrections. Policy citation support improved in the tested task. The [workplace report](reviews/2026-10-19-workplace/report.zh-CN.md) retains 42 main executions, six confirmations, measurement repairs and the runtime configuration deviation.

The original raw execution files are preserved in [checksum-bound review archives](reviews/2026-10-19-shipping/README.md). Run `python3 -B scripts/restore_amind_review_artifacts.py --apply` before opening raw-run links in a fresh checkout; restoration copies regular files only and executes no captured code.

当前版本为知识 1.9.1 / FDE 0.5.0 / Engineering 0.9.0 / Eval Improve 0.10.0，离线检查数量和分项见上文。分阶段执行、多代理归属、费用身份、评分器、覆盖率和报告合同有本地回归；10 月 18 日对照记录了所测知识／时效与 helper 合同的改善，技能引导的模型工程与评估任务持平。24 次 CLI 任务执行覆盖 12 个配对任务，每个任务每版仅运行一次，不足以推出普遍优势。真实 API 兼容与生产质量、成本仍需另行验证；9 月未达到整体优于标准的结论保留。知识覆盖量与截止日期以独立 manifest 为准。工作场景三轮对照经评分语义修正后，工程仅网关出现一次拒绝合同差异，其余工程／评测任务持平；政策题的引用支持有所改善。42 次主执行、6 次确认、评分器修正与工具配置偏差见[工作场景评估报告](reviews/2026-10-19-workplace/report.zh-CN.md)。

## December 22 method supplement

The [ten catalog decisions](release/amind-v1-increment-2026-12-22-methods/reports/source-inventory.zh-CN.md) yield six sources of transferable methods and four metadata-only entries. FDE links 13 new summaries to their passages. [Incident review](skills/amind-engineering/references/incident-review.md) checks one recorded change. [Edition review](skills/eval-improve/references/edition-review.md) checks sample overlap, matching conditions and prospective records. Both tools run offline against redacted or synthetic inputs.

## December 22 catalog and release review

[AMind 1.9.0](release/amind-v1-increment-2026-12-22/reports/source-inventory.zh-CN.md) adds Jan Leike’s signed essays, Anthropic dataset documentation and Claude Cookbook contributions as recurring sources. Platform and CLI notes are filtered by individual change. The [decision record](release/amind-v1-increment-2026-12-22/audits/channels.json) distinguishes 103 selected bullets, 77 indexed sections and 10 catalog-only items.

Use the [FDE guide](skills/amind-fde/references/readiness.md) to separate completion and adoption from customer outcomes, [release evidence](skills/amind-engineering/references/release-evidence.md) to verify the delivered version and turn, and [paired latency](skills/eval-improve/references/paired-latency.md) to compare identical trials before recommending rollout.

## December 21 source recovery and application update

[AMind 1.8.0](release/amind-v1-increment-2026-12-21/reports/source-inventory.zh-CN.md) adds 26 analysis units. All eight [incomplete entry points](release/amind-v1-increment-2026-12-21/audits/source-recovery.json) retain their earlier checkpoints. The [FDE evidence map](release/amind-v1-increment-2026-12-21/audits/field-coverage.json) connects 74 locators to indexed passages and two to navigation and identity pages. [Engineering](skills/amind-engineering/references/mcp-skills.md) checks connector and direct server paths separately. [Eval Improve](skills/eval-improve/references/sample-budget.md) compares repeated samples with fixed attempt budgets.

## December 20 knowledge update

[AMind 1.7.0](release/amind-v1-increment-2026-12-20/reports/update.zh-CN.md) adds 12 analysis units, restores Academy speaker credits and checks all 29 FDE references. Its [verification record](reviews/2026-12-20-update/validation/final.json) covers the aligned four packages. The 27 content sources map to indexed passages. The collection and personal identity pages remain reference material.

## December 20 companion update

[FDE](skills/amind-fde/references/readiness.md) covers all five field articles and helps identify who can resolve a missing pilot dependency. [Engineering](skills/amind-engineering/references/integration-review.md) checks unresolved effects, coordinates and follow-up windows. [Eval Improve](skills/eval-improve/references/field-evaluation.md) reports which cases changed across repetitions and compares [request timing](skills/eval-improve/references/timing.md) separately from task time and the quality decision. The companion checks preceded the December 20 knowledge refresh.

## December 19 knowledge update

[Knowledge 1.6.0](release/amind-v1-increment-2026-12-19/reports/update.zh-CN.md) adds 238 analysis units and retains all earlier evidence. The [inventory](release/amind-v1-increment-2026-12-19/reports/source-inventory.zh-CN.md) includes the fifth field article and updated product and policy material. All five field articles are searchable in the main knowledge skill. The three application packages keep their own versions.

## December 9 update

[`amind-fde`](skills/amind-fde/SKILL.md) adds the four articles in Notes from the Field, attributed public remarks, partner and customer examples, hiring and adjacent engineering evidence. Search the [standalone index](skills/amind-fde/references/evidence.json) with `python3 skills/amind-fde/scripts/evidence.py --kind field --list`. See the [worksheets](skills/amind-fde/assets/field-kit.md) and [scope and verification](reviews/2026-12-09-fde/report.zh-CN.md). At the time of this standalone release, the knowledge skill had a December 7 cutoff.

## December 7 update

[Knowledge 1.5.0](release/amind-v1-increment-2026-12-07/reports/update.zh-CN.md) adds 91 analysis units and keeps the October evidence searchable. [Engineering 0.5.0](skills/amind-engineering/references/december-methods.md) adds harness review, latency and integration workflows. [Eval Improve 0.6.0](skills/eval-improve/references/timing.md) adds adapter-reported final request timing alongside the existing runner clock. The [series report](reviews/2026-12-07-update/report.zh-CN.md) distinguishes reviewed upstream changes from local implementation.

## October 30 update

Knowledge 1.4.0 appends the October 30 observation to the immutable October 18 release. Engineering 0.4.0 adds executable architecture/review/oversight/handoff diagnostics; Eval Improve 0.5.0 adds native cache/Decisions contracts. See the [update and verification report](reviews/2026-10-30-update/report.zh-CN.md).

To validate and install all four packages together, including the materialized knowledge index, use `python3 -B scripts/install_amind_series.py --with-knowledge --apply --replace`. The installer stages the complete set, keeps previous copies outside skill discovery and rolls back publication failures. Omit `--apply` to preview.
