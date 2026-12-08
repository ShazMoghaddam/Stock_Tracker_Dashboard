<!-- This file is written by findings/build.py. Edit that script, not this file. -->

# Four stocks, 4.9 years: the report

**JPMorgan Chase came out on top.** Here's what happened to Apple, Amazon, Alphabet and JPMorgan Chase from
3 Jan 2022 to 8 Dec 2026: how much they made, how far they fell, how much they swung, and whether a simple
trading rule could have done better than holding on.

> Prices are adjusted for splits and dividends. This is a look back at real data, not financial advice, and past
> returns don't predict future ones.

## Contents

1. [The headline numbers](#1-the-headline-numbers)
2. [What $1,000 became](#2-what-1000-became)
3. [Year by year](#3-year-by-year)
4. [The falls, and the climb back](#4-the-falls-and-the-climb-back)
5. [Risk and reward](#5-risk-and-reward)
6. [Day to day](#6-day-to-day)
7. [Do they move together?](#7-do-they-move-together)
8. [Does the moving-average strategy work?](#8-does-the-moving-average-strategy-work)
9. [Trading volume](#9-trading-volume)
10. [How this was worked out](#10-how-this-was-worked-out)

## 1. The headline numbers

| Company | Ticker | Business | First close | Last close | Total return | A year, on average | Swings a year |
|---|---|---|---:|---:|---:|---:|---:|
| JPMorgan Chase | JPM | Banking | $142.83 | $311.53 | 118% | 17.1% | 25% |
| Apple | AAPL | Technology | $177.65 | $354.05 | 99% | 15.0% | 28% |
| Alphabet | GOOGL | Search and advertising | $143.51 | $284.55 | 98% | 14.9% | 33% |
| Amazon | AMZN | Retail and cloud | $170.40 | $259.43 | 52% | 8.9% | 37% |

"A year, on average" is the compound annual growth rate: the steady yearly return that would have got from the
first price to the last. "Swings a year" is annualised volatility, the usual measure of how bumpy a stock is.

## 2. What $1,000 became

Put $1,000 into each stock at the close on 3 Jan 2022, and by 8 Dec 2026 you had JPMorgan Chase $2,181, Apple $1,993, Alphabet $1,983, Amazon $1,522.

![Growth of $1,000 in each stock, weekly](../charts/growth-of-1000.svg)

JPMorgan Chase returned 118% and Amazon 52%. Every one of them dipped below its starting $1,000 at some point. Amazon sank furthest, to $480 on 28 Dec 2022. The timing mattered: these four were bought just before a year in which all of them fell.

![Total return for each stock](../charts/total-return.svg)

## 3. Year by year

![Return for each stock in each calendar year](../charts/returns-by-year.svg)

In 2022 every one of the four fell. In 2023, 2024 and 2025 every one of them rose. The best single year belonged to Amazon in 2023 (+81%), and the
worst to Amazon in 2022 (−51%). The last column is the year so far, not a full year.

## 4. The falls, and the climb back

A drawdown is how far a stock sits below its highest price so far. It's the number that tells you how painful
holding on would have felt.

![How far each stock was below its high, weekly](../charts/drawdowns.svg)

| Company | Biggest fall | From the high on | To the low on | Back to that high on | Now |
|---|---:|---|---|---|---|
| Amazon | 52% | 3 Jan 2022 | 28 Dec 2022 | 2 Feb 2024 | 9% below |
| Alphabet | 44% | 2 Feb 2022 | 3 Nov 2022 | 24 Jan 2024 | 29% below |
| JPMorgan Chase | 38% | 12 Jan 2022 | 11 Oct 2022 | 12 Dec 2023 | 14% below |
| Apple | 33% | 26 Dec 2024 | 8 Apr 2025 | 20 Oct 2025 | 1% below |

Amazon fell furthest, losing 52% between 3 Jan 2022 and
28 Dec 2022.

## 5. Risk and reward

![Volatility against annual return for each stock](../charts/risk-and-reward.svg)

Amazon was the bumpiest ride at 37% a year, and JPMorgan Chase the smoothest at
25%. Dividing the yearly return by the swings gives a rough "reward for each unit of risk":
JPMorgan Chase scored best on that (0.70), and
Amazon worst (0.24).

## 6. Day to day

![Spread of daily moves for each stock](../charts/daily-moves.svg)

Most days are quiet. Each box holds the middle half of a stock's days, and none of them reaches more than
1.3% either side of its middle. The dots beyond the whiskers are the unusual days.

| Company | Best day | Worst day |
|---|---|---|
| Apple | +15.3% on 9 Apr 2025 | −9.2% on 3 Apr 2025 |
| Amazon | +15.3% on 31 Jul 2026 | −14.0% on 29 Apr 2022 |
| Alphabet | +10.2% on 26 Apr 2024 | −12.6% on 29 Oct 2026 |
| JPMorgan Chase | +11.5% on 6 Nov 2024 | −7.5% on 4 Apr 2025 |

![Spread of Amazon's daily moves](../charts/daily-moves-spread.svg)

![Share of days each stock closed higher](../charts/up-days.svg)

Even JPMorgan Chase, the best performer, closed higher on only 54.4% of days. Gains come from the up days
being a little more common, and sometimes much bigger, than the down days.

## 7. Do they move together?

![Correlation of daily moves between the stocks](../charts/correlation.svg)

The closest pair was Alphabet and Amazon (0.62). The loosest was JPMorgan Chase and Alphabet
(0.32). Stocks that move less in step spread risk better when held together.

## 8. Does the moving-average strategy work?

The notebook's rule: hold the stock while its 20-day average price is above its 50-day average, and sell when
it drops below. Trades happen the day after a signal, with no costs or tax.

![Price, moving averages and crossover signals over the last year](../charts/crossover-signals.svg)

![Crossover strategy against buy and hold for each stock](../charts/strategy-vs-hold.svg)

| Company | Buy and hold | Crossover | Trades | Days holding the stock |
|---|---:|---:|---:|---:|
| Apple | 134% | 30% | 31 | 60% |
| Amazon | 76% | −1% | 25 | 63% |
| Alphabet | 123% | 65% | 28 | 61% |
| JPMorgan Chase | 165% | 42% | 26 | 66% |

The crossover didn't beat holding for any of the four stocks.
Crossovers react late by design: they buy after a rise has started and sell after a fall has begun, so in choppy
markets they often buy high and sell low. Real trading costs would make the crossover look worse still.

## 9. Trading volume

![Monthly trading volume and price](../charts/volume.svg)

Amazon had the biggest spike in trading. In May 2022 an average of
108 million shares changed hands a day, against a typical 48 million, and the price
ended the month down 3%.

## 10. How this was worked out

- **Data:** daily prices from Yahoo Finance, downloaded by [`data/fetch.py`](../data/fetch.py) and adjusted for splits
  and dividends.
- **Returns** compare closing prices. Yearly figures run from the last close of one year to the last close of the next.
- **Volatility** is the standard deviation of daily returns times the square root of 252.
- **Charts** are drawn with [bezel-charts](https://pypi.org/project/bezel-charts/). Long charts use Friday closes to
  stay light.
- **Rebuild** everything with `python data/fetch.py` then `python findings/build.py`.

---

*Built from data up to 8 Dec 2026.*
