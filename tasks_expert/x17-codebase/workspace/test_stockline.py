import unittest
from datetime import datetime
from decimal import Decimal
from stockline import pricing, config, pagination, scheduling, reporting, money, formatting, inventory
from stockline.models import Order, OrderLine


class TestBasics(unittest.TestCase):
    def setUp(self):
        pricing.clear_cache()

    def test_quote_list_price(self):
        self.assertEqual(pricing.quote("WID-1001", 2, "cobalt"), Decimal("25.00"))

    def test_config_currency(self):
        self.assertEqual(config.load_config("cobalt")["currency"], "GBP")

    def test_paginate_small(self):
        self.assertEqual(pagination.paginate([1, 2, 3], 1, 10), [1, 2, 3])

    def test_overdue_utc_tenant(self):
        o = Order("A1", "cobalt", datetime(2026, 3, 1, 8), datetime(2026, 3, 2, 12), [OrderLine("WID-1001", 1)])
        cfg = config.load_config("cobalt")
        self.assertEqual(scheduling.overdue_orders([o], cfg, datetime(2026, 3, 2, 13)), [o])

    def test_split_evenly(self):
        self.assertEqual(sum(money.split_evenly(Decimal("10.00"), 3)), Decimal("10.00"))

    def test_indian_grouping(self):
        self.assertEqual(formatting.fmt_money(Decimal("1234567.5"), "INR", "en_IN"), "₹12,34,567.50")

    def test_fifo_pick(self):
        inv = inventory.Inventory()
        inv.receive("WID-1001", "W1", 5, "L1"); inv.receive("WID-1001", "W1", 5, "L2")
        self.assertEqual(inv.pick("WID-1001", "W1", 7), [("L1", 5), ("L2", 2)])


if __name__ == "__main__":
    unittest.main()
