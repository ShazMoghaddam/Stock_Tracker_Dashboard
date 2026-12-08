# Contributing

Thanks for taking an interest. Ideas, fixes and new analysis are all welcome.

## Reporting a bug

Open an issue with what you ran, what you expected and what happened. If a number in the report looks wrong, say which section and why.

## Making a change

1. Fork the repo and create a branch from `main`.
2. Set up:
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Make your change:
   - **New analysis or charts:** add a function in `findings/build.py` that returns its chart paths and numbers, and write its section in `write()`. Every sentence should come from the data, so it stays true when prices change.
   - **Different stocks:** edit `data/tickers.json`, then run `python data/fetch.py`.
4. Rebuild and commit the output:
   ```bash
   python findings/build.py
   ```
   CI rebuilds the report from the committed prices and fails if it doesn't match, so always commit `findings/README.md`, `README.md` and `charts/` together with your change.
5. Add a line under a new `Unreleased` heading in [CHANGELOG.md](CHANGELOG.md).
6. Open a pull request that explains what changed and why.

## Style

- Plain English in the report: short sentences, no jargon without a one-line explanation.
- Charts use the colours in `data/tickers.json`, so each stock looks the same everywhere.
- Nothing in the report should read as advice to buy or sell.

By contributing, you agree your work is released under the [MIT licence](LICENSE).
