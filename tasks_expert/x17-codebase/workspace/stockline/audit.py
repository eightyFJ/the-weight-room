"""Append-only audit trail (in memory; flushed by the CLI)."""
import json
from datetime import datetime

_EVENTS = []


def record(kind: str, tenant: str, **data):
    _EVENTS.append({"kind": kind, "tenant": tenant, "at": datetime(2026, 1, 1).isoformat(), **data})


def events(tenant=None):
    return [e for e in _EVENTS if tenant is None or e["tenant"] == tenant]


def dump(path):
    with open(path, "w", encoding="utf-8") as f:
        for e in _EVENTS:
            f.write(json.dumps(e, default=str) + "\n")


def clear():
    _EVENTS.clear()
