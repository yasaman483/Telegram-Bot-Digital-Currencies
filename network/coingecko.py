import json
from decimal import Decimal
import aiohttp
import logging
from pydantic import ValidationError
from models import Quote

logger = logging.getLogger(__name__)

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


def parse_quotes(payload: dict, ids: tuple[str, ...]) -> dict[str, Quote]:
    """"
    Validate requested cryptocurrency quotes.
    """
    quotes: dict[str, Quote] = {}

    for coin_id in ids:
        if coin_id not in payload:
            continue

        try:
            quote = Quote.model_validate(payload[coin_id])

        except ValidationError as exc:
            error = exc.errors(include_input=False)[0]
            logger.warning("Invalid quote for %s: %s %s", coin_id,
                           error["loc"], error["type"])
            continue

        quotes[coin_id] = quote

    if not quotes:
        raise ValueError("No valid quotes")

    return quotes


class CoinGeckoClient:
    def __init__(self, session: aiohttp.ClientSession, api_key: str, ids: tuple[str, ...]):
        self.session = session
        self.api_key = api_key
        self.ids = ids

    async def fetch(self) -> dict[str, Quote]:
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

        return parse_quotes(payload, self.ids)
