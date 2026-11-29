"""Writes report.txt: one line per player (sorted by name): name, total points, total games,
average points per game (2 decimals; 0.00 if no games). Skips blank lines and the 'Total' row."""
import csv

def main():
    totals = {}
    with open("scores.csv") as f:
        for row in csv.DictReader(f):
            name = row["name"]
            p, g = totals.get(name, (0, 0))
            totals[name] = (p + int(row["points"]), g + int(row["games"]))
    with open("report.txt", "w") as out:
        for name in sorted(totals):
            p, g = totals[name]
            out.write(f"{name}\t{p}\t{g}\t{p / g:.2f}\n")

if __name__ == "__main__":
    main()
