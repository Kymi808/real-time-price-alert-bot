import yfinance as yf
import pandas as pd
from config import HISTORY_DAYS


def fetch_history(ticker: str, period_days: int = HISTORY_DAYS) -> pd.DataFrame:
    """Fetch daily OHLCV history for a ticker."""
    t = yf.Ticker(ticker)
    df = t.history(period=f"{period_days}d")
    if df.empty:
        return df
    df.index = df.index.tz_localize(None)
    return df


def fetch_current_price(ticker: str) -> float | None:
    """Get the latest price for a ticker."""
    t = yf.Ticker(ticker)
    info = t.fast_info
    try:
        return float(info["lastPrice"])
    except (KeyError, TypeError):
        return None
