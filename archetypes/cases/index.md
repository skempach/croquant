---
# CASE FILE TEMPLATE. Create a new one with:  hugo new content cases/<short-slug>
# Every number in this file must trace to a file in the study folder (list it under "Sources").
# A number that cannot be traced is marked "(unverified)" or left out.
title: "{{ replace .File.ContentBaseName "-" " " | title }}"
date: {{ .Date }}
tested: YYYY-MM-DD                 # day the verdict run happened
draft: true                        # set false only when approved for publishing
claim: "One sentence: the claim exactly as its source makes it."
verdict: INCONCLUSIVE              # REJECTED | NO-EDGE | INCONCLUSIVE | PASSED | DESCRIPTIVE (data/verdicts.toml)
verdict_line: "One sentence: the result and the main reason."
summary: "Two sentences for the case list, search engines and link previews."
market: "MNQ futures"
data: "Instrument, bar size, session, development period, validation period (and whether it was opened)."
source:
  name: "Who made the claim and where (paper, book, video, post), with date"
  url: ""                          # public link if one exists
  note: ""
preregistration:
  status: internal                 # public | internal | none
  date: YYYY-MM-DD                 # day the test plan was written
  link: ""                         # public plan, if status is public
trials: "How many versions were tested, counting every one"
failure-modes: []                  # e.g. ["look-ahead"], ["base-rate"], ["bar-artifact"], ["costs"], ["multiple-testing"]
code: "Not yet published."
code_path: ""                      # e.g. code/<slug>, once the code is copied into the repository
toc: true
ticker: "Short name"               # 2-3 words for the verdict strip under the header
readout:                           # the one number that carries the verdict (big panel + strip)
  value: "0 / 12"
  label: "versions make money after costs"
figures:                           # 3-4 claimed-vs-found strips; alarm: true paints a misleading number red
  - label: "Claimed"
    value: ""
    note: ""
  - label: "Found"
    value: ""
    note: ""
---

## The claim and where it comes from

What exactly is claimed, by whom, with what evidence. Quote the claimed numbers and cite where in
the source they appear. Why the claim is popular or worth testing.

## Red flags before any test

What was visible before testing (if anything): data problems, look-ahead, arithmetic, survivorship.
Only list what was recorded before the result.

## What was tested

Market, bars, session, the rule in plain words, how the source's rule was translated, fills, costs,
and the list of versions fixed in advance.

## The gates, fixed before testing

| Gate | Rule | Why this strict |
|---|---|---|
| Pre-registration | | |
| Development / validation split | | |
| Multiple testing | | |
| Costs | | |
| Random baseline | | |
| Stability | | |
| Sample size | | |
| Look-ahead | | |

## Results

Lead with the verdict in one sentence, then the chart, then the table, then what the table says.

Charts: put the SVG and its CSV in this folder and use the chart shortcode (see README.md).

## Why it passed or failed

The mechanism, in plain words. For a failure, the diagnostic that shows where any apparent profit
came from (baseline, look-ahead version, tick check, random walk).

## What this does not rule out

Power (the smallest edge the test could detect), other markets and periods, bar resolution,
interpretation choices, reused data.

## Deviations from the plan

Every change after the plan was written, with its reason, or "None".

## Sources for every number

| Number(s) | Source |
|---|---|
| | study file, table or section |

## Corrections

None so far.
