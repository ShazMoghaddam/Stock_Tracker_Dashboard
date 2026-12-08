# Security policy

## Supported versions

| Version | Supported |
| --- | --- |
| 2.x | ✅ |
| 1.x | ❌ |

## Reporting a vulnerability

Please don't open a public issue for security problems.

Report privately through GitHub instead: go to the **Security** tab of this repo and choose **Report a vulnerability**. Include what you found and how to reproduce it.

You'll get a reply within 7 days. If the report is confirmed, a fix will follow as soon as practical, and you'll be credited unless you'd rather not be.

## Scope

This project runs on your own machine. `data/fetch.py` calls Yahoo Finance through yfinance, and `findings/build.py` reads only the CSV and JSON files in `data/` and writes SVG and Markdown files in the repo. It uses no accounts, keys or tokens.

The most useful reports are about a dependency with a known vulnerability, or a crafted data file that makes the build write outside the repo or produce SVG that runs script when opened.
