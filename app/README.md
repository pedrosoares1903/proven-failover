# payments-api

A small API that creates and reads payments. It exists to give the platform something worth not losing.

## What happens when a region fails in the middle of a payment

```mermaid
sequenceDiagram
  participant C as Client
  participant P as Primary region
  participant S as Standby region
  C->>P: PUT /payments/7f3a… (19.99 €)
  P--xC: region fails, no answer
  Note over C: Was it charged? The client cannot know.
  C->>S: PUT /payments/7f3a… (same ID)
  S->>C: 200 already there, or 201 created now
```

## Endpoints

| Request | Answer |
|---|---|
| `PUT /payments/{id}` with `{"amount_cents": 1999}` | `201` created · `200` already there · `409` same ID, other amount |
| `GET /payments/{id}` | `200` or `404` |
| `GET /healthz` | the process is alive; shows region and version |
| `GET /readyz` | `200` if the database answers, `503` if not |

## Files

| File | What | Why |
|---|---|---|
| `main.py` | the endpoints | |
| `store.py` | where payments are kept | the only file that changes when Azure SQL arrives |
| `Dockerfile` | the image | every version is fixed, runs as user 10001, not root |
| `.dockerignore` | only three files enter the image | nothing else can leak into it |

## Run

```bash
docker build -t payments-api:dev .
docker run --rm -p 8080:8080 -e REGION=laptop payments-api:dev
```
