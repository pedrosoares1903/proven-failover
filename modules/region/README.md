# modules/region

Everything one region needs. Two regions are this module called twice, so they cannot drift apart.

| Creates | Name | Cost |
|---|---|---|
| Resource group, with the tags the reaper reads | `rg-pf-<location>` | 0 € |
| Virtual network | `vnet-pf-<location>` | 0 € |
| Subnet for the cluster nodes | `snet-nodes` | 0 € |

| Input | Example |
|---|---|
| `location` | `swedencentral` |
| `address_space` | `10.10.0.0/16` |
| `expires_at` | `2026-12-29T22:00:00Z` |

No name says "primary" or "standby": see `docs/adr/0006`.
