---
title: "Opening-range breakout with a 5-point trailing stop: Sharpe 7 on 1-minute bars, a loss on real ticks"
date: 2026-12-09
tested: 2026-12-04
slug: orb-trailing-stop
claim: "The textbook opening-range breakout on MNQ makes money, and a tight trailing stop makes it far better: a 1-minute backtest shows a 5-point trail winning 58% of trades with a Sharpe ratio of 7."
verdict: REJECTED
verdict_line: "On 55 days checked against real ticks, 1-minute bars overstate the 5-point trail by 10.64 points a trade. On ticks it makes 0.12 points before costs, a loss after them."
summary: "A 1-minute backtest of the opening-range breakout with a 5-point trailing stop shows a Sharpe ratio of 7.14 and a maximum drawdown of $156 over seven years. Re-run on real tick data, the edge disappears: the bars hide the price wiggles that stop a tight trail out."
market: "MNQ futures"
data: "MNQ 1-minute bars, 1,858 regular-session days, 2019-09-13 to 2026-12-03 (36 days filled from NQ, the same index). Tick check: 55 trades on NQ or MNQ tick data, 2026-08-24 to 2026-12-02. No period was sealed."
source:
  name: "The textbook opening-range breakout, tested at my own request"
  url: ""
  note: ""
preregistration:
  status: internal
  date: 2026-12-04
  note: "Exits, trail distances, costs and the tick check were fixed before any profit was computed"
trials: "60 rows: 4 opening-range lengths times 15 exits. Only the 32 rows with stops of 50 points or more can be measured on 1-minute bars"
failure-modes: ["bar-resolution"]
code: "Not yet published."
toc: true
ticker: "ORB 5-pt trail"
readout:
  value: "+10.64"
  label: "points per trade that 1-minute bars add to a 5-point trailing stop"
figures:
  - label: "1-minute backtest, 5-point trail"
    value: "Sharpe 7.14"
    note: "+$9.09 per trade after costs, t 19.39, max drawdown $156 over 1,857 trades"
    alarm: true
  - label: "Same 55 days, 1-minute bars"
    value: "+10.76 pts"
    note: "per trade before costs, as the bars see it"
    alarm: true
  - label: "Same 55 days, real ticks"
    value: "+0.12 pts"
    note: "per trade before costs: -$1.76 after costs"
  - label: "Plain breakout, held to the close"
    value: "-$7.02"
    note: "per trade after costs, 15-minute range, t -0.85"
---

A Sharpe ratio of 7.14. Seven years without a drawdown bigger than a nice dinner for two ($156). If
you have seen screenshots like that online, this case is for you, because I made one myself with an
ordinary backtest, nobody cheated, and it was still wrong. Below: where the profit came from, the
check that exposed it, and how to run that check on your own backtest.

## The claim and where it comes from

The opening-range breakout is one of the oldest day-trading setups. Mark the high and low of the
first minutes of the regular session. Buy if price breaks above the range, sell if it breaks below,
and hold. I wanted to know whether the textbook version works on MNQ, and whether a trailing
stop improves it.

The claim on this page is what the first backtest seemed to say: a **5-point trailing stop** turns
the breakout into a near-perfect strategy. Over seven years it shows a Sharpe ratio of 7.14, wins
58.3% of trades, and never draws down more than $156. Numbers like that get posted online every
week. This case file shows where they come from.

## What was tested

- **Market:** MNQ (Micro E-mini Nasdaq-100 futures), one contract, regular session 09:30 to 16:00 ET.
- **Opening range:** the high and low of the first 15 minutes (main version); 5, 30 and 60 minutes
  were also run.
- **Entry:** a buy stop one tick above the range or a sell stop one tick below. The first one touched
  wins, one trade per day, entries until 15:00 ET.
- **Exits, each run separately:** hold to the close; the classic stop at the other side of the range;
  or a trailing stop 5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 150 or 200 points behind the best
  price since entry. Anything still open is closed at the end of the session.
- **Costs:** $2.00 per round trip (commission plus one tick of slippage on each side). A stress case
  uses $3.00 (two ticks a side).
- **How a 1-minute bar is read:** a bar does not show whether its high or its low came first. The
  main model assumes a rising bar went open, low, high, close and a falling bar open, high, low,
  close. Both fixed orders were also run as bounds.

## The gates, fixed before testing

The plan was written before any profit was computed. It included the step that decided this case:
re-running the rules on real tick data for every day where ticks were available.

| Gate | What the plan fixed | Met? |
|---|---|---|
| Rules first | Entry, all exits, the trail distances and the costs, written down before any result | Yes |
| Real costs | $2.00 per trade, plus a $3.00 stress case | Yes |
| Check the fill model | The same rules on real ticks, compared with 1-minute bars built from those ticks | Yes, 55 trades |
| Count every try | All 60 rows reported, with a warning that the best of many rows is not evidence | Yes |
| Beat luck | No random baseline: t-statistics are measured against zero | **No** |
| Sealed data | None: all years were used, split only into 2019-2022 and 2023-2026 | **No** |

The last two gates are missing, which makes this study weaker than the others on this site. It
does not affect the verdict: the tight-trail profit fails on the fill check alone.

## Results

**The bars invent the profit.** On the 55 days with tick data, the same entries were run twice:
once on the real sequence of trades, and once on 1-minute bars built from those same ticks. With a
5-point trail, the bars show +10.76 points per trade. The ticks show +0.12.

{{< chart svg="tick-days.svg" data="tick-days.csv" caption="Running total of the 5-point trail over the 55 days checked against real ticks (2026-08-24 to 2026-12-02), points before costs. Red: the 1-minute bar model. Black: the real tick sequence, same entries, same rule. The data table lists each day's result." >}}

{{< chart svg="bar-error.svg" data="bar-error.csv" caption="Mean error of the 1-minute bar model against real ticks, in points per trade, 15-minute opening range, 55 trades (2026-08-24 to 2026-12-02). Red: trails under 50 points, where the bars are wrong. Black: 50 points and over, where bars and ticks agree to 0.02 points." >}}

| Trailing stop | Bars, pts per trade | Ticks, pts per trade | Bars overstate by |
|---|---:|---:|---:|
| 5 pts | +10.76 | +0.12 | **+10.64** |
| 10 pts | +8.69 | +0.35 | +8.34 |
| 15 pts | +5.09 | +1.10 | +3.98 |
| 20 pts | +2.17 | -2.35 | +4.53 |
| 40 pts | -2.03 | -6.14 | +4.11 |
| 50 pts | -4.98 | -5.00 | +0.02 |
| 100 pts | -13.57 | -13.59 | +0.02 |

Points are before costs. One MNQ point is $2, so +0.12 points is +$0.24 per trade, or -$1.76 after
the $2.00 of costs. Those 55 days were a bad stretch for the breakout in general (holding to the
close lost 90.14 points per trade), which is why the measure that matters here is the *error*, not
the level.

**A Monte Carlo does not rescue it.** The study ran no simulation, so one was run for this page from
the same 55 days: 10,000 runs, each drawing 55 days at random with replacement, to see how much of
the result could be luck of the draw. The bar model's average stays above zero in every run (90% of
runs between +7.75 and +14.00 points). On real ticks the average sits on zero before costs, and after
the $2.00 of costs it is below zero in 93.6% of runs.

{{< chart svg="mc-tick.svg" data="mc-tick.csv" caption="Bootstrap of the 55 tick-checked days, 5-point trail: average points per trade in 10,000 resampled runs (seed 20261209). Computed for this page by the chart script from the study's per-day tick check; the averages of the original 55 days (+10.76 and +0.12) match the study's results file. Fifty-five days is a small sample, which is why the real-tick ranges are wide." >}}

**The certainty is the artifact too.** Over the full seven years, the t-statistic is very large
exactly where the tick check says the bars are wrong, and below 2 everywhere they are right.

{{< chart svg="backtest-t.svg" data="backtest-t.csv" caption="t-statistic of the 1-minute backtest by trailing stop distance, 15-minute opening range, 1,857 trades, 2019-09 to 2026-12, after costs. The dashed line is t = 2. No trail that the bars can measure correctly reaches it." >}}

| Exit, 15-minute range | $ per trade after costs | t | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|
| Hold to the close | -7.02 | -0.85 | -0.31 | $19,039 |
| Stop at the other side of the range | +3.92 | +0.64 | +0.23 | $13,460 |
| 5-point trail (bars wrong) | +9.09 | +19.39 | +7.14 | $156 |
| 10-point trail (bars wrong) | +5.30 | +8.95 | +3.30 | $334 |
| 50-point trail | +3.22 | +1.37 | +0.50 | $3,458 |
| 100-point trail | +6.78 | +1.61 | +0.59 | $4,520 |
| 200-point trail | -3.52 | -0.57 | -0.21 | $12,013 |

**On bars, every full year is a winner.** This is what makes the backtest so convincing: the
5-point trail makes money in all seven full years and loses $54 only in the four months of 2019. The
tick check above says these numbers are not real.

{{< chart svg="yearly.svg" data="yearly.csv" caption="Net dollars per calendar year for the 5-point trail on 1-minute bars, 1 MNQ, after $2.00 costs, 15-minute opening range. 2019 starts on 13 September and 2026 ends on 3 December. Red because these are the bar model's numbers, which the tick check shows to be wrong." >}}

## Why it failed

A 5-point trailing stop on MNQ sits very close to the price. Inside a single minute, the Nasdaq
often moves up and down by more than 5 points. The bar model sees only one clean move per bar,
so the stop is never hit by the back-and-forth in between; the backtest books the best part of
each bar and skips the stop-outs.

The tell-tale signs were all in the backtest: an average trade of about 2 minutes, an average win
of $20 against an average loss of $6, and a drawdown of $156 over seven years. Fixing the order of
high and low inside each bar does not help: with either fixed order, the bars still overstate the
5-point trail by 9.19 points. Only real ticks show the true path. This is a
[bar-resolution artifact](/failure-modes/bar-resolution/).

## Other readings

- **The plain breakout has no reliable edge.** Held to the close, the 15-minute version lost $7.02 per
  trade. The opening-range length flips the sign: 5 minutes made +$12.80, 30 minutes +$7.71 and
  60 minutes +$9.49, all with t below 1.6. Simply buying at 09:45 every day and holding to the
  close made +$4.24 per day (t 0.51): the breakout's long trades ride the Nasdaq's upward drift,
  and its short trades fight it.
- **The best wide-stop rows are what chance produces.** The best measurable row anywhere was a
  30-minute range with a 100-point trail: +$8.95 per trade, t 2.21. The next was a 60-minute
  range with the classic stop: +$12.45, t 2.01. They were picked from 32 measurable rows that
  move together, and a best t of about 2.2 is what picking the best of that many gives by chance.
  With the 15-minute range, the wide trails have been flat to down since early 2025.

## How to spot it yourself

{{< spot >}}
- The warning signs of a bar artifact: results that get **better as the stop gets tighter**, trades
  that last a minute or two, tiny losses and an unbelievably small drawdown.
- If your stop sits only a few points from price, re-run the rule on **tick data**, even for a few
  weeks. Here 55 days were enough.
- Fixing the order of the high and low inside each bar does **not** solve it: either fixed order still
  overstated the 5-point trail by 9.19 points. Only ticks show the real path.

All ten questions: [check your backtest](/checklist/).
{{< /spot >}}

## What this does not rule out

- **A small edge with wide stops.** The wide-trail rows are slightly positive. Without a random
  baseline or sealed data they can only count as ideas for a fresh, pre-registered test, not as
  results.
- **The true long-run result of tight trails.** The tick check covers 55 trades over about three
  months. It shows that the 1-minute result is wrong, not what the tight trails would have made
  over seven years of ticks. On the days checked, the 5- and 10-point trails made less than half a point per trade before costs.
- **Other versions of the breakout:** other markets, filters on the entry, or exits that do not depend
  on the path inside a minute.

## Deviations from the plan

Two, both about how the plan was written rather than how it was run.

- **The plan's screen was too loose.** It said a row "counts as interesting" if it was positive in both
  halves and after the stress cost. 27 of the 32 measurable rows pass that screen, mostly by riding
  the upward drift, so it separates nothing. It is reported here and not used as a gate.
- **The plan's row count does not match.** The plan expected 88 rows (22 per range length). The
  results contain 60 (15 per range length), and the difference could not be reconciled from the
  study files. This page reports the 60 that exist.

## Sources for every number

All numbers come from the study's plan, report and auto-generated results, written by its code on
2026-12-04.

| Number(s) | Source |
|---|---|
| Rules, exits, trail distances, costs, bar-order model, the plan's screen and its 88-row count | hypotheses.md |
| 1,858 days, date range, 36 days from NQ | results_auto.md, header; report.md |
| 15-minute table: $/trade, t, Sharpe, drawdown, win rate 58.3%, hold 2 minutes, average win and loss | results_auto.md, Opening range 15 min |
| Hold to close for 5, 30 and 60 minutes; best rows +$8.95 (t 2.21) and +$12.45 (t 2.01) | results_auto.md, other range tables; report.md items 1 and 4 |
| Buy at 09:45 and hold: +$4.24 per day, t 0.51 | results_auto.md, Context |
| Tick check: 55 trades, bars and ticks per trail, errors, the 9.19 bound, -90.14 hold-to-close | results_auto.md, Check of the 1-min bar model |
| -$1.76 after costs for the 5-point trail on ticks | report.md item 2 |
| Tick dates 2026-08-24 to 2026-12-02 | tick_check.csv, counted |
| Day-by-day tick check and running totals (+591.75 and +6.50 points) | tick_check.csv, rows of the 5-point trail |
| Monte Carlo ranges, 100.0%, 57.6%, 6.4% of runs above zero | Computed for this page from tick_check.csv by the chart script (10,000 resamples, seed 20261209) |
| Net $ per year on 1-minute bars | results_auto.md, Net $ per calendar year (OR 15 min) |
| 32 measurable rows, best t about 2.2 is chance, flat to down since early 2025 | report.md items 3 and 4 |
| 27 of 32 rows pass the plan's screen; 60 rows in the results | results_auto.md, counted |

## Corrections

None so far. Corrections are logged here and on the [corrections page](/corrections/).
