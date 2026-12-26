# bootstrap

Creates the two identities the pipeline uses, and the container that holds its state.
Applied by hand from a laptop, by an owner of the subscription. Cost: zero.

## Architecture

```mermaid
flowchart LR
  PR["Pull request"] -- "subject: pull_request" --> PLAN["proven-failover-plan"]
  MAIN["main + human approval"] -- "subject: environment:azure" --> APPLY["proven-failover-apply"]
  PLAN -- "Reader" --> SUB["Subscription"]
  APPLY -- "Contributor" --> SUB
  PLAN -- "read" --> ST["State container<br/>proven-failover"]
  APPLY -- "read and write" --> ST
```

## What is here, and why

| File | What | Why |
|---|---|---|
| `versions.tf` | Providers and backend | this state lives in another container, where neither identity has a data role |
| `identities.tf` | Two app registrations, each with one federated credential | no password exists, and a pull request cannot sign in as `apply` |
| `roles.tf` | Four role assignments | `plan` only reads; `apply` writes, but cannot grant access to anyone |
| `state.tf` | The container `proven-failover` | the pipeline does not share a container with the labs |
| `env.sh` | Two variables read from `az` and `gh` | no ID is written in the repository |

`.github/workflows/identity-test.yml` checks all of this on every pull request that changes it.

## Outside Terraform, and why

| What | Why |
|---|---|
| GitHub environment `azure` (reviewer, `main` only) | it lives in GitHub, not in Azure |
| Repository secrets with the client and tenant IDs | they are not passwords, but logs here are public and GitHub masks secrets |

## Apply

```bash
source env.sh
terraform init
terraform apply
```
