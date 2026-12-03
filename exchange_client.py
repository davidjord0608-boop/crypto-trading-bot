import ccxt
import pandas as pd
from config import Config

class ExchangeClient:
    def __init__(self):
        exchange_class = getattr(ccxt, Config.EXCHANGE)
        self.exchange = exchange_class({
            'apiKey': Config.API_KEY,
            'secret': Config.API_SECRET,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'spot',
            }
        })
        
        if Config.PAPER_TRADING:
            print("📝 Mode PAPER TRADING activé - Aucun ordre réel ne sera passé")
        else:
            print("⚠️ Mode TRADING RÉEL - Attention aux risques !")
            self.exchange.load_markets()

    def fetch_ohlcv(self, limit=100):
        """Récupère les données OHLCV"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(
                Config.SYMBOL, 
                timeframe=Config.TIMEFRAME, 
                limit=limit
            )
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            print(f"Erreur lors de la récupération des données: {e}")
            return None

    def get_balance(self):
        """Récupère le solde (simulé en paper trading)"""
        if Config.PAPER_TRADING:
            return {"USDT": 10000.0, "BTC": 0.0}  # Solde fictif
        try:
            balance = self.exchange.fetch_balance()
            return balance['total']
        except Exception as e:
            print(f"Erreur solde: {e}")
            return {}

    def create_order(self, side: str, amount: float):
        """Crée un ordre (simulé ou réel)"""
        if Config.PAPER_TRADING:
            print(f"[PAPER] Ordre {side.upper()} de {amount} {Config.SYMBOL.split('/')[0]} simulé")
            return {"id": "paper-order", "status": "closed", "side": side, "amount": amount}
        
        try:
            order = self.exchange.create_market_order(
                Config.SYMBOL,
                side,
                amount
            )
            print(f"Ordre réel passé: {order['id']}")
            return order
        except Exception as e:
            print(f"Erreur lors de la création de l'ordre: {e}")
            return None
