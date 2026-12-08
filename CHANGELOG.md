# Changelog

All notable changes to Stock Tracker Dashboard are listed here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [2.0.0] - 2026-12-08

The notebook project becomes a full report that rebuilds itself from the data.

### Added
- **The report** ([`findings/README.md`](findings/README.md)): nine sections on returns, year-by-year results, drawdowns and recovery, risk against reward, daily moves, correlation, the crossover strategy for every stock, and trading volume. Every number and every comparison in the text is worked out from the data.
- **16 charts** drawn with [bezel-charts](https://pypi.org/project/bezel-charts/): price tiles, lines, bars, a year-by-year matrix, a scatter, box plots, a histogram, a bullet chart, a correlation matrix and a bars-plus-line combo.
- `findings/build.py`, which draws the charts, writes the report and fills the tiles and key findings in the main README.
- `data/fetch.py` to download prices up to today, and `data/tickers.json` so the stocks can be changed in one place.
- README rewrite, banner and social preview; CHANGELOG, SECURITY, CONTRIBUTING, Dependabot, `requirements.txt` and `.gitignore`.
- `Check` workflow: rebuilds the report from the committed prices and fails if it differs from what was committed.

### Fixed
- **The crossover signals never fired.** The notebook set the signal to 1 when the 20-day average was above the 50-day average and also when it was below, so the signal never changed and no buy or sell dates were found. Holding is now 1 and not holding 0, and trades happen the day after a signal.

### Changed
- The notebook is rewritten: it loads all four stocks from `data/`, draws its charts with bezel-charts, and finishes by comparing the strategy with buy and hold. Its result matches the report.
- Price files moved from the repo root to `data/` and renamed from `AAPL_hist.csv` to `AAPL.csv`. The notebook moved to `notebook/` and its file name typo (`dashbord`) is fixed.
- Licence line in standard form.

## [1.0.0] - 2025-06-10

### Added
- Jupyter notebook that downloads Apple, Amazon, Alphabet and JPMorgan Chase prices with yfinance, explores and charts them with pandas and matplotlib, and builds a 20/50-day moving-average crossover.

[2.0.0]: https://github.com/ShazMoghaddam/Stock_Tracker_Dashboard/releases/tag/v2.0.0
[1.0.0]: https://github.com/ShazMoghaddam/Stock_Tracker_Dashboard/tree/3d7c594
