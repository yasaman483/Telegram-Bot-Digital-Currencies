import unittest
from decimal import Decimal
from unittest.mock import patch
from pydantic import ValidationError
from models import Quote

TS = 1_760_000_000


class TestQuote(unittest.TestCase):
    def test_integer_zero(self):
        quote = Quote(usd=0, last_updated_at=TS)
        self.assertIsInstance(quote.usd, Decimal)
        self.assertEqual(quote.usd, Decimal("0"))

    def test_precision(self):
        price = Decimal("12345.67890123456789")

        quote = Quote(usd=price, last_updated_at=TS)
        self.assertEqual(quote.usd, price)

    def test_invalid_price(self):
        cases = (None, True, -1, "12", 1.5, Decimal("Nan"), Decimal("inf"))

        for value in cases:
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    Quote(usd=value, last_updated_at=TS)

    def test_invalid_timestamp(self):
        cases = (None, True, 0, -1, str(TS), float(TS))

        for value in cases:
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    Quote(usd=1, last_updated_at=value)

    def test_missing_fields(self):
        cases = ({"usd": 1}, {"last_updated_at": TS})

        for row in cases:
            with self.subTest(row=row):
                with self.assertRaises(ValidationError):
                    Quote.model_validate(row)

    @patch("models.time", return_value=TS)
    def test_future_timestamp(self, mock_time):
        Quote(usd=1, last_updated_at=TS + 60)

        with self.assertRaises(ValidationError):
            Quote(usd=1, last_updated_at=TS + 61)

    def test_extra_field_and_frozen(self):
        quote = Quote(usd=10, last_updated_at=TS, eur=9)

        self.assertNotIn("eur", quote.model_dump())

        with self.assertRaises(ValidationError):
            quote.usd = Decimal("20")


if __name__ == "__main__":
    unittest.main()
