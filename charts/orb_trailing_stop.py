"""Charts for content/cases/orb-trailing-stop/, in English and Croatian.

Most numbers are copied from the study's auto-generated results (the study archive,
research/orb_mnq_2026-12-04/results_auto.md, 2026-12-04): the "Opening range 15 min" table, its
"Net $ per calendar year" table, and the "Check of the 1-min bar model against real ticks" table.

Two charts are computed here, from the study's per-day tick check (tick_check.csv, the 55 rows of
the 5-point trail): the running total over those days, and a bootstrap (Monte Carlo resampling of
the 55 days, 10,000 runs, fixed seed). Their averages match the results file: +0.12 and +10.76.
Each chart is written twice from the same numbers: name.svg / name.csv and name.hr.svg / name.hr.csv.

Run:  python charts/orb_trailing_stop.py      (standard library only)
      Set ORB_TICK_CHECK to the study's tick_check.csv to re-extract tick-days.csv first.
"""
from __future__ import annotations

import csv
import math
import os
import random
from pathlib import Path
from xml.sax.saxutils import escape

from loc import LANGS, num, pct, usd, write_csv, write_svg
from ranges import Row, range_chart, svg_open

OUT = Path(__file__).resolve().parents[1] / "content" / "cases" / "orb-trailing-stop"

TRAILS = [5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 150, 200]
EXACT_FROM = 50  # from here up the bar model matches ticks (error 0.02 pt)

# results_auto.md, tick check (OR 15 min, 55 trades, 2026-08-24 .. 2026-12-02), points per trade
TICK = [0.12, 0.35, 1.10, -2.35, -1.87, -4.31, -6.14, -5.00, -5.30, -14.35, -13.59, -13.90, -34.43]
BAR = [10.76, 8.69, 5.09, 2.17, 0.51, -2.16, -2.03, -4.98, -5.28, -14.33, -13.57, -13.89, -34.41]
ERR = [10.64, 8.34, 3.98, 4.53, 2.39, 2.15, 4.11, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02]
ERR_LOWFIRST = [9.19, 6.70, 2.53, 3.78, 1.69, 1.45, 5.91, 1.50, -0.19, 0.02, 0.02, 0.02, 0.02]
ERR_HIGHFIRST = [9.19, 3.95, -1.80, -3.12, -6.00, -6.24, -7.11, -8.46, -6.41, -0.62, -5.55, 0.02, 0.02]

# results_auto.md, "Opening range 15 min" table, rows T5 .. T200 (1,857 trades each)
USD_TR = [9.09, 5.30, 2.73, 1.88, 1.44, 1.73, 1.82, 3.22, 3.21, 4.97, 6.78, 1.28, -3.52]
T_STAT = [19.39, 8.95, 3.66, 1.93, 1.22, 1.19, 0.96, 1.37, 1.17, 1.43, 1.61, 0.24, -0.57]
SHARPE = [7.14, 3.30, 1.35, 0.71, 0.45, 0.44, 0.36, 0.50, 0.43, 0.53, 0.59, 0.09, -0.21]
MAX_DD = [156, 334, 1162, 1540, 1881, 1674, 1826, 3458, 3123, 5324, 4520, 9418, 12013]

# results_auto.md, "Net $ per calendar year (OR 15 min)", row T5. 2019 starts 2019-09-13, 2026 ends 2026-12-03.
YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
T5_YEAR = [-54, 879, 1314, 2878, 1413, 2003, 3559, 4894]

COST_PTS = 1.00          # $2.00 per round trip, MNQ $2 a point (case file, "What was tested")
BOOT_N, BOOT_SEED = 10_000, 20261209

BOX_LEGEND = {
    "en": "Box: the middle half of the 10,000 runs. Line: 90% of runs (5th to 95th percentile). Light tick: the median.",
    "hr": "Kutija: srednja polovina od 10.000 simulacija. Linija: 90 % simulacija (5. do 95. percentil). "
          "Svijetla crtica: medijan.",
}

T = {
    "en": {
        "legend_wrong": "Under 50 pts: the tick check shows the bars are wrong",
        "legend_ok": "50 pts and over: bars match ticks",
        "trail_x": "Trailing stop distance (points)",
        "be_y": "Points per trade added by the bars",
        "be_title": "How many points per trade 1-minute bars add to each trailing stop",
        "be_desc": "Bar chart. On 55 days checked against real ticks, 1-minute bars overstate a 5-point "
                   "trailing stop by 10.64 points per trade and a 10-point trail by 8.34. From 50 points "
                   "up the error is 0.02 points.",
        "be_tip": "{t} pt trail, 55 trades: bars {b}, ticks {k}, error {e} pts per trade",
        "be_csv": ["trail pts", "trades", "tick truth pts/trade", "1-min bars pts/trade", "error pts/trade",
                   "error if every bar low-first", "error if every bar high-first", "source"],
        "bt_y": "t-statistic, 1-minute backtest",
        "bt_title": "How certain the 1-minute backtest looks, by trailing stop distance",
        "bt_desc": "Bar chart of t-statistics over 1,857 trades, 15-minute opening range. The 5-point trail "
                   "shows t 19.39 and the 10-point trail t 8.95, both in the range where bars are wrong. "
                   "Every trail of 50 points or more stays below t 2.",
        "bt_tip": "{t} pt trail, 1,857 trades: {u} per trade after costs, t {ts}, Sharpe {sh}, max drawdown {dd}",
        "bt_csv": ["trail pts", "trades", "$ per trade after costs", "t", "Sharpe", "max drawdown $", "source"],
        "td_csv": ["day", "date", "real ticks pts", "1-min bars pts", "real ticks running total",
                   "1-min bars running total", "source"],
        "rt_title": "Running total over the 55 days checked against real ticks, 5-point trail",
        "rt_desc": "Line chart. Over the same 55 trades the 1-minute bar model adds up to +591.75 points; "
                   "the real tick sequence adds up to +6.50 points, before costs.",
        "rt_leg_bars": "1-minute bar model", "rt_leg_ticks": "Real ticks, same days, same rule",
        "rt_x": "Trade number ({a} to {b})", "rt_y": "Points, running total, before costs",
        "rt_bars": "1-minute bars", "rt_ticks": "Real ticks",
        "rt_tip": "{name}: {tot} points after {n} trades, {per} per trade", "rt_label": "{tot} pts",
        "mc_series": ["1-minute bars, before costs", "Real ticks, before costs", "Real ticks, after $2.00 costs"],
        "mc_tip": "{name}: average per trade p5 {p5}, median {p50}, p95 {p95} points; above zero in {pos} of runs",
        "mc_x": "Average points per trade over 55 trades, 10,000 resampled runs", "mc_right": "Runs above zero",
        "mc_title": "Monte Carlo of the 55 tick-checked days: bars against real ticks",
        "mc_desc": "Range chart. Resampling the 55 days 10,000 times, the 1-minute bar model is above zero in every "
                   "run. On real ticks the average straddles zero before costs, and after costs it is below zero in "
                   "93.6% of runs.",
        "mc_legend2": "Each run draws 55 of the 55 days at random, with replacement (seed {seed}).",
        "mc_csv": ["series", "average of the 55 days", "p5", "p25", "median", "p75", "p95", "runs above zero", "source"],
        "mc_src": "computed by charts/orb_trailing_stop.py from tick-days.csv: {n} resamples, seed {seed}, "
                  "nearest-rank percentiles",
        "yr_title": "Net dollars per year on 1-minute bars, 5-point trail",
        "yr_desc": "Bar chart. On 1-minute bars the 5-point trail makes money in every full year, from +$879 in "
                   "2020 to +$4,894 in 2026, and loses $54 in the part of 2019 tested. These are the bar model's "
                   "numbers, which the tick check shows to be wrong.",
        "yr_legend": "1 MNQ, after $2.00 costs, 15-minute opening range. 2019 starts on 13 September; "
                     "2026 ends on 3 December.",
        "yr_tip": "{yr}: {lab} on 1-minute bars", "yr_y": "Net $ per year",
        "yr_csv": ["year", "net $ on 1-minute bars", "source"],
    },
    "hr": {
        "legend_wrong": "Ispod 50 bod.: tickovi pokazuju da barovi griješe",
        "legend_ok": "50 bod. i više: barovi se slažu s tickovima",
        "trail_x": "Udaljenost trailing stopa (bodovi)",
        "be_y": "Bodova po tradeu koje dodaju barovi",
        "be_title": "Koliko bodova po tradeu 1-minutni barovi dodaju svakom trailing stopu",
        "be_desc": "Stupčasti graf. Na 55 dana provjerenih stvarnim tickovima 1-minutni barovi precjenjuju trailing "
                   "stop od 5 bodova za 10,64 boda po tradeu, a stop od 10 bodova za 8,34. Od 50 bodova "
                   "naviše greška je 0,02 boda.",
        "be_tip": "Trailing stop {t} bod., 55 tradeova: barovi {b}, tickovi {k}, greška {e} bod. po tradeu",
        "be_csv": ["trailing stop bod.", "tradeovi", "tickovi (stvarno) bod./trade", "1-min barovi bod./trade",
                   "greška bod./trade", "greška ako svaki bar prvo ide na low",
                   "greška ako svaki bar prvo ide na high", "izvor"],
        "bt_y": "t-statistika, 1-minutni backtest",
        "bt_title": "Koliko uvjerljivo izgleda 1-minutni backtest, po udaljenosti trailing stopa",
        "bt_desc": "Stupčasti graf t-statistika kroz 1.857 tradeova, 15-minutni opening range. Trailing stop "
                   "od 5 bodova pokazuje t 19,39, a od 10 bodova t 8,95, oba u području u kojem barovi griješe. "
                   "Svaki stop od 50 bodova ili više ostaje ispod t 2.",
        "bt_tip": "Trailing stop {t} bod., 1.857 tradeova: {u} po tradeu nakon troškova, t {ts}, "
                  "Sharpe {sh}, max drawdown {dd}",
        "bt_csv": ["trailing stop bod.", "tradeovi", "$ po tradeu nakon troškova", "t", "Sharpe",
                   "max drawdown $", "izvor"],
        "td_csv": ["dan", "datum", "stvarni tickovi bod.", "1-min barovi bod.", "stvarni tickovi kumulativno",
                   "1-min barovi kumulativno", "izvor"],
        "rt_title": "Kumulativni zbroj kroz 55 dana provjerenih stvarnim tickovima, trailing stop od 5 bodova",
        "rt_desc": "Linijski graf. Kroz istih 55 tradeova model 1-minutnih barova zbraja +591,75 boda; stvarni "
                   "redoslijed tickova zbraja +6,50 boda, prije troškova.",
        "rt_leg_bars": "Model 1-minutnih barova", "rt_leg_ticks": "Stvarni tickovi, isti dani, isto pravilo",
        "rt_x": "Redni broj tradea ({a} do {b})", "rt_y": "Bodovi, kumulativno, prije troškova",
        "rt_bars": "1-minutni barovi", "rt_ticks": "Stvarni tickovi",
        "rt_tip": "{name}: {tot} boda nakon {n} tradeova, {per} po tradeu", "rt_label": "{tot} bod.",
        "mc_series": ["1-minutni barovi, prije troškova", "Stvarni tickovi, prije troškova",
                      "Stvarni tickovi, nakon troškova od 2,00 $"],
        "mc_tip": "{name}: prosjek po tradeu p5 {p5}, medijan {p50}, p95 {p95} boda; iznad nule u {pos} simulacija",
        "mc_x": "Prosječno bodova po tradeu kroz 55 tradeova, 10.000 simulacija",
        "mc_right": "Simulacije iznad nule",
        "mc_title": "Monte Carlo 55 dana provjerenih tickovima: barovi prema stvarnim tickovima",
        "mc_desc": "Graf raspona. Uz 10.000 bootstrap uzoraka 55 dana model 1-minutnih barova iznad je nule u "
                   "svakoj simulaciji. Na stvarnim tickovima prosjek prije troškova leži s obje strane nule, a nakon "
                   "troškova ispod je nule u 93,6 % simulacija.",
        "mc_legend2": "Svaka simulacija nasumično izvlači 55 od 55 dana, s vraćanjem (seed {seed}).",
        "mc_csv": ["serija", "prosjek 55 dana", "p5", "p25", "medijan", "p75", "p95", "simulacije iznad nule", "izvor"],
        "mc_src": "izračunao charts/orb_trailing_stop.py iz tick-days.csv: {n} bootstrap uzoraka, seed {seed}, "
                  "percentili po najbližem rangu",
        "yr_title": "Neto dolara po godini na 1-minutnim barovima, trailing stop od 5 bodova",
        "yr_desc": "Stupčasti graf. Na 1-minutnim barovima trailing stop od 5 bodova zarađuje u svakoj punoj godini, "
                   "od +879 $ 2020. do +4.894 $ 2026., a gubi 54 $ u testiranom dijelu 2019. To su brojevi modela "
                   "barova, za koje provjera tickovima pokazuje da su pogrešni.",
        "yr_legend": "1 MNQ, nakon troškova od 2,00 $, 15-minutni opening range. 2019. počinje 13. rujna; "
                     "2026. završava 3. prosinca.",
        "yr_tip": "{yr}.: {lab} na 1-minutnim barovima", "yr_y": "Neto $ po godini",
        "yr_csv": ["godina", "neto $ na 1-minutnim barovima", "izvor"],
    },
}


def sg(v: float, lang: str) -> str:
    return num(v, "+.2f", lang)


def cls(trail: int) -> str:
    return "s1" if trail >= EXACT_FROM else "s2"


def legend(x: float, y: float, t: dict) -> list[str]:
    return [
        f'<rect class="s2" x="{x}" y="{y - 6}" width="12" height="12" rx="2"/>',
        f'<text class="legend" x="{x + 20}" y="{y + 5}">{escape(t["legend_wrong"])}</text>',
        f'<rect class="s1" x="{x + 420}" y="{y - 6}" width="12" height="12" rx="2"/>',
        f'<text class="legend" x="{x + 440}" y="{y + 5}">{escape(t["legend_ok"])}</text>',
    ]


def bar(x: float, y0: float, y1: float, bw: float, c: str, tip: str) -> str:
    """A bar from baseline y0 to y1 with a 3px rounded data end."""
    top, base = min(y0, y1), max(y0, y1)
    r = min(3.0, (base - top) / 2, bw / 2)
    if y1 <= y0:  # positive bar, round the top
        d = (f"M{x:.1f},{base:.1f} L{x:.1f},{top + r:.1f} Q{x:.1f},{top:.1f} {x + r:.1f},{top:.1f} "
             f"L{x + bw - r:.1f},{top:.1f} Q{x + bw:.1f},{top:.1f} {x + bw:.1f},{top + r:.1f} L{x + bw:.1f},{base:.1f} Z")
    else:  # negative bar, round the bottom
        d = (f"M{x:.1f},{top:.1f} L{x:.1f},{base - r:.1f} Q{x:.1f},{base:.1f} {x + r:.1f},{base:.1f} "
             f"L{x + bw - r:.1f},{base:.1f} Q{x + bw:.1f},{base:.1f} {x + bw:.1f},{base - r:.1f} L{x + bw:.1f},{top:.1f} Z")
    neg = " neg" if y1 > y0 else ""
    return f'<path class="{c} bar{neg}" d="{d}"><title>{escape(tip)}</title></path>'


def bars_chart(name: str, lang: str, vals: list[float], ymin: float, ymax: float, step: float, ytitle: str,
               title: str, desc: str, tips: list[str], labels: dict[int, str],
               ref: tuple[float, str] | None = None) -> None:
    t = T[lang]
    w, h = 900, 400
    left, right, top, bottom = 76, 24, 70, 62
    pw, ph = w - left - right, h - top - bottom
    slot = pw / len(TRAILS)
    bw = slot * 0.56

    def Y(v: float) -> float:
        return top + ph * (ymax - v) / (ymax - ymin)

    s = svg_open(w, h, title, desc, name)
    s += legend(20, 22, t)
    v = ymin
    while v <= ymax + 1e-9:
        c = "zero" if abs(v) < 1e-9 else "grid"
        s.append(f'<line class="{c}" x1="{left}" x2="{left + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        s.append(f'<text class="tick" x="{left - 8}" y="{Y(v) + 5:.1f}" text-anchor="end">{v:g}</text>')
        v += step
    if ref:
        s.append(f'<line class="axis" x1="{left}" x2="{left + pw}" y1="{Y(ref[0]):.1f}" y2="{Y(ref[0]):.1f}" '
                 'stroke-dasharray="5 4" stroke-width="1.5"/>')
        s.append(f'<text class="tick" x="{left + pw - 4}" y="{Y(ref[0]) - 8:.1f}" text-anchor="end">{escape(ref[1])}</text>')
    for i, (tr, val) in enumerate(zip(TRAILS, vals)):
        x = left + slot * i + (slot - bw) / 2
        s.append(bar(x, Y(0), Y(val), bw, cls(tr), tips[i]))
        s.append(f'<text class="tick" x="{x + bw / 2:.1f}" y="{top + ph + 20}" text-anchor="middle">{tr}</text>')
        if i in labels:
            ly = Y(val) - 10 if val >= 0 else Y(val) + 22
            s.append(f'<text class="label" x="{x + bw / 2:.1f}" y="{ly:.1f}" text-anchor="middle">{escape(labels[i])}</text>')
    s.append(f'<text class="axis-title" x="{left + pw / 2}" y="{h - 12}" text-anchor="middle">{escape(t["trail_x"])}</text>')
    s.append(f'<text class="axis-title" transform="translate(18 {top + ph / 2}) rotate(-90)" '
             f'text-anchor="middle">{escape(ytitle)}</text>')
    s.append("</svg>")
    write_svg(OUT, name, lang, "\n".join(s))


def bar_error(lang: str) -> None:
    t = T[lang]
    tips = [t["be_tip"].format(t=tr, b=sg(b, lang), k=sg(k, lang), e=sg(e, lang))
            for tr, b, k, e in zip(TRAILS, BAR, TICK, ERR)]
    bars_chart("bar-error", lang, ERR, 0, 12, 2, t["be_y"], t["be_title"], t["be_desc"], tips,
               {0: sg(ERR[0], lang), 1: sg(ERR[1], lang), 7: sg(ERR[7], lang)})
    write_csv(OUT, "bar-error", lang, t["be_csv"],
              [[row[0], 55, *(sg(x, lang) for x in row[1:]),
                "results_auto.md, check of the 1-min bar model against real ticks"]
               for row in zip(TRAILS, TICK, BAR, ERR, ERR_LOWFIRST, ERR_HIGHFIRST)])


def backtest_t(lang: str) -> None:
    t = T[lang]
    if lang == "en":
        money = [f"${u:+.2f}" for u in USD_TR]
        dds = [f"${dd:,}" for dd in MAX_DD]
    else:
        money = [usd(u, lang, 2) for u in USD_TR]
        dds = [usd(dd, lang, 0, sign=False) for dd in MAX_DD]
    tips = [t["bt_tip"].format(t=tr, u=u, ts=sg(ts, lang), sh=sg(sh, lang), dd=dd)
            for tr, u, ts, sh, dd in zip(TRAILS, money, T_STAT, SHARPE, dds)]
    bars_chart("backtest-t", lang, T_STAT, -2, 20, 4, t["bt_y"], t["bt_title"], t["bt_desc"], tips,
               {i: num(T_STAT[i], ".2f", lang) for i in (0, 1, 10)}, ref=(2, "t = 2"))
    write_csv(OUT, "backtest-t", lang, t["bt_csv"],
              [[row[0], 1857, sg(row[1], lang), sg(row[2], lang), sg(row[3], lang), row[4],
                "results_auto.md, Opening range 15 min table"]
               for row in zip(TRAILS, USD_TR, T_STAT, SHARPE, MAX_DD)])


def tick_days() -> list[tuple[str, float, float]]:
    """(date, tick pts, bar pts) for the 5-point trail on the 55 tick-checked days.

    tick-days.csv is the English data file and the input here; tick-days.hr.csv is written from it.
    """
    path = OUT / "tick-days.csv"
    src = os.environ.get("ORB_TICK_CHECK")
    if src:
        with open(src, newline="", encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if r["variant"].startswith("T5 ")]
        with open(path, "w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f)
            wr.writerow(T["en"]["td_csv"])
            ct = cb = 0.0
            for i, r in enumerate(rows, 1):
                ct += float(r["tick_pts"]); cb += float(r["bar_ohlc"])
                wr.writerow([i, r["date"], r["tick_pts"], r["bar_ohlc"], f"{ct:.2f}", f"{cb:.2f}",
                             "tick_check.csv, T5 trail 5 pt (study folder)"])
    with open(path, newline="", encoding="utf-8") as f:
        raw = list(csv.reader(f))[1:]
    swap = str.maketrans({".": ",", ",": "."})
    write_csv(OUT, "tick-days", "hr", T["hr"]["td_csv"],
              [[r[0], r[1], *(c.translate(swap) for c in r[2:6]), r[6]] for r in raw])
    return [(r[1], float(r[2]), float(r[3])) for r in raw]


def running_total(days: list[tuple[str, float, float]], lang: str) -> None:
    t = T[lang]
    w, h = 900, 400
    left, right, top, bottom = 76, 150, 56, 56
    pw, ph = w - left - right, h - top - bottom
    ymin, ymax = -100.0, 650.0
    n = len(days)

    def X(i: int) -> float:
        return left + pw * i / n

    def Y(v: float) -> float:
        return top + ph * (ymax - v) / (ymax - ymin)

    s = svg_open(w, h, t["rt_title"], t["rt_desc"], "tick-days")
    s += [f'<line class="s2" x1="20" y1="22" x2="42" y2="22" stroke-width="2.5"/>',
          f'<text class="legend" x="50" y="27">{escape(t["rt_leg_bars"])}</text>',
          f'<line class="s1" x1="230" y1="22" x2="252" y2="22" stroke-width="2.5"/>',
          f'<text class="legend" x="260" y="27">{escape(t["rt_leg_ticks"])}</text>']
    for v in range(-100, 651, 100):
        c = "zero" if v == 0 else "grid"
        s.append(f'<line class="{c}" x1="{left}" x2="{left + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        s.append(f'<text class="tick" x="{left - 8}" y="{Y(v) + 5:.1f}" text-anchor="end">{v:+d}</text>' if v else
                 f'<text class="tick" x="{left - 8}" y="{Y(v) + 5:.1f}" text-anchor="end">0</text>')
    for i in (1, 10, 20, 30, 40, 50, 55):
        s.append(f'<text class="tick" x="{X(i):.1f}" y="{top + ph + 20}" text-anchor="middle">{i}</text>')
    s.append(f'<text class="axis-title" x="{left + pw / 2}" y="{h - 10}" text-anchor="middle">'
             f'{escape(t["rt_x"].format(a=days[0][0], b=days[-1][0]))}</text>')
    s.append(f'<text class="axis-title" transform="translate(18 {top + ph / 2}) rotate(-90)" text-anchor="middle">'
             f'{escape(t["rt_y"])}</text>')
    for c, k, name in (("s2", 2, t["rt_bars"]), ("s1", 1, t["rt_ticks"])):
        tot, pts = 0.0, [f"M{X(0):.1f},{Y(0):.1f}"]
        for i, d in enumerate(days, 1):
            tot += d[k]
            pts.append(f"L{X(i):.1f},{Y(tot):.1f}")
        s.append(f'<path class="{c}" d="{" ".join(pts)}"/>')
        tip = t["rt_tip"].format(name=name, tot=sg(tot, lang), n=n, per=sg(tot / n, lang))
        s.append(f'<circle class="{c}" cx="{X(n):.1f}" cy="{Y(tot):.1f}" r="5"><title>{escape(tip)}</title></circle>')
        s.append(f'<text class="label" x="{X(n) + 12:.1f}" y="{Y(tot) + 5:.1f}">'
                 f'{escape(t["rt_label"].format(tot=sg(tot, lang)))}</text>')
    s.append("</svg>")
    write_svg(OUT, "tick-days", lang, "\n".join(s))


def pctl(sorted_vals: list[float], p: float) -> float:
    """Nearest-rank percentile."""
    return sorted_vals[max(0, math.ceil(p / 100 * len(sorted_vals)) - 1)]


def bootstrap(days: list[tuple[str, float, float]]) -> list[tuple[str, tuple[float, ...], float, float]]:
    """(class, percentiles, % of runs above zero, mean) for bars, ticks, ticks after costs. Seeded, so repeatable."""
    rng = random.Random(BOOT_SEED)
    n = len(days)
    series = [("s2", [d[2] for d in days]), ("s1", [d[1] for d in days]), ("s1", [d[1] - COST_PTS for d in days])]
    idx = [[rng.randrange(n) for _ in range(n)] for _ in range(BOOT_N)]
    out = []
    for c, vals in series:
        means = sorted(sum(vals[j] for j in ix) / n for ix in idx)
        q = tuple(pctl(means, p) for p in (5, 25, 50, 75, 95))
        pos = 100 * sum(m > 0 for m in means) / BOOT_N
        out.append((c, q, pos, sum(vals) / n))
    return out


def mc_tick(boot: list[tuple[str, tuple[float, ...], float, float]], lang: str) -> None:
    t = T[lang]
    rows, table = [], []
    for name, (c, q, pos, mean) in zip(t["mc_series"], boot):
        tip = t["mc_tip"].format(name=name, p5=sg(q[0], lang), p50=sg(q[2], lang), p95=sg(q[4], lang),
                                 pos=pct(pos, ".1f", lang))
        rows.append(Row(name, c, q, tip, right=pct(pos, ".1f", lang)))
        table.append([name, sg(mean, lang), *(sg(v, lang) for v in q), pct(pos, ".1f", lang),
                      t["mc_src"].format(n=num(BOOT_N, ",", lang), seed=BOOT_SEED)])
    svg = range_chart(
        rows, uid="mc-tick", kind="box", xmin=-4, xmax=16, step=2, xfmt=lambda v: "0" if v == 0 else f"{v:+g}",
        label_w=270, xtitle=t["mc_x"], right_title=t["mc_right"], title=t["mc_title"], desc=t["mc_desc"],
        legend=[BOX_LEGEND[lang], t["mc_legend2"].format(seed=BOOT_SEED)])
    write_svg(OUT, "mc-tick", lang, svg)
    write_csv(OUT, "mc-tick", lang, t["mc_csv"], table)


def usd_tick(v: float, lang: str) -> str:
    if lang == "en":
        return "$0" if v == 0 else (f"+${v:,.0f}" if v > 0 else f"-${-v:,.0f}")
    return "0 $" if v == 0 else usd(v, lang)


def yearly(lang: str) -> None:
    t = T[lang]
    w, h = 900, 370
    left, right, top, bottom = 104, 24, 62, 56
    pw, ph = w - left - right, h - top - bottom
    ymin, ymax = -1000.0, 5000.0
    slot = pw / len(YEARS)
    bw = slot * 0.56

    def Y(v: float) -> float:
        return top + ph * (ymax - v) / (ymax - ymin)

    s = svg_open(w, h, t["yr_title"], t["yr_desc"], "yearly")
    s.append(f'<text class="legend" x="20" y="26">{escape(t["yr_legend"])}</text>')
    for v in range(-1000, 5001, 1000):
        c = "zero" if v == 0 else "grid"
        s.append(f'<line class="{c}" x1="{left}" x2="{left + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        s.append(f'<text class="tick" x="{left - 8}" y="{Y(v) + 5:.1f}" text-anchor="end">{usd_tick(v, lang)}</text>')
    for i, (yr, v) in enumerate(zip(YEARS, T5_YEAR)):
        x = left + slot * i + (slot - bw) / 2
        lab = usd_tick(v, lang)
        s.append(bar(x, Y(0), Y(v), bw, "s2", t["yr_tip"].format(yr=yr, lab=lab)))
        s.append(f'<text class="tick" x="{x + bw / 2:.1f}" y="{top + ph + 20}" text-anchor="middle">{yr}</text>')
        if i in (0, 1, 7):
            ly = Y(v) - 10 if v >= 0 else Y(v) + 20
            s.append(f'<text class="label" x="{x + bw / 2:.1f}" y="{ly:.1f}" text-anchor="middle">{escape(lab)}</text>')
    s.append(f'<text class="axis-title" transform="translate(20 {top + ph / 2}) rotate(-90)" text-anchor="middle">'
             f'{escape(t["yr_y"])}</text>')
    s.append("</svg>")
    write_svg(OUT, "yearly", lang, "\n".join(s))
    write_csv(OUT, "yearly", lang, t["yr_csv"],
              [[yr, num(v, "+,", lang), "results_auto.md, Net $ per calendar year (OR 15 min), T5"]
               for yr, v in zip(YEARS, T5_YEAR)])


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    days = tick_days()
    boot = bootstrap(days)
    for lang in LANGS:
        bar_error(lang)
        backtest_t(lang)
        yearly(lang)
        running_total(days, lang)
        mc_tick(boot, lang)
    print("charts written to", OUT.name)


if __name__ == "__main__":
    main()
