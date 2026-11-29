import unittest
from durations import parse_duration, format_duration

class T(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(parse_duration("90s"), 90)
        self.assertEqual(parse_duration("2m"), 120)
        self.assertEqual(parse_duration("1h"), 3600)
    def test_combined(self):
        self.assertEqual(parse_duration("1h30m"), 5400)
        self.assertEqual(parse_duration("2h 5m 10s"), 7510)
    def test_days(self):
        self.assertEqual(parse_duration("1d2h"), 93600)
    def test_case_and_space(self):
        self.assertEqual(parse_duration(" 3M "), 180)
    def test_invalid(self):
        for bad in ["", "abc", "5x", "h"]:
            with self.assertRaises(ValueError):
                parse_duration(bad)
    def test_format(self):
        self.assertEqual(format_duration(0), "0s")
        self.assertEqual(format_duration(59), "59s")
        self.assertEqual(format_duration(3600), "1h")
        self.assertEqual(format_duration(93784), "1d2h3m4s")
        self.assertEqual(format_duration(3660), "1h1m")
    def test_roundtrip(self):
        for n in [1, 61, 3599, 86400, 90061]:
            self.assertEqual(parse_duration(format_duration(n)), n)

if __name__ == "__main__":
    unittest.main()
