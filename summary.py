from datetime import datetime

import pandas as pd
from data import fetch_history
from strategy import apply_sma_crossover
from config import UNIVERSE


def daily_summary() -> str:
    """Build a 'what changed since yesterday' summary for the universe."""
    sections = []
    for ticker in UNIVERSE:
        df = fetch_history(ticker, period_days=60)
        if df.empty or len(df) < 2:
            continue
        df = apply_sma_crossover(df)
        today = df.iloc[-1]
        yesterday = df.iloc[-2]

        price_chg = today["Close"] - yesterday["Close"]
        price_pct = (price_chg / yesterday["Close"]) * 100
        vol_chg = ((today["Volume"] - yesterday["Volume"]) / yesterday["Volume"]) * 100 if yesterday["Volume"] else 0

        sig = int(today["signal"])
        sig_str = ""
        if sig == 1:
            sig_str = " | NEW BUY signal"
        elif sig == -1:
            sig_str = " | NEW SELL signal"

        sma_status = ""
        if pd.notna(today["sma_fast"]) and pd.notna(today["sma_slow"]):
            if today["sma_fast"] > today["sma_slow"]:
                sma_status = "fast > slow (bullish)"
            else:
                sma_status = "fast < slow (bearish)"

        sections.append(
            f"**{ticker}**: ${today['Close']:.2f} ({price_chg:+.2f}, {price_pct:+.1f}%) "
            f"| vol {vol_chg:+.0f}% | {sma_status}{sig_str}"
        )

    header = f"**Daily Summary  ({datetime.now().date()})**\n"
    if not sections:
        return header + "_No tickers had usable data._"
    return header + "\n".join(sections)
