import sys
from convert.reader import read_rows
from convert.writer import write_json

def main(src, dst):
    rows = read_rows(src)
    write_json(rows, dst)
    print(f"wrote {len(rows)} rows")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
