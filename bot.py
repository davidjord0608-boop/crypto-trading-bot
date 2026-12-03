#!/usr/bin/env python3
"""
Bot de trading crypto - Multi-stratégies + Stop-Loss / Take-Profit
⚠️ Uniquement à but éducatif. Utilisez en paper trading.
"""

import time
import json
from datetime import datetime
from pathlib import Path
from config import Config
from exchange_client import ExchangeClient
from strategy import get_strategy

STATUS_FILE = Path("bot_status.json")


def save_status(data: dict):
    """Sauvegarde l'état pour le dashboard"""
    data["updated_at"] = datetime.now().isoformat()
    with open(STATUS_FILE, "w") as f:
        json.dump(data, f, indent=2)


def main():
    print("=" * 55)
    print("   CRYPTO TRADING BOT - Multi Stratégies")
    print("=" * 55)
    print(f"Exchange       : {Config.EXCHANGE}")
    print(f"Symbole        : {Config.SYMBOL}")
    print(f"Timeframe      : {Config.TIMEFRAME}")
    print(f"Stratégie      : {Config.STRATEGY.upper()}")
    print(f"Stop-Loss      : {Config.STOP_LOSS_PCT}%")
    print(f"Take-Profit    : {Config.TAKE_PROFIT_PCT}%")
    print(f"Paper Trading  : {Config.PAPER_TRADING}")
    print("=" * 55)

    client = ExchangeClient()
    strategy = get_strategy()

    print("\n🚀 Bot démarré. Appuyez sur Ctrl+C pour arrêter.\n")

    try:
        while True:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{now}] Vérification du marché...")

            df = client.fetch_ohlcv(limit=100)
            if df is None or df.empty:
                print("Impossible de récupérer les données. Nouvelle tentative...")
                time.sleep(Config.CHECK_INTERVAL)
                continue

            current_price = float(df['close'].iloc[-1])
            print(f"Prix actuel de {Config.SYMBOL}: {current_price:.2f}")

            # 1. Vérifier Stop-Loss / Take-Profit
            risk_signal = strategy.check_stop_loss_take_profit(current_price)
            if risk_signal:
                reason = "STOP-LOSS" if risk_signal == 'sl' else "TAKE-PROFIT"
                print(f"🚨 {reason} déclenché !")
                order = client.create_order('sell', Config.TRADE_AMOUNT)
                if order:
                    pnl_pct = ((current_price - strategy.entry_price) / strategy.entry_price) * 100
                    print(f"Position fermée. PnL: {pnl_pct:+.2f}%")
                    strategy.close_position()

            # 2. Signaux de la stratégie
            signal = strategy.generate_signal(df)

            if strategy.should_enter_long(signal):
                print(f"🟢 SIGNAL ACHAT ({Config.STRATEGY.upper()})")
                order = client.create_order('buy', Config.TRADE_AMOUNT)
                if order:
                    strategy.open_long(current_price)
                    print(f"Position LONG ouverte à {current_price:.2f}")

            elif strategy.should_exit_long(signal):
                print(f"🔴 SIGNAL VENTE ({Config.STRATEGY.upper()})")
                order = client.create_order('sell', Config.TRADE_AMOUNT)
                if order:
                    pnl_pct = ((current_price - strategy.entry_price) / strategy.entry_price) * 100
                    print(f"Position fermée. PnL: {pnl_pct:+.2f}%")
                    strategy.close_position()

            else:
                status = strategy.position or "Aucune"
                extra = ""
                if strategy.position == 'long' and strategy.entry_price:
                    pnl = ((current_price - strategy.entry_price) / strategy.entry_price) * 100
                    extra = f" | PnL: {pnl:+.2f}%"
                print(f"Pas de signal. Position: {status}{extra}")

            # Sauvegarde état pour le dashboard
            save_status({
                "symbol": Config.SYMBOL,
                "strategy": Config.STRATEGY,
                "price": current_price,
                "position": strategy.position,
                "entry_price": strategy.entry_price,
                "paper_trading": Config.PAPER_TRADING,
                "stop_loss_pct": Config.STOP_LOSS_PCT,
                "take_profit_pct": Config.TAKE_PROFIT_PCT,
                "last_signal": signal,
            })

            print("-" * 45)
            time.sleep(Config.CHECK_INTERVAL)

    except KeyboardInterrupt:
        print("\n\n🛑 Bot arrêté par l'utilisateur.")
    except Exception as e:
        print(f"\n❌ Erreur critique: {e}")


if __name__ == "__main__":
    main()
