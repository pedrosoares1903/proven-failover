# 0005 — The client chooses the payment ID

**Status:** accepted · 28 Dec 2026

## Context

When a region fails, some clients have sent a payment and never got an answer. They cannot know if it was saved.
If they give up, a sale is lost. If they send it again and the server creates a new ID each time, the customer pays twice.

## Decision

The client creates the ID (a UUID) and sends `PUT /payments/{id}`. The primary key of the table refuses a second row
with the same ID. The same request again answers `200`; the same ID with another amount answers `409`.

## Consequences

- After a failover, clients can send every unanswered payment again without charging anyone twice.
- The drill can compare the IDs the clients got confirmed with the IDs in the promoted database, and count the
  confirmed payments that were lost.
- Database replication between regions is asynchronous, so a confirmed payment can still be lost. This decision makes
  the loss visible and repairable; it does not prevent it.
