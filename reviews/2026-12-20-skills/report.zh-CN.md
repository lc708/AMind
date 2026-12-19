# AMind 三个配套技能更新 · 2026 年 12 月 20 日

按新加坡时间于 12 月 20 日复核，三个应用技能均已更新。**385 项离线测试全部通过，零跳过**。本机已备份并替换三个旧版，逐文件比对一致。知识主库保持 [1.6.0](../../skills/amind/data/manifest.json)，资料截止日为 12 月 19 日。公开页面和测试记录使用 UTC 时间戳，12 月 19 日 16 时 UTC 对应新加坡时间 12 月 20 日零时。

| 技能 | 版本 | 这次可以解决的问题 |
|---|---|---|
| [AMind FDE](../../skills/amind-fde/SKILL.md) | 0.1.0 → 0.2.0 | 试点卡在哪一项，谁应提供什么证据 |
| [AMind Engineering](../../skills/amind-engineering/SKILL.md) | 0.5.0 → 0.6.0 | 中断后哪些操作已完成，截图坐标还能否使用，代码上线后的跟踪是否完整 |
| [AMind Eval Improve](../../skills/eval-improve/SKILL.md) | 0.6.0 → 0.7.0 | 请求提速是否伴随质量下降，同一案例的多次评分是否一致 |

## FDE 证据与试点准备

[专题索引](../../skills/amind-fde/references/evidence.json)由 22 个来源、45 条中文转述增至 **29 个来源、66 条转述**。保留原有编号和定位词。逐项对照原页，核对了 66 个定位词、4 个岗位编号和[现场笔记合集](https://claude.com/resources/collections/notes-from-the-field)的全部 5 篇文章。定位词用于回查原文，观点归属和适用限制随条目保留。

- 补入 12 月 14 日的[基础设施准备](https://claude.com/resources/articles/dont-let-infrastructure-slow-down-your-agent-build)，并分别收录 12 月 15 日的[团队规模研究](https://www.anthropic.com/institute/scaling-agents)和 12 月 17 日的[六个团队评测经验](https://claude.com/resources/articles/how-teams-evaluate-new-models)。后两篇归入相关资料。
- 回查旧文补入 [Cresta 案例](https://claude.com/resources/articles/how-cresta-turned-cx-expertise-into-an-agent-builder-on-the-claude-agent-sdk)和[伙伴网络](https://www.anthropic.com/news/claude-partner-network)。补录[美国 FDE](https://job-boards.greenhouse.io/anthropic/jobs/5302966008)及[纽约管理岗](https://job-boards.greenhouse.io/anthropic/jobs/5099753008)的职责，按观察日记录。区分客户团队、伙伴计划和 Anthropic 自身岗位。
- 在主库 1,936 个分析单元的正文中扩展关键词检索。命中的 18 个单元中，17 个关联到专题来源，另一个是一般政策建议。具体检索式、链接和排除原因见[复查清单](validation/discovery.json)。另有[来源核验记录](validation/fde-sources.json)，覆盖本轮核对到的公开资料。
- [试点检查](../../skills/amind-fde/references/readiness.md)按模拟、沙盒、影子运行和小范围试用分别列出缺项。门店调拨示例会指出漏转的预留冲突和待补的隔离证据。表单整理结果仅供复核，实际授权由项目方确认。

## 工程清单与可执行检查

[上游目录](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api)与 12 月 7 日审阅的目录一致。此前安装版的清单仍停在 10 月 9 日的 96 个文件。本次补齐为 **117 个文件**，核对路径、字节数、SHA-256 和 1,305 个 Markdown 标题位置。旧统计包含部分代码示例行，新统计排除了代码块和源码注释。历史清单和计算口径见[能力映射](../../skills/amind-engineering/references/capability-map.md)与[逐文件差异](validation/upstream.json)。

12 个现行上游模板均有对应入口。两个改名模板保留旧名兼容，另保留一个本地性能调优模板，共 [13 个本地模板](../../skills/amind-engineering/references/templates.md)。使用模板别名不触发部署。

[集成检查](../../skills/amind-engineering/references/integration-review.md)新增三种离线判断。会话中断时保留已知结果，待核对操作不会自动重试。坐标换算考虑裁剪、非等比缩放和边距，视图改变时要求重新取图。参考[代码评审跟踪案例](https://claude.dev/blog/our-prs-doubled-every-45-days/)，分别统计回退和后续修复，合计去重，未满观察期的变更单列。

## 评测补齐

核对[上游评测目录](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/evals)的 7 个文件。其中 5 个相对 10 月清单有变动，轻量报告脚本与上游逐字节一致。根据 [OpenAI 更新日志](https://developers.openai.com/api/docs/changelog)和[停用时间表](https://developers.openai.com/api/docs/deprecations)更新[历史数据迁移说明](../../skills/eval-improve/references/platform-lifecycle.md)。

- [计时比较](../../skills/eval-improve/references/timing.md)分开处理最后一次成功请求和整项任务的耗时。合成样例中，请求从 3 毫秒降至 1 毫秒，但一个案例的质量下降，质量判断仍阻止晋级。另一例中候选版只提供 7/8 条计时，比较结果为数据不完整，评分仍可单独使用。
- [重复运行分析](../../skills/eval-improve/references/field-evaluation.md)列出评分变化和重复次数不足的案例。完整配对后按案例计算变化比例，避免把同一案例的多次运行当成多份独立证据。完整 HTML 与 JSON 报告均可查看。

## 测试与复核

[汇总记录](validation/final.json)包含各套件数量和分项文件摘要。[应用测试](validation/application-checks.json)通过 242 项，其中本轮新增 20 项。[知识回归](validation/knowledge-checks.json)通过 143 项，[快照校验](validation/knowledge-snapshot.json)通过。另核对[本机安装结果](validation/installation.json)及[跨目录运行示例](validation/standalone.json)，未重复计入 385 项。没有调用真实模型、付费评分器或客户系统。样例数字仅用于验证工具行为，无法据此推断生产性能。

在仓库根目录运行以下命令。若要复核源文件，给应用验证命令追加 `--upstream` 和上述固定版本的 `skills/claude-api` 本地目录。知识回归所用的十个测试模块列在知识回归记录的 `modules` 字段中。

```bash
python3 -B scripts/verify_amind_application_skills.py --output .codex-tmp/application-checks.json
python3 -B scripts/verify_amind_increment.py
python3 -B scripts/install_amind_series.py --with-knowledge
```

最后一条命令只预览安装差异。安装和调用方式见[系列说明](../../AMIND-SERIES.md)。
