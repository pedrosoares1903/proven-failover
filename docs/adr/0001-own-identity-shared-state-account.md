# 0001 — Own pipeline identity, shared state account

**Status:** accepted · 24 Dec 2026

## Context

The `az104-labs` repository already has a storage account for Terraform state and a pipeline identity that signs in
with OIDC. That identity can create users and groups in Microsoft Entra ID, because a lab needed it.
This repository is public and needs none of that.

## Decision

- **Identity:** a new app registration, trusted only by this repository.
- **State:** the existing storage account, in a new container called `proven-failover`.

## Consequences

- A mistake in this repository cannot create, change or delete users in the tenant.
- The new identity reads and writes only its own container, so it cannot see the state of the labs.
- Both projects depend on one storage account. It has versioning, soft delete and a `CanNotDelete` lock.
