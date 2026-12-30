# envs/drill

The regions that are created for a session and destroyed at the end of it.

```mermaid
flowchart LR
  M["modules/region"] --> SE["swedencentral<br/>10.10.0.0/16"]
  M -. "phase 3" .-> ES["spaincentral<br/>10.20.0.0/16"]
  R["reaper, every hour"] -- "deletes after expires-at" --> SE
```

```bash
source env.sh        # expires in 4 hours; "source env.sh 2" for 2
terraform init
terraform apply
terraform destroy
```

If the reaper gets there first, the next `terraform plan` finds the region missing and proposes to create it again.
