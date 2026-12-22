# 12 月 22 日专业材料复查清单

以下六项均来自本日首版的 [10 条目录记录](../audits/method-candidates.jsonl)。每个编号可在 AMind 中用 `python3 -B scripts/query.py show CLAIM_ID --passage` 打开。参见[逐条映射](../audits/method-coverage.json)和[采集范围](../audits/method-policy.json)。

### 1. [BioMysteryBench (full set)](https://huggingface.co/datasets/Anthropic/BioMysteryBench-full)

Anthropic，修订月份为 2026-07。原研究的 99 题和 v11 的 90 题各有适用时间。答案审核后删去 9 题、修改 24 题。仅引用版本与限定用途。

`nuwa1-claim-2c1c488b6d7c9995c16fc400`、`nuwa1-claim-b97f39219ca57b09f762f483`、`nuwa1-claim-eb0ff23ec56c5cdc45d20767`

### 2. [BioMysteryBench (preview)](https://huggingface.co/datasets/Anthropic/BioMysteryBench-preview)

Anthropic，修订月份为 2026-07。5 题预览集来自完整集，随版本换题。不能当作独立样本追加，也不能用它代表完整集表现。

`nuwa1-claim-12f0d5d65ebc09298c6ad8ca`、`nuwa1-claim-34b3493f822c63cd41cb938d`

### 3. [ShellFold predictions](https://huggingface.co/datasets/Anthropic/shellfold-predictions)

Anthropic，未确认首发日。保留失误，区分已知结果与结果公开前锁定的 160 条预测。核验时间凭证与完整分母后再评价表现。

`nuwa1-claim-61b7bb33067a19708f736ba3`

### 4. [The site reliability agent](https://platform.claude.com/cookbook/claude-agent-sdk-03-the-site-reliability-agent)

Ben Lehrburger、Isabella He，2026-02-16。先用只读信息定位问题，将处置单独授权。按清单核对提案，变更后复核健康指标并复盘。

`nuwa1-claim-1c371b8f888fc6f1a3962c5a`、`nuwa1-claim-1d5604bce5175ea71545ef29`、`nuwa1-claim-2a696c539c28e5af76d022dd`、`nuwa1-claim-661e69ebbd3230b4395b70fe`、`nuwa1-claim-7e7abcf85c8b3fadfd9a1439`、`nuwa1-claim-9b0f7623fd54dfb58f7d5a9a`

### 5. [Review your agents' sessions for security issues with Claude](https://platform.claude.com/cookbook/managed-agents-cma-agent-security-review)

Brad Abrams，2026-10-16。事后审查只能回顾已记录的事件。引文逐条对照被引事件，冲突和有疑点的结论须交人复核。

`nuwa1-claim-317276fec2732bd27d27bbeb`、`nuwa1-claim-526fc795195b43610393c286`、`nuwa1-claim-a24c0835499c1c3d167f6e76`、`nuwa1-claim-d66c4f267519a790d296f024`、`nuwa1-claim-df4afeadf2088ae0c85b1d33`

### 6. [Build an SRE incident response agent with Claude Managed Agents](https://platform.claude.com/cookbook/managed-agents-sre-incident-responder)

Gagan Bhat，2026-04-10。遵循团队手册，提交拟议变更，并在执行前取得人工批准。保留会话轨迹以便复核。示例使用模拟环境。

`nuwa1-claim-1742d20fff856f300901eed1`、`nuwa1-claim-2e7eac825f7240ae94366061`、`nuwa1-claim-49597d8c221ec1b3e34581bb`、`nuwa1-claim-9c4f47d24cde9fb66e44ad3c`、`nuwa1-claim-d2f16794f384057ec203f376`

## 继续只保留目录记录

两项专项研究数据与两个专业工具示例超出本次通用评测和交付方法的收录范围。四项均未请求正文、下载附件或生成知识条目。

- [claude-protein-binder-design](https://huggingface.co/datasets/Anthropic/claude-protein-binder-design)
- [scorpion-toxin-binder-design](https://huggingface.co/datasets/Anthropic/scorpion-toxin-binder-design)
- [claude-agent-sdk-06-the-vulnerability-detection-agent](https://platform.claude.com/cookbook/claude-agent-sdk-06-the-vulnerability-detection-agent)
- [tool-use-threat-intel-enrichment-agent](https://platform.claude.com/cookbook/tool-use-threat-intel-enrichment-agent)
