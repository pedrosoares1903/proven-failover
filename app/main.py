import os
from uuid import UUID

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

from store import Conflict, Store

REGION = os.environ.get("REGION", "local")
VERSION = os.environ.get("VERSION", "dev")

app = FastAPI(title="payments-api")
store = Store()


class Payment(BaseModel):
    amount_cents: int = Field(gt=0)  # whole cents: decimals lose money when rounded


@app.put("/payments/{payment_id}")
def create_payment(payment_id: UUID, payment: Payment, response: Response):
    """The client chooses the ID, so it can safely send the same payment again."""
    try:
        is_new = store.save(str(payment_id), payment.amount_cents)
    except Conflict:
        raise HTTPException(409, "this ID was already used with a different amount")
    response.status_code = 201 if is_new else 200
    return {"id": payment_id, "amount_cents": payment.amount_cents, "region": REGION}


@app.get("/payments/{payment_id}")
def read_payment(payment_id: UUID):
    amount_cents = store.get(str(payment_id))
    if amount_cents is None:
        raise HTTPException(404, "no such payment")
    return {"id": payment_id, "amount_cents": amount_cents, "region": REGION}


@app.get("/healthz")
def healthz():
    """The process is alive."""
    return {"region": REGION, "version": VERSION}


@app.get("/readyz")
def readyz():
    """The process can take payments: its database answers."""
    try:
        store.ping()
    except Exception:
        raise HTTPException(503, "database does not answer")
    return {"ready": True}
