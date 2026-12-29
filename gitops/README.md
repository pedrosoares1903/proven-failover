# gitops

What must be running inside the clusters. For now it is applied by hand to a local cluster; in phase 1, Flux applies it.

```mermaid
flowchart TD
  D["Deployment payments-api<br/>replicas: 2"] -- "creates, and replaces when missing" --> P1["Pod"]
  D --> P2["Pod"]
  P1 --> C1["container api"]
  P2 --> C2["container api"]
```

| File | What | Why |
|---|---|---|
| `base/deployment.yaml` | two pods of `payments-api` | a pod created alone is not replaced when it disappears |

The image tag is the commit that built it, so this folder always says exactly which code is running.

## Run on a laptop

```bash
kind create cluster --name proven-failover
kubectl apply -f gitops/base
```
