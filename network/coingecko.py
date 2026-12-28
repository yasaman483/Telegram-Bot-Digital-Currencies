import json
from decimal import Decimal
import aiohttp

PRICE_URL = "https://api.coingecko.com/api/v3/simple/price"


def decode_market_json(text: str) -> dict:
    """
    Decode market data while preserving decimal precision.
    :param text: The JSON string to decode.
    :return: A list of dictionaries representing the market data.
    """
    payload = json.loads(text, parse_float=Decimal)

    if not isinstance(payload, dict):
        raise ValueError("Expected a Json object.")

    return payload


class CoinGeckoClient:
    def __init__(self, session: aiohttp.ClientSession, api_key: str, ids: tuple[str, ...]):
        self.session = session
        self.api_key = api_key
        self.ids = ids

    async def fetch(self) -> dict[str, dict]:
        """
        Fetch USD prices for all configured currencies.
        """
        params = {
            "ids": ",".join(self.ids),
            "vs_currencies": "usd",
            "include_last_updated_at": "true",
            "precision": "full"
        }

        headers = {}
        if self.api_key:
            headers["x-cg-demo-api-key"] = self.api_key

        async with self.session.get(
            PRICE_URL,
            params=params,
            headers=headers,
            allow_redirects=False
        ) as response:
            response.raise_for_status()

            if response.status != 200:
                raise ValueError(f"Unexpected response status")

            payload = await response.json(loads=decode_market_json)

        quotes = {}

        for coin_id in self.ids:
            row = payload.get(coin_id)

            if isinstance(row, dict) and "usd" in row:
                quotes[coin_id] = row

        if not quotes:
            raise ValueError("No matching price data")

        return quotes
