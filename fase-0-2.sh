#!/usr/bin/env bash
# Fase 0.2: cria os ficheiros iniciais do proven-failover.
# Corre-se dentro da pasta do repositorio. So cria ficheiros: nao faz commit e nao toca no Azure.
set -euo pipefail
[ -d .git ] || { echo "Corre isto dentro da pasta proven-failover."; exit 1; }
[ ! -e README.md ] || { echo "README.md ja existe: nao mudei nada."; exit 1; }

mkdir -p docs/adr tools

cat > .gitignore <<'EOF'
# Terraform: working directory, state and saved plans never go to Git.
.terraform/
*.tfstate
*.tfstate.*
*.tfplan
crash.log
crash.*.log

# Local values can hold IDs and secrets.
*.tfvars
.env

# Cluster credentials
kubeconfig
*.kubeconfig

# Editors and OS
.vscode/
.idea/
.DS_Store
EOF

cat > README.md <<'EOF'
# Proven Failover

A two-region payments platform on Azure that rehearses its own regional failure and measures the recovery.

**Status:** phase 0, foundations. Nothing is deployed yet and no result has been measured.

## The question this repository answers

If the primary region goes down while payments are coming in, how long is the service down, and how many
confirmed payments are lost? The answer has to be a measured number, not a design goal.

The company is fictional. The need is real: EU financial entities must test the switchover to their backup
infrastructure at least yearly (DORA, article 11).

## Documentation

- `docs/adr/` — one file per decision: context, decision, consequences.

## Cost rule

Everything except a small permanent layer is destroyed at the end of each session.
EOF

cat > docs/adr/0001-own-identity-shared-state-account.md <<'EOF'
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
EOF

cat > tools/node-size.py <<'EOF'
# Lists the VM sizes that fit both regions: allowed, accepted by AKS and with at least 8 free vCPUs.
import json, re, subprocess

REGIONS = ["swedencentral", "northeurope"]
# EUR per hour in North Europe, Linux, no VAT (Azure Retail Prices API, 24 Dec 2026)
PRICE = {"D2as_v7": 0.0921, "D2s_v3": 0.0975, "D2s_v5": 0.0975, "D2s_v6": 0.1021,
         "D2ads_v6": 0.1158, "F2as_v7": 0.1386, "F4als_v7": 0.2461}

def az(*args):
    r = subprocess.run(["az", *args, "-o", "json"], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None

found = {}
for region in REGIONS:
    usage = {u["name"]["value"].lower(): int(u["limit"]) - int(u["currentValue"])
             for u in az("vm", "list-usage", "-l", region)}
    aks = az("aks", "list-vm-skus", "-l", region)
    aks = {s["name"] for s in aks} if aks else None
    # Without --all, az hides the sizes this subscription cannot use in the region.
    for sku in az("vm", "list-skus", "-l", region, "--resource-type", "virtualMachines"):
        caps = {c["name"]: c["value"] for c in sku["capabilities"]}
        cpu, mem = int(caps.get("vCPUs", 0)), float(caps.get("MemoryGB", 0))
        name = sku["name"].replace("Standard_", "")
        if not re.fullmatch(r"[DF]\d+[a-z]*_v\d", name) or cpu not in (2, 4) or mem < 8:
            continue
        if caps.get("CpuArchitectureType", "x64") != "x64":
            continue
        free = min(usage["cores"], usage.get(sku["family"].lower(), 0))
        ok_aks = "?" if aks is None else ("sim" if sku["name"] in aks else "nao")
        found.setdefault(name, {})[region] = (cpu, mem, free, ok_aks)

rows = []
for name, by_region in found.items():
    if len(by_region) < 2:
        continue
    cpu, mem = by_region[REGIONS[0]][:2]
    free = min(v[2] for v in by_region.values())
    states = {v[3] for v in by_region.values()}
    ok_aks = "nao" if "nao" in states else "?" if "?" in states else "sim"
    if free >= 8 and ok_aks != "nao":
        rows.append((PRICE.get(name, 9), name, cpu, mem, free, ok_aks))

print(f"{'tamanho':<12}{'vCPU':>5}{'GB':>5}{'livre':>7}{'AKS':>5}{'EUR/h':>9}")
for price, name, cpu, mem, free, ok_aks in sorted(rows):
    print(f"{name:<12}{cpu:>5}{mem:>5.0f}{free:>7}{ok_aks:>5}{price if price < 9 else '-':>9}")
print("\nESCOLHA:", sorted(rows)[0][1] if rows else "nenhum tamanho serve nas duas regioes")
EOF

find . -path ./.git -prune -o -type f -print | sort
