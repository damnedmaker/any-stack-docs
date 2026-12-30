# Versions tested together

The releases of the projects that the maintainers ran side by side after a round of their own upgrades. Newest first, the last ten rounds.

| Date | any-rag | any-sdd | any-skills | any-secrets | Matrix connector | Session operator |
|---|---|---|---|---|---|---|
| 2026-12-30 | 0.32.0 | 0.45.0 | 0.19.0 | 0.4.0 | 0.8.0 | 0.25.0 |

## How it was tested

Each release was deployed to the maintainers' own cluster, one at a time, and watched for about ten minutes: pods up, no restarts, no error or warning lines in the logs.

This is not an end-to-end test of every combination. On 2026-12-30, agent sessions that were already running kept the wrapper image of the earlier session operator, 0.24.0.

Upgrade steps are in each project's own guides; see [Start small, go big](adoption.md).
