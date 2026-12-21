# Verify the version and result the caller received

## Plugin rollout

A Git-synced revision can wait while members continue on the previous version. Record the target, latest, served and observed versions for the same organization, member and time. A pinned r17 rollout can succeed while r18 is pending. A successful single-member check leaves other cohorts unverified. If the version differs, hold the rollout and inspect the delivery status before retrying. See the [December 18 platform note](https://platform.claude.com/docs/en/release-notes/overview#december-18-2026).

Run `python3 scripts/release_evidence.py assets/plugin-rollout.json`. Change the target to r18 to exercise the hold.

## CLI result

The [2.1.353 release](https://code.claude.com/docs/en/changelog#2-1-353) describes previous turn answers in `earlier_results` and a multi-turn fix for `structured_output`. Capture the expected turn before sending. Use your own trace to associate the final result with that turn and map earlier answers to trace IDs. Run the agreed JSON Schema validator on the final output and record its actual boolean verdict. A valid result from an earlier turn cannot fill a missing final field.

Run `python3 scripts/release_evidence.py assets/cli-turn.json`. Both fixtures are local evidence formats. They use synthetic IDs, and raw upstream responses need an adapter. Strip customer content and keep a schema-compatible example where possible. The helper trusts the supplied schema verdict. Recheck other client versions against their published contract.

The helper exits 0 for the verified local condition, 1 for a hold, and 2 for malformed input. No network access or external changes occur.
