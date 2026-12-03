import pandas as pd
import numpy as np
from config import Config


class BaseStrategy:
    def __init__(self):
        self.position = None          # None or 'long'
        self.entry_price = None
        self.last_signal = None

    def generate_signal(self, df: pd.DataFrame):
        raise NotImplementedError

    def should_enter_long(self, signal):
        return signal == 'buy' and self.position is None

    def should_exit_long(self, signal):
        return signal == 'sell' and self.position == 'long'

    def check_stop_loss_take_profit(self, current_price: float):
        """Retourne 'sl', 'tp' ou None"""
        if self.position != 'long' or self.entry_price is None:
            return None

        change_pct = ((current_price - self.entry_price) / self.entry_price) * 100

        if change_pct <= -Config.STOP_LOSS_PCT:
            return 'sl'
        if change_pct >= Config.TAKE_PROFIT_PCT:
            return 'tp'
        return None

    def open_long(self, price: float):
        self.position = 'long'
        self.entry_price = price

    def close_position(self):
        self.position = None
        self.entry_price = None


class SMAStrategy(BaseStrategy):
    """Stratégie de croisement de moyennes mobiles"""

    def calculate(self, df: pd.DataFrame):
        df = df.copy()
        df['sma_fast'] = df['close'].rolling(window=Config.FAST_SMA).mean()
        df['sma_slow'] = df['close'].rolling(window=Config.SLOW_SMA).mean()
        return df

    def generate_signal(self, df: pd.DataFrame):
        if len(df) < Config.SLOW_SMA + 2:
            return None

        df = self.calculate(df)

        prev_fast = df['sma_fast'].iloc[-2]
        prev_slow = df['sma_slow'].iloc[-2]
        curr_fast = df['sma_fast'].iloc[-1]
        curr_slow = df['sma_slow'].iloc[-1]

        if prev_fast <= prev_slow and curr_fast > curr_slow:
            return 'buy'
        if prev_fast >= prev_slow and curr_fast < curr_slow:
            return 'sell'
        return None


class RSIStrategy(BaseStrategy):
    """Stratégie RSI (Relative Strength Index)"""

    def calculate(self, df: pd.DataFrame):
        df = df.copy()
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=Config.RSI_PERIOD).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=Config.RSI_PERIOD).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        return df

    def generate_signal(self, df: pd.DataFrame):
        if len(df) < Config.RSI_PERIOD + 2:
            return None

        df = self.calculate(df)

        prev_rsi = df['rsi'].iloc[-2]
        curr_rsi = df['rsi'].iloc[-1]

        # Sortie de zone de survente
        if prev_rsi <= Config.RSI_OVERSOLD and curr_rsi > Config.RSI_OVERSOLD:
            return 'buy'
        # Entrée en zone de surachat
        if prev_rsi >= Config.RSI_OVERBOUGHT and curr_rsi < Config.RSI_OVERBOUGHT:
            return 'sell'
        return None


class MACDStrategy(BaseStrategy):
    """Stratégie MACD"""

    def calculate(self, df: pd.DataFrame):
        df = df.copy()
        exp1 = df['close'].ewm(span=Config.MACD_FAST, adjust=False).mean()
        exp2 = df['close'].ewm(span=Config.MACD_SLOW, adjust=False).mean()
        df['macd'] = exp1 - exp2
        df['signal'] = df['macd'].ewm(span=Config.MACD_SIGNAL, adjust=False).mean()
        df['histogram'] = df['macd'] - df['signal']
        return df

    def generate_signal(self, df: pd.DataFrame):
        if len(df) < Config.MACD_SLOW + Config.MACD_SIGNAL + 2:
            return None

        df = self.calculate(df)

        prev_macd = df['macd'].iloc[-2]
        prev_signal = df['signal'].iloc[-2]
        curr_macd = df['macd'].iloc[-1]
        curr_signal = df['signal'].iloc[-1]

        # Croisement haussier
        if prev_macd <= prev_signal and curr_macd > curr_signal:
            return 'buy'
        # Croisement baissier
        if prev_macd >= prev_signal and curr_macd < curr_signal:
            return 'sell'
        return None


def get_strategy(name: str = None):
    """Factory pour récupérer la stratégie demandée"""
    name = (name or Config.STRATEGY).lower()
    strategies = {
        'sma': SMAStrategy,
        'rsi': RSIStrategy,
        'macd': MACDStrategy,
    }
    if name not in strategies:
        raise ValueError(f"Stratégie inconnue: {name}. Choisissez parmi: {list(strategies.keys())}")
    return strategies[name]()
