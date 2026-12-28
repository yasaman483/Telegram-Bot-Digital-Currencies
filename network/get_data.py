from decimal import InvalidOperation
import time
from aiohttp_socks import ProxyConnector, ProxyError
import aiohttp
import logging
from config import COINGECKO_DEMO_KEY, proxy
from currencies import IDS
from network.coingecko import CoinGeckoClient
from models import Quote


logger = logging.getLogger(__name__)

CACHE_TTL = 120

_data: dict[str, Quote] | None = None
_expires_at = 0.0


async def get_data() -> dict[str, Quote] | None:
    """
    Return cached prices or fetch new prices
    from CoinGecko.
    """
    global _data, _expires_at

    if _data is not None and time.monotonic() < _expires_at:
        return _data

    try:
        connector = (ProxyConnector.from_url(proxy) if proxy else None)

        timeout = aiohttp.ClientTimeout(total=50)

        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            client = CoinGeckoClient(session, COINGECKO_DEMO_KEY, IDS)
            quotes = await client.fetch()

    except aiohttp.ClientResponseError as exc:
        logger.error("CoinGecko HTTP error: %s", exc.status)
        return None

    except (aiohttp.ClientError, OSError, ProxyError, ValueError, InvalidOperation,) as exc:
        logger.error("CoinGecko failure: %s", type(exc).__name__)
        return None

    _data = quotes
    _expires_at = time.monotonic() + CACHE_TTL

    return _data
