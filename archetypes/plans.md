---
# TEST PLAN. Create with:  hugo new content plans/<short-slug>.md
# Publish (commit + push + Internet Archive snapshot) BEFORE computing any result.
title: "Plan: {{ replace .File.ContentBaseName "-" " " | title }}"
written: {{ .Date }}
status: planned                    # planned | running | done
case: ""                           # when done: path of the case file, e.g. /cases/my-case
archived: ""                       # Internet Archive snapshot URL of this page
market: "MNQ futures"
summary: "One sentence: what will be tested and what would count as passing."
---

## The claim and its source

The claim exactly as stated, who made it, where, when, with a link if public.

## Data

Instrument, bar size, session, the full date range. **Development period** (used to build the
test) and **validation period** (sealed; opened once, only for versions that pass).

## Rules

Entry, exit, stop, target, position size, session filters. Exact enough that someone else could
code it without asking a question.

## Versions

Every version that will be run, numbered. The count is final: anything added later is a deviation.

## Costs

Commission and slippage per round trip; the stress case.

## Baselines

The random or matched baseline each version must beat, and how it is built.

## Pass bar

What a version must show, on the development period, to be allowed onto the validation period;
and what it must show there. Include the multiple-testing correction.

## Diagnostics (not hypotheses)

Anything that will be looked at but cannot make a version pass.
