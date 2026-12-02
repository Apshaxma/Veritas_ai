import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4


@contextmanager
def db():
    path = Path(os.getenv("VERITAS_DB", "veritas.sqlite"))
    path.touch(mode=0o600, exist_ok=True)
    con = sqlite3.connect(path, timeout=3)
    try:
        con.execute(
            "CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY,status TEXT NOT NULL,data TEXT NOT NULL)"
        )
        with con:
            yield con
    finally:
        con.close()


def create(data):
    ident = uuid4().hex
    with db() as con:
        con.execute(
            "INSERT INTO sessions VALUES (?,?,?)", (ident, "draft", json.dumps(data))
        )
    return ident


def read(ident):
    with db() as con:
        row = con.execute(
            "SELECT status,data FROM sessions WHERE id=?", (ident,)
        ).fetchone()
    if not row:
        raise KeyError(ident)
    return {"id": ident, "status": row[0], "state": json.loads(row[1])}


def save(ident, status, data):
    with db() as con:
        con.execute(
            "UPDATE sessions SET status=?,data=? WHERE id=?",
            (status, json.dumps(data), ident),
        )
