import json

def write_json(rows, path):
    with open(path, "w") as f:
        json.dump(rows, f)
