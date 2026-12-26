from decimal import Decimal


def format_price(value: int | float | Decimal | None) -> str | None:
    """
    Format a cryptocurrency price without losing meaningful decimal digits.
    :param value: The price value to format.
    :return: The formatted price string or None if the price is None.
    """

    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        return None

    price = Decimal(str(value))

    if not price.is_finite() or price < 0:
        return None

    if price == 0:
        return "0"

    text = format(price, ",f")

    if "." in text:
        text = text.rstrip("0").rstrip(".")

    return text
