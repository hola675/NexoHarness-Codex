import unittest
from price import subtotal_cents
from stock import remaining_stock

class PriceTests(unittest.TestCase):
    def test_subtotal(self):
        self.assertEqual(subtotal_cents(125, 3), 375)
        self.assertEqual(subtotal_cents(0, 3), 0)
        self.assertEqual(subtotal_cents(125, 0), 0)

    def test_invalid_price(self):
        for args in [(-1, 3), (125, -1), (True, 1), (1.5, 2)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                subtotal_cents(*args)

class StockTests(unittest.TestCase):
    def test_remaining(self):
        self.assertEqual(remaining_stock(8, 3), 5)
        self.assertEqual(remaining_stock(8, 8), 0)
        self.assertEqual(remaining_stock(8, 0), 8)

    def test_invalid_stock(self):
        for args in [(-1, 0), (3, -1), (3, 4), (True, 0), (3, 1.5)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                remaining_stock(*args)

if __name__ == "__main__":
    unittest.main()
