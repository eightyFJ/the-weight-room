"""Command line: python -m stockline report|overdue|invoice ..."""
import argparse
from datetime import datetime
from .config import load_config
from .importers import read_orders
from .reporting import monthly_report
from .scheduling import overdue_orders
from .formatting import fmt_report


def main(argv=None):
    ap = argparse.ArgumentParser(prog="stockline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report"); r.add_argument("orders"); r.add_argument("--tenant", required=True); r.add_argument("--month", required=True)
    o = sub.add_parser("overdue"); o.add_argument("orders"); o.add_argument("--tenant", required=True); o.add_argument("--now", required=True, help="UTC, YYYY-MM-DD HH:MM")
    args = ap.parse_args(argv)
    orders = read_orders(args.orders)
    cfg = load_config(args.tenant)
    if args.cmd == "report":
        print(fmt_report(monthly_report(args.tenant, orders, args.month), cfg))
    else:
        now = datetime.strptime(args.now, "%Y-%m-%d %H:%M")
        for od in overdue_orders([x for x in orders if x.tenant == args.tenant], cfg, now):
            print(od.order_id)
    return 0
