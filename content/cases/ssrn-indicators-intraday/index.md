---
title: "Twenty indicators from five SSRN papers, traded intraday: 60 tries, no winner"
date: 2026-12-10
tested: 2026-09-28
slug: ssrn-indicators-intraday
claim: "Technical indicators that academic papers studied on daily and monthly data also work on intraday charts: put them on 5, 15 or 30-minute MNQ bars and they make money after costs."
verdict: REJECTED
verdict_line: "None of the 60 rules passed on 2019-2022. The best reached t = 1.67, below the 2.3 that luck alone would be expected to give. The best-looking group, tested once on the sealed years 2023-2026, lost money."
summary: "Twenty indicators from five SSRN papers, each run with default settings on 5, 15 and 30-minute MNQ bars: 60 rules. Not one passed. The six best trend systems, picked afterwards and tested once on sealed data, turned into losers in five cases out of six. A textbook case of how the best of many tries looks better than it is."
market: "MNQ futures"
data: "MNQ 1-minute bars combined into 5, 15 and 30-minute bars, trading during RTH only. Development period 2019-09-13 to 2022-12-30 (830 sessions). Validation period 2023-01-03 to 2026-09-18, opened once for one follow-up test."
source:
  name: "Five papers on SSRN, listed below"
  url: ""
  note: ""
preregistration:
  status: internal
  date: 2026-09-28
  note: "Rules, costs, split and pass thresholds written before any return was computed; the follow-up test was written before the sealed years were opened"
trials: "62: 20 indicators × 3 bar sizes on the development period, plus 2 portfolios tested once on the sealed period"
failure-modes: ["multiple-testing"]
code: "Not published yet."
toc: true
ticker: "SSRN indicators"
readout:
  value: "0 / 60"
  label: "rules passed; the best-looking group then failed on sealed data"
figures:
  - label: "Best of 60 rules"
    value: "t = 1.67"
    note: "PI-DMC on 30-minute bars, +7.79 points a day after costs"
    alarm: true
  - label: "Needed to pass"
    value: "t ≈ 2.94"
    note: "Holm correction across 60 tests; luck alone gives about 2.3"
  - label: "Six best trend systems, 2019-2022"
    value: "+5.82 pts/day"
    note: "the years they were chosen on (in-sample)"
    alarm: true
  - label: "Same six, sealed 2023-2026"
    value: "-2.97 pts/day"
    note: "t -0.55; five of the six lost money"
---

Five papers on SSRN, twenty indicators with academic pedigree, three chart timeframes: sixty chances
to find something that works intraday. Test sixty things and one of them will look good by accident.
The real question is how good "by accident" looks. Here the luckiest of the sixty did worse than luck
alone would predict: sixty lottery tickets, and not even the best one won. Then I tried to rescue the
best-looking group, and the sealed years finished the job.

## The claim and where it comes from

Plenty of traders put indicators with academic backing on intraday charts: moving-average
crossovers, momentum, RSI, channel breakouts. The reasoning goes: if a paper found it works, it should
work on my 15-minute chart too. This test takes the indicators from five papers on SSRN:

- Neely, Rapach, Tu and Zhou, [Forecasting the Equity Risk Premium: The Role of Technical
  Indicators](https://papers.ssrn.com/abstract=1787554): moving-average, momentum and volume (OBV)
  rules.
- Neely and Weller, [Intraday Technical Trading in the Foreign Exchange
  Market](https://papers.ssrn.com/abstract=189495): an autoregressive forecasting rule.
- Moskowitz, Ooi and Pedersen, [Time Series Momentum](https://papers.ssrn.com/abstract=2089463):
  time-series momentum (TSMOM).
- Thomann, [appendix](https://papers.ssrn.com/abstract=3246671) to "Is Trading Indicator Performance
  Robust? Evidence from Scenario Building": RSI, CMO and CCI rules.
- Park and Irwin, [The Profitability of Technical Trading Rules in US Futures Markets: A Data Snooping
  Free Test](https://papers.ssrn.com/abstract=722264): twelve classic trend-following systems.

**To be fair to the authors:** none of the papers claims these indicators work intraday on Nasdaq
futures. Most study daily or monthly data, and two are sceptical themselves. Neely and Weller find no
excess returns from intraday rules once costs and trading hours are counted, and Park and Irwin find
technical rules generally unprofitable in US futures once data snooping is corrected for. The claim
tested here is the one traders make when they take these indicators to an intraday chart.

## What was tested

- **Market:** MNQ (Micro E-mini Nasdaq-100 futures), one contract, $2 a point.
- **Bars:** 1-minute bars combined into 5, 15 and 30-minute bars. The indicators see the overnight
  session too, but trading happens only during RTH (09:30 to 16:00 ET), flat every night.
- **Rules:** the 20 indicators with their default settings, lengths counted in bars, no tuning. Each
  on three bar sizes: **60 rules**.
- **Execution:** the position decided at the close of a bar is taken at the open of the next bar.
  For some of the systems that is one bar later than in the papers, so that no fill uses a price
  that was not yet known.
- **Costs:** 1.25 points per round trip (commission plus about one tick of slippage), a stress case of
  2.50 points, and before costs.
- **Split:** development period 2019-09-13 to 2022-12-30 for screening. Validation period
  2023-01-03 to 2026-09-18 kept sealed.

## The gates, fixed before testing

| Gate | Rule | Why so strict |
|---|---|---|
| Fixed in advance | Plan written 2026-09-28, before any return was computed | Choosing settings after seeing results makes almost anything look good. |
| Count every try | Holm correction across all 60 rules at 10% family-wise error: about t ≥ 2.94 | With 60 tries, the best one looks significant by luck. |
| Real costs | Positive at 1.25 points per round trip and still positive at 2.50 | Small gross edges disappear in costs. |
| Stable | Positive in at least 2 of the 3 full years 2020, 2021 and 2022, and at least 30 round trips | One good year is a story about that year. |
| Beat buy-and-hold | On the sealed years, the part of the return not explained by simply holding the index must be positive (HAC t ≥ 1.645) | A rule that is mostly long looks good for free on a rising index. |
| Sealed data | 2023-2026 opened once, only for rules that survive | Only data the choice never saw can judge it. |

## Results

**Nothing passed.** Not one of the 60 rules came close to the bar, so under the plan the sealed years
stayed closed.

{{< chart svg="screen-t.svg" data="screen-t.csv" caption="t-statistic of every rule after 1.25 points of costs per round trip, development period 2019-09 to 2022-12, sorted from best to worst. Upper dashed line: the t ≈ 2.94 needed to pass with 60 tests. Lower dashed line: about 2.3, the best t that luck alone would be expected to produce from 60 tries. The best rule reached 1.67. The data table lists all 60 rules." >}}

- **The best was not even lucky.** PI-DMC on 30-minute bars made +7.79 points a day after costs, with
  t = 1.67. Passing needed about 2.94, and with 60 tries the best t expected from luck alone is about
  2.3.
- **Costs eat the small gross tendency.** 49 of the 60 rules were positive before costs; only 31
  after.
- **Short bars are the worst.** Fast rules trade a lot and costs dominate. PI-PAR on 5-minute bars
  made +2.17 points a day before costs and lost 8.57 after, trading 8.6 round trips a day.
- **Mean reversion lost everywhere.** Thomann's RSI and CMO rules lost on every bar size, even before
  costs.
- **TSMOM is a monthly effect.** Intraday it made +3.06 points a day on 5-minute bars (t 0.61), +2.61
  on 15-minute bars and lost 1.41 on 30-minute bars.
- **Two rules were significantly negative,** mainly through costs: NRTZ OBV on 5-minute bars (t -2.55)
  and Thomann RSI on 5-minute bars (t -2.02). Betting on their opposite would be a new idea needing
  its own test and data, so it does not count here.

## The rescue attempt

One group stood out as the least bad: Park and Irwin's trend-following systems on 30-minute bars.
Picking them *after* seeing the results is exactly the trap this site warns about, so it did not count
as a finding. Instead I wrote a new plan before opening the sealed years, with two portfolios to be
tested once on 2023-2026:

- **P6:** the six 30-minute Park-Irwin systems with the best t on 2019-2022 (chosen after looking).
- **P12:** all 12 of them, no selection.

The plan wrote down the expectation before the run: likely to fail, because the 2019-2022 gains came
mostly from 2022.

{{< chart svg="d-vs-v.svg" data="d-vs-v.csv" caption="Average points per day after costs for each of the 12 Park-Irwin systems on 30-minute bars, 1 MNQ: 2019-2022, where the six were chosen (hollow), against the sealed years 2023-01 to 2026-09 (filled). The number on the right is the sealed-years result. Five of the six chosen systems lost money on the sealed years." >}}

| Portfolio | 2019-2022 (in-sample) | 2023-2026 | t | Before costs | Verdict |
|---|---:|---:|---:|---:|---|
| P6, six chosen systems | +5.82 | **-2.97** | -0.55 | -0.96 | Fail |
| P12, all 12 systems | +2.69 | **-2.43** | -0.50 | -0.54 | Fail |

Points per day after 1.25 points of costs, one contract split equally across the systems. Both
portfolios lose even before costs.

{{< chart svg="p6-curve.svg" data="p6-curve.csv" caption="Running total of points after costs for both portfolios, one contract split equally across the systems, month by month from September 2019 to September 2026. Solid: P6, the six systems chosen on 2019-2022. Dashed: P12, all 12 without selection. Left of the dashed vertical line are the years the six were chosen on; right of it, the sealed years, run once. P6 stood at +4,799 at the end of 2022 and finished at +2,053; P12 finished at -28. Computed for this page by re-running the study's own P&L code on its saved data; the daily averages match the study's report exactly." >}}

{{< chart svg="p6-years.svg" data="p6-years.csv" caption="The P6 portfolio's average points per day after costs, by calendar year. Red: 2019 (from 13 September) to 2022, the years the six systems were chosen on. Black: the sealed years 2023 to 2026 (to 18 September), run once. Most of the in-sample profit is 2022." >}}

## Why it failed

The 2019-2022 "edge" was one year, 2022, plus selection. With 60 rules, a few look good by chance,
and picking the best of them picks the luckiest. That is
[multiple testing](/failure-modes/multiple-testing/): the more versions you try, the better the best
one looks, whether or not anything is there. The sealed years are the honest judge, and they said no.

The indicators also come from daily and monthly research. Moved to 5 or 15-minute bars, they trade
several times a day, and costs grow with every trade while the signal does not.

## How to spot it yourself

{{< spot >}}
- **Count every version**, including bar sizes and settings: 20 indicators on 3 bar sizes is 60
  tests, not 20.
- **Compare the best result with what luck would give.** With 60 tries, a t of about 2.3 is expected
  by chance alone, so a "significant" t of 2 from a big search means nothing.
- **Choose on one period, judge on another you have not looked at.** The six best systems of
  2019-2022 lost money on 2023-2026.
- **Check before and after costs.** 49 of 60 rules were positive before costs, only 31 after.

All ten questions: [check your backtest](/checklist/).
{{< /spot >}}

## What this does not rule out

- **A small edge.** No survivor means no edge large enough to detect in about 3.3 years of data. It
  does not prove the edge is exactly zero.
- **Tuned settings.** Only the default settings were tested, by design. Tuned versions would look
  better on 2019-2022, which is exactly the overfitting the plan avoids; testing them would need new
  data.
- **The papers' own results.** This tests intraday use on MNQ only, not the daily and monthly results
  the papers report.
- **The fill delay.** Taking the position one bar later than the papers hurts some of the systems a
  little.

## Deviations from the plan

None in the deviations log. There was one amendment, written before the sealed years were opened: the
two portfolios above, clearly labelled as chosen after looking at the development results. The sealed
years are now used up, so any new idea from this family needs data after 2026-09-18.

## Sources for every number

All numbers come from the study's plan, amendment and reports, written by its code on 2026-09-28.

| Number(s) | Source |
|---|---|
| 20 indicators and their settings, 5, 15 and 30-minute bars, 60 rules, RTH 09:30 to 16:00, execution, costs of 1.25 and 2.50 points, split dates, every gate | PROTOCOL.md |
| 830 sessions; Holm needs about t ≥ 2.94; best t from luck about 2.3; about 3.3 years | REPORT.md |
| All 60 rules: points per day, t, before costs, double costs, round trips; 49 and 31 of 60; best 1.67, worst -2.55, -2.02 | screen_D.md |
| P6 and P12, the written expectation, 62 trials | PROTOCOL_V2.md |
| P6 and P12 results, t, before costs, years, each system on both periods | portfolio_V.md |
| Which indicator comes from which paper; SSRN numbers | SOURCE.md (study notes) |
| Running totals in the line chart (+4,799, +2,053, -28) | Computed for this page with the study's own P&L code and saved data; its daily averages match portfolio_V.md exactly |
| No deviations | DEVIATIONS.md |
| What the papers themselves conclude (no numbers quoted) | The papers' abstracts |

## Corrections

None so far. Corrections are logged here and on the [corrections page](/corrections/).
