# 0006 — One module per region, named by region and not by role

**Status:** accepted · 29 Dec 2026

## Context

The two regions must be able to replace each other. If they are written separately, a change made in one and
forgotten in the other is only found on the day of the failover.

## Decision

- `modules/region` holds everything a region needs. `envs/drill` calls it once per region, from one list.
- Names carry the region (`rg-pf-swedencentral`), never the role ("primary", "standby").
- Each region has its own address range: `10.10.0.0/16` in Sweden Central, `10.20.0.0/16` in Spain Central.

## Consequences

- Adding a region is one line, and both regions always have the same content.
- After a failover the roles swap, and no name becomes a lie. An Azure resource cannot be renamed.
- The ranges do not overlap, so the networks can be peered in phase 3. They also stay out of the AKS defaults
  for services (`10.0.0.0/16`) and pods (`10.244.0.0/16`).
