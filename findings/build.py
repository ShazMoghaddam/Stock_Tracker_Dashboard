"""Draw every chart and write the stock report from the price files in data/.

Run from the repository root (after data/fetch.py if you want the latest prices):

    python findings/build.py

Charts go into charts/ as SVG files, made with bezel-charts (https://pypi.org/project/bezel-charts/).
The report is written to findings/README.md, and the headline tiles and key findings in the main README
are rewritten between their marker comments. Every number and every comparison in the text is worked out
from the data, so the report stays true when new prices come in.

Prices are adjusted for splits and dividends, so a change in Close is what a shareholder actually got.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

import bezel_charts as bc

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CHARTS = ROOT / "charts"
REPORT = ROOT / "findings" / "README.md"
README = ROOT / "README.md"

THEME = {"theme": "light"}
WIDE = 760
TRADING_DAYS = 252           # trading days in a year, used to annualise
STAKE = 1000                 # the "$1,000 on day one" example
FAST, SLOW = 20, 50          # moving-average windows, the same as the notebook

# Things that moved markets, shown as notes on the long charts when they fall inside the data.
EVENTS = {
    "2022-03-16": "First US rate rise",
    "2022-11-30": "ChatGPT launches",
    "2023-03-10": "Silicon Valley Bank fails",
    "2025-04-02": "US tariffs announced",
}


# Loading -------------------------------------------------------------------------------------

def load() -> dict:
    info = json.loads((DATA / "tickers.json").read_text(encoding="utf-8"))
    frames = {t: pd.read_csv(DATA / f"{t}.csv", parse_dates=["Date"]).set_index("Date").sort_index() for t in info}
    close = pd.concat({t: f["Close"] for t, f in frames.items()}, axis=1).dropna()
    volume = pd.concat({t: f["Volume"] for t, f in frames.items()}, axis=1).loc[close.index]
    return {"info": info, "close": close, "volume": volume, "returns": close.pct_change().dropna()}


# Words for numbers and dates ---------------------------------------------------------------

def day(ts) -> str:
    """Timestamp -> '6 Jun 2025'."""
    ts = pd.Timestamp(ts)
    return f"{ts.day} {ts.strftime('%b %Y')}"


def pct(x: float, decimals: int = 0, sign: bool = False) -> str:
    if round(x, decimals) == 0:
        x = 0.0  # never "-0%"
    s = f"{x:+.{decimals}f}%" if sign else f"{x:.{decimals}f}%"
    return s.replace("-", "−")


def and_list(items) -> str:
    """['a', 'b', 'c'] -> 'a, b and c'."""
    items = [str(i) for i in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def change(x: float, decimals: int = 0) -> str:
    """A % change in words: 34.2 -> 'up 34%', -12 -> 'down 12%'."""
    if round(x, decimals) == 0:
        return "flat"
    return f"{'up' if x > 0 else 'down'} {abs(x):.{decimals}f}%"


def usd(x: float, decimals: int = 0) -> str:
    return f"${x:,.{decimals}f}"


def name(d: dict, t: str) -> str:
    return d["info"][t]["name"]


def colours(d: dict, tickers) -> list[str]:
    return [d["info"][t]["colour"] for t in tickers]


def axis(labels: list[str]) -> list[str]:
    """Labels for a long line chart. The first is left blank so it can't run into the next one."""
    return [""] + labels[1:]


def event_notes(labels: list[str], dates: pd.DatetimeIndex) -> dict:
    """Pin each event to the first point on or after its date, if it falls inside the chart."""
    notes = {}
    for when, text in EVENTS.items():
        at = dates.searchsorted(pd.Timestamp(when))
        if 0 < at < len(dates):
            notes[labels[at]] = text
    return notes


def save(chart: bc.Chart, slug: str) -> str:
    CHARTS.mkdir(exist_ok=True)
    chart.save(CHARTS / f"{slug}.svg", spec=True)
    return f"../charts/{slug}.svg"


def img(path: str, alt: str) -> str:
    return f"![{alt}]({path})"


def weekly(s: pd.DataFrame | pd.Series):
    """Friday closes, so a three-year line has about 180 points instead of 900."""
    return s.resample("W-FRI").last().dropna(how="all")


# 1. Headline tiles ---------------------------------------------------------------------------

def tiles(d: dict) -> dict:
    w = weekly(d["close"])
    labels = [day(x) for x in w.index]
    out = {}
    for t in d["close"]:
        out[t] = save(bc.spark(w[t].round(2).tolist(), labels=labels, heading=f"{name(d, t)} ({t})", prefix="$",
                               decimals=2, color=d["info"][t]["colour"], **THEME), f"tile-{t.lower()}")
    return out


# 2. $1,000 on day one ------------------------------------------------------------------------

def growth(d: dict) -> dict:
    c = d["close"]
    grown = c / c.iloc[0] * STAKE
    w = weekly(grown).round(0)
    labels = [day(x) for x in w.index]
    series = {name(d, t): w[t].tolist() for t in c}
    line = bc.line(series, labels=axis(labels), heading=f"What {usd(STAKE)} put into each stock on {day(c.index[0])} became",
                   prefix="$", decimals=0, goal=STAKE, goal_label="Starting stake:", notes=event_notes(labels, w.index),
                   color=colours(d, c), fill="none", width=WIDE, height=300, **THEME)
    total = (c.iloc[-1] / c.iloc[0] - 1) * 100
    order = total.sort_values(ascending=False)
    bars = bc.bars(pd.Series({name(d, t): round(v, 1) for t, v in order.items()}), horizontal=True, suffix="%", decimals=0,
                   show_values=True, heading=f"Total return, {day(c.index[0])} to {day(c.index[-1])}",
                   color=colours(d, order.index), width=WIDE, **THEME)
    years = (c.index[-1] - c.index[0]).days / 365.25
    cagr = ((c.iloc[-1] / c.iloc[0]) ** (1 / years) - 1) * 100
    return {"line": save(line, "growth-of-1000"), "bars": save(bars, "total-return"), "total": total, "order": order,
            "final": grown.iloc[-1], "cagr": cagr, "years": years, "below": [t for t in c if grown[t].min() < STAKE],
            "low": grown.min(), "low_day": grown.idxmin()}


# 3. Year by year -----------------------------------------------------------------------------

def by_year(d: dict) -> dict:
    c = d["close"]
    ends = c.groupby(c.index.year).tail(1)
    starts = pd.concat([c.iloc[[0]], ends.iloc[:-1]])
    ret = pd.DataFrame((ends.values / starts.values - 1) * 100, index=ends.index.year, columns=c.columns)
    last_year = int(c.index[-1].year)
    partial = c.index[-1] < pd.Timestamp(f"{last_year}-12-24")
    cols = [str(y) if not (y == last_year and partial) else f"{y} so far" for y in ret.index]
    first_label = "2022 from 3 Jan" if c.index[0] > pd.Timestamp(f"{c.index[0].year}-01-03") else str(c.index[0].year)
    cols[0] = cols[0] if cols[0] != str(c.index[0].year) else first_label
    grid = pd.DataFrame(ret.T.values.round(1), index=[name(d, t) for t in c], columns=cols)
    chart = bc.matrix(grid, heading="Return in each calendar year", suffix="%", decimals=0, show_values=True,
                      width=WIDE, **THEME)
    flat = ret.stack()
    best, worst = flat.idxmax(), flat.idxmin()
    down_all = [y for y in ret.index if (ret.loc[y] < 0).all()]
    up_all = [y for y in ret.index if (ret.loc[y] > 0).all()]
    return {"chart": save(chart, "returns-by-year"), "ret": ret, "best": (best, float(flat.max())),
            "worst": (worst, float(flat.min())), "down_all": down_all, "up_all": up_all, "partial": partial}


# 4. The falls ----------------------------------------------------------------------------------

def drawdowns(d: dict) -> dict:
    c = d["close"]
    dd = (c / c.cummax() - 1) * 100
    wdd = weekly(dd)
    labels = [day(x) for x in wdd.index]
    line = bc.line({name(d, t): wdd[t].round(1).tolist() for t in c}, labels=axis(labels),
                   heading="How far each stock was below its highest price so far", suffix="%", decimals=0,
                   notes=event_notes(labels, wdd.index), color=colours(d, c), fill="none", width=WIDE, height=280, **THEME)
    out = {}
    for t in c:
        low = dd[t].idxmin()
        peak_price = c[t].loc[:low].max()
        peak = c[t].loc[:low].idxmax()
        back = c[t].loc[low:]
        rec = back[back >= peak_price]
        out[t] = {"depth": float(dd[t].min()), "low": low, "peak": peak,
                  "recovered": rec.index[0] if len(rec) else None}
    now_below = dd.iloc[-1]
    return {"chart": save(line, "drawdowns"), "stats": out, "now": now_below}


# 5. Risk and reward ------------------------------------------------------------------------

def risk(d: dict, g: dict) -> dict:
    r = d["returns"]
    vol = r.std() * math.sqrt(TRADING_DAYS) * 100
    df = pd.DataFrame({"Swings in price, % a year (volatility)": vol.round(1),
                       "Return, % a year": g["cagr"].round(1),
                       "stock": [name(d, t) for t in r]})
    scatter = bc.scatter(df, x="Swings in price, % a year (volatility)", y="Return, % a year", by="stock", label="stock",
                         heading="Risk and reward: how much each stock swung against what it returned",
                         color=colours(d, r), width=WIDE, height=320, **THEME)
    daily = {name(d, t): (r[t] * 100).round(2).tolist() for t in r}
    box = bc.boxplot(daily, heading="Daily price moves, %", suffix="%", decimals=0, mark="mean",
                     color=colours(d, r), width=WIDE, height=280, **THEME)
    wild = vol.idxmax()
    hist = bc.histogram((r[wild] * 100).round(2).tolist(), bin_width=1, mark="mean,median",
                        heading=f"How {name(d, wild)}'s daily moves were spread out, number of days", suffix="%",
                        color=d["info"][wild]["colour"], width=WIDE, height=260, **THEME)
    up = (r > 0).mean() * 100
    bullet = bc.bullet({name(d, t): round(float(up[t]), 1) for t in r}, target=50, zones=[48, 52], max=60, suffix="%",
                       decimals=1, zone_labels=["More down days", "About even", "More up days"],
                       heading="Share of trading days that closed higher", width=WIDE, **THEME)
    biggest = pd.DataFrame({"up": r.max() * 100, "up_day": r.idxmax(), "down": r.min() * 100, "down_day": r.idxmin()})
    sharpe = g["cagr"] / vol
    return {"scatter": save(scatter, "risk-and-reward"), "box": save(box, "daily-moves"),
            "hist": save(hist, "daily-moves-spread"), "bullet": save(bullet, "up-days"), "vol": vol, "wild": wild,
            "up": up, "biggest": biggest, "per_risk": sharpe}


# 6. Moving together ------------------------------------------------------------------------

def together(d: dict) -> dict:
    corr = d["returns"].corr()
    named = corr.rename(index=lambda t: name(d, t), columns=lambda t: name(d, t)).round(2)
    chart = bc.matrix(named, min=0, max=1, decimals=2, show_values=True,
                      heading="How closely daily moves line up (1 = always move together, 0 = no link)",
                      width=WIDE, **THEME)
    pairs = corr.where(~pd.DataFrame(
        [[i <= j for j in range(len(corr))] for i in range(len(corr))], index=corr.index, columns=corr.columns)).stack()
    return {"chart": save(chart, "correlation"), "closest": (pairs.idxmax(), float(pairs.max())),
            "loosest": (pairs.idxmin(), float(pairs.min())), "corr": corr}


# 7. The moving-average strategy ------------------------------------------------------------

def strategy(d: dict) -> dict:
    c = d["close"]
    rows, trades = {}, {}
    for t in c:
        fast, slow = c[t].rolling(FAST).mean(), c[t].rolling(SLOW).mean()
        held = (fast > slow).astype(int)
        held[slow.isna()] = 0
        # Act on the next day's close: a signal seen at today's close can't earn today's move.
        daily = c[t].pct_change().fillna(0) * held.shift(1).fillna(0)
        start = slow.first_valid_index()
        hold = (c[t].iloc[-1] / c[t].loc[start] - 1) * 100
        strat = ((1 + daily.loc[start:]).prod() - 1) * 100
        rows[t] = {"hold": hold, "strategy": strat, "trades": int(held.loc[start:].diff().abs().sum()),
                   "days_in": float(held.loc[start:].mean() * 100), "start": start}
        trades[t] = held
    res = pd.DataFrame(rows).T
    labels = [name(d, t) for t in res.index]
    bars = bc.bars({"Buy and hold": res["hold"].astype(float).round(1).tolist(),
                    f"{FAST}/{SLOW}-day crossover": res["strategy"].astype(float).round(1).tolist()},
                   labels=labels, suffix="%", decimals=1, show_values=True, color=["#9AA3AE", "#1F2937"],
                   heading=f"Return from {day(res['start'].iloc[0])}: holding the stock against following the crossover",
                   width=WIDE, height=300, **THEME)

    # A close-up of the stock the notebook studies, over its last year, with every signal marked.
    t = "AAPL" if "AAPL" in c else c.columns[0]
    last = c[t].iloc[-TRADING_DAYS:]
    fast, slow = c[t].rolling(FAST).mean().loc[last.index], c[t].rolling(SLOW).mean().loc[last.index]
    held = trades[t].loc[last.index]
    flips = held.diff().fillna(0)
    labels_d = [day(x) for x in last.index]
    notes = {labels_d[i]: ("Buy" if flips.iloc[i] > 0 else "Sell") for i in range(1, len(flips)) if flips.iloc[i] != 0}
    line = bc.line({f"{name(d, t)} close": last.round(2).tolist(), f"{FAST}-day average": fast.round(2).tolist(),
                    f"{SLOW}-day average": slow.round(2).tolist()},
                   labels=axis(labels_d), prefix="$", decimals=0, notes=notes,
                   color=[d["info"][t]["colour"], "#1F2937", "#9AA3AE"], dash=["solid", "solid", "dash"],
                   heading=f"{name(d, t)} over the last year, with the crossover's buy and sell signals",
                   width=WIDE, height=300, **THEME)
    return {"bars": save(bars, "strategy-vs-hold"), "line": save(line, "crossover-signals"), "res": res, "focus": t,
            "signals": len(notes)}


# 8. Trading volume ---------------------------------------------------------------------------

def volume(d: dict) -> dict:
    v, c = d["volume"], d["close"]
    monthly_v = v.resample("ME").mean() / 1e6
    spike = (monthly_v.max() / monthly_v.median()).idxmax()
    mv = monthly_v[spike]
    mc = c[spike].resample("ME").last()
    labels = [x.strftime("%b %Y") for x in mv.index]
    frame = pd.DataFrame({"month": axis(labels), "Shares traded a day, millions": mv.round(1).values,
                          "Price at month end": mc.round(2).values})
    combo = bc.combo(frame, x="month", bars="Shares traded a day, millions", line="Price at month end", suffix="m",
                     decimals=0, line_prefix="$", line_decimals=0,
                     heading=f"{name(d, spike)}: average shares traded a day each month, and the price",
                     color=["#C9CED6", d["info"][spike]["colour"]], width=WIDE, height=280, **THEME)
    busiest = mv.idxmax()
    return {"chart": save(combo, "volume"), "stock": spike, "busiest": busiest, "busiest_v": float(mv.max()),
            "median_v": float(mv.median()), "move": float((mc.loc[busiest] / mc.shift(1).loc[busiest] - 1) * 100)}


# Writing -------------------------------------------------------------------------------------

def write(d: dict) -> tuple[str, dict]:
    c = d["close"]
    first, last = c.index[0], c.index[-1]
    tl = tiles(d)
    g = growth(d)
    y = by_year(d)
    dd = drawdowns(d)
    rk = risk(d, g)
    tg = together(d)
    st = strategy(d)
    vo = volume(d)

    win, lose = g["order"].index[0], g["order"].index[-1]
    calm, wild = rk["vol"].idxmin(), rk["vol"].idxmax()
    best_ratio = rk["per_risk"].idxmax()
    deepest = min(dd["stats"], key=lambda t: dd["stats"][t]["depth"])
    beat = [t for t in st["res"].index if st["res"].loc[t, "strategy"] > st["res"].loc[t, "hold"]]

    def finals():
        return ", ".join(f"{name(d, t)} {usd(g['final'][t])}" for t in g["order"].index)

    # The README's tiles and key findings ---------------------------------------------------
    tiles_md = "<p align=\"center\">\n" + "\n".join(
        f'  <img src="{p.replace("../", "")}" width="360" alt="{name(d, t)} share price, weekly, {day(first)} to {day(last)}">'
        for t, p in tl.items()) + "\n</p>"

    win_risk = ("and it was also the calmest of the four" if win == calm else
                "while swinging less than the others" if rk["vol"][win] < rk["vol"].median() else
                "but it took a bumpy ride to get there")
    key = [
        f"### {name(d, win)} turned {usd(STAKE)} into {usd(g['final'][win])}\n\n"
        f"From {day(first)} to {day(last)}, {name(d, win)} returned {pct(g['total'][win])}, {win_risk}. "
        f"The same {usd(STAKE)} in each stock ended up as {finals()}.\n\n{img(g['line'].replace('../', ''), 'Growth of $1,000 in each stock')}",
        (f"### Every stock fell hard: {name(d, deepest)} lost {pct(-dd['stats'][deepest]['depth'])} at its worst\n\n"
         if all(v["depth"] <= -25 for v in dd["stats"].values()) else
         f"### {name(d, deepest)} lost {pct(-dd['stats'][deepest]['depth'])} at its worst\n\n")
        + f"The biggest drop from a high was {name(d, deepest)}'s, bottoming out on {day(dd['stats'][deepest]['low'])}. "
        + (f"All four ended {and_list(y['down_all'])} lower." if y["down_all"] else "")
        + f"\n\n{img(dd['chart'].replace('../', ''), 'How far each stock fell from its high')}",
        f"### More risk didn't mean more reward\n\n"
        f"{name(d, wild)} swung the most ({pct(rk['vol'][wild])} a year) and {name(d, calm)} the least ({pct(rk['vol'][calm])}). "
        f"For each unit of risk taken, {name(d, best_ratio)} paid back the most.\n\n"
        f"{img(rk['scatter'].replace('../', ''), 'Risk against reward for each stock')}"
        if rk["vol"][win] <= rk["vol"].median() else
        f"### The swings came with the gains\n\n"
        f"{name(d, wild)} swung the most ({pct(rk['vol'][wild])} a year) and {name(d, calm)} the least ({pct(rk['vol'][calm])}). "
        f"For each unit of risk taken, {name(d, best_ratio)} paid back the most.\n\n"
        f"{img(rk['scatter'].replace('../', ''), 'Risk against reward for each stock')}",
        ("### The moving-average strategy never beat holding on\n\n" if not beat else
         f"### The moving-average strategy beat holding in {len(beat)} of {len(c.columns)} stocks\n\n")
        + f"Buying when the {FAST}-day average rose above the {SLOW}-day average, and selling when it fell back, "
        + ("never beat simply holding the stock." if not beat else
           f"only did better for {and_list(name(d, t) for t in beat)}." if len(beat) < len(c.columns) else
           "did better every time.")
        + f"\n\n{img(st['bars'].replace('../', ''), 'Crossover strategy against buy and hold')}",
    ]
    key_md = "\n\n".join(key)

    # The full report -----------------------------------------------------------------------
    S = dd["stats"]
    down_line = (f"In {and_list(y['down_all'])} every one of the four fell. " if y["down_all"] else "")
    up_line = (f"In {and_list(y['up_all'])} every one of them rose. " if y["up_all"] else "")
    n = len(c.columns)
    below = g["below"]
    if len(below) == n:
        dip = (f"Every one of them dipped below its starting {usd(STAKE)} at some point. "
               f"{name(d, g['low'].idxmin())} sank furthest, to {usd(g['low'].min())} on {day(g['low_day'][g['low'].idxmin()])}.")
    elif below:
        dip = f"{and_list(name(d, t) for t in below)} dipped below the starting {usd(STAKE)} at some point."
    else:
        dip = f"None of them ever fell below the starting {usd(STAKE)}."
    first_year = int(first.year)
    start_note = (" The timing mattered: these four were bought just before a year in which all of them fell."
                  if first_year in y["down_all"] else "")
    iqr = max(float((d["returns"][t].quantile(.75) - d["returns"][t].quantile(.25)) * 100) for t in c) / 2
    up_win = rk["up"][win]
    bt, wt = y["best"], y["worst"]
    rec_lines = "\n".join(
        f"| {name(d, t)} | {pct(-S[t]['depth'])} | {day(S[t]['peak'])} | {day(S[t]['low'])} | "
        f"{day(S[t]['recovered']) if S[t]['recovered'] is not None else 'Not yet'} | "
        f"{'At a new high' if dd['now'][t] > -0.5 else pct(-dd['now'][t]) + ' below'} |"
        for t in sorted(S, key=lambda t: S[t]["depth"]))
    big = rk["biggest"]
    big_lines = "\n".join(
        f"| {name(d, t)} | {pct(big.loc[t, 'up'], 1, True)} on {day(big.loc[t, 'up_day'])} | "
        f"{pct(big.loc[t, 'down'], 1, True)} on {day(big.loc[t, 'down_day'])} |" for t in c)
    (a1, b1), cmax = tg["closest"]
    (a2, b2), cmin = tg["loosest"]
    res = st["res"]
    strat_lines = "\n".join(
        f"| {name(d, t)} | {pct(res.loc[t, 'hold'])} | {pct(res.loc[t, 'strategy'])} | {int(res.loc[t, 'trades'])} | "
        f"{pct(res.loc[t, 'days_in'])} |" for t in res.index)
    stats_lines = "\n".join(
        f"| {name(d, t)} | {t} | {d['info'][t]['sector']} | {usd(c[t].iloc[0], 2)} | {usd(c[t].iloc[-1], 2)} | "
        f"{pct(g['total'][t])} | {pct(g['cagr'][t], 1)} | {pct(rk['vol'][t])} |" for t in g["order"].index)

    report = f"""<!-- This file is written by findings/build.py. Edit that script, not this file. -->

# Four stocks, {g['years']:.1f} years: the report

**{name(d, win)} came out on top.** Here's what happened to Apple, Amazon, Alphabet and JPMorgan Chase from
{day(first)} to {day(last)}: how much they made, how far they fell, how much they swung, and whether a simple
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
{stats_lines}

"A year, on average" is the compound annual growth rate: the steady yearly return that would have got from the
first price to the last. "Swings a year" is annualised volatility, the usual measure of how bumpy a stock is.

## 2. What $1,000 became

Put {usd(STAKE)} into each stock at the close on {day(first)}, and by {day(last)} you had {finals()}.

{img(g['line'], 'Growth of $1,000 in each stock, weekly')}

{name(d, win)} returned {pct(g['total'][win])} and {name(d, lose)} {pct(g['total'][lose])}. {dip}{start_note}

{img(g['bars'], 'Total return for each stock')}

## 3. Year by year

{img(y['chart'], 'Return for each stock in each calendar year')}

{down_line}{up_line}The best single year belonged to {name(d, bt[0][1])} in {bt[0][0]} ({pct(bt[1], 0, True)}), and the
worst to {name(d, wt[0][1])} in {wt[0][0]} ({pct(wt[1], 0, True)}).{' The last column is the year so far, not a full year.' if y['partial'] else ''}

## 4. The falls, and the climb back

A drawdown is how far a stock sits below its highest price so far. It's the number that tells you how painful
holding on would have felt.

{img(dd['chart'], 'How far each stock was below its high, weekly')}

| Company | Biggest fall | From the high on | To the low on | Back to that high on | Now |
|---|---:|---|---|---|---|
{rec_lines}

{name(d, deepest)} fell furthest, losing {pct(-S[deepest]['depth'])} between {day(S[deepest]['peak'])} and
{day(S[deepest]['low'])}.

## 5. Risk and reward

{img(rk['scatter'], 'Volatility against annual return for each stock')}

{name(d, wild)} was the bumpiest ride at {pct(rk['vol'][wild])} a year, and {name(d, calm)} the smoothest at
{pct(rk['vol'][calm])}. Dividing the yearly return by the swings gives a rough "reward for each unit of risk":
{name(d, best_ratio)} scored best on that ({rk['per_risk'][best_ratio]:.2f}), and
{name(d, rk['per_risk'].idxmin())} worst ({rk['per_risk'].min():.2f}).

## 6. Day to day

{img(rk['box'], 'Spread of daily moves for each stock')}

Most days are quiet. Each box holds the middle half of a stock's days, and none of them reaches more than
{pct(iqr, 1)} either side of its middle. The dots beyond the whiskers are the unusual days.

| Company | Best day | Worst day |
|---|---|---|
{big_lines}

{img(rk['hist'], f"Spread of {name(d, wild)}'s daily moves")}

{img(rk['bullet'], 'Share of days each stock closed higher')}

Even {name(d, win)}, the best performer, closed higher on only {pct(up_win, 1)} of days. Gains come from the up days
being a little more common, and sometimes much bigger, than the down days.

## 7. Do they move together?

{img(tg['chart'], 'Correlation of daily moves between the stocks')}

The closest pair was {name(d, a1)} and {name(d, b1)} ({cmax:.2f}). The loosest was {name(d, a2)} and {name(d, b2)}
({cmin:.2f}). Stocks that move less in step spread risk better when held together.

## 8. Does the moving-average strategy work?

The notebook's rule: hold the stock while its {FAST}-day average price is above its {SLOW}-day average, and sell when
it drops below. Trades happen the day after a signal, with no costs or tax.

{img(st['line'], 'Price, moving averages and crossover signals over the last year')}

{img(st['bars'], 'Crossover strategy against buy and hold for each stock')}

| Company | Buy and hold | Crossover | Trades | Days holding the stock |
|---|---:|---:|---:|---:|
{strat_lines}

{("The crossover didn't beat holding for any of the " + {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}.get(n, str(n)) + " stocks.") if not beat else ("The crossover beat holding for " + and_list(name(d, t) for t in beat) + ".")}
Crossovers react late by design: they buy after a rise has started and sell after a fall has begun, so in choppy
markets they often buy high and sell low. Real trading costs would make the crossover look worse still.

## 9. Trading volume

{img(vo['chart'], 'Monthly trading volume and price')}

{name(d, vo['stock'])} had the biggest spike in trading. In {vo['busiest'].strftime('%B %Y')} an average of
{vo['busiest_v']:.0f} million shares changed hands a day, against a typical {vo['median_v']:.0f} million, and the price
ended the month {change(vo['move'])}.

## 10. How this was worked out

- **Data:** daily prices from Yahoo Finance, downloaded by [`data/fetch.py`](../data/fetch.py) and adjusted for splits
  and dividends.
- **Returns** compare closing prices. Yearly figures run from the last close of one year to the last close of the next.
- **Volatility** is the standard deviation of daily returns times the square root of {TRADING_DAYS}.
- **Charts** are drawn with [bezel-charts](https://pypi.org/project/bezel-charts/). Long charts use Friday closes to
  stay light.
- **Rebuild** everything with `python data/fetch.py` then `python findings/build.py`.

---

*Built from data up to {day(last)}.*
"""
    return report, {"tiles": tiles_md, "key-findings": key_md, "as-of": f"*Data from {day(first)} to {day(last)}.*"}


def fill(text: str, name: str, block: str) -> str:
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if start not in text or end not in text:
        return text
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}\n{block}\n{end}{tail}"


def main() -> None:
    d = load()
    report, blocks = write(d)
    REPORT.write_text(report, encoding="utf-8")
    if README.exists():
        text = README.read_text(encoding="utf-8")
        for name, block in blocks.items():
            text = fill(text, name, block)
        README.write_text(text, encoding="utf-8")
    print(f"Wrote {REPORT.relative_to(ROOT)} and {len(list(CHARTS.glob('*.svg')))} charts")


if __name__ == "__main__":
    main()
