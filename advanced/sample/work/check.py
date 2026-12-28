"""python check.py [small|medium|large] : fabric length used by NAME_plan.csv, or why the plan is not valid"""
import csv, os, sys

WIDTH = 1000


def length(pieces, text):
    """(length used, None) or (None, what is wrong). pieces: {number: (width, length)}"""
    pos = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            i, x, y = (int(v) for v in line.split(","))
        except ValueError:
            return None, f"can't read the line {line[:40]!r}"
        if i in pos or i not in pieces:
            return None, f"piece {i} is repeated or unknown"
        pos[i] = (x, y)
    if len(pos) != len(pieces):
        return None, f"{len(pieces) - len(pos)} pieces missing"
    done = []
    for i, (x, y) in sorted(pos.items(), key=lambda p: p[1][1]):
        w, h = pieces[i]
        if x < 0 or y < 0 or x + w > WIDTH:
            return None, f"piece {i} is off the fabric"
        for j, a, b, c, d in done:
            if x < c and a < x + w and y < d and b < y + h:
                return None, f"pieces {i} and {j} overlap"
        done.append((i, x, y, x + w, y + h))
    return max(d[4] for d in done), None


def read_pieces(path):
    with open(path, newline="") as f:
        return {int(r["piece"]): (int(r["width"]), int(r["length"])) for r in csv.DictReader(f)}


if __name__ == "__main__":
    for name in sys.argv[1:] or ["small", "medium", "large"]:
        if not os.path.exists(f"{name}_plan.csv"):
            print(name, "no plan yet"); continue
        pieces = read_pieces(f"{name}.csv")
        used, bad = length(pieces, open(f"{name}_plan.csv").read())
        best = sum(w * h for w, h in pieces.values()) / WIDTH
        print(name, f"NOT VALID: {bad}" if bad else f"length {used} (no waste would be {best:g})")
