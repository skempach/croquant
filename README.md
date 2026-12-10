# CroQuant

**Popular trading claims, tested with rules fixed before the test. Most of them fail.**

🌐 **[skempach.github.io/croquant](https://skempach.github.io/croquant/)** · 🇭🇷 [Hrvatski](https://skempach.github.io/croquant/hr/)

Every week someone posts a strategy with a 70% win rate or a Sharpe ratio of 4. CroQuant tests
claims like that properly: the plan is written down first, recent years of data stay sealed until
the end, the rule has to beat random entries, costs are realistic, and every version tried is
counted. The verdict is published either way, and every number on the site traces back to a file
from the study.

*Popularne trading tvrdnje, testirane pravilima zadanima prije testa. Većina ih ne prođe.*

## Verdicts so far

| Case | Verdict | What went wrong |
|---|---|---|
| [Twenty indicators from five SSRN papers, traded intraday](https://skempach.github.io/croquant/cases/ssrn-indicators-intraday/) | Rejected | 60 tries, none passed; the best-looking group lost money on sealed years ([multiple testing](https://skempach.github.io/croquant/failure-modes/multiple-testing/)) |
| [Volume profile mean reversion](https://skempach.github.io/croquant/cases/volume-profile-look-ahead/) | Rejected | The backtest's target used data from later in the day ([look-ahead bias](https://skempach.github.io/croquant/failure-modes/look-ahead/)) |
| [Overnight high gets touched 80% of the time](https://skempach.github.io/croquant/cases/onbox-overnight-high/) | No edge | True, but so is any level at the same distance ([base-rate illusion](https://skempach.github.io/croquant/failure-modes/base-rate/)) |
| [Opening-range breakout with a 5-point trailing stop](https://skempach.github.io/croquant/cases/orb-trailing-stop/) | Rejected | 1-minute bars invented the profit; real ticks erased it ([bar-resolution artifact](https://skempach.github.io/croquant/failure-modes/bar-resolution/)) |

Want your own backtest checked? Start with the [ten-question checklist](https://skempach.github.io/croquant/checklist/).

## Suggest a claim

Know a strategy that sounds too good to be true? [Open a suggestion](https://github.com/skempach/croquant/issues/new/choose)
with the rule, the number claimed and a public link to where it was claimed. Croatian is fine.

## Not advice

Everything here is research and education, not investment advice and not a trading signal. A
"passed" verdict means "survived these tests on this data", not "trade this". See the
[full disclaimer](https://skempach.github.io/croquant/disclaimer/).

## What is in this repository

The site is built with [Hugo](https://gohugo.io/). Most folder names are Hugo's own.

| Folder | What it holds |
|---|---|
| `content/` | All the writing: pages and case files, English (`*.md`) and Croatian (`*.hr.md`) |
| `charts/` | Python scripts that draw every chart, holding each plotted number with its source |
| `code/` | Study code, where it is mine to publish |
| `layouts/` | HTML templates |
| `assets/` | Stylesheet and the small site script |
| `static/` | Fonts and link-preview images, copied as-is |
| `data/` | Verdict labels and the checklist questions |
| `i18n/` | Interface text, one file per language |
| `archetypes/` | Templates for a new case file or test plan |
| `tools/` | The site checker and the link-preview card generator |
| `.github/` | The deploy workflow and the suggestion form |
| `hugo.toml` | Site settings: address, menus, languages |

## License

Code: [MIT](LICENSE). Writing, charts and their data tables: [CC BY 4.0](LICENSE-CONTENT.md).
No raw market data is published here.

---

## Working on the site

### Add a case file

1. `hugo new content cases/<short-slug>` creates `content/cases/<short-slug>/index.md` from
   `archetypes/cases/index.md`.
2. Fill in the front matter and the sections. Every number must trace to a study file; list it
   in "Sources for every number". Allowed verdicts are in `data/verdicts.toml`.
3. Charts: write a small script in `charts/` that holds the plotted numbers (with their source)
   and writes `<name>.svg` and `<name>.csv` (plus `.hr.svg` / `.hr.csv`) into the case folder.
   Then in the Markdown:

       {{</* chart svg="<name>.svg" data="<name>.csv" caption="..." */>}}

   The CSV is shown under the chart as a table ("Show the numbers"). Aggregated numbers only,
   never raw market data.
4. Tag the failure mode in `failure-modes: [...]`. A new mode also needs
   `content/failure-modes/<mode>/_index.md` (and `_index.hr.md`).
5. Write the Croatian version as `index.hr.md`, with exactly the same numbers. Keep trading terms
   in English with Croatian grammar ("po tradeu", "trailing stopom"). Then run
   `python charts/loc.py` (non-breaking spaces) and `python tools/make_cards.py` (preview cards).
6. Set `draft: false` when it is approved.

### Preview and check

    hugo server -D                         # preview at http://localhost:1313/croquant/
    python tools/check_site.py             # privacy, data, translation, link and disclaimer checks
    python tools/check_site.py --publish   # stricter: also fails on TODOs and placeholders

`tools/private_patterns.txt` holds private privacy patterns. It is gitignored and must stay that
way; the checker fails if it is ever tracked.

### Publish

Pushing to `main` builds, checks and deploys via `.github/workflows/pages.yml`. If the check
fails, nothing is deployed and the previous version stays live. Own domain later: add
`static/CNAME` with the domain, set `baseURL` in `hugo.toml`, and add the DNS records GitHub Pages
lists.
