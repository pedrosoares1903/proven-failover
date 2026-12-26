# 0003 — Separate identities for plan and apply

**Status:** accepted · 25 Dec 2026

## Context

A pull request runs the workflow file of its own branch. With a single identity that can write, a pull request
could change the workflow and destroy resources before anyone reviewed it.

## Decision

- **`proven-failover-plan`** accepts tokens from pull requests and can only read.
- **`proven-failover-apply`** accepts tokens from the GitHub environment `azure`, which needs a human approval and
  only runs from `main`.
- Neither identity can grant access to others.

## Consequences

- The worst a pull request can do in Azure is read. That includes this project's Terraform state, so no secret
  may be stored in it.
- Pull requests from forks get no Azure token at all: GitHub does not issue one to them, and the job is skipped.
- `plan` runs with `-lock=false`, because taking the state lock is a write.
- `apply` is still powerful. Contributor on the subscription can list the keys of the state account and, with them,
  reach the other containers. The human approval is the control for that today.
- A later phase may need more read permissions for `plan`, for example to refresh an AKS cluster.
