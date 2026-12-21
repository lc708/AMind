# AMind 1.8.0 更新报告

截至 2026 年 12 月 21 日 14:19（新加坡时间），主库在 [12 月 20 日快照](../../amind-v1-increment-2026-12-20/manifest.json) 上新增 **26 个分析单元、121 个段落和 388 条论断**。本轮可确认的最新发布日期是 12 月 19 日。抓取日与发布日期分开记录。完整清单见[逐条来源](source-inventory.zh-CN.md)。

## 8 个入口的排查结果

8 个入口涉及 16 个不同的失败网址。直连复测仍有失败，全部保留原成功时间。下表列出其他公开渠道能核实的范围。可对照[原始请求](../audits/source-fetches.jsonl)、[失败网址](../audits/prior-gaps.json)、[补查依据](../audits/source-recovery.json)和[公开记录比对](../audits/public-record-checks.json)。

| 入口 | 直接访问 | 补查结果与使用范围 |
| --- | --- | --- |
| Anthropic 历史政策 | 英国回应目录和 9 个旧地址返回 404 | 从 Common Crawl 父页找回 9 个实际子路径，逐个核对 Wayback 归档正文、规范网址和哈希。只供历史检索。 |
| Notebook 首页 | 无有效响应 | [公开账号](https://substack.com/@anthropicnotebook)可核对身份，未显示可验证的文章。 |
| Notebook 站点地图 | 无有效响应 | 上一次可用地图只有关于页和归档页，不能据此断言当前目录为空。 |
| Notebook 最新内容 | 无有效响应 | 未取得可复核的新文章列表，保留缺口和旧检查点。 |
| Dario 个人归档 | 归档页返回 404 | [主页](https://darioamodei.com/)和[站点地图](https://darioamodei.com/sitemap.xml)列出的 7 篇均已入库。从[政策文章](https://darioamodei.com/post/policy-on-the-ai-exponential)补入 2024 年 8 月 21 日致加州州长的署名信。 |
| Dario 署名材料 | 参议院 PDF 连接失败 | 复查另 5 篇文章。将 2023 年 7 月 25 日书面证词的 193 行有效文本逐一与[政府听证记录](https://www.govinfo.gov/content/pkg/CHRG-118shrg53503/pdf/CHRG-118shrg53503.pdf#page=44)对应，沿用已有单元。 |
| Jared Kaplan 院系页及简历 | 返回 403 | 通过公开阅读结果核对 [JHU 介绍](https://physics-astronomy.jhu.edu/directory/jared-kaplan/)和[简历](https://krieger.jhu.edu/physics/wp-content/uploads/sites/11/2013/05/JaredKaplanCVFall2018.pdf)中 46 条编号书目。仅保存核对记录，未声称取得原始文件。 |
| Jared Kaplan 出版目录 | 原入口访问不完整 | 复核[公开书目](https://scholar.google.com/citations?hl=en&user=KNr3vb4AAAAJ)的 159 行，排除同名、重复和无关学科条目。从原论文页补入 12 篇合著论文的摘要，另补 1 份署名讲义的选段。 |

## 新资料怎样使用

- **历史政策**　[存档索引](../sources/archive-index.json)保留目录和 9 份子页。2023 年 11 月 30 日是新加坡时区下能确认的存档时间，文中 10 月 5 日指来信日期。导入时划入历史检索，不推定政策的生效或终止日。Claude 2 模型卡和第一版 RSP 的失效附件按官方替代文件与原有记录核对，避免重复入库。
- **研究与署名**　每份摘要均用论文 PDF 的题目、署名和开头文字交叉核对。10 个 arXiv 版本按当版日期检索。ACL、JMLR 只有月份，未填造日期。Sharma 和 Kaplan 论文的预印本及期刊版属于同一研究线索。合著结果归研究团队。[课程讲义镜像](https://smaeland.github.io/reference-manager/pdfs/ContemporaryMLforPhysicists.pdf)与[原站](https://sites.krieger.jhu.edu/jared-kaplan/files/2019/04/ContemporaryMLforPhysicists.pdf)的公开题名、署名和首页相符，无法确认两份文件逐字节相同。仅提取部分章节的论断。
- **产品时间线**　另补三篇产品公告。区分 [11 月 24 日测试版](https://claude.com/changelog/mcp-servers-now-deliver-skills)、[12 月 18 日正式可用](https://claude.com/changelog/skills-from-mcp-servers-are-generally-available)及 [12 月 19 日周报](https://claude.com/changelog/also-shipped-december-14-2026)。2027 年 1 月 21 日为部分 Team 和 Enterprise 成员的计划默认变更。实际配置仍需在客户环境核实。

## 主库和应用技能

主库现有 1,974 个分析单元、25,144 个段落和 181,785 条论断。新增 24 条带日期的使用规则，保留旧版本。新增论断逐条匹配引文，另选 34 条由 AI 复核上下文。人工复核的 54 条核心证据保持原样。详见[复核记录](../curation/curation-audit.json)。

| 技能 | 本次更新 | 可复查的材料 |
| --- | --- | --- |
| amind-fde 0.3.0 | 增加任务分布、服务器技能、数据留存、模型说明和人工复核案例。34 个来源中的 74 条定位对应主库段落，另 2 条保留导航或身份页。 | [逐条映射](../audits/field-coverage.json)和[来源复查](../../../reviews/2026-12-21-update/validation/fde-sources.json) |
| amind-engineering 0.7.0 | 区分连接器和直接服务器，分别检查策略、版本与实际会话证据。 | [MCP 技能检查](../../../skills/amind-engineering/references/mcp-skills.md) |
| eval-improve 0.8.0 | 在相同任务和采样预算下区分首次成功、重复尝试成功和缺失结果。 | [采样预算检查](../../../skills/eval-improve/references/sample-budget.md) |

## 覆盖与验证

97 个发现入口中有 89 个通过全流程校验。与前一版相比，去重网址从 8,099 增至 8,139。[新增的 48 个网址](../audits/discovery-comparison.json)包括 46 个第三方市场条目及 2 篇产品公告，另有 8 个市场网址不再列出。市场目录变化只记录发现信息。

本次选择的 46 份正文与 6 个附件全部核验，其中 43 份来自在线抓取、9 份来自存档。除新增 26 个单元外，8 份正文未变，6 个重定向指向已有资料，12 份只有编辑或模板差异。可复查[逐项处置](../delta/source-decisions.jsonl)和[最终验证记录](../../../reviews/2026-12-21-update/validation/final.json)。测试使用本地样本，未调用付费模型或线上评分器。
