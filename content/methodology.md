---
title: "Methodology"
summary: "How a claim is tested and judged: pre-registration, a sealed validation period, look-ahead checks, matched random baselines, realistic costs, and counting every try."
---

A backtest is an argument, and it is easy to make a bad argument look convincing. Each gate below
closes one specific way a backtest fools its author. The gates are strict on purpose: a rule that
only passes when the gates are loosened has not been shown to work.

Every case file lists the gates it used and the exact thresholds, and those were fixed before
the result was known.

## Pre-registration {#preregistration}

Before any profit or loss is computed, a test plan is written down: the exact rule, the data, the
split between development and validation periods, the costs, every version that will be tried, and
the bar a version must clear to pass. After that, a change to the plan is allowed only as a logged
deviation with its reason, and the case file lists every deviation.

**Why:** without a fixed plan, every small choice (the stop size, the session, the filter, the
period) drifts toward whatever looks best, and the final backtest measures how well the author
searched, not whether the idea works.

**How much you have to trust me.** Case files say which of two kinds of pre-registration they had:

- **Written before the test, kept privately.** The plan exists as a dated file in my archive, written
  before the results. You cannot verify the date independently, so you have to trust it. All case
  files from before this site launched are of this kind.
- **Public, before the test.** The plan is published on the [test plans](/plans/) page and committed
  to this site's public repository before the test is run, with an Internet Archive snapshot whose
  date I cannot set. Any later change is visible in the file's history. New studies use this kind.

## Development and validation periods {#split}

The data is split by date. Rules are screened and chosen on the earlier **development** period only.
The later **validation** period stays sealed. It is opened once, for the versions that survived
development, with everything frozen. If nothing survives development, validation is not opened at
all, and it stays clean for a future test.

**Why:** a rule chosen on the same data it is judged on always looks better than it is. Only data
the choice never saw can say whether it generalises.

## Look-ahead checks {#look-ahead}

Every input to a decision must be known at the moment of that decision: a level computed from the
whole day, a filter using the day's close, or a "next bar open" that is really the current close all
leak the future into the past. Checks used:

- Every level and indicator is computed only from bars that closed before the signal.
- Where a claim's original version uses future data, that version is run as a labelled diagnostic
  to measure how much of the claimed result the leak explains.
- **Random-walk test:** the rule is run on price paths with all market structure destroyed. A rule
  that makes money on a random walk is exploiting its own construction, not the market.

## Matched random baselines {#baselines}

A raw number ("the level gets tapped 80% of the time", "60% win rate") means nothing on its own. It
has to be compared with what luck gives under the same conditions:

- **Random entries** on the same days, with the same stop and target distances, and random direction.
- **Same entry time, random direction:** does the signal pick the direction, or does the payoff shape
  do the work?
- **Matched random levels:** the same distance from the open, laid on other days, so that "the level
  gets hit" is compared with "any level that close gets hit".

A rule passes only if it beats its baseline, typically at p &le; 0.05 over 199 random draws or more.

## Realistic costs and fills {#costs}

- Every trade pays commission and slippage. The headline cost on MNQ is 1.25 points per round trip,
  and results are also shown gross (0) and under stress (2.50 points).
- Entries fill at the next bar's open after a signal, never at the signal bar's own close.
- When one bar touches both the stop and the target, the stop is assumed to have come first.
- Tight stops and fast exits cannot be priced from 1-minute bars. Where they matter, the result is
  checked against tick data, or the case file says it could not be.

## Multiple testing {#multiple-testing}

Test 20 versions of a useless rule and one will probably look significant at the 5% level. So every
version tried is counted, including the ones that were thrown away, and the pass bar rises with the
count (Holm correction across the family, and the deflated Sharpe ratio where it applies).
Each case file states its trial count.

## Power {#power}

"No edge detected" is not the same as "no edge". Each case file states the smallest effect the test
could have detected with its number of trades. A small edge below that size cannot be ruled out, and
the case file says so.

## Verdicts {#verdicts}

| Verdict | Meaning |
|---|---|
| **REJECTED** | Failed its pre-registered gates, or the reported profit was shown to be an artifact. |
| **NO EDGE** | Indistinguishable from a matched random baseline, with an interval tight enough to rule out a material effect. |
| **INCONCLUSIVE** | Cannot tell: too few trades, data problems, or the result depends on an unverifiable fill assumption. |
| **PASSED** | Survived these gates on this data. |
| **DESCRIPTIVE** | Base rates only; no trading claim was tested. |

**PASSED does not mean "trade this".** It means the idea survived these tests on this historical
data. Markets change, costs differ between traders, and a test can be wrong. Nothing on this site is
a recommendation or a signal.

## Data, code and numbers {#numbers}

- **Every number traces to a file.** Each case file ends with a sources table naming the study file
  each number came from. A number that cannot be traced is marked unverified or left out.
- **No raw market data is published.** Exchange data is licensed, so case files show charts and
  aggregated statistics only.
- **Code** is published where it is mine to publish, and each case file says whether it is.
- **Corrections** are logged on the case file and on the [corrections page](/corrections/), never
  edited away silently.
