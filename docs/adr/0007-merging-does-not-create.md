# 0007 — Merging does not create infrastructure

**Status:** accepted · 30 Dec 2026

## Context

Terraform must run in a pipeline, so that nobody needs write access to Azure on a laptop. The usual pattern applies
on every merge to `main`. Here the environment is temporary and paid by the hour, so a merge that only fixes a
comment would create two clusters.

## Decision

- A pull request shows the plan. It creates nothing.
- Creating and destroying are started by hand, with the workflow `Terraform` and the number of hours.
- The plan runs first, with the read-only identity. A human approves after reading it, and only then the identity
  that can write is used.
- The workflow refuses to create anything while the reaper is switched off.

## Consequences

- Money is only spent when someone asks for it, and every session has an end time that starts at the approval.
- `main` can be ahead of Azure. That is normal here: between sessions there is nothing in Azure.
- The plan is calculated again after the approval, so Azure could change in between. Passing the approved plan file
  from one job to the other would avoid it, but files kept by a public repository can be downloaded by anyone, and
  that file holds the details of the subscription.
- The plan identity accepts tokens from pull requests and from `main`. It still can only read.
