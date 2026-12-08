"""Download daily prices for every stock in data/tickers.json, from 3 January 2022 to today.

Run from the repository root:

    python data/fetch.py

Prices come from Yahoo Finance through the yfinance library. They are adjusted for stock splits and
dividends (auto_adjust=True), so a day-to-day change in Close is the return a shareholder actually got.
Each stock is written to data/<TICKER>.csv with the columns Date, Open, High, Low, Close, Volume.
Then run findings/build.py to redraw the charts and rewrite the report.
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent
START = "2022-01-01"


def main() -> None:
    try:
        import yfinance as yf
    except ImportError:
        sys.exit("yfinance isn't installed. Run: pip install -r requirements.txt")

    tickers = list(json.loads((DATA / "tickers.json").read_text(encoding="utf-8")))
    end = (date.today() + timedelta(days=1)).isoformat()  # yfinance's end date is exclusive
    data = yf.download(tickers, start=START, end=end, group_by="ticker", auto_adjust=True, progress=False)
    if data.empty:
        sys.exit("No data came back from Yahoo Finance. Check your connection and try again.")

    for t in tickers:
        df = data[t].dropna(how="all").reset_index()
        df = df[["Date", "Open", "High", "Low", "Close", "Volume"]]
        df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
        df.to_csv(DATA / f"{t}.csv", index=False)
        print(f"{t}: {len(df)} days, {df['Date'].iloc[0]} to {df['Date'].iloc[-1]}")


if __name__ == "__main__":
    main()
