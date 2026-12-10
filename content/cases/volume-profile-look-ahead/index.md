---
title: "Volume profile mean reversion: a Sharpe of 4 built on data from later in the day"
date: 2026-12-09
tested: 2026-09-30
slug: volume-profile-look-ahead
claim: "Fade a break of yesterday's value area, aim for today's point of control (POC), and earn a Sharpe ratio near 4."
verdict: REJECTED
verdict_line: "0 of 12 versions make money after costs. The paper's profit comes from a target that uses data from later in the day."
summary: "A paper reports Sharpe 3.98 for a volume profile mean-reversion rule. On MNQ futures the tradable version loses money in all 12 tested versions; the paper's version only wins because its target is computed from the whole day, and it wins on random walks too."
market: "MNQ futures"
data: "MNQ 1-minute bars, regular trading hours. Development period 2019-09-13 to 2022-12-30 (789 tradable days). Validation period 2023-01-03 to 2026-09-18 left sealed."
source:
  name: "\"Volume Profile Mean Reversion Strategy with Tape Speed Confirmation for Cryptocurrency Futures Markets\", self-published research white paper, version 1.0, 2026-06-13"
  url: ""
  note: "no public listing found; PDF on file"
preregistration:
  status: internal
  date: 2026-09-30
trials: "12 pre-registered versions, plus labelled diagnostics that are not hypotheses"
failure-modes: ["look-ahead"]
code: "Published: the code as run, with tests (data not included)"
code_path: "code/volume-profile-look-ahead"
toc: true
ticker: "Volume profile"
readout:
  value: "0 / 12"
  label: "versions make money after costs"
figures:
  - label: "Claimed in the paper"
    value: "Sharpe 3.98"
    note: "2% stop, on simulated SOL prices"
  - label: "Tradable version on MNQ"
    value: "-1.45 pts"
    note: "per trade after costs, 2% stop, t = -0.93"
  - label: "Paper's target on MNQ"
    value: "+19.83 pts"
    note: "per trade, but the target needs data from later in the day"
    alarm: true
  - label: "Paper's target on random walks"
    value: "+16.49 to +29.05"
    note: "pts per trade where no edge can exist: proof of the look-ahead"
    alarm: true
---

A Sharpe ratio of 3.98, and a Monte Carlo that puts the **probability of profit at 100.0%**. When a
backtest tells you it cannot lose, it is usually right about one thing: it has already seen the
answers. This strategy trades beautifully, as long as you know where the day's busiest price will be
before the day is over. Below: how one line of the backtest pulled that off, what is left once you
take it away (a loss, in all 12 versions), and how to check your own backtest for the same mistake.

## The claim and where it comes from

Volume profile is one of the most popular tools in futures day trading. It shows how much volume
traded at each price. The busiest price is the **point of control (POC)**, and the band holding about
70% of the volume is the **value area**, bounded by the value area high (VAH) and low (VAL). A
common idea is that price which leaves yesterday's value area tends to come back to it.

A self-published research white paper dated 13 June 2026 turns this into a rule and backtests it on five years of
SOL/USDT perpetual futures:

- **Long** when price closes at or below **yesterday's VAL**, **short** at or above **yesterday's VAH**.
- Only if a "tape speed" filter agrees (5-bar momentum sign times relative volume, smoothed, at least 0.5).
- **Target: today's POC.** Fixed percentage stop. One trade a day, flat at the end of the day.

At its "optimal" 2% stop the paper reports a 56.0% win rate, profit factor 2.83, **Sharpe ratio 3.98**
and +354.0% net over 1,701 trades. Its Monte Carlo (1,000 runs of 420 trades) gives a median final
return of **+2,511%** and a **100.0% probability of profit**.

## Red flags before any test

These were written into the test plan before any result existed, because they decide what a fair
test must *not* copy.

1. **The data is synthetic.** The SOL prices are simulated (a random-walk model with fat tails and a
   built-in pull back toward a mean). No real market was tested.
2. **The target uses future data.** "Today's POC" is computed from the *whole* day. The paper says so
   itself (section 5.4, limitation 4) and calls it "a subtle look-ahead bias". At 10:30 nobody knows
   where the day's busiest price will end up.
3. **The numbers do not add up.** +354.19% over 1,701 trades is +0.208% per trade, but the paper's
   table says +0.843%, and its Monte Carlo compounds the larger figure. 424 stop-outs out of 1,701 is
   24.9%, not the stated 28.6%. The 0.15% stop loses 470.59% in total while its table shows a 0.00%
   maximum drawdown.

So the test below uses a **causal** target, the POC of the bars traded *so far today*, which is known
at the moment of the signal. The paper's look-ahead version is run only as a labelled diagnostic, to
measure how much of its result the look-ahead explains.

## What was tested

- **Market:** MNQ (Micro E-mini Nasdaq-100 futures), 1 contract, regular trading hours 09:30-16:00 ET.
  Signals on 5-minute bars, exits checked on 1-minute bars inside each trade.
- **Rule:** the paper's rule as written (same profile construction: 50 bins, 70% value area,
  same tape-speed filter), except that the target is the developing POC.
- **Stops:** the paper's stops are a percentage of a coin with 8.49% daily volatility. Copied literally to
  MNQ, a 2% stop would almost never be hit, so each stop was carried over **in units of daily
  volatility**. The paper's 2% becomes 0.236 daily standard deviations, about 45 MNQ points over the
  development period.
- **Fills:** entry at the open of the next 5-minute bar after the signal. Targets fill on touch.
  When one 1-minute bar touches both the stop and the target, the **stop is assumed first**.
- **Costs:** 1.25 points per round trip as the headline (about $1.00 commission plus one tick of
  slippage), with 0 (gross) and 2.50 (stress) reported next to it.
- **12 versions** were fixed in advance: the paper's nine stop sizes (0.15% to 5%, the 2% one being
  the primary), the 2% stop without the tape filter, an ATR stop (the paper's own suggestion) and a
  24-hour-session version.

## The gates, fixed before testing

A version had to pass **all** of these on the development period before the validation period could
be opened.

| Gate | Rule | Why this strict |
|---|---|---|
| Pre-registration | Test plan written 2026-09-30, before any return was computed | Stops the rules from drifting toward whatever looks good. See [pre-registration](/methodology/#preregistration). |
| Development / validation split | Screen on 2019-09 to 2022-12 only; open 2023-01 to 2026-09 once, for survivors only | A rule chosen on the same data it is judged on always looks better than it is. |
| Multiple testing | Holm correction at 10% across all 12 versions | With 12 tries, one can look good by luck. Holm raises the bar to a t-statistic of about 2.4. |
| Costs | Positive after 1.25 pts **and** still positive at 2.50 pts | Real slippage on stop orders is often worse than one tick. |
| Random baselines | Beat two random controls at p &le; 0.05 (199 draws each): random time and direction on the same day, and same time with random direction, both with the same stop and target distances | Profit can come from the stop/target shape or from market drift rather than the signal. The signal has to beat its own shape. |
| Stability | Positive in at least 2 of 2020, 2021 and 2022 | One good year is not an edge. |
| Sample size | At least 100 trades | Fewer trades cannot separate a small edge from noise. |
| Look-ahead | Only information available at the signal bar | The point of this case. |

## Results

**No version passed. 0 of 12.** Eleven of the twelve lose money even *before* costs.

{{< chart svg="stop-sweep.svg" data="stop-sweep.csv" caption="Net points per trade after costs (1.25 pts) for each of the paper's stop sizes, development period 2019-09 to 2022-12, 1 MNQ. Black: the tradable rule with a causal target. Red: the same trades aimed at the paper's look-ahead target. Hover a point for its t-statistic and trade count." >}}

| Version | Trades | Net pts/trade | t | Before costs | Win rate | Random-control p |
|---|---:|---:|---:|---:|---:|---:|
| 0.15% stop | 620 | -2.34 | -5.32 | -1.09 | 12% | 0.98 |
| 0.3% stop | 620 | -2.95 | -5.02 | -1.70 | 22% | 0.99 |
| 0.5% stop | 620 | -1.64 | -1.89 | -0.39 | 33% | 0.79 |
| 0.75% stop | 620 | -1.90 | -1.73 | -0.65 | 39% | 0.92 |
| 1% stop | 620 | -2.17 | -1.71 | -0.92 | 46% | 0.94 |
| 1.5% stop | 620 | -2.89 | -1.90 | -1.64 | 53% | 0.965 |
| **2% stop (primary)** | 620 | **-1.45** | -0.93 | -0.20 | 59% | 0.845 |
| 3% stop | 620 | -1.48 | -0.82 | -0.23 | 65% | 0.79 |
| 5% stop | 620 | -4.96 | -2.25 | -3.71 | 67% | 0.97 |
| 2% stop, no tape filter | 751 | -2.00 | -1.39 | -0.75 | 60% | 0.885 |
| ATR stop | 620 | -1.66 | -1.05 | -0.41 | 54% | 0.895 |
| 24-hour session | 709 | +0.07 | +0.05 | +1.32 | 59% | 0.245 |

Random-control p is for the random time and direction control. A value near 1 means almost every random draw did better than the rule.

What the table says:

- **The best version is a coin flip.** The 24-hour version makes +0.07 points per trade, t = 0.05,
  and loses money at the 2.50-point stress cost.
- **The rule picks worse entries than chance.** Random entries with the same stop and target
  distances average about +0.30 points per trade at the 2% stop; the rule averages -1.45. For the
  eleven regular-hours versions, random-control p-values of 0.79 to 0.99 put the rule near the
  *bottom* of the random distribution.
- **The tape filter does not help.** Without it the 2% stop loses -2.00 instead of -1.45.
- **The win rate climbs with the stop, from 12% to 67%, while profit stays negative.** The paper shows
  the same climb. A wider stop buys a higher win rate with bigger losses; that is a different payoff
  shape, not an edge.
- **No stable year.** The 2% stop lost in 2019, 2020 and 2021 (-0.7, -2.2 and -3.0 points per trade)
  and made +0.6 in 2022.

Because nothing survived, **the validation period was never opened** for this rule.

## Where the paper's profit comes from

Point the same trades at the paper's target, the POC of the *whole* day, and the rule turns into a
money machine: **+19.83 points per trade, t = 7.48, 73% win rate, profit factor 3.48, Sharpe 4.55.**
That is close to the paper's own Sharpe of 3.98. Changing the fill to the signal bar's close instead
of the next open gives +19.79, so the fill model is not the cause.

The decisive check is to run it where no edge *can* exist. Take each day's 1-minute bars and
shuffle them (random walk A), or build days from bars drawn at random (random walk B). There is no
market structure left to exploit. The tradable rule loses there, as it should. The look-ahead version
still makes **+16.49 to +29.05 points per trade.**

{{< chart svg="worlds.svg" data="worlds.csv" caption="The paper's 2% stop in three worlds, net points per trade after costs. Random walk A shuffles each day's 1-minute bars; random walk B builds days from bars drawn at random. Each dot on those rows is one random seed. The look-ahead target makes money whether or not the market has any structure, which means the profit comes from knowing the answer, not from the signal." >}}

Why it works: the day's final POC is, by definition, the price where the most trading happened. Price
is almost certain to pass through it at some point in the day. A wide stop gives price time to get
there. The rule does not predict where price will go; the target already knows.

## The Monte Carlo lesson

The paper's "100% probability of profit" comes from a Monte Carlo, so the same Monte Carlo was run
(10,000 runs of 420 trades, risking 2% per trade, compounding):

| Trades fed in | Median final return | Probability of profit |
|---|---:|---:|
| Tradable rule (causal target, 2% stop) | -39% | 7.9% |
| Paper's look-ahead target | +4,249% | 100.0% |
| The paper's own figure (synthetic SOL) | +2,511% | 100.0% |

A Monte Carlo only reshuffles the trades it is given. Feed it trades that could never have been
taken and it returns a confident, beautiful distribution. It can size risk; it cannot tell you
whether the edge is real.

The study also ran the Monte Carlo four different ways on the tradable version. Reshuffling single
trades (the paper's method), reshuffling blocks of 20 to keep losing streaks together, allowing for
luck in which trades the sample happened to contain, and removing the edge entirely all give the
same picture: a median loss of 36% to 39%. The run with **no edge at all looks no worse** than the
real trades, which is another way of saying the real trades have no edge to find.

{{< chart svg="mc-methods.svg" data="mc-methods.csv" caption="Final return after 420 trades risking 2% per trade, tradable rule with the paper's 2% stop, 10,000 runs per method. The four methods differ in how they resample the 620 trades. The right column is the share of runs that end in profit." >}}

For scale: one MNQ contract trading the tradable 2% version for a year has a median result of
**-$540** and a **69.6%** chance of a losing year in the same simulation.

{{< chart svg="mc-year.svg" data="mc-year.csv" caption="Profit or loss over one year with 1 MNQ contract, after costs, 10,000 simulated years each. Black: the tradable rule. Red: the paper's look-ahead target at the 2% and 5% stops, which never shows a losing year because its target is only known after the close." >}}

## Other readings, checked after the fact

To be sure the verdict does not hang on one interpretation of the paper, other readings were run
on the development period *after* the main screen. They are labelled post-hoc and could not open the
validation period.

| Reading | Net pts/trade | t |
|---|---:|---:|
| Fill at the signal bar's close | -1.25 | -0.81 |
| Target follows the developing POC | -1.67 | -1.18 |
| Target = yesterday's POC ("return to value") | -0.43 | -0.15 |
| Yesterday's POC, no tape filter | +0.97 | +0.36 |

None comes close to significance.

## How to spot it yourself

{{< spot >}}
- Ask of every number the rule uses: **at what time would I have known this?** A level built from the
  whole day (the final POC, the day's high, the closing price) only exists after the close.
- Run the rule on a **random walk**. If it still makes money where no edge can exist, it is reading
  the future.
- Distrust a Monte Carlo that says **100% probability of profit**. Reshuffling trades cannot find a
  bug in the backtest; it only repeats it 1,000 times.

All ten questions: [check your backtest](/checklist/).
{{< /spot >}}

## What this does not rule out

- **A small edge.** With 620 trades over 3.3 years, the test rules out an edge above about +1.6 points
  per trade after costs (the top of the 95% interval for the 2% stop). An edge between 0 and +1.6
  points cannot be excluded, although the best estimate is negative.
- **Other markets.** This is MNQ, regular hours, 2019 to 2022. It says nothing about crypto, but
  neither does the paper: its data is simulated.
- **Bar resolution.** The test uses 1-minute bars and assumes the stop is hit first when a bar touches
  both levels. Requiring the target to trade one tick through changes the 2% result by only -0.07
  points.
- **Stop translation.** Carrying the stop over in volatility units is one choice. The literal
  2%-of-price stop is worse: -5.02 points per trade.
- **Reused history.** The same MNQ history was used by earlier, unrelated studies. The validation period
  has never been used for this rule, but it is not untouched data.

## Deviations from the plan

One, logged on the day of the test: the post-hoc readings above and a second random-walk check
(random walk B) were added after the main screen. The first random walk keeps each day's open and
close fixed, which builds in a little mean reversion; random walk B has no such constraint. None of
these were hypotheses, and none could open the validation period. The engine was re-run afterwards to
confirm the primary result was reproduced exactly.

## Sources for every number

All numbers come from the study's archive, written by its code on 2026-09-30, or from the paper.

| Number(s) | Source |
|---|---|
| Paper rule, 56.0% / 2.83 / 3.98 / +354.0% / 1,701 trades | Paper, sections 3 and 4.4, appendix A.3 |
| Paper Monte Carlo +2,511%, 100.0% | Paper, section 4.5, table 2 |
| Paper inconsistencies (+0.843%, 28.6%, 424 stops, -470.59%, 0.00% drawdown) | Paper, appendix A.2 and A.3; test plan section 0 |
| Look-ahead admitted | Paper, section 5.4, limitation 4 |
| 12 versions, gates, costs, split dates | Test plan (PROTOCOL.md), sections 1 to 6 |
| 789 tradable days, 0.236 sigma, ~45 points, Holm t ~2.4 | REPORT.md, sections 2 and 3 |
| Results table, yearly results, random-control means | screen_D.md, main, yearly and controls tables |
| Look-ahead +19.83 / 7.48 / 73% / 3.48 / 4.55, THRU, literal stop | screen_D.md, diagnostics table |
| Random walk A results | screen_D.md, synthetic random walk table |
| Random walk B results, other readings, +19.79 close fill | explore_D.md |
| Monte Carlo results, -$540, 69.6%, the four methods, one-year ranges | monte_carlo.md |
| +1.6 points upper bound | REPORT.md, section 8 |
| Deviation | DEVIATIONS.md, D1 |

## Corrections

None so far. Corrections are logged here and on the [corrections page](/corrections/).
