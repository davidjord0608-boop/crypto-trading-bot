#!/usr/bin/env python3
"""
Dashboard Streamlit pour le bot de trading
Lancer avec : streamlit run dashboard.py
"""

import json
import time
from pathlib import Path
from datetime import datetime

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from config import Config
from exchange_client import ExchangeClient
from strategy import get_strategy, SMAStrategy, RSIStrategy, MACDStrategy

STATUS_FILE = Path("bot_status.json")

st.set_page_config(
    page_title="Crypto Trading Bot",
    page_icon="📈",
    layout="wide",
)


def load_status():
    if STATUS_FILE.exists():
        with open(STATUS_FILE) as f:
            return json.load(f)
    return None


def main():
    st.title("📈 Crypto Trading Bot Dashboard")

    # Sidebar
    st.sidebar.header("Configuration")
    st.sidebar.write(f"**Exchange** : {Config.EXCHANGE}")
    st.sidebar.write(f"**Symbole** : {Config.SYMBOL}")
    st.sidebar.write(f"**Timeframe** : {Config.TIMEFRAME}")
    st.sidebar.write(f"**Stratégie** : {Config.STRATEGY.upper()}")
    st.sidebar.write(f"**Stop-Loss** : {Config.STOP_LOSS_PCT}%")
    st.sidebar.write(f"**Take-Profit** : {Config.TAKE_PROFIT_PCT}%")
    st.sidebar.write(f"**Paper Trading** : {'✅ Oui' if Config.PAPER_TRADING else '❌ Non'}")

    auto_refresh = st.sidebar.checkbox("Auto-refresh (30s)", value=True)

    # Status du bot
    status = load_status()

    col1, col2, col3, col4 = st.columns(4)

    if status:
        with col1:
            st.metric("Prix actuel", f"{status.get('price', 0):.2f}")
        with col2:
            pos = status.get("position") or "Aucune"
            st.metric("Position", pos.upper() if pos else "Aucune")
        with col3:
            entry = status.get("entry_price")
            if entry and status.get("price"):
                pnl = ((status["price"] - entry) / entry) * 100
                st.metric("PnL", f"{pnl:+.2f}%", delta=f"{pnl:+.2f}%")
            else:
                st.metric("PnL", "-")
        with col4:
            updated = status.get("updated_at", "")
            if updated:
                try:
                    dt = datetime.fromisoformat(updated)
                    st.metric("Dernière MAJ", dt.strftime("%H:%M:%S"))
                except:
                    st.metric("Dernière MAJ", updated)
    else:
        st.info("⏳ Le bot n'a pas encore écrit de statut. Lance d'abord `python bot.py`")

    st.divider()

    # Graphique
    st.subheader("Graphique & Indicateurs")

    try:
        client = ExchangeClient()
        df = client.fetch_ohlcv(limit=100)

        if df is not None and not df.empty:
            strategy = get_strategy()

            # Calcul des indicateurs selon la stratégie
            if isinstance(strategy, SMAStrategy):
                df = strategy.calculate(df)
                fig = make_subplots(rows=1, cols=1)
                fig.add_trace(go.Candlestick(
                    x=df['timestamp'], open=df['open'], high=df['high'],
                    low=df['low'], close=df['close'], name="Prix"
                ))
                fig.add_trace(go.Scatter(x=df['timestamp'], y=df['sma_fast'], name=f"SMA {Config.FAST_SMA}", line=dict(color='orange')))
                fig.add_trace(go.Scatter(x=df['timestamp'], y=df['sma_slow'], name=f"SMA {Config.SLOW_SMA}", line=dict(color='blue')))

            elif isinstance(strategy, RSIStrategy):
                df = strategy.calculate(df)
                fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                                    vertical_spacing=0.05, row_heights=[0.7, 0.3])
                fig.add_trace(go.Candlestick(
                    x=df['timestamp'], open=df['open'], high=df['high'],
                    low=df['low'], close=df['close'], name="Prix"
                ), row=1, col=1)
                fig.add_trace(go.Scatter(x=df['timestamp'], y=df['rsi'], name="RSI", line=dict(color='purple')), row=2, col=1)
                fig.add_hline(y=Config.RSI_OVERBOUGHT, line_dash="dash", line_color="red", row=2, col=1)
                fig.add_hline(y=Config.RSI_OVERSOLD, line_dash="dash", line_color="green", row=2, col=1)

            elif isinstance(strategy, MACDStrategy):
                df = strategy.calculate(df)
                fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                                    vertical_spacing=0.05, row_heights=[0.7, 0.3])
                fig.add_trace(go.Candlestick(
                    x=df['timestamp'], open=df['open'], high=df['high'],
                    low=df['low'], close=df['close'], name="Prix"
                ), row=1, col=1)
                fig.add_trace(go.Scatter(x=df['timestamp'], y=df['macd'], name="MACD", line=dict(color='blue')), row=2, col=1)
                fig.add_trace(go.Scatter(x=df['timestamp'], y=df['signal'], name="Signal", line=dict(color='orange')), row=2, col=1)
                colors = ['green' if v >= 0 else 'red' for v in df['histogram']]
                fig.add_trace(go.Bar(x=df['timestamp'], y=df['histogram'], name="Histogram", marker_color=colors), row=2, col=1)

            else:
                fig = go.Figure(data=[go.Candlestick(
                    x=df['timestamp'], open=df['open'], high=df['high'],
                    low=df['low'], close=df['close']
                )])

            # Lignes SL / TP si position ouverte
            if status and status.get("position") == "long" and status.get("entry_price"):
                entry = status["entry_price"]
                sl = entry * (1 - Config.STOP_LOSS_PCT / 100)
                tp = entry * (1 + Config.TAKE_PROFIT_PCT / 100)
                fig.add_hline(y=entry, line_dash="dot", line_color="yellow", annotation_text="Entrée")
                fig.add_hline(y=sl, line_dash="dash", line_color="red", annotation_text="Stop-Loss")
                fig.add_hline(y=tp, line_dash="dash", line_color="green", annotation_text="Take-Profit")

            fig.update_layout(
                height=600,
                xaxis_rangeslider_visible=False,
                template="plotly_dark",
                margin=dict(l=20, r=20, t=30, b=20),
            )
            st.plotly_chart(fig, use_container_width=True)

            # Dernières bougies
            with st.expander("Dernières données OHLCV"):
                st.dataframe(df.tail(10).iloc[::-1], use_container_width=True)
        else:
            st.warning("Impossible de charger les données de marché.")

    except Exception as e:
        st.error(f"Erreur : {e}")

    if auto_refresh:
        time.sleep(30)
        st.rerun()


if __name__ == "__main__":
    main()
