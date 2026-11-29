"""Tiny todo list stored in todo.json.
Usage:
  python todo.py add "text"
  python todo.py list
"""
import json, sys
from pathlib import Path

DB = Path("todo.json")

def load():
    return json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else []

def save(items):
    DB.write_text(json.dumps(items, indent=2), encoding="utf-8")

def main(argv):
    items = load()
    if argv[:1] == ["add"] and len(argv) == 2:
        items.append({"id": len(items) + 1, "text": argv[1], "done": False})
        save(items)
        print(f"added {len(items)}")
    elif argv == ["list"]:
        for it in items:
            mark = "x" if it["done"] else " "
            print(f"[{mark}] {it['id']}: {it['text']}")
    else:
        print(__doc__)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
