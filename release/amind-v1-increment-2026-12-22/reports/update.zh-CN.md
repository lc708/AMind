# AMind 1.9.0 更新记录

新加坡时间 2026 年 12 月 22 日 02:06:45 完成本轮来源检查。与 [12 月 21 日快照](../../amind-v1-increment-2026-12-21/manifest.json) 比较，新增 216 个分析单元、1,818 个段落、8,900 条论断。合计 2,190 个分析单元、26,962 个段落、190,685 条论断。54 条人工审阅的 Gold 保持原样。

## 每次采集检查什么

| 渠道 | 规则 | 本次范围 |
| --- | --- | --- |
| [Jan Leike](https://aligned.substack.com/) | 复查完整站点地图并验证署名与发布日期 | 14 篇，保留个人观点归属 |
| [Anthropic 数据集](https://huggingface.co/Anthropic/datasets) | 复查官方目录、数据卡和 Economic Index 分版文档 | 16 个数据集中的 11 份卡片，另有 10 份方法与版本说明 |
| [Claude Cookbook](https://platform.claude.com/cookbook/) | 复查目录，按署名保留方法正文 | 102 篇中收录 97 篇，代码、运行输出与站点导航不作为作者论断 |
| [Claude Platform](https://platform.claude.com/docs/en/release-notes/overview) | 按发布日期和单条变更筛选 | 187 个日期、445 条中选 89 条，涉及 66 天 |
| [Claude Code](https://code.claude.com/docs/en/changelog) | 按版本和单条变更筛选 | 465 个版本、12,612 条中选 14 条，涉及 11 个版本 |

两份日志共选中 103 条，按原生锚点形成 77 个分析单元。优先收录会改变接口、模型迁移、使用口径、工作流、输出结构或组织交付的内容。常规样式改动和零碎修复不参与检索。保留原始页面供重放。每条选中项的理由和指纹见[平台记录](../audits/claude-platform-material-changes.jsonl)与[客户端记录](../audits/claude-code-material-changes.jsonl)。2.1.347 的一条历史 beta 说明保留了原始段落，未拆成独立论断。部分生物研究、专门安全及运维条目共 10 项仅保留[目录记录](../audits/channels.json)。

## 补录与使用边界

- 187 个单元带有更早的发布日期，6 个是上次截止日 12 月 21 日首次入库的材料，23 个缺少明确发布日期。后者使用可验证的观察日。6 个重定向别名和 1 份内容不变的系统卡未重复计入。
- 12 月 21 日的[对齐公告](https://www.anthropic.com/research/aligning-claude)与[训练干预](https://alignment.anthropic.com/training/interventions/)、[评测](https://alignment.anthropic.com/training/evaluations/)和[提示策略更新](https://alignment.anthropic.com/training/removing-inoculation-prompting/)一并收录。全局提示调整实施于 10 月 19 日，报告保留了特定训练条件的限制。
- [Academy 接口指南](https://platform.claude.com/docs/en/manage-claude/academy-enrollments)与当日两处发布说明共同说明读取条件、完课状态及适用组织。验收业务收益仍须检查真实项目。
- 12 月 18 日的正式发布替代此前两份 MCP 技能 beta 说明。2027 年 1 月 21 日的计划默认值切换沿用上一版时间规则。早期日志和旧版经济指数说明保留历史查询。现有 376 条证据适用规则中新增 98 条，包含无明确发布日期的来源和历史版本。

## 经济指数核对

[官方 v1.0 文件](https://huggingface.co/datasets/Anthropic/EconomicIndex/tree/main/v1.0)的发布标识为 2026-10，实际数据截至 10 月 31 日。按清单复算三份 CSV 的 SHA-256，逐行检查共 16,795,492 条汇总记录。行数不能换算为用户或对话数量。

| 文件 | 行数 | 有数据的月份数 | 10 月全球总体自动化占比 |
| --- | ---: | ---: | ---: |
| claude_ai.csv | 15,168,807 | 31 | 50.84% |
| 1p_api.csv | 1,006,430 | 7 | 93.36% |
| claude_code.csv | 620,255 | 7 | 81.17% |

各产品独立抽样，表中占比使用各自分母，不做跨产品加总或客户收益推断。结束日期为开区间，未发布单元不补零。约 2.17 GB 的原始 CSV 未复制到版本库。见[逐月结果与文件指纹](../../../reviews/2026-12-22-update/validation/economic-index.json)和[复核脚本](../../../skills/amind-fde/scripts/economic_index.py)。

## 技能与验证

| 技能 | 本次变化 |
| --- | --- |
| [AMind 1.9.0](../../../skills/amind/SKILL.md) | 40 条重点论断逐条复核，5 个主题补充出处和适用条件 |
| [FDE 0.4.0](../../../skills/amind-fde/SKILL.md) | 39 个来源和 88 条转述。86 条对应主库段落，两条导航或身份材料按原网页核对 |
| [Engineering 0.8.0](../../../skills/amind-engineering/SKILL.md) | 区分插件最新版本、实际提供版本和成员观测结果，检查多回合命令行输出归属 |
| [Eval Improve 0.9.0](../../../skills/eval-improve/SKILL.md) | 按同一案例和重复编号配对，检查质量底线、失败等待时间、成本和尾部延迟 |

[102 个配置入口](../audits/configured-sources.json)中有 94 个通过采集校验，含五个新渠道。八个旧入口仍保留[上次成功检查时间](../audits/prior-gaps.json)，沿用[上次补查结果](../../amind-v1-increment-2026-12-21/audits/source-recovery.json)。221 个选中网址与 2 份附件全部取得正文。完整清单见[来源明细](source-inventory.zh-CN.md)，离线验证范围见[测试记录](../../../reviews/2026-12-22-update/validation/final.json)。
