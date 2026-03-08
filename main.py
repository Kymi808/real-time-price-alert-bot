#!/usr/bin/env python3
"""Real-time price alert bot with backtest mode.

Usage:
    python main.py live      # Run live scanner (checks every 15 min during market hours)
    python main.py backtest  # Run backtest on the universe and post results
    python main.py summary   # Post daily "what changed" summary
    python main.py scan      # One-shot scan for current signals
"""

import sys
import time
from datetime import datetime

import schedule

from config import UNIVERSE, CHECK_INTERVAL_MINUTES
from data import fetch_history
from strategy import apply_sma_crossover, latest_signal
from backtest import run_backtest, format_backtest_report
from summary import daily_summary
from alerts import send_discord


def scan_signals() -> str:
    """Scan all tickers and return alert text for any new signals."""
    alerts = []
    for ticker in UNIVERSE:
        df = fetch_history(ticker)
        if df.empty:
            continue
        df = apply_sma_crossover(df)
        info = latest_signal(df)
        if info["signal"] == 1:
            alerts.append(
                f"BUY  {ticker} @ ${info['close']}  "
                f"(SMA{info['sma_fast']}/{info['sma_slow']})"
            )
        elif info["signal"] == -1:
            alerts.append(
                f"SELL {ticker} @ ${info['close']}  "
                f"(SMA{info['sma_fast']}/{info['sma_slow']})"
            )
    if not alerts:
        return ""
    header = f"**Signal Alert  ({datetime.now().strftime('%Y-%m-%d %H:%M')})**\n"
    return header + "\n".join(alerts)


def cmd_scan():
    msg = scan_signals()
    if msg:
        send_discord(msg)
    else:
        print("No new signals.")


def cmd_live():
    print(f"Live mode: scanning every {CHECK_INTERVAL_MINUTES} min. Ctrl+C to stop.")
    schedule.every(CHECK_INTERVAL_MINUTES).minutes.do(cmd_scan)
    cmd_scan()  # run once immediately
    while True:
        schedule.run_pending()
        time.sleep(30)


def cmd_backtest():
    print("Running backtest...")
    results = run_backtest(period_days=365)
    report = format_backtest_report(results)
    send_discord(report)
    print(report)


def cmd_summary():
    msg = daily_summary()
    send_discord(msg)
    print(msg)


COMMANDS = {
    "live": cmd_live,
    "backtest": cmd_backtest,
    "summary": cmd_summary,
    "scan": cmd_scan,
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(1)
    COMMANDS[sys.argv[1]]()


if __name__ == "__main__":
    main()
