#!/usr/bin/env python3
"""
Bot de trading crypto simple - Stratégie SMA Cross
⚠️ Uniquement à but éducatif. Utilisez en paper trading.
"""

import time
from datetime import datetime
from config import Config
from exchange_client import ExchangeClient
from strategy import SMAStrategy

def main():
    print("=" * 50)
    print("   CRYPTO TRADING BOT - SMA Strategy")
    print("=" * 50)
    print(f"Exchange     : {Config.EXCHANGE}")
    print(f"Symbole      : {Config.SYMBOL}")
    print(f"Timeframe    : {Config.TIMEFRAME}")
    print(f"SMA Fast/Slow: {Config.FAST_SMA}/{Config.SLOW_SMA}")
    print(f"Paper Trading: {Config.PAPER_TRADING}")
    print("=" * 50)

    client = ExchangeClient()
    strategy = SMAStrategy()

    print("\n🚀 Bot démarré. Appuyez sur Ctrl+C pour arrêter.\n")

    try:
        while True:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{now}] Vérification du marché...")

            df = client.fetch_ohlcv(limit=Config.SLOW_SMA + 50)
            if df is None or df.empty:
                print("Impossible de récupérer les données. Nouvelle tentative...")
                time.sleep(Config.CHECK_INTERVAL)
                continue

            current_price = df['close'].iloc[-1]
            print(f"Prix actuel de {Config.SYMBOL}: {current_price:.2f}")

            signal = strategy.generate_signal(df)

            if strategy.should_enter_long(signal):
                print("🟢 SIGNAL ACHAT (Golden Cross)")
                order = client.create_order('buy', Config.TRADE_AMOUNT)
                if order:
                    strategy.position = 'long'
                    print(f"Position LONG ouverte")

            elif strategy.should_exit_long(signal):
                print("🔴 SIGNAL VENTE (Death Cross)")
                order = client.create_order('sell', Config.TRADE_AMOUNT)
                if order:
                    strategy.position = None
                    print(f"Position fermée")

            else:
                status = strategy.position or "Aucune"
                print(f"Pas de signal. Position actuelle: {status}")

            print("-" * 40)
            time.sleep(Config.CHECK_INTERVAL)

    except KeyboardInterrupt:
        print("\n\n🛑 Bot arrêté par l'utilisateur.")
    except Exception as e:
        print(f"\n❌ Erreur critique: {e}")

if __name__ == "__main__":
    main()
