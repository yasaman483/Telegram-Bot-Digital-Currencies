from decimal import Decimal
import json
import time
from aiohttp_socks import ProxyConnector
import aiohttp
import logging
from config import URL, proxy
from telebot import asyncio_helper
asyncio_helper.proxy = proxy

fetch_time = 0
data = None
session = None

logger = logging.getLogger(__name__)


def decode_market_json(text: str) -> list[dict]:
    """
    Decode market data while preserving decimal precision.
    :param text: The JSON string to decode.
    :return: A list of dictionaries representing the market data.
    """
    return json.loads(text, parse_float=Decimal)


async def get_data():
    """
    Get data from Binance.
    """
    global fetch_time, data

    if time.time() - fetch_time < 120 and data is not None:
        return data

    try:
        global session
        if not session:
            if proxy:
                connector = ProxyConnector.from_url(proxy)
            else:
                connector = aiohttp.TCPConnector(ssl=False)

            session = aiohttp.ClientSession(connector=connector)

        async with session.get(URL) as response:
            if response.status != 200:
                logger.error(
                    f'Get bad response with {response.status} status.')
                return None

            data = await response.json(loads=decode_market_json)

            fetch_time = time.time()
            logger.info('Data created.')
            return data

    except RuntimeError as e:
        logger.error(f'Find runtime error: {e}')
    except Exception as e:
        logger.error(f'Find an error while fetching datas: {e}')
        return None
