import logging
from config import token
from telebot.async_telebot import AsyncTeleBot
import asyncio
import platform
from currencies import COINS
if platform.system() == 'windows':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
from handlers import default_handlers, currency_handlers

logger = logging.getLogger(__name__)


def create_bot():
    """
    Create the bot.
    :return: telebot.async_telebot.AsyncTeleBot
    """
    try:
        bot = AsyncTeleBot(token)
        logger.info(f'Bot created with token.')

        labels = tuple(coin.label for coin in COINS)
        default_handlers.register(bot, labels)
        currency_handlers.register(bot, labels)

        logger.info('Registers activate.')
        return bot

    except Exception as e:
        logger.error(f'Exception: {e}')
