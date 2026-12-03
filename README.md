# Crypto Trading Bot 📈

Bot de trading simple pour les cryptomonnaies utilisant la stratégie de croisement de moyennes mobiles (SMA).

**⚠️ AVERTISSEMENT IMPORTANT**
- Ce bot est **uniquement à but éducatif**.
- Il est configuré par défaut en **mode paper trading** (simulation).
- Le trading réel comporte des risques élevés de perte de capital.
- Ce n'est **pas un conseil financier**. Utilisez à vos propres risques.

## Fonctionnalités

- Stratégie SMA Cross (moyenne mobile courte / longue)
- Support multi-exchange via [CCXT](https://github.com/ccxt/ccxt)
- Mode paper trading (simulation) par défaut
- Logging des trades
- Configuration simple via variables d'environnement

## Installation

```bash
git clone https://github.com/davidjord0608-boop/crypto-trading-bot.git
cd crypto-trading-bot
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

## Configuration

1. Copiez le fichier d'exemple :
```bash
cp .env.example .env
```

2. Éditez `.env` avec vos clés API (uniquement si vous voulez du trading réel) :

```env
EXCHANGE=binance
API_KEY=votre_api_key
API_SECRET=votre_api_secret
SYMBOL=BTC/USDT
TIMEFRAME=1h
FAST_SMA=10
SLOW_SMA=30
PAPER_TRADING=true
TRADE_AMOUNT=0.001
```

> **Conseil** : Gardez `PAPER_TRADING=true` tant que vous testez.

## Utilisation

```bash
python bot.py
```

Le bot va :
1. Se connecter à l'exchange
2. Récupérer les données OHLCV
3. Calculer les SMA
4. Détecter les signaux (Golden Cross / Death Cross)
5. Exécuter des ordres (simulés ou réels)

## Stratégie

- **Achat (Long)** : Quand la SMA rapide croise la SMA lente **par le haut** (Golden Cross)
- **Vente (Close)** : Quand la SMA rapide croise la SMA lente **par le bas** (Death Cross)

## Structure du projet

```
.
├── bot.py              # Point d'entrée principal
├── strategy.py         # Logique de la stratégie SMA
├── exchange_client.py  # Wrapper CCXT
├── config.py           # Chargement de la configuration
├── requirements.txt
├── .env.example
└── README.md
```

## Améliorations possibles

- [ ] Backtesting
- [ ] Stop-loss / Take-profit
- [ ] Notifications Telegram/Discord
- [ ] Interface web (Dashboard)
- [ ] Support de plus de stratégies (RSI, MACD, Bollinger...)
- [ ] Gestion de position sizing

## Licence

MIT
