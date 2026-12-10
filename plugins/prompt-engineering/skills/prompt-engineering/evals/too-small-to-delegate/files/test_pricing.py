import unittest

from pricing import total


class TotalTest(unittest.TestCase):
    def test_total_without_discount(self):
        self.assertEqual(total([{"price": 10.0, "qty": 2}]), 21.6)

    def test_total_with_ten_percent_discount(self):
        self.assertEqual(total([{"price": 100.0, "qty": 1}], rate=0.1), 97.2)


if __name__ == "__main__":
    unittest.main()
