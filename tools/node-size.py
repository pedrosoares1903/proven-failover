# Shows which VM sizes can be AKS nodes in each region, and why the others cannot.
import json, re, subprocess
from concurrent.futures import ThreadPoolExecutor

REGIONS = ["swedencentral", "northeurope", "norwayeast", "germanywestcentral", "francecentral",
           "polandcentral", "spaincentral", "italynorth", "uksouth", "switzerlandnorth"]
DETAIL = ["swedencentral", "spaincentral"]
NEEDED = 4  # two nodes with 2 vCPUs, or one with 4


def az(*args):
    r = subprocess.run(["az", *args, "-o", "json"], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None


def scan(region):
    usage = az("vm", "list-usage", "-l", region)
    # Without --all, az hides the sizes this subscription cannot use in the region.
    skus = az("vm", "list-skus", "-l", region, "--resource-type", "virtualMachines")
    aks = az("aks", "list-vm-skus", "-l", region)
    if usage is None or skus is None:
        return region, None, []
    left = {u["name"]["value"].lower(): int(u["limit"]) - int(u["currentValue"]) for u in usage}
    aks = {s["name"] for s in aks} if aks else None
    rows = []
    for sku in skus:
        caps = {c["name"]: c["value"] for c in sku.get("capabilities") or []}
        cpu, mem = int(caps.get("vCPUs", 0)), float(caps.get("MemoryGB", 0))
        name = sku["name"].replace("Standard_", "")
        # General purpose (D), compute (F) and memory (E) sizes. AKS does not support B in system pools.
        if not re.fullmatch(r"[DEF]\d+[a-z]*_v\d", name) or cpu not in (2, 4) or mem < 4:
            continue
        if caps.get("CpuArchitectureType", "x64") != "x64":
            continue
        family = left.get(sku["family"].lower())
        if aks is not None and sku["name"] not in aks:
            why = "AKS nao aceita"
        elif family is None:
            why = "sem quota visivel"
        elif family < NEEDED:
            why = f"quota da familia: {family}"
        elif left["cores"] < NEEDED:
            why = f"quota da regiao: {left['cores']}"
        else:
            why = "SERVE"
        rows.append((why != "SERVE", mem < 8, cpu, name, mem, family, why))
    return region, left["cores"], sorted(rows, key=lambda r: r[:4])


with ThreadPoolExecutor(4) as pool:
    results = list(pool.map(scan, REGIONS))

print("== Resumo por regiao")
for region, cores, rows in results:
    if cores is None:
        print(f"{region:<20} nao consegui ler")
        continue
    fits = [f"{r[3]} ({r[4]:.0f} GB)" for r in rows if r[6] == "SERVE"]
    more = f" +{len(fits) - 5}" if len(fits) > 5 else ""
    print(f"{region:<20} quota {cores:<4} {', '.join(fits[:5]) + more if fits else 'nenhum'}")

for region, cores, rows in results:
    if region not in DETAIL or cores is None:
        continue
    print(f"\n== {region}: {len(rows)} tamanhos permitidos na subscricao")
    for _, _, cpu, name, mem, family, why in rows[:25]:
        print(f"{name:<13}{cpu} vCPU {mem:>4.0f} GB   {why}")
    if len(rows) > 25:
        print(f"... e mais {len(rows) - 25}")
