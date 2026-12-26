import unittest
from decimal import Decimal
from handlers.formatters import format_price


class TestFormatPrice(unittest.TestCase):
    def test_valid_prices(self):
        cases = [
            (65000, "65,000"),
            (65000.0, "65,000"),
            (120, "120"),
            (0, "0"),
            (Decimal("-0.00"), "0"),
            (Decimal("12.5000"), "12.5"),
            (Decimal("0.00001230"), "0.0000123"),
            (1e-10, "0.0000000001"),
            (
                Decimal("1.1234567890123456789"),
                "1.1234567890123456789"
            ),
        ]

        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(format_price(value), expected)

    def test_invalid_prices(self):
        cases = [
            None,
            -1,
            True,
            False,
            float("nan"),
            float("inf"),
        ]

        for value in cases:
            with self.subTest(value=value):
                self.assertIsNone(format_price(value))


if __name__ == "__main__":
    unittest.main()
