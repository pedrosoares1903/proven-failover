# 0004 — Every session expires, and a scheduled job deletes it

**Status:** accepted · 26 Dec 2026

## Context

Two regions cost about 0.56 € per hour, or 411 € per month if left on. `terraform destroy` at the end of a session
depends on someone remembering. A budget only sends an email, and Azure cost data arrives hours late.

## Decision

- Every temporary resource group carries `project=proven-failover` and `expires-at` (UTC, at most 24 hours ahead).
- `reaper.yml` runs every hour and deletes the groups that have expired.
- A group without a readable `expires-at` is never deleted. The run fails, and GitHub sends an email.
- Permanent groups carry `lifetime=permanent`.
- The job has its own identity and a custom role that can only list and delete resource groups.

## Consequences

- A forgotten session costs a few more hours, not a weekend.
- The role can delete any resource group in the subscription. The tag filter in `tools/reaper.py` is what limits it,
  so that filter has tests. The state account is also protected by a `CanNotDelete` lock.
- The Terraform state still lists what was deleted. The next `plan` finds it missing and proposes to create it again.
- GitHub can delay or drop a scheduled run, and disables the schedule after 60 days without activity in the repository.
  The subscription budget is the second line of defence.
