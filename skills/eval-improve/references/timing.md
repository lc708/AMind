# Latency measurement and retries

Choose an objective before selection. A fast final call can coexist with a slow task.

| Field | Start and end | Use |
|---|---|---|
| `latency_s` in run_eval results | Runner task start through successful grading, including local work, backoff and retries | Existing runner comparison metric |
| Optional application output `final_request_s` | Immediately before dispatch of the last successful provider attempt through its complete response | Descriptive per-request p50/p95 and measured count in the full report |
| First visible output / user wait | Instrument the application from user submission to the first visible content / completed task | Product measurement, recorded separately |

For example, an application adapter may return `{"output":"ok","final_request_s":0.82,"cost_usd":0.01}`. Supply a finite, nonnegative number of seconds. Omit it or use null when the SDK hides retries, a cached response bypassed the provider, or the boundary cannot be isolated. Exclude queueing, previous attempts, backoff, application postprocessing and grading. Preserve the measurement when reusing application output on a judge retry. It is adapter-reported and cannot be independently inferred by the runner. Existing strict comparison still uses `latency_s`. Do not substitute a partially observed subset for a registered gate.

Log attempt counts, timeouts, region, path, model, effort, thinking, cache usage, output size and tool spans. Preserve failures in the denominator. Alternate arms on identical cases under matched load. Report coverage, median and tail with uncertainty and the number of independent tasks. With few tail samples report the individual slow cases. Search model, effort and thinking combinations before combining other changes. Check warm and cold traffic separately. Confirm the chosen combination on untouched cases with the original quality and cost gates.

Map transient SDK failures using structured status and nested error types inside the adapter. For example, a rate limit or overload can warrant retry within budget. A word such as “timeout” in prose is insufficient. Return the runner's explicit retryable error contract only for reviewed safe operations. Preserve all attempt costs, including billed parse failures. Reconcile unknown effects or spend before replay. A bad grade is a measurement failure, never grounds for silently repeating a successful application call.
