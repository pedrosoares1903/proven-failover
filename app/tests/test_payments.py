import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).parent.parent))

import main
from fastapi.testclient import TestClient

client = TestClient(main.app)


def send(payment_id, amount_cents):
    return client.put(f"/payments/{payment_id}", json={"amount_cents": amount_cents})


def test_payment_is_created_and_can_be_read():
    payment_id = uuid4()
    assert send(payment_id, 1999).status_code == 201
    assert client.get(f"/payments/{payment_id}").json()["amount_cents"] == 1999


def test_sending_the_same_payment_again_does_not_charge_twice():
    payment_id = uuid4()
    assert [send(payment_id, 500).status_code for _ in range(3)] == [201, 200, 200]


def test_same_id_with_another_amount_is_refused():
    payment_id = uuid4()
    send(payment_id, 500)
    assert send(payment_id, 900).status_code == 409
    assert client.get(f"/payments/{payment_id}").json()["amount_cents"] == 500


def test_bad_requests_are_refused():
    assert send(uuid4(), 0).status_code == 422
    assert send("not-a-uuid", 500).status_code == 422


def test_unknown_payment_is_not_found():
    assert client.get(f"/payments/{uuid4()}").status_code == 404


def test_not_ready_when_the_database_does_not_answer(monkeypatch):
    assert client.get("/readyz").status_code == 200

    def broken():
        raise ConnectionError

    monkeypatch.setattr(main.store, "ping", broken)
    assert client.get("/readyz").status_code == 503
    assert client.get("/healthz").status_code == 200
