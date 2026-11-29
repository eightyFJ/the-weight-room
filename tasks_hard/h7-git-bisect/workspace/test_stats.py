import unittest
from stats import mean, median

class T(unittest.TestCase):
    def test_mean(self):
        self.assertEqual(mean([1, 2, 3]), 2)
    def test_median_odd(self):
        self.assertEqual(median([3, 1, 2]), 2)
    def test_median_even(self):
        self.assertEqual(median([4, 1, 3, 2]), 2.5)
        self.assertEqual(median([10, 20, 30, 40, 50, 60]), 35)

if __name__ == "__main__":
    unittest.main()
