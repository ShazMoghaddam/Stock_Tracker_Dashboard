<p align="center">
  <img src="assets/banner.png" alt="Stock Tracker Dashboard: four stocks, one honest report. A chart of what $1,000 on day one became in Apple, Amazon, Alphabet and JPMorgan Chase" width="100%">
</p>

<p align="center">
  <a href="https://github.com/ShazMoghaddam/Stock_Tracker_Dashboard/actions/workflows/check.yml"><img src="https://github.com/ShazMoghaddam/Stock_Tracker_Dashboard/actions/workflows/check.yml/badge.svg" alt="Check"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-0B1F33?logo=python&logoColor=white" alt="Python 3.11 or newer">
  <a href="https://pypi.org/project/bezel-charts/"><img src="https://img.shields.io/badge/charts-bezel--charts-12B76A" alt="Charts by bezel-charts"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-555" alt="MIT licence"></a>
</p>

# Stock Tracker Dashboard

**Four well-known stocks, followed day by day: how much they made, how far they fell, how bumpy the ride was, and
whether a simple trading rule could beat just holding on.**

The stocks are **Apple, Amazon, Alphabet and JPMorgan Chase**: three of the biggest names in tech and America's
largest bank. The project downloads their daily prices, works out the numbers, draws every chart and writes a
plain-English report. Run two commands and the whole thing rebuilds itself with the latest prices.

> 📈 **Every chart here is drawn with [bezel-charts](https://pypi.org/project/bezel-charts/), an open-source Python
> library created by Shaz Moghaddam, the author of this project.** It turns pandas data into clean, self-contained
> SVG charts in one line. `pip install bezel-charts` · [PyPI](https://pypi.org/project/bezel-charts/) ·
> [GitHub](https://github.com/ShazMoghaddam/bezel-charts)

---

## Right now

<!-- tiles:start -->
<p align="center">
  <img src="charts/tile-aapl.svg" width="360" alt="Apple share price, weekly, 3 Jan 2022 to 8 Dec 2026">
  <img src="charts/tile-amzn.svg" width="360" alt="Amazon share price, weekly, 3 Jan 2022 to 8 Dec 2026">
  <img src="charts/tile-googl.svg" width="360" alt="Alphabet share price, weekly, 3 Jan 2022 to 8 Dec 2026">
  <img src="charts/tile-jpm.svg" width="360" alt="JPMorgan Chase share price, weekly, 3 Jan 2022 to 8 Dec 2026">
</p>
<!-- tiles:end -->

<!-- as-of:start -->
*Data from 3 Jan 2022 to 8 Dec 2026.*
<!-- as-of:end -->

---

## Key findings

<!-- key-findings:start -->
### JPMorgan Chase turned $1,000 into $2,181

From 3 Jan 2022 to 8 Dec 2026, JPMorgan Chase returned 118%, and it was also the calmest of the four. The same $1,000 in each stock ended up as JPMorgan Chase $2,181, Apple $1,993, Alphabet $1,983, Amazon $1,522.

![Growth of $1,000 in each stock](charts/growth-of-1000.svg)

### Every stock fell hard: Amazon lost 52% at its worst

The biggest drop from a high was Amazon's, bottoming out on 28 Dec 2022. All four ended 2022 lower.

![How far each stock fell from its high](charts/drawdowns.svg)

### More risk didn't mean more reward

Amazon swung the most (37% a year) and JPMorgan Chase the least (25%). For each unit of risk taken, JPMorgan Chase paid back the most.

![Risk against reward for each stock](charts/risk-and-reward.svg)

### The moving-average strategy never beat holding on

Buying when the 20-day average rose above the 50-day average, and selling when it fell back, never beat simply holding the stock.

![Crossover strategy against buy and hold](charts/strategy-vs-hold.svg)
<!-- key-findings:end -->

**[Read the full report, with all nine sections →](findings/README.md)**

| # | Section | What it covers |
|---|---|---|
| 1 | The headline numbers | Prices, total and yearly returns, and volatility, in one table |
| 2 | What $1,000 became | Growth of the same stake in each stock, with the events that moved markets |
| 3 | Year by year | Each stock's return in each calendar year |
| 4 | The falls, and the climb back | The biggest drop from a high, and how long each took to recover |
| 5 | Risk and reward | How much each stock swung against what it returned |
| 6 | Day to day | Best and worst days, and how daily moves are spread out |
| 7 | Do they move together? | How closely the four stocks track each other |
| 8 | Does the moving-average strategy work? | The 20/50-day crossover against buy and hold, for every stock |
| 9 | Trading volume | The busiest month for trading, and what the price did |

> This is a look back at real prices, not financial advice. Past returns don't predict future ones.

---

## Run it yourself

```bash
git clone https://github.com/ShazMoghaddam/Stock_Tracker_Dashboard.git
cd Stock_Tracker_Dashboard
pip install -r requirements.txt
python data/fetch.py        # download prices from 3 Jan 2022 up to today
python findings/build.py    # redraw every chart and rewrite the report
```

`fetch.py` needs an internet connection. `build.py` works offline from the CSV files already in `data/`, so you can
skip the fetch and rebuild from the prices in the repo.

### What the scripts do

| Script | Does | Writes |
|---|---|---|
| `data/fetch.py` | Downloads daily open, high, low, close and volume from Yahoo Finance through [yfinance](https://pypi.org/project/yfinance/), adjusted for splits and dividends | `data/<TICKER>.csv` |
| `findings/build.py` | Works out every number, draws every chart and writes the report text from the data | `charts/*.svg`, `findings/README.md`, and the tiles and key findings in this README |

Every sentence in the report is built from the numbers, including which stock came first, which fell furthest and
whether the strategy won. When new prices change the story, the words change with it.

### Change the stocks

Edit [`data/tickers.json`](data/tickers.json): each entry is a ticker with a display name, a short description of the
business and a chart colour. Then run both scripts. Any stock Yahoo Finance covers will work.

```json
"MSFT": {"name": "Microsoft", "sector": "Software and cloud", "colour": "#E8B92F"}
```

## The notebook

[`notebook/stock_tracker_dashboard.ipynb`](notebook/stock_tracker_dashboard.ipynb) walks through the working step by
step: loading and checking the data, charting it, building the moving averages and testing the crossover on Apple.
It's the place to start if you're learning pandas.

```bash
pip install notebook
jupyter notebook notebook/stock_tracker_dashboard.ipynb
```

> **Fixed in this version:** the original notebook's buy and sell signals never fired, because both directions set
> the signal to 1. The rule now holds the stock (1) or not (0), trades the day after a signal, and the result
> matches the report.

## How the numbers are worked out

| Measure | Meaning |
|---|---|
| Total return | Last close divided by first close, minus one |
| A year, on average | Compound annual growth rate: the steady yearly return that gets from the first price to the last |
| Swings a year | Annualised volatility: the standard deviation of daily returns times √252 |
| Drawdown | How far the price is below its highest close so far |
| Correlation | How closely two stocks' daily returns move together, from 0 (no link) to 1 (in lock step) |
| Crossover strategy | Hold while the 20-day average is above the 50-day average. Trades happen the next day, with no costs or tax |

Long charts use Friday closes so each SVG stays small. Everything else uses daily closes.

## Repo layout

```
Stock_Tracker_Dashboard/
├── data/
│   ├── fetch.py            downloads the prices
│   ├── tickers.json        the stocks, their names and chart colours
│   └── AAPL.csv …          one file of daily prices per stock
├── findings/
│   ├── build.py            works out the numbers, draws the charts, writes the report
│   └── README.md           the report (generated)
├── charts/                 every chart as SVG, with a .spec.json data snapshot (generated)
├── notebook/               the step-by-step notebook
├── assets/                 README banner and social preview
└── .github/workflows/      the Check workflow
```

## Checks

The `Check` workflow runs on every push to `main` and every pull request. It installs the requirements, runs
`findings/build.py` from the prices in the repo, and fails if the report or this README come out different from what
was committed. That way the words and numbers on GitHub always match the data next to them.

If it fails after you change the data or the script, run `python findings/build.py` and commit the result.

## Contributing and security

Ideas and fixes are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Changes are
listed in the [CHANGELOG](CHANGELOG.md).

## Licence

[MIT](LICENSE). Price data comes from Yahoo Finance and is for personal and research use.

---

Created by **Shaz Moghaddam** · London
<br>
[Website](https://shazmoghaddam.github.io/) · [LinkedIn](https://www.linkedin.com/in/shazmoghaddam/)
