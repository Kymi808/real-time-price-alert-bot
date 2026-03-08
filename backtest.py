import pandas as pd
from data import fetch_history
from strategy import apply_sma_crossover
from config import UNIVERSE


def backtest_ticker(ticker: str, period_days: int = 365) -> dict:
    """Run SMA crossover backtest on a single ticker and return summary stats."""
    df = fetch_history(ticker, period_days)
    if df.empty or len(df) < 31:
        return {"ticker": ticker, "error": "insufficient data"}

    df = apply_sma_crossover(df)
    df = df.dropna(subset=["sma_fast", "sma_slow"])

    # Simulate: long when position==1, flat otherwise. No shorting.
    df["market_return"] = df["Close"].pct_change()
    df["strategy_return"] = df["market_return"] * (df["position"].shift(1) == 1).astype(int)

    cum_market = (1 + df["market_return"]).cumprod().iloc[-1] - 1
    cum_strategy = (1 + df["strategy_return"]).cumprod().iloc[-1] - 1

    trades = (df["signal"] != 0).sum()

    return {
        "ticker": ticker,
        "days": len(df),
        "trades": int(trades),
        "market_return": f"{cum_market:.2%}",
        "strategy_return": f"{cum_strategy:.2%}",
    }


def run_backtest(period_days: int = 365) -> list[dict]:
    """Backtest every ticker in the universe."""
    results = []
    for ticker in UNIVERSE:
        print(f"  Backtesting {ticker}...")
        results.append(backtest_ticker(ticker, period_days))
    return results


def format_backtest_report(results: list[dict]) -> str:
    lines = ["**Backtest Report  (SMA crossover)**", "```"]
    lines.append(f"{'Ticker':<8} {'Days':>5} {'Trades':>7} {'Market':>9} {'Strategy':>10}")
    lines.append("-" * 44)
    for r in results:
        if "error" in r:
            lines.append(f"{r['ticker']:<8} {r['error']}")
        else:
            lines.append(
                f"{r['ticker']:<8} {r['days']:>5} {r['trades']:>7} "
                f"{r['market_return']:>9} {r['strategy_return']:>10}"
            )
    lines.append("```")
    return "\n".join(lines)
