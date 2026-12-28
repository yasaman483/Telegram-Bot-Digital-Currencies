import unittest
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from network.coingecko import CoinGeckoClient, decode_market_json, parse_quotes
from models import Quote

TS = 1_760_000_000


class TestCoinGecko(unittest.IsolatedAsyncioTestCase):
    def test_precision(self):
        raw = '{"bitcoin": {"usd": 12345.67890123456789}}'
        data = decode_market_json(raw)
        self.assertEqual(data["bitcoin"]["usd"],
                         Decimal("12345.67890123456789"))

    def test_old_response_is_rejected(self):
        raw = '[{"id": "bitcoin", "current_price": 10}]'
        with self.assertRaises(ValueError):
            decode_market_json(raw)

    async def test_batch_request(self):
        session = MagicMock()
        response = MagicMock()
        response.status = 200

        response.json = AsyncMock(return_value={
            "bitcoin": {"usd": 0, "last_updated_at": TS},
            "other": {"usd": 99, "last_updated_at": TS}
        })

        session.get.return_value.__aenter__.return_value = response

        client = CoinGeckoClient(session, "test-key", ("bitcoin", "ethereum"))

        quotes = await client.fetch()

        session.get.assert_called_once()

        options = session.get.call_args.kwargs

        self.assertEqual(options["params"]["ids"], "bitcoin,ethereum")
        self.assertEqual(options["headers"]["x-cg-demo-api-key"], "test-key")
        response.json.assert_awaited_once_with(loads=decode_market_json)

        self.assertEqual(set(quotes), {"bitcoin"})
        self.assertIsInstance(quotes["bitcoin"], Quote)
        self.assertEqual(quotes["bitcoin"].usd, Decimal("0"))
        self.assertEqual(quotes["bitcoin"].last_updated_at, TS)

    async def test_request_without_api_key(self):
        session = MagicMock()
        response = MagicMock()
        response.status = 200

        response.json = AsyncMock(
            return_value={"bitcoin": {"usd": 65000, "last_updated_at": TS}})

        session.get.return_value.__aenter__.return_value = response

        client = CoinGeckoClient(session, "", ("bitcoin",))

        quotes = await client.fetch()

        options = session.get.call_args.kwargs

        self.assertNotIn("x-cg-demo-api-key", options["headers"])

        self.assertEqual(quotes["bitcoin"].usd, 65000)

    def test_partial_response(self):
        payload = {
            "bitcoin": {"usd": 65000, "last_updated_at": TS},
            "ethereum": {"usd": -1, "last_updated_at": TS}
        }

        with self.assertLogs("network.coingecko", level="WARNING"):
            quotes = parse_quotes(payload, ("bitcoin", "ethereum"))
            self.assertEqual(set(quotes), {"bitcoin"})

    def test_all_invalid(self):
        payload = {
            "bitcoin": {"usd": 10}
        }

        with self.assertLogs("network.coingecko", level="WARNING"):
            with self.assertRaisesRegex(ValueError, "No valid quotes"):
                parse_quotes(payload, ("bitcoin",))


if __name__ == "__main__":
    unittest.main()
