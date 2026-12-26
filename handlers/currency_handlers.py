import telebot
from config import proxy
from telebot import asyncio_helper
from network.get_data import get_data
from currencies import lookup_coin
from handlers.formatters import format_price


asyncio_helper.proxy = proxy


def register(bot, labels: tuple[str, ...]):
    async def make_markup(message):
        """
        Make buttons if the message of user isn't recognize.
        :param message:
        """
        markup = telebot.types.ReplyKeyboardMarkup(row_width=1)
        markup.add('Back to the currencies.')
        await bot.reply_to(message, "Can't find your chosen currency.", reply_markup=markup)

    @bot.message_handler(func=lambda m: m.text == 'Back to the currencies.')
    async def back_to_the_currencies(message):
        new_markup = telebot.types.ReplyKeyboardMarkup(
            row_width=4, resize_keyboard=True)

        new_markup.add(*labels)

        await bot.send_message(message.chat.id, 'Choose a currency:', reply_markup=new_markup)

    @bot.message_handler(func=lambda m: m.text != 'Back to the currencies.')
    async def response_to_message(message):
        """
        Find the selected currency and return its price.
        """
        coin = lookup_coin(message.text)
        if coin is None:
            await make_markup(message)
            return

        data = await get_data()

        if data is None:
            await bot.reply_to(message, "Can't fetch pices, please try again later.")
            return

        pair = next((item for item in data if item.get("id") == coin.id))

        if pair is None:
            await bot.reply_to(message, f"No price available for {coin.label}")
            return

        price = format_price(pair.get("current_price"))

        if price is None:
            await bot.reply_to(message, f"Price data for {coin.label} is unavailable.")
            return

        result = f"💰{coin.symbol} -> ${price}"

        await bot.reply_to(message, result)
