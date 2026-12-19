# December 20, 2026 evidence changes

The Singapore observation cutoff is December 20, 2026 at 01:21. The refresh adds nine backfilled works and three later captures. It retains the [December 19 edition](increment-2026-12-19.md), including dated eligibility decisions. No new publication dated December 19 or 20 was confirmed within the checked sources. Eight of 97 entry points remained incomplete.

## Find the right voice

Search job descriptions and partner quotations with `--include-reported`. The [New York manager](https://job-boards.greenhouse.io/anthropic/jobs/5099753008) and [US FDE](https://job-boards.greenhouse.io/anthropic/jobs/5302966008) listings describe distinct responsibilities. Original posting dates precede updates to the listings. The captured wording is eligible from December 20. Use location, role and posting ID when discussing staffing, qualification and handoff.

[Claude Frontier Academy](https://www.anthropic.com/news/claude-frontier-academy) uses Frontier in the program name. The job postings use Forward. The refreshed Academy text restores seven partner credits, including Ram Ramalingam of Accenture. Separate their comments from Steve Corfield's remarks and the institution's training target. Count the editions once per underlying work.

## Read the date and scope

- The [Roadmap archive](https://www.anthropic.com/responsible-scaling-policy/updates) distinguishes completion of an evaluator proposal goal on December 15 from its removal on December 18. The earlier Roadmap evidence remains available. The archive's wording was captured December 20.
- [Sam McCandlish's announcement](https://www.anthropic.com/news/expanding-safeguards-ai-research) was published December 18. Its revised condition appears in the December 20 capture. Preserve the prospective scope of statements about the next Opus model.
- For Claude Data, distinguish the [November release](https://claude.com/changelog/claude-data-generally-available), [December 17 availability](https://claude.com/changelog/claude-data-certified-queries-live-sharing-ga) and later changes to default settings. For Enterprise Frontier Safeguards check the [separate platform beta](https://claude.com/changelog/enterprise-frontier-safeguards-for-platforms-beta) before applying the internal-use restriction to a customer-facing service.

Run from the installed knowledge skill directory.

```bash
python3 scripts/query.py search "Ram Ramalingam" --current --include-reported --limit 3 --json
python3 scripts/query.py show nuwa1-claim-a6fd9161fbc22494a28736a1 --passage --json
python3 scripts/query.py search "certified queries live sharing" --as-of 2026-12-16 --limit 5 --json
python3 scripts/query.py search "certified queries live sharing" --as-of 2026-12-17 --limit 5 --json
```

The full review is in [the December 20 report](https://github.com/lc708/AMind/blob/main/release/amind-v1-increment-2026-12-20/reports/update.zh-CN.md).
