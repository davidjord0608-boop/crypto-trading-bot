# Crypto Trading Bot 📈

Bot de trading crypto multi-stratégies avec **Stop-Loss / Take-Profit** et **dashboard web**.

**⚠️ AVERTISSEMENT IMPORTANT**
- Ce bot est **uniquement à but éducatif**.
- Il est configuré par défaut en **mode paper trading** (simulation).
- Le trading réel comporte des risques élevés de perte de capital.
- Ce n'est **pas un conseil financier**. Utilisez à vos propres risques.

## Fonctionnalités

- ✅ 3 stratégies disponibles : **SMA Cross**, **RSI**, **MACD**
- ✅ **Stop-Loss** et **Take-Profit** configurables
- ✅ Support multi-exchange via [CCXT](https://github.com/ccxt/ccxt)
- ✅ Mode paper trading (simulation) par défaut
- ✅ **Dashboard web** avec Streamlit (graphiques en temps réel)
- ✅ Logging des trades + suivi du PnL

## Installation

```bash
git clone https://github.com/davidjord0608-boop/crypto-trading-bot.git
cd crypto-trading-bot
python -m venv venv
source venv/bin/activate          # Linux/Mac
# ou
venv\Scripts\activate             # Windows
pip install -r requirements.txt
```

## Configuration

```bash
cp .env.example .env
```

Éditez le fichier `.env` :

```env
EXCHANGE=binance
SYMBOL=BTC/USDT
TIMEFRAME=1h

# Stratégie : sma | rsi | macd
STRATEGY=sma

# Risk Management
STOP_LOSS_PCT=2.0
TAKE_PROFIT_PCT=4.0

PAPER_TRADING=true
TRADE_AMOUNT=0.001
```

## Utilisation

### 1. Lancer le bot

```bash
python bot.py
```

### 2. Lancer le dashboard (dans un autre terminal)

```bash
streamlit run dashboard.py
```

Le dashboard s'ouvre dans le navigateur (généralement http://localhost:8501).

## Stratégies disponibles

| Stratégie | Description | Paramètres clés |
|-----------|-------------|-----------------|
| **SMA** | Croisement de moyennes mobiles | `FAST_SMA`, `SLOW_SMA` |
| **RSI** | Relative Strength Index | `RSI_PERIOD`, `RSI_OVERBOUGHT`, `RSI_OVERSOLD` |
| **MACD** | Moving Average Convergence Divergence | `MACD_FAST`, `MACD_SLOW`, `MACD_SIGNAL` |

## Gestion du risque

- **Stop-Loss** : ferme automatiquement la position si la perte atteint `STOP_LOSS_PCT` %
- **Take-Profit** : ferme automatiquement la position si le gain atteint `TAKE_PROFIT_PCT` %

Ces niveaux sont aussi affichés sur le graphique du dashboard.

## Structure du projet

```
.
├── bot.py              # Bot principal (boucle de trading)
├── dashboard.py        # Dashboard Streamlit
├── strategy.py         # SMA + RSI + MACD + gestion SL/TP
├── exchange_client.py  # Wrapper CCXT
├── config.py           # Configuration
├── requirements.txt
├── .env.example
└── README.md
```

## Améliorations futures possibles

- [ ] Backtesting
- [ ] Notifications Telegram / Discord
- [ ] Position sizing dynamique
- [ ] Support futures / leverage
- [ ] Historique des trades en base de données

## Licence

MIT
