import pandas as pd
from config import FAST_SMA, SLOW_SMA


def apply_sma_crossover(df: pd.DataFrame) -> pd.DataFrame:
    """Add SMA columns and generate crossover signals.

    Signal values:
        1  = fast SMA just crossed above slow SMA  (bullish)
       -1  = fast SMA just crossed below slow SMA  (bearish)
        0  = no crossover
    """
    df = df.copy()
    df["sma_fast"] = df["Close"].rolling(window=FAST_SMA).mean()
    df["sma_slow"] = df["Close"].rolling(window=SLOW_SMA).mean()

    df["position"] = 0
    df.loc[df["sma_fast"] > df["sma_slow"], "position"] = 1
    df.loc[df["sma_fast"] <= df["sma_slow"], "position"] = -1

    df["signal"] = df["position"].diff()
    # diff gives 2 for cross-up, -2 for cross-down; normalise to 1/-1
    df["signal"] = df["signal"].apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))

    return df


def latest_signal(df: pd.DataFrame) -> dict:
    """Return the most recent signal info from an already-processed dataframe."""
    if df.empty:
        return {"signal": 0}
    last = df.iloc[-1]
    return {
        "date": str(last.name.date()) if hasattr(last.name, "date") else str(last.name),
        "close": round(last["Close"], 2),
        "sma_fast": round(last["sma_fast"], 2) if pd.notna(last["sma_fast"]) else None,
        "sma_slow": round(last["sma_slow"], 2) if pd.notna(last["sma_slow"]) else None,
        "signal": int(last["signal"]),
    }
