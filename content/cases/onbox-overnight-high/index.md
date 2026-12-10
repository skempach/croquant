---
title: "The overnight high gets hit 79% of the time. So does any level that close."
date: 2026-12-09
tested: 2026-11-07
slug: onbox-overnight-high
claim: "When the regular session opens in the upper half of the overnight range, price touches the overnight high about 80% of the time (and the overnight low, when it opens in the lower half)."
verdict: NO-EDGE
verdict_line: "The 80% is real: 79.4% on MNQ. A random level at the same distance from the open is hit 79.0% of the time, so the overnight high adds nothing."
summary: "The claim that the overnight high gets tapped about 80% of the time checks out on MNQ (79.4%). But a random level at the same distance is hit 79.0% of the time. The level itself carries no information; its distance from the open does all the work."
market: "MNQ futures"
data: "MNQ 1-minute bars. In-sample 2019-10-03 to 2024-08-15 (1,104 sessions). Out-of-sample 2024-08-16 to 2026-09-11 (474 sessions) left sealed."
source:
  name: "My own idea, written up as a test plan before trading it"
  url: ""
  note: ""
preregistration:
  status: internal
  date: 2026-11-07
  note: "Main measures and the pass bar were fixed in the study plan before the run"
trials: "2 main measures fixed in advance, plus 44 descriptive subgroup rows that were not hypotheses"
failure-modes: ["base-rate"]
code: "Not yet published."
toc: true
ticker: "Overnight high 80%"
readout:
  value: "+0.7 pp"
  label: "edge over a random level at the same distance; +5 pp was needed"
figures:
  - label: "Claimed"
    value: "about 80%"
    note: "overnight high (or low) touched during the session"
  - label: "Observed on MNQ"
    value: "79.4%"
    note: "of 1,102 sessions: the claim itself checks out"
  - label: "Random level, same distance"
    value: "79.0%"
    note: "the matched baseline, built from other sessions' price paths"
  - label: "Hit first, before the opposite level"
    value: "73.5% vs 72.8%"
    note: "observed vs random level: the measure a trade needs"
---

This one is my own idea, and it failed. I was sure the regular session "goes and gets" the overnight
high; I had watched it happen on the charts again and again. The test agreed with me: it happens
79.4% of the time. Then it showed that a random level at the same distance gets hit 79.0% of the
time. The level was not a magnet. It was just close. Below: how a true number can still be worth
nothing, and the one question that would have saved me the whole test.

## The claim and where it comes from

The overnight session (18:00 to 09:29 ET) leaves a high and a low: the **overnight box**. Many day
traders watch those levels. My own idea was that the regular session tends to "go and get" one of
them, and before trading it I wrote it down as a specific, testable claim:

- If the 09:30 open sits in the **upper half** of the overnight box, price touches the **overnight
  high** before the close about 80% of the time.
- If it opens in the **lower half**, it touches the **overnight low** just as often.

The 80% figure was my own estimate from watching charts. Testing my own ideas with the same gates
as anyone else's is the point of this site.

## What was tested

- **Market:** MNQ (Micro E-mini Nasdaq-100 futures), 1-minute bars.
- **Overnight box:** the high and low from 18:00 the evening before to 09:29 ET.
- **Open position:** where the 09:30 open sits in the box, from 0 (at the low) to 1 (at the high).
  0.5 or above counts as the upper half.
- **Touch:** the regular-session high reaches the overnight high (or the low reaches the overnight
  low) at any point up to the close. Whether the target was reached **before** the opposite level
  was measured separately, because that is what a trade needs.
- **Sessions:** NYSE trading days only. Expiry weeks were dropped, so no session mixes two contracts;
  so were early closes and days with data gaps. That left 1,578 sessions. The first 70% by date,
  1,104 sessions from October 2019 to August 2024, were used; the last 30% stay sealed.

This was a **descriptive** test of the claim itself. No trading rule was run and no profit or loss
was computed, because a trade on the claim only makes sense if the level does better than chance.

## The gate: beat a random level at the same distance

A hit rate on its own means little. A level 20 points above the open is reached on most days
whether or not it is an overnight high. So each session's target was compared with a **matched
random level**:

1. Measure the session's distance from the open to its target, in units of that day's average range
   (14-day ATR).
2. Lay that same distance, in the same direction, on every *other* session's price path from its
   open.
3. The share of those sessions that reach it is the baseline: how often a level that far away gets
   hit anyway.

Upward drift in the Nasdaq is built into the baseline, because up-targets are tested on up-moves.

| Gate | Rule | Why this strict |
|---|---|---|
| Fixed in advance | Main measure: target hit before the opposite level, against the matched baseline; second measure: target touched at all | Picking the measure after seeing the data makes almost anything look good. |
| Material edge | At least +5 percentage points over the baseline, with p &lt; 0.05 | The bar was set before the run, so a small difference found afterwards cannot be talked up into an edge. |
| Uncertainty | 95% intervals from a block bootstrap (blocks of 20 sessions, 2,000 draws) | Market days are not independent; blocks keep that structure. |
| Sealed data | The last 474 sessions stay unopened unless the claim passes | They are the test for any trading rule built later. |

## Results

**The claim is true and means nothing.** The overnight level is touched 79.4% of the time, but a
random level at the same distance is touched 79.0% of the time.

{{< chart svg="observed-vs-baseline.svg" data="observed-vs-baseline.csv" caption="Observed hit rates (filled dots) against the matched random level (hollow dots), in-sample sessions 2019-10 to 2024-08. The label on each row is the difference in percentage points. No row comes close to the +5 point bar." >}}

| Measure | Sessions | Observed | Random level | Difference (95% interval) | p |
|---|---:|---:|---:|---:|---:|
| Target touched by the close | 1,102 | 79.4% | 79.0% | +0.4 pp (-1.7 to +2.0) | 0.41 |
| **Target hit before the opposite level (main)** | 1,102 | **73.5%** | **72.8%** | **+0.7 pp (-1.4 to +2.5)** | 0.30 |
| Upper half: overnight high touched | 609 | 83.1% | 81.8% | +1.3 pp (-0.9 to +3.1) | 0.14 |
| Lower half: overnight low touched | 493 | 74.8% | 75.6% | -0.8 pp (-3.9 to +2.0) | 0.72 |

What else the data says:

- **The "magnet" shape is just distance.** Split by where the session opens in the box, the chance of
  touching each level follows the random-level line in every tenth of the box, for the high and the
  low alike.
- **No better than a coin-flip walk.** For hitting the target first, a random walk with no drift would
  score 76.2% from the same starting positions. The observed 73.5% is slightly *below* that.
- **Same timing as chance.** The median time to the touch is 6 minutes, observed and baseline alike.
  Waiting until 09:45, 10:00, 10:30 or 11:00 does not change the picture: the later hit rates
  match the baseline within 2.5 points.
- **Upper beats lower only because the Nasdaq drifts up,** and the baseline already contains that drift.

{{< chart svg="by-open-position.svg" data="by-open-position.csv" caption="Chance of touching the overnight high (left) and low (right) by where the 09:30 open sits in the box, observed (solid) against the matched random level (dashed). The closer the open is to a level, the more often it is touched, exactly as distance alone predicts." >}}

{{< chart svg="decay.svg" data="decay.csv" caption="If the level has not been touched by a given time, the chance it is still touched later that session, observed (solid) against the matched random level (dashed). Vertical lines are 95% intervals from the study's bootstrap. The two curves fall together, so waiting for a later entry adds nothing." >}}

## Why it failed

The rule that splits the box in half puts the target **close to the open**. A level that close is
reached most days, whatever it is. The 80% comes from that distance, not from anything special
about the overnight high or low. This is a [base-rate illusion](/failure-modes/base-rate/): a
true number that sounds like an edge until you ask what chance alone would give.

One real effect did show up, and it is about volatility, not direction. Sessions touched **neither**
level less often than the baseline (3.8% against 6.1%). A wide overnight box tends to come before a
busy day, so the regular session reaches at least one edge of the box more often than its average
range predicts. It says nothing about *which* edge, so it is no use for a directional trade.

## Subgroups, and why they do not count

The report broke the results down 44 ways: by weekday, box width, gap, news days and position. A few
rows reach p &lt; 0.05, for example FOMC days (+9.6 points on only 30 sessions), a gap away from the
target (+5.3) and Fridays (-5.6). With 44 rows, about two would cross that line by chance alone, and
none of them was chosen in advance. Reading them as findings would be exactly the
[multiple-testing](/methodology/#multiple-testing) mistake this site exists to avoid.

The chart shows the 22 rows for the main measure, each with the 95% interval from the study's
bootstrap: 2,000 resamples of whole 20-session blocks, a Monte Carlo of how much each number could
move by luck alone. Only one interval stays above zero, about what chance predicts for 22 rows, and
none reaches the +5 points the plan required.

{{< chart svg="subgroups.svg" data="subgroups.csv" caption="Edge over the matched random level for the main measure (target hit before the opposite level), all sessions and 22 subgroups, with 95% bootstrap intervals (20-session blocks, 2,000 draws). The dashed line is the +5 points fixed as material. Red marks the one interval that stays above zero: a gap away from the target, +6.6 points on 212 sessions, not chosen in advance." >}}

## How to spot it yourself

{{< spot >}}
- Never accept a hit rate on its own. Ask: **how often would a random level at the same distance get
  hit?** That is the number to beat.
- The closer a target sits to the entry, the higher its hit rate, whatever the level is called.
- The edge is the **difference** from that baseline, not the hit rate. Here it was +0.7 percentage
  points, against the +5 the plan required.

All ten questions: [check your backtest](/checklist/).
{{< /spot >}}

## What this does not rule out

- **A small edge.** The 95% interval for the main measure reaches +2.5 points. An edge of 1 or 2
  points cannot be excluded, but it is far below the +5 points fixed as material.
- **Trading rules that use the level differently.** This tests the touch claim, not every strategy
  that mentions the overnight high, such as fading it or breaking through it.
- **Opens outside the box.** Because the box runs to 09:29, the 09:30 open almost always sits inside it
  (only 2 in-sample sessions opened above it). That part of the idea could not be tested.
- **Other periods.** The sealed sessions from August 2024 to September 2026 were never opened, so the
  result covers 2019 to 2024 on MNQ only.

## Deviations from the plan

One. The first run had a bug in the conditional-timing baseline (it could exceed 100%) and ran
before the news-event calendar existed. Both were fixed and the study was run again. The headline
numbers are identical in both runs; this page reports the second.

## Sources for every number

All numbers come from the study's Phase 0 and Phase 1 reports, written by its code on 2026-11-07.

| Number(s) | Source |
|---|---|
| 1,578 eligible sessions, 142 expiry weeks dropped, in-sample and sealed date ranges, 1,104 and 474 sessions | phase0.md, Sessions and split sections |
| Overnight window, open position, upper/lower split, touch definition | phase0.md; study code levels.py |
| 79.4%, 79.0%, 73.5%, 72.8%, upper 83.1% vs 81.8%, lower 74.8% vs 75.6%, intervals and p-values | phase1.md, section 1-3 tables (ATR-matched null) |
| Gates: main measure, +5 pp and p &lt; 0.05, bootstrap settings | phase1.md, method notes |
| 76.2% random-walk first touch | phase1.md, after the points-matched tables |
| Median 6 minutes, conditional timing within 2.5 points, touched by 10:00 and 11:00 | phase1.md, sections 5 and 6, and its reading |
| Neither level touched 3.8% vs 6.1% | phase1.md, pooled table |
| Hit rates by open position | phase1.md, section 4 |
| 44 subgroup rows, FOMC +9.6 (n 30), gap away +5.3, Friday -5.6 | phase1.md, sections 4b and 4c, and its reading |
| Subgroup chart: 22 rows of the main measure, intervals, gap away +6.6 (n 212) | phase1.md, section 4c |
| Chance of a later touch by time, intervals | phase1.md, section 6 |
| 2 sessions opened above the box | phase1.md, ABOVE/BELOW section |
| Deviation (run 1 bug) | phase1.md, ledger note |

## Corrections

None so far. Corrections are logged here and on the [corrections page](/corrections/).
