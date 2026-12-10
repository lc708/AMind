# AMind 知识更新 · 2026 年 12 月 7 日

本轮观察窗口为新加坡时间 10 月 31 日至 12 月 7 日。新增 91 个分析单元、1,370 段原文、16,831 条原子命题。合并后共 1,698 个单元、22,886 段、157,496 条命题。原有 54 条人工校准样本保持不变。[数据清单](../manifest.json)记录文件指纹和总数。

## 哪些内容值得重新查

| 主题 | 新证据与使用边界 |
|---|---|
| 前沿能力与治理 | [Dario Amodei 续篇](https://darioamodei.com/post/we-must-pace-the-frontier-part-2)只确认到 11 月。[Jared Kaplan 的文章](https://www.anthropic.com/research/measuring-capabilities-pacing-frontier)发表于 12 月 4 日。区分预训练损失、下游能力和治理提案，文中转述的他人主张保留原归属。 |
| 代理与工程 | 新增[代理记忆](https://www.anthropic.com/research/components-of-agent-memory)、[协作失败实验](https://alignment.anthropic.com/2026/worse-together/)、[代码验证](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)等。跨会话记忆、模型权重和临时上下文分别处理。形式证明复现实验中的团队规模只适用于该实验。 |
| 评测与可解释性 | [安全评测](https://www.anthropic.com/research/building-strong-safety-evaluations)强调领域和测量专长。[团队研究方向](https://transformer-circuits.pub/2026/priorities-update/index.html)涉及监测和行为归因，研究计划与已验证效果分开。 |
| 模型与产品 | 纳入 [Fable 5.2 与 Mythos 5.2 发布材料](https://www.anthropic.com/claude-fable-and-mythos-5-2)、264 页系统卡、Message Threads、托管与自托管代理、企业功能。区分发布前测试、可用范围、权限与试用条件。 |
| 工作与福祉 | [企业研究](https://www.anthropic.com/research/working-with-ai)基于 58 家客户的 66 次访谈。[福祉调查](https://www.anthropic.com/research/wellbeing-ai-use)没有非用户对照组。不能由此推断总体因果效果。 |
| 人物与科技 | 新收录 Import AI 479–483、科研使用调查、物理与电子设计案例。个人预测、第三方转述和模拟内容分开。 |

## 如何判断时间与版本

[91 个单元](source-inventory.md)包括窗口内发表 74 个、历史回补 1 个、首次收录但发表日未确认 11 个、已有作品修订 5 个。正文、报告和附录可能属于同一研究。另有 16 个迁移别名、11 个未变正文或附件、3 个模板变化和 1 个失效附件未计入新增。[逐项判断](../delta/source-decisions.jsonl)保留依据。

[新增 29 条时效决定](../curation/current-status.jsonl)与原 134 条合并。11 月 12 日的两项政策沿用原生效日期。模型概览、退役手册、Constitution、RSP 总览和透明度页按 12 月 7 日观察切换。页面变化不自动证明当天修订了政策。8 月风险报告内部复核摘录在 12 月 2 日公开。IPO 相关材料分别按 11 月 18 日定价及注册生效、11 月 20 日交割公告更新。保留原申报事实和历史日期查询。

## 覆盖缺口与复核

[90 个入口](../audits/discovery-summary.json)共发现 7,504 个唯一网址。6 个入口失败，涉及 Notebook 的三个配置、Dario 旧归档、Jared Kaplan 的高校目录和 Yuntao Bai 的 arXiv 查询。Dario 个人站点地图与 Anthropic 研究页提供了上述两篇文章。未核实所有访谈或站外材料。

111 个选定网址另跟随 11 个附件链接，共留存 122 份记录。旧版 RSP 2.0 附件链接跳回首页，已排除该页面。通过[官方版本目录](https://www.anthropic.com/responsible-scaling-policy)另行核对[替代 PDF](https://assets.claude.com/616dee633636e5bd309cb73aed8622e80fe47839.pdf)首页的 2024 年 10 月 15 日生效日期，[副本](../audits/historical-rsp-2.0.pdf)仅供核查，未计入新增。原链接仍标为失效。[74 个入口通过入库核验](../audits/checkpoint-verification.json)，其余保留原游标。

全部新增命题均检查原文、引文位置与哈希。[16 条选段](../curation/claim-reviews.jsonl)另经 AI 复核，[60 个来源](../curation/source-scope-notes.jsonl)附适用范围。没有新增人工审核样本。新证据的数量不能衡量整体回答质量。
