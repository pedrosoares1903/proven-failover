# 0002 — Regions and node size

**Status:** accepted · 24 Dec 2026

## Context

The first plan used Sweden Central as primary and North Europe as standby. `tools/node-size.py` showed that AKS
accepts no suitable VM size in North Europe for this subscription, although the regional quota is 10 vCPUs.
West Europe refuses new resources for this subscription.

## Decision

- **Primary:** Sweden Central.
- **Standby:** Spain Central.
- **Permanent layer** (Terraform state, drill reports, failover decision): North Europe, which needs no VMs.
- **Nodes:** two `Standard_D2as_v6` per region. The size is a module input, so each region can differ.

## Consequences

- Whatever decides a failover runs outside both regions that can fail.
- Sweden Central and Spain Central are not an Azure region pair. The SQL failover group over private endpoints
  must be tested first, because the Microsoft guide asks for paired regions.
- Quota and size restrictions can change. Run the script again before each two-region phase.
