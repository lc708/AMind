# Evaluation platform lifecycle and export

Checked 2026-12-20 against the [OpenAI deprecation timeline](https://developers.openai.com/api/docs/deprecations) and [API changelog](https://developers.openai.com/api/docs/changelog). The November 30 shutdown date has passed for the hosted Evals API and dashboard, Datasets, prompt optimization, graders for those workflows, reusable prompts and Agent Builder. Start with saved exports and the project's maintained evaluator. The current [evaluation guide](https://developers.openai.com/api/docs/guides/evals) is a migration reference. Record missing artifacts explicitly and avoid promising access to retired endpoints.

The self-serve fine-tuning API and dashboard closed on December 15, earlier than the original January target. Job history is unavailable. If authorized saved file IDs still resolve, inventory those files separately. Existing fine-tuned model inference depends on access and the base model's lifespan. Do not count an inaccessible historical grade as a zero or a successful rerun.

The Agents API beta introduced optional session outcomes on December 14. A revision after a failed check is part of the treatment. Record the criteria, iteration budget, all attempts and their spend. Keep a separate held-out evaluator for the final result.

The official [Agent Builder migration guide](https://developers.openai.com/api/docs/guides/agent-builder/migrate-from-agent-builder) describes moving existing workflows into a maintained application. Preserve the project's selected provider and public entry point, and route implementation to `amind-engineering`. Agent Builder is a legacy compatibility/migration path, not a new default in this skill. Do not delete working workflows merely because a migration guide exists.

Use this migration sequence where applicable.

1. Inventory saved datasets, human decisions, graders, prompt and configuration versions, run outputs, traces and usage. Include any authorized files still accessible. Keep original exports and record their IDs, export dates, owners and known gaps.
2. Recreate the real application adapter and grader in the target environment. Preserve splits, independent groups, model/interface/tier/region and tool effects. An old dashboard result is not automatically compatible with a newly constructed runner identity.
3. Replay a small authorized sample through the replacement. Compare against the saved reference or an accessible earlier implementation. Check case/repetition denominators, terminal states, stage/item coverage, grades, all-attempt cost and result identity. Separate deterministic migration checks from fresh model-quality evidence.
4. Regrade or rerun both sides when the rubric, task or evaluator changes. Keep unmeasured or unexported items explicit. Keep any available rollback path until recovery has been verified.

No migration or model call is launched merely by reading this reference. Existing project authorization governs execution; the runner still plans by default and preserves unknown spend.
