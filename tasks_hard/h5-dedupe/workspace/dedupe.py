"""Finds duplicate customers. Two customers are the same person if their normalised e-mail OR their
normalised phone number is equal (and non-empty). Duplicates are transitive. Writes groups.json:
a list of groups (each a sorted list of ids, only groups of 2+), sorted by first id.
Usage: python dedupe.py customers.csv groups.json"""
import csv, json, sys

def norm_email(e):
    e = e.strip().lower()
    if "@" not in e:
        return ""
    local, dom = e.split("@", 1)
    if dom == "gmail.com":
        local = local.split("+", 1)[0].replace(".", "")
    return local + "@" + dom

def norm_phone(p):
    d = "".join(c for c in p if c.isdigit())
    if len(d) == 11 and d.startswith("1"):
        d = d[1:]
    return d

def main(src, dst):
    with open(src, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    parent = list(range(len(rows)))
    def find(i):
        while parent[i] != i:
            i = parent[i]
        return i
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            a, b = rows[i], rows[j]
            ea, eb = norm_email(a["email"]), norm_email(b["email"])
            pa, pb = norm_phone(a["phone"]), norm_phone(b["phone"])
            if (ea and ea == eb) or (pa and pa == pb):
                parent[find(j)] = find(i)
    groups = {}
    for i, r in enumerate(rows):
        groups.setdefault(find(i), []).append(r["id"])
    out = sorted(sorted(g) for g in groups.values() if len(g) > 1)
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(out, f)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
