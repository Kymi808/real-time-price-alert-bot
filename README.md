# Real-Time Price Alert Bot

SMA crossover alert bot with backtesting, daily summaries, and Discord notifications.

## Universe

AAPL, MSFT, GOOGL, AMZN, META, NVDA, TSLA, JPM, V, SPY

## Strategy

Simple Moving Average crossover (10-day fast / 30-day slow). Generates a **BUY** signal when the fast SMA crosses above the slow SMA, and a **SELL** signal on the reverse.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your Discord webhook URL
```

## Usage

```bash
python main.py backtest   # Run 1-year backtest and post results
python main.py summary    # Post "what changed since yesterday" summary
python main.py scan       # One-shot scan for current signals
python main.py live       # Continuous scanner (every 15 min)
```

## Discord

Create a webhook in your Discord server (Server Settings > Integrations > Webhooks) and paste the URL into `.env`.

If no webhook is configured, output prints to the terminal instead.
