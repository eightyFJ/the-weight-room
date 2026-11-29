import json, sys
from .parse import read_transactions
from .fx import Rates
from .report import monthly_totals

def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    tx_path, rates_path = argv
    totals = monthly_totals(read_transactions(tx_path), Rates.load(rates_path))
    print(json.dumps(totals))

if __name__ == "__main__":
    main()
