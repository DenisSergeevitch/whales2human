"""Private local queue for proposed encounter groups. No data access or grants."""
import json
from pathlib import Path
import re
import sqlite3
import sys
import uuid
from contextlib import closing

ROLES = ("target", "context", "control")
SCHEMA = """
CREATE TABLE ledger(identity TEXT PRIMARY KEY);
CREATE TABLE groups_(unit TEXT PRIMARY KEY, state TEXT NOT NULL);
CREATE TABLE links(view TEXT, unit TEXT REFERENCES groups_, PRIMARY KEY(view, unit));
CREATE TABLE attempts(
    seq INTEGER PRIMARY KEY,
    stamp TEXT DEFAULT CURRENT_TIMESTAMP,
    ticket TEXT, expected INTEGER, observed INTEGER, decision TEXT
);
CREATE INDEX ticket_history ON attempts(ticket);
CREATE TABLE items(seq INTEGER REFERENCES attempts, role TEXT, view TEXT,
                   PRIMARY KEY(seq, role, view));
CREATE TABLE pending(unit TEXT PRIMARY KEY REFERENCES groups_, seq INTEGER REFERENCES attempts);
"""


def require(ok):
    if not ok:
        raise ValueError("invalid input")


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def read(path, keys):
    obj = json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)
    require(isinstance(obj, dict) and set(obj) == set(keys))
    return obj


def token(value, prefix):
    require(isinstance(value, str) and re.fullmatch(prefix + r"[0-9]{1,16}", value))


def names(tokens, prefix):
    require(isinstance(tokens, list))
    for value in tokens:
        token(value, prefix)
    require(len(set(tokens)) == len(tokens))


def connect(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True, timeout=5)
    db.execute("PRAGMA foreign_keys=ON")
    return db


def initialize(path, inventory):
    data = read(inventory, ["groups", "views"])
    groups, views = data["groups"], data["views"]
    require(isinstance(groups, dict) and groups and isinstance(views, dict) and views)
    for key, state in groups.items():
        token(key, "g")
        require(state in ("candidate", "prior", "uncertain"))
    edges = []
    for view, units in views.items():
        token(view, "v")
        names(units, "g")
        require(units and set(units) <= groups.keys())
        edges.extend((view, unit) for unit in units)
    # Never reset an existing journal or initialize one during submission.
    path.touch(mode=0o600, exist_ok=False)
    with closing(connect(path)) as db, db:
        db.executescript("BEGIN IMMEDIATE;\n" + SCHEMA)
        db.execute("INSERT INTO ledger VALUES (?)", (uuid.uuid4().hex,))
        db.executemany("INSERT INTO groups_ VALUES (?, ?)", groups.items())
        db.executemany("INSERT INTO links VALUES (?, ?)", edges)
    return "INITIALIZED"


def current(db):
    identity, version = db.execute(
        "SELECT identity, (SELECT count(*) FROM attempts WHERE decision='QUEUED') FROM ledger"
    ).fetchone()
    return {"ledger": identity, "version": version}


def snapshot(path, output):
    with closing(connect(path)) as db:
        stamp = current(db)
    with output.open("x", encoding="utf8") as file:
        json.dump(stamp, file)
    return "SNAPSHOT"


def submit(path, source, request):
    stamp = read(source, ["ledger", "version"])
    require(isinstance(stamp["ledger"], str) and re.fullmatch("[0-9a-f]{32}", stamp["ledger"]))
    require(type(stamp["version"]) is int and 0 <= stamp["version"] < 2**63)
    plan = read(request, ["ticket", *ROLES])
    ticket = plan["ticket"]
    token(ticket, "r")
    for role in ROLES:
        names(plan[role], "v")
    require(plan["target"])
    with closing(connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        now = current(db)
        seen = db.execute("SELECT 1 FROM attempts WHERE ticket=?", (ticket,)).fetchone()
        groups = set()
        blocked = False
        for view in {v for role in ROLES for v in plan[role]}:
            rows = db.execute(
                "SELECT unit, state FROM links JOIN groups_ USING(unit) WHERE view=?", (view,)
            ).fetchall()
            if not rows or any(state != "candidate" for _, state in rows):
                blocked = True
            groups.update(unit for unit, _ in rows)
        if stamp["ledger"] != now["ledger"]:
            decision = "WRONG_LEDGER"
        elif seen:
            decision = "REPEAT"
        elif blocked:
            decision = "REVIEW"
        elif any(db.execute("SELECT 1 FROM pending WHERE unit=?", (key,)).fetchone()
                 for key in groups):
            decision = "CONFLICT"
        elif stamp != now:
            decision = "STALE"
        else:
            decision = "QUEUED"

        seq = db.execute(
            "INSERT INTO attempts(ticket, expected, observed, decision) VALUES (?,?,?,?)",
            (ticket, stamp["version"], now["version"], decision)
        ).lastrowid
        db.executemany("INSERT INTO items VALUES (?,?,?)",
                       ((seq, role, v) for role in ROLES for v in plan[role]))
        if decision == "QUEUED":
            db.executemany("INSERT INTO pending VALUES (?,?)", ((g, seq) for g in sorted(groups)))
    return decision  # Report only after commit.


def main(args):
    try:
        require(args)
        commands = {"init": (initialize, 3), "snapshot": (snapshot, 3), "submit": (submit, 4)}
        function, size = commands[args[0]]
        require(len(args) == size)
        result = function(*map(Path, args[1:]))
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error, RecursionError):
        print("ERROR")
        return 2
    print(result)
    return 0 if result in ("INITIALIZED", "SNAPSHOT", "QUEUED") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
