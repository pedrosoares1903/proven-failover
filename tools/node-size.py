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
