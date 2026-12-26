from dataclasses import dataclass


@dataclass(frozen=True)
class Coin:
    label: str
    symbol: str
    id: str
    aliases: tuple[str, ...] = ()


COINS = (
    Coin("Bitcoin", "BTC", "bitcoin"),
    Coin("Tether", "USDT", "tether"),
    Coin("Litecoin", "LTC", "litecoin"),
    Coin("Dogecoin", "DOGE", "dogecoin"),
    Coin("Ripple", "XRP", "ripple"),
    Coin("Dash", "DASH", "dash"),
    Coin("NEO", "NEO", "neo"),
    Coin("Monero", "XMR", "monero"),
    Coin("Stellar", "XLM", "stellar"),
    Coin("Ethereum", "ETH", "ethereum"),
    Coin("Ethereum Classic", "ETC", "ethereum-classic"),
    Coin("Zcash", "ZEC", "zcash"),
    Coin("Bitcoin Cash", "BCH", "bitcoin-cash"),
    Coin("Cardano", "ADA", "cardano"),
    Coin("Tron", "TRX", "tron"),
    Coin("Algorand", "ALGO", "algorand"),
    Coin("Avalanche", "AVAX", "avalanche-2"),
    Coin("Shiba Inu", "SHIB", "shiba-inu", ("Shiba lnu",)),
    Coin("Polkadot", "DOT", "polkadot"),
    Coin("Solana", "SOL", "solana"),
    Coin("Binance Coin", "BNB", "binancecoin"),
    Coin("USDC", "USDC", "usd-coin"),
    Coin("Polygon", "POL", "polygon-ecosystem-token"),
    Coin("Chainlink", "LINK", "chainlink"),
    Coin("Gram", "GRAM", "the-open-network", ("Toncoin", "TON")),
    Coin("Arbitrum", "ARB", "arbitrum"),
    Coin("Sui", "SUI", "sui"),
    Coin("Hedera", "HBAR", "hedera-hashgraph"),
    Coin("Dai", "DAI", "dai"),
    Coin("Uniswap", "UNI", "uniswap"),
    Coin("World Liberty Financial", "WLFI", "world-liberty-financial"),
    Coin("Aave", "AAVE", "aave"),
    Coin("Ethena", "ENA", "ethena"),
    Coin("Pepe", "PEPE", "pepe"),
    Coin("Aptos", "APT", "aptos"),
    Coin("Bittensor", "TAO", "bittensor"),
    Coin("Ondo", "ONDO", "ondo-finance"),
    Coin("Worldcoin", "WLD", "worldcoin-wld"),
    Coin("Internet Computer", "ICP", "internet-computer"),
    Coin("Cosmos", "ATOM", "cosmos"),
)


def build_index(coins: tuple[Coin, ...]) -> dict[str, Coin]:
    """
    Build an index of coins by their label, symbol, and aliases.
    :param coins: A tuple of Coin objects.
    :return: A dictionary mapping coin labels, symbols, and aliases to Coin objects.
    """
    index = {}

    if len({coin.id for coin in coins}) != len(coins):
        raise ValueError("Duplicate coin ID.")

    for coin in coins:
        for text in (coin.label, coin.symbol, *coin.aliases):
            key = text.strip().casefold()

            if key in index and index[key] != coin:
                raise ValueError(f"Duplicate coin text: {text}")

            index[key] = coin

    return index


def lookup_coin(text: str) -> Coin | None:
    """
    Lookup a coin by its label, symbol, or alias.
    :param text: The label, symbol, or alias of the coin.
    :return: The Coin object if found, otherwise None.
    """
    return INDEX.get(text.strip().casefold())


IDS = tuple(coin.id for coin in COINS)
INDEX = build_index(COINS)
