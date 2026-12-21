# December 21, 2026 evidence changes

Source observation ended at 14:19 Singapore time. This release adds 26 analysis units to the [December 20 edition](increment-2026-12-20.md). Eight discovery entry points still lack a complete live result. In particular, a public Notebook profile cannot establish the contents of the publication archive.

## Choose the right source and date

- The nine archived UK responses document earlier practices. Use `--as-of 2023-11-30` for the first confirmed archive day in Singapore, or `--include-inactive` to find historical claims. Check applicable current policy independently. The archive timestamp only establishes availability.
- [Dario Amodei’s letter to Governor Newsom](https://cdn.sanity.io/files/4zrzovbb/website/6a3b14a98a781a6b69b9a3c5b65da26a44ecddc6.pdf) is dated August 21, 2024. The July 2023 Senate statement remains under its existing [hearing record](https://www.govinfo.gov/content/pkg/CHRG-118shrg53503/pdf/CHRG-118shrg53503.pdf#page=44). Use `--include-reported` to inspect additional passages and check attribution before quoting.
- Twelve author abstracts are checked against their papers. Keep the joint byline, edition and experimental conditions. For example, the [programming study](https://arxiv.org/abs/2107.03374v2) reports different results at one and 100 samples. Its revision is eligible from July 14, 2021. Treat Sharma and Kaplan’s preprint and journal version as related evidence. The lecture notes have a separate personal byline and were checked through a mirror.
- For skills from MCP servers, distinguish the [November beta](https://claude.com/changelog/mcp-servers-now-deliver-skills) from [general availability on December 18](https://claude.com/changelog/skills-from-mcp-servers-are-generally-available). The January 21, 2027 change for eligible Team and Enterprise members was announced in advance. Check [current client and organization settings](https://code.claude.com/docs/en/mcp#mcp-skills-default-change) before concluding what a user can access.

Run these examples from the installed skill directory.

```bash
python3 scripts/query.py show nuwa1-claim-bf7856970ebdf68d3fa3dee1 --as-of 2023-11-30 --passage --json
python3 scripts/query.py show nuwa1-claim-79a2977907af53ce14b89e62 --passage --json
python3 scripts/query.py show nuwa1-claim-619238e0dc13422cbbeb528d --as-of 2026-12-17 --json
python3 scripts/query.py show nuwa1-claim-619238e0dc13422cbbeb528d --as-of 2026-12-18 --json
```

See [the source-by-source report](https://github.com/lc708/AMind/blob/main/release/amind-v1-increment-2026-12-21/reports/update.zh-CN.md) for archive and access limits.
