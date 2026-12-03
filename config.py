import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    EXCHANGE = os.getenv("EXCHANGE", "binance")
    API_KEY = os.getenv("API_KEY", "")
    API_SECRET = os.getenv("API_SECRET", "")
    SYMBOL = os.getenv("SYMBOL", "BTC/USDT")
    TIMEFRAME = os.getenv("TIMEFRAME", "1h")

    # Stratégie
    STRATEGY = os.getenv("STRATEGY", "sma").lower()

    # SMA
    FAST_SMA = int(os.getenv("FAST_SMA", 10))
    SLOW_SMA = int(os.getenv("SLOW_SMA", 30))

    # RSI
    RSI_PERIOD = int(os.getenv("RSI_PERIOD", 14))
    RSI_OVERBOUGHT = float(os.getenv("RSI_OVERBOUGHT", 70))
    RSI_OVERSOLD = float(os.getenv("RSI_OVERSOLD", 30))

    # MACD
    MACD_FAST = int(os.getenv("MACD_FAST", 12))
    MACD_SLOW = int(os.getenv("MACD_SLOW", 26))
    MACD_SIGNAL = int(os.getenv("MACD_SIGNAL", 9))

    # Risk Management
    STOP_LOSS_PCT = float(os.getenv("STOP_LOSS_PCT", 2.0))
    TAKE_PROFIT_PCT = float(os.getenv("TAKE_PROFIT_PCT", 4.0))

    PAPER_TRADING = os.getenv("PAPER_TRADING", "true").lower() == "true"
    TRADE_AMOUNT = float(os.getenv("TRADE_AMOUNT", 0.001))
    CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", 60))
