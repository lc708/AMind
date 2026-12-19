# AMind 1.7.0 知识主库更新

**本轮观察截至 2026 年 12 月 20 日 01:21（新加坡时间）。** 主库与 [FDE 0.2.0、Engineering 0.6.0、Eval Improve 0.7.0](../../../AMIND-SERIES.md) 的复核日期已对齐。从 [12 月 19 日版](../../amind-v1-increment-2026-12-19/reports/update.zh-CN.md)的采集日开始回查，未确认在 12 月 19 日或 20 日新发表的资料。最晚确认发表日仍为 12 月 18 日。20 日后续发布的内容需在下轮复查。

| 统计 | 12 月 19 日 | 本次增加 | 12 月 20 日 |
|---|---:|---:|---:|
| 分析单元 | 1,936 | 12 | 1,948 |
| 段落 | 24,974 | 49 | 25,023 |
| 可检索论断 | 180,994 | 403 | 181,397 |
| 时效记录 | 243 | 11 | 254 |
| 人工审核 Gold 样本 | 54 | 0 | 54 |

[逐条来源清单](source-inventory.zh-CN.md)包含 9 个首次收录的历史单元和 3 份修订版。修订版保留上下文，所以新增的 403 行论断包含与前版重复的内容。综合分析时应按作品去重，按日期选择适用版本。

## 补齐配套技能用到的资料

- **岗位与交付**　补入[美国 FDE](https://job-boards.greenhouse.io/anthropic/jobs/5302966008)和[纽约管理岗](https://job-boards.greenhouse.io/anthropic/jobs/5099753008)。[公开招聘目录](https://boards-api.greenhouse.io/v1/boards/anthropic/jobs)记录两者首次发表于 8 月 12 日和 2 月 5 日。两份说明都经过修改，当前文字从本轮采集日起可查。筛选项目、资源分配、工程审查和沉淀可复用材料均须按具体岗位解释。
- **合作方署名**　[Claude Frontier Academy](https://www.anthropic.com/news/claude-frontier-academy)于 10 月 2 日发布。10 月保留的原始网页含有七位合作方发言人的姓名，旧正文丢失了这些署名。本次恢复姓名、职务与机构，将 20 条合作方表述标为转述。Accenture 的 Ram Ramalingam、Anthropic 的 Steve Corfield 和公告本身分别归属。培训计划称 Frontier，招聘岗位称 Forward。
- **配套核对**　[对应记录](../audits/field-coverage.json)覆盖 FDE 索引的 29 个来源、66 个定位词。27 个内容来源的 64 个定位词已匹配到段落，另两个对应合集导航和个人身份页，保留网页核验记录。工程、评测引用的代码评审分析、代理运行流程、开发实践和安全评测文章均有主库记录。配套技能中的本地工具和其他厂商的产品说明不作为 Anthropic 的公开立场。

## 修订内容与时效

[研究防护公告](https://www.anthropic.com/news/expanding-safeguards-ai-research)的首发日期为 12 月 18 日。原文修订后，风险条件改为相关能力是否容易被发现，保留了对下一款 Opus 的前瞻表述。[路线图历史页](https://www.anthropic.com/responsible-scaling-policy/updates)补齐了独立评估提案目标的完成和移除时间。12 月 15 日发布的政策原则被认定为完成目标，12 月 18 日移出路线图。新归档页按观察时间切换，原有带日期的路线图证据保留。

旧解析方法逐个读取网页中的数据块，会漏掉跨块的产品发布说明。拼接后，两次快照各有 377 条相同的发布日期记录，12 月 7 日起的 81 条均有对应正文。本次补录 7 条，包含 [12 月 10 日桌面版推理提供商更新](https://claude.com/changelog/desktop-two-new-inference-providers)。检索旧说明时还需应用两项后续变化。

- [Claude Data](https://claude.com/changelog/claude-data-certified-queries-live-sharing-ga) 的认证查询和实时分享于 12 月 17 日转为正式可用。企业默认设置另有生效时间。
- [Enterprise Frontier Safeguards 平台测试](https://claude.com/changelog/enterprise-frontier-safeguards-for-platforms-beta)在 12 月 17 日扩展了适用场景，须核对客户及平台资格。

## 覆盖范围和验证

[入口对比](../audits/discovery-comparison.json)显示 8,098 个原有网址全部保留，新增的一个网址为第三方插件页，仅记入审计。检索入口发现的网址不等于已收录作品。检查的 29 份正文和附件中，11 份内容未变，6 份为已核实的地址迁移，12 份进入增量。[逐项决策](../delta/source-decisions.jsonl)保留处理依据。

[97 个配置入口](../audits/checkpoint-verification.json)中 89 个完成本轮检查。余下 [8 个入口](../audits/prior-gaps.json)仍有失败，包括 Notebook 的三个入口、旧政策目录、Dario Amodei 的两个入口及 Jared Kaplan 的两个入口。失败入口沿用此前成功检查时间。未重新枚举全部历史网络存档。

[来源绑定](../audits/source-binding-verification.json)覆盖新增的 49 个段落和 403 条论断。[上下文复核](../curation/curation-audit.json)由 AI 完成，额外复核 41 条论断，未新增人工 Gold。原始记录、历史版本和旧时效决定均保留。另见[完整测试记录](../../../reviews/2026-12-20-update/validation/final.json)及[检索示例](../../../skills/amind/references/increment-2026-12-20.md)。
