# Integration review and field measurements

Use a normalized, redacted capture from the actual application. The local helper reads one JSON object and prints a diagnostic. Exit 2 means malformed input. A valid report may call for reconciliation, another capture or a longer observation window. These commands run entirely offline.

```bash
python3 scripts/integration_checks.py thread assets/integration/thread.json
python3 scripts/integration_checks.py vision assets/integration/vision.json
python3 scripts/integration_checks.py outcomes assets/integration/outcomes.json
```

## Audit the harness with a counterexample

Start with a failing trace and a comparable success. Describe each inherited review, reminder, budget or narrow tool and why it was added. Separate authorization, privacy and side-effect boundaries from model-specific workarounds. Keep required controls in force. Isolate one optional change, run it on the same held-out tasks and record both improvements and regressions. Inspect truncated work, transitive permission changes and high-loss cases before accepting a faster trace.

[Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/) covers constraints that can become counterproductive. [Rethinking Claude Code best practices](https://claude.dev/blog/rethinking-claude-code-best-practices/) motivates reviewing whether stale instructions still serve a purpose. Neither establishes that a specific control is redundant in the user's application. Use [method diagnostics](method-diagnostics.md) for paired coverage.

**Review outcomes.** The [December 8 review analysis](https://claude.dev/blog/our-prs-doubled-every-45-days/) excludes forward fixes from its revert metric. For each cohort freeze the population, review policy and follow-up period. Supply one unique change ID, days observed and two flags measuring events **within that period**. Null denotes missing evidence. The `outcomes` mode reports both rates on fully observed rows and names excluded IDs. The demo counts one revert and two forward fixes among two mature changes. One change had both events. The third lacks a full week. Compare like windows and retain unresolved rows in the population count. A low rollback rate cannot establish that reviewers caught all important defects.

## Recover a conversation without repeating work

For [Message Threads](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/message-threads.md), keep authoritative messages, prior tool results and request settings locally. Use the server error code, never the error text. The helper consumes your normalized events. Use the complete set of tool IDs in local history and a ledger entry for each result. `expected_context` and `actual_context` are trusted references to the principal, tenant, settings and tool policy. Exclude credentials and message bodies.

- A changed context stops review. A missing ledger row, unknown effect, in-flight request, competing continuation, interrupted stream or timeout requires reconciliation. Look up the committed result before allowing further dispatch.
- A confirmed missing thread with full history can be reviewed for reconstruction. When the request is unsupported or reconstruction has already failed, inspect a stateless alternative and preserve application-side history. An incomplete history must be restored first.
- Use `committed` or `failed` with a result reference for settled operations. Use `pending` or `unknown` while uncertain. The example preserves the reservation and flags the notification. No automated retry is performed.

## Recover source coordinates

Use [vision coordinates](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/vision-coordinates.md) for the chosen endpoint. Supply the measured unpadded image dimensions in `processed`, crop origin and size in `crop`, and left, top, right and bottom margins in `padding`. The local convention is continuous edge coordinates with exclusive right and bottom edges. Map x and y independently after removing padding. The demo maps (310, 220) to (700, 340) in the source image. Coordinates in padding are rejected. If the view changed, recapture. Apply display scaling separately using the current application's transform.

## SDK and platform checks

- For C# inspect content types and header overrides. For PHP inspect per-client options and per-call overrides. For Go and Java, test batch item identity, cancellations, partial results and ordering with the installed SDK. Follow [language adapters](language-adapters.md) for the selected runtime.
- For each provider record who operates the endpoint, the project, location, service tier, installed version and supported features. A cloud marketplace agreement alone proves none of the endpoint capabilities. Inspect a redacted OpenTelemetry trace with an application span, child attempt spans and separate grading time. Verify propagation, sampling, redaction and retry boundaries locally.
- [OpenAI December changes](https://developers.openai.com/api/docs/changelog) include optional persistent reasoning, session outcomes in the Agents API beta, organization webhook management and Live video input. Keep them opt-in. For long-running turns track deadlines, cancellation and tool effects. For an outcome check include every revision in the budget and keep an independent final evaluator. For webhooks test duplicate delivery and disabled endpoints using a fixture. For video check consent and distinguish the displayed frame from an aged observation. This package makes no hosted configuration changes.
- The [deprecation record](https://developers.openai.com/api/docs/deprecations) lists November 30 for legacy prompt objects and Agent Builder. The self-serve fine-tuning API closed December 15. Separate saved artifacts, previously deployed models and base-model availability. Avoid depending on live job history during recovery.

## Field handoff and latency

Use the [field infrastructure article](https://claude.com/resources/articles/dont-let-infrastructure-slow-down-your-agent-build) to ask which representative data, backend peak, isolated identity, runtime, trace retention and responder are in scope. A mock trial can leave live integrations out. For larger agent teams, compare elapsed task time and total resource use separately, as motivated by the [agent scaling research](https://www.anthropic.com/institute/scaling-agents).

When a workflow changes, measure the entire task. For an individual request, alternate matched conditions, stamp model and effort, and remeasure cold and warm cache counters. Use Eval Improve's `compare_runs.py --metric final_request_s` for eligible paired request measurements. Retain the existing `latency_s` task comparison, grading time, errors and costs. Repeatability and timing checks inform the decision. The companion's all-metric comparison remains the registered quality test.
