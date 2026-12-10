# AMind 三项技能更新 · 2026 年 12 月 7 日

仓库内有三项独立发布的技能。本轮更新了源文件与本机安装，保留历史知识和旧版备份。未提交或推送 Git 变更。

| 技能 | 版本 | 本轮变化 |
|---|---|---|
| [AMind](../../skills/amind/SKILL.md) | 1.4.0 → 1.5.0 | 观察截止日从 10 月 30 日推进到 12 月 7 日，更新索引、主题、作者及时间规则 |
| [Engineering](../../skills/amind-engineering/SKILL.md) | 0.4.1 → 0.5.0 | 增加代理运行流程审查、延迟分析、API 版本迁移、线程恢复、视觉坐标与遥测检查指引 |
| [Eval Improve](../../skills/eval-improve/SKILL.md) | 0.5.1 → 0.6.0 | 运行器与完整报告分别记录末次成功请求和整个任务的耗时，补充重试与缓存检查 |

## 知识内容

| 指标 | 上次 | 本次新增 | 当前 |
|---|---:|---:|---:|
| 分析单元 | 1,607 | 91 | 1,698 |
| 原文段落 | 21,516 | 1,370 | 22,886 |
| 原子命题 | 140,665 | 16,831 | 157,496 |
| 时效决定 | 134 | 29 | 163 |
| 人工校准样本 | 54 | 0 | 54 |

本轮补充前沿能力与治理、代理记忆与协作、安全评测、产品及系统卡、企业使用研究、个人福祉和五篇开发者博客。新增单元含 74 个窗口内发表单元、1 个历史补录、11 个发表日未确认的首次收录和 5 个修订版本。网页、报告和附录可指向同一研究。

[知识更新说明](../../release/amind-v1-increment-2026-12-07/reports/update.zh-CN.md)和[逐项来源清单](../../release/amind-v1-increment-2026-12-07/reports/source-inventory.md)列出证据、署名与时间边界。90 个入口中 6 个访问失败，涉及 Notebook 的三个入口、Dario 归档、Kaplan 高校页面和 Yuntao Bai 的 arXiv 查询。已通过其他一手入口收录 Dario 与 Kaplan 的新文。另有 1 个旧 PDF 链接跳转至首页，已排除并从官方现行目录核对替代文件。下次从 12 月 8 日开始做增量，同时复查[未推进的入口](../../release/amind-v1-increment-2026-12-07/audits/checkpoint-verification.json)。

## 两项应用技能的上游核对

从 10 月核对点到 [12 月 4 日上游版本](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api)，claude-api 目录有两次更新。[逐文件清单](validation/upstream.json)记录 117 个文件及 107 个变更项，包括 22 个新增、82 个修改、2 个重命名、1 个删除。shared/evals 下 7 个文件中 5 个有变化，轻量报告生成器与本地版本逐字节相同。

- [工程工作流](../../skills/amind-engineering/references/december-methods.md)将审查和延迟分析接入技能入口，给出如何复现重复调用、核查交接权限、区分等待时间、恢复会话和校验坐标的步骤。保留原 96 文件能力映射和 13 个本地模板。未整体搬入上游的语言 SDK 示例、托管模板和在线探针。
- [评测计时](../../skills/eval-improve/references/timing.md)接受应用适配器可选的 `final_request_s`，在完整 HTML 和 JSON 报告展示测得的样本数、P50 与 P95。缺失值保留为空。原 `latency_s` 仍包含运行器和评分耗时，严格比较继续使用原指标。重试仍需明确的安全声明，并保留失败尝试费用。

## 验证与本地安装

[344 项离线测试](validation/final.json)通过，包括[知识与采集 133 项](validation/knowledge-checks.json)、[工程与评测 211 项](validation/application-checks.json)。[快照验证](validation/snapshot.json)逐条核验新增引文，并确认 2,723 个历史文件未改写。16 条命题另经 AI 上下文复核。未调用付费模型，未测量生产环境的回答质量、速度或成本收益。

[安装收据](validation/installation.json)记录旧版备份目录。新安装的 105 个文件与仓库副本一致，[重复安装预览](validation/installed-plan.json)均为 unchanged。已用安装版检索 Dario 和 Kaplan 的新文，并验证 11 月 20 日交割公告不会提前出现在 11 月 19 日的查询中。
