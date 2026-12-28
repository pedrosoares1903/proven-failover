"""Where payments are kept. In memory for now: phase 2 replaces this file's database with Azure SQL."""

import sqlite3
import threading


class Conflict(Exception):
    """The same payment ID was already used with different data."""


class Store:
    def __init__(self):
        self.lock = threading.Lock()
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.execute("CREATE TABLE payments (id TEXT PRIMARY KEY, amount_cents INTEGER NOT NULL)")

    def save(self, payment_id, amount_cents):
        """Returns True if the payment is new, False if it was already there."""
        with self.lock:
            try:
                with self.db:  # commits, or rolls back on error
                    self.db.execute("INSERT INTO payments VALUES (?, ?)", (payment_id, amount_cents))
                return True
            except sqlite3.IntegrityError:  # the primary key refuses a second row with this ID
                if self._get(payment_id) != amount_cents:
                    raise Conflict from None
                return False

    def get(self, payment_id):
        with self.lock:
            return self._get(payment_id)

    def ping(self):
        with self.lock:
            self.db.execute("SELECT 1")

    def _get(self, payment_id):
        row = self.db.execute("SELECT amount_cents FROM payments WHERE id = ?", (payment_id,)).fetchone()
        return row[0] if row else None
