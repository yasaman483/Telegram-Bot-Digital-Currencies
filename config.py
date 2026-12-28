import os
from dotenv import load_dotenv

load_dotenv()

token = os.getenv('BOT_TOKEN')
proxy = os.getenv('PROXY')
COINGECKO_DEMO_KEY = os.getenv("COINGECKO_DEMO_KEY", "").strip()
