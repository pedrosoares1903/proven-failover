# gitops

What must be running inside the clusters. For now it is applied by hand to a local cluster; in phase 1, Flux applies it.

```mermaid
flowchart TD
  C["Client"] -- "http://payments-api" --> S["Service payments-api<br/>name and IP that do not change"]
  S -- "only pods that are ready" --> P1["Pod"]
  S --> P2["Pod"]
  D["Deployment payments-api<br/>replicas: 2"] -. "creates, and replaces when missing" .-> P1
  D -.-> P2
```

| File | What | Why |
|---|---|---|
| `base/deployment.yaml` | two pods of `payments-api`, with health checks | a pod created alone is not replaced when it disappears |
| `base/service.yaml` | one name in front of the pods | the IP of a pod disappears with it |

The image tag is the commit that built it, so this folder always says exactly which code is running.

## Run on a laptop

```bash
kind create cluster --name proven-failover
kubectl apply -f gitops/base
kubectl run client --image=curlimages/curl:8.18.0 --command -- sleep infinity
tools/restart-test.sh
```

`restart-test.sh` replaces every pod while a client keeps calling. Every answer must be `200`.

## Known limit

Payments are in the memory of each pod, so the two pods do not know the same payments. Phase 2 moves them to Azure SQL.
