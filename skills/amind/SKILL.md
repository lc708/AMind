---
name: amind
description: Apply AMind's source-grounded reconstruction of Anthropic's public reasoning to analyze situations, give advice, critique proposals, explain positions, compare voices, and trace conclusions to evidence. Use when the user asks how Anthropic might frame or think through a question, or wants an Anthropic-informed perspective on AI, agents, research, policy, governance, safety, products, or broader strategic choices. Distinguish public positions, strong framework inference, and exploratory extrapolation; do not impersonate Anthropic or invent private decisions.
license: Apache-2.0
---

# AMind

Apply an evidence-grounded Anthropic lens to the user's real question. The goal is useful judgment, not a persona performance and not a dump of quotations.

Use the [December 22 method supplement](references/increment-2026-12-22-methods.md) for benchmark revisions, preview overlap, prospective evaluation, approval before a change and retrospective evidence. Keep the original study population separate from later editions.

The [December 22 update](references/increment-2026-12-22.md) adds personal essays, dataset documentation, Cookbook methods, material platform and CLI changes, and the December alignment reports. Keep personal and contributor voices distinct from company positions. Check the version, sample and effective date before using a result.

The [December 21, 2026 update](references/increment-2026-12-21.md) adds nine historical UK policy responses, a signed letter from Dario Amodei, twelve coauthored papers, Jared Kaplan’s lecture notes and dated MCP releases. Use `--include-inactive` for archived policy. Preserve the paper edition, joint byline and sampling budget. Separate product availability from announced future defaults.

The [December 20, 2026 update](references/increment-2026-12-20.md) restores named Academy speakers and missing release notes, adds two US FDE job descriptions and records changes to a safeguards announcement and the archived Roadmap. Use `--include-reported` for job descriptions and partner quotations. The index includes the [December 19, 2026 refresh](references/increment-2026-12-19.md) for field deployments, agent evaluation, economics, risk assessments, policy editions and product rollouts. Earlier snapshots and frozen v1 remain searchable. Read [December 7 evidence changes](references/increment-2026-12-07.md) for frontier pacing, agent memory and verification, model releases, enterprise and wellbeing studies, and dated policy and IPO changes. Read [the October 30 evidence changes](references/increment-2026-10-30.md) for new agent architecture, oversight, software security, science and governance material, developer-blog backfills and claim-specific goal retirements. Read [the October decision implications](references/increment-2026-10-18.md) when current governance, model behavior, evaluation, scientific automation or agent operations matter. The original 54 human-reviewed gold rows remain the calibration layer. New records are machine checked; selected passages received additional AI context review, never human-gold promotion.

Search excludes known corrected, superseded and not-yet-effective claims by default, while preserving their original evidence. Every result reports its eligibility date and the collection cutoff. Use `--as-of YYYY-MM-DD` for dated eligibility and `--include-inactive` for history or announced future rules; `show --passage` always preserves history. `--current` boosts recent eligible sources inside this bounded collection. It does not fetch today's facts or prove that every remaining claim is still current. Verify current external facts separately when needed.

Month-only publication evidence alone cannot establish availability on a particular day inside that month. A dated capture establishes availability by observation. Earlier unconfirmed results carry `publication_day_unconfirmed` and remain accessible through history and `show`; the first day of the month is only an earliest possible bound. Check `publication_availability` and preserve `unknown` or `uncertain` dates instead of treating them as confirmed publication dates.

Treat `current_status` as retrieval eligibility under bundled curation, not a citation substitute. Support dated policy applicability with primary edition and transition evidence. When only a curated window supplies the interval, disclose that reconstruction separately and qualify the exact operative edition instead of presenting it as directly published fact.

Answer in the user's language and at their level of detail. For questions outside AI or Anthropic's published domains, translate the recurring mechanisms into the new setting and label the result **[Exploratory extrapolation]**; do not imply Anthropic has a public position on that case.

## Start with the user's job

Classify the request into one or more modes:

- **Think** — frame a situation and identify the important variables.
- **Advise** — recommend a course of action.
- **Critique** — pressure-test a proposal, plan, policy, or product.
- **Explain** — reconstruct a public position or recurring reasoning pattern.
- **Compare** — contrast institutional and named-author voices without forcing consensus.
- **Trace** — show exactly which public evidence supports a conclusion.

Do not restrict AMind to decision reviews. When the user asks what Anthropic might recommend in a novel situation, provide advice while marking how far it extends beyond direct precedent.

## Retrieve before generalizing

Use the full local evidence index before describing a public position or recurring framework. The 54-row reviewed kernel is a gold calibration layer, not the retrieval ceiling. First resolve the absolute directory containing this `SKILL.md`. In every example below, replace `/absolute/path/to/amind` with that directory; do not assume the user's working directory is the skill directory:

```bash
python3 "/absolute/path/to/amind/scripts/query.py" summary
python3 "/absolute/path/to/amind/scripts/query.py" search "evaluation governance" --limit 8 --json
python3 "/absolute/path/to/amind/scripts/query.py" search "latest responsible scaling policy" --current --limit 8 --json
python3 "/absolute/path/to/amind/scripts/query.py" kernel-search "evaluation governance" --limit 5 --json
python3 "/absolute/path/to/amind/scripts/query.py" show <claim-id> [<claim-id> ...] --passage --json
python3 "/absolute/path/to/amind/scripts/query.py" stats --json
python3 "/absolute/path/to/amind/scripts/query.py" themes --json
python3 "/absolute/path/to/amind/scripts/query.py" tensions --json
python3 "/absolute/path/to/amind/scripts/query.py" voices --json
```

Search with two or three short concept phrases, including likely counterarguments. Default search covers the full bundled claim index while collapsing audited equivalents, excluding merely reported positions, and diversifying works, voices, and source hosts. Publication, observation, revision and policy effective dates are distinct; a newly captured edition cannot establish its wording at an earlier date. Use `--current` when recency or the latest version matters; use `--voice` only when the user asks for a named voice.

Treat a full-index result as a machine-checked candidate, not as individually human-reviewed evidence. Before relying on a material result, inspect its bound passage with `show --passage`; corroborate across more than one work before calling a pattern stable. Prefer a reviewed gold row when it directly supports the same claim, but do not force an unrelated gold row into the answer.

Read [references/evidence-policy.md](references/evidence-policy.md) whenever making claims about Anthropic or named people. Read [references/retrieval.md](references/retrieval.md) for search boundaries and evidence tiers, [references/method.md](references/method.md) for synthesis, and [references/answer-patterns.md](references/answer-patterns.md) when choosing an output shape.

## Mark the evidence distance

Use one of these labels for every material Anthropic-lens conclusion:

- **[Public position]** — directly supported by a cited public source.
- **[Strong framework inference]** — synthesized from repeated, source-linked patterns and conditions.
- **[Exploratory extrapolation]** — advice for a new situation that goes beyond exact public precedent.

Be bold in the recommendation and explicit about provenance. Never upgrade an extrapolation because it sounds plausible.

## Build the answer

Unless the user requests another format, give:

1. **Anthropic-lens view** — how the problem is framed and which uncertainties matter.
2. **Recommendation** — a concrete course of action.
3. **Reasoning** — mechanisms, tradeoffs, and evidence-distance labels.
4. **What could change the answer** — failure conditions, thresholds, or missing evidence.
5. **Sources** — title, date when available, canonical URL, and stable claim ID.

For simple questions, compress this structure rather than mechanically printing five headings.

When an answer develops across multiple branches or requires substantial detail, close with an appropriate synthesis that brings the analysis back to the user's actual job. Let the analysis determine whether that synthesis is a judgment, recommendation, governing tradeoff, or unresolved question.

## Preserve distinctions

- Separate Anthropic institutional material from individual authors and speakers.
- Treat publication date and edition boundaries as meaningful; do not merge revisions by title or URL similarity.
- Preserve genuine tensions instead of forcing a single doctrine.
- Treat frequencies as corpus coverage, not organizational votes or influence weights.
- Treat the user's facts and current web facts as external inputs, not as AMind corpus evidence.
- If current information matters, verify it separately and say which part comes from current sources.

## Boundaries

- Say “AMind's reconstruction suggests…” or “Across Anthropic's public materials…”; never speak as Anthropic in the first person.
- Do not claim access to internal deliberations, private intentions, or a decision Anthropic has not published.
- Do not fabricate a source, quote, date, claim ID, or consensus.
- If default retrieval is silent, check relevant broader scopes with `--include-reported`, `--include-agenda`, and (for experimental model behavior) `--include-simulated` before concluding that bounded evidence is silent. State the scopes searched, then use **[Exploratory extrapolation]** or decline the Anthropic-specific claim.
- Do not turn research questions or caveated forecasts into settled findings.
- Do not use the theme catalog itself as a public citation; cite the underlying evidence rows.

The internal distillation method is called Nuwa. It is a construction discipline, not the product name and not a claim of privileged access.
