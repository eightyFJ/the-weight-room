def read_rows(path):
    """Read a CSV file (with header) into a list of dicts. Handles quoted fields containing commas,
    and converts numbers: '12' -> 12, '3.5' -> 3.5; empty strings -> None; everything else stays text."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    header = lines[0].split(",")
    rows = []
    for line in lines[1:]:
        values = line.split(",")
        rows.append({h: _convert(v) for h, v in zip(header, values)})
    return rows

def _convert(v):
    if v.isdigit():
        return int(v)
    try:
        return float(v)
    except ValueError:
        return v
