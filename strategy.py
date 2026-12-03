import pandas as pd
from config import Config

class SMAStrategy:
    def __init__(self):
        self.position = None  # None, 'long'
        self.last_signal = None

    def calculate_sma(self, df: pd.DataFrame):
        """Calcule les moyennes mobiles"""
        df = df.copy()
        df['sma_fast'] = df['close'].rolling(window=Config.FAST_SMA).mean()
        df['sma_slow'] = df['close'].rolling(window=Config.SLOW_SMA).mean()
        return df

    def generate_signal(self, df: pd.DataFrame):
        """
        Génère un signal basé sur le croisement des SMA.
        Retourne: 'buy', 'sell' ou None
        """
        if len(df) < Config.SLOW_SMA + 2:
            return None

        df = self.calculate_sma(df)
        
        # Dernières valeurs
        prev_fast = df['sma_fast'].iloc[-2]
        prev_slow = df['sma_slow'].iloc[-2]
        curr_fast = df['sma_fast'].iloc[-1]
        curr_slow = df['sma_slow'].iloc[-1]

        # Golden Cross : SMA rapide croise SMA lente par le haut
        if prev_fast <= prev_slow and curr_fast > curr_slow:
            return 'buy'

        # Death Cross : SMA rapide croise SMA lente par le bas
        if prev_fast >= prev_slow and curr_fast < curr_slow:
            return 'sell'

        return None

    def should_enter_long(self, signal):
        return signal == 'buy' and self.position is None

    def should_exit_long(self, signal):
        return signal == 'sell' and self.position == 'long'
