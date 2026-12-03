import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    EXCHANGE = os.getenv("EXCHANGE", "binance")
    API_KEY = os.getenv("API_KEY", "")
    API_SECRET = os.getenv("API_SECRET", "")
    SYMBOL = os.getenv("SYMBOL", "BTC/USDT")
    TIMEFRAME = os.getenv("TIMEFRAME", "1h")
    FAST_SMA = int(os.getenv("FAST_SMA", 10))
    SLOW_SMA = int(os.getenv("SLOW_SMA", 30))
    PAPER_TRADING = os.getenv("PAPER_TRADING", "true").lower() == "true"
    TRADE_AMOUNT = float(os.getenv("TRADE_AMOUNT", 0.001))
    CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", 60))
