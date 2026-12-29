# Proven Failover

A two-region payments platform on Azure that rehearses its own regional failure and measures the recovery.

**Status:** phase 0 done: the API runs on a local cluster. Nothing runs in Azure yet and no recovery has been measured.

## The question this repository answers

If the primary region goes down while payments are coming in, how long is the service down, and how many
confirmed payments are lost? The answer has to be a measured number, not a design goal.

The company is fictional. The need is real: EU financial entities must test the switchover to their backup
infrastructure at least yearly (DORA, article 11).

## Documentation

- `docs/adr/` — one file per decision: context, decision, consequences.

## Cost rule

Everything except a small permanent layer is destroyed at the end of each session.
