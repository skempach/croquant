# Code: volume profile mean reversion, look-ahead test

The code behind the case file
[Volume profile mean reversion: a Sharpe of 4 built on data from later in the day](../../content/cases/volume-profile-look-ahead/index.md).
It is the code as it was run, with one change: the path to the data file is now a setting.

**No market data is included.** Exchange data cannot be republished. To rerun the study you need
your own 1-minute MNQ data, so expect small differences from the published numbers if your data
comes from another vendor.

## What each file does

| File | Role |
|---|---|
| `data.py` | Loads 1-minute bars, back-adjusts the continuous contract at each quarterly roll, builds 5-minute bars and the regular-session and Globex day windows |
| `engine.py` | Volume profile (POC, value area), tape speed, the rule, execution on 1-minute bars, the random controls |
| `stats.py` | Newey-West t, Holm correction, alpha against buy and hold, deflated Sharpe ratio, summary tables |
| `run.py` | The stages: `screen` (12 versions + controls + diagnostics), `robust`, `validate` (runs once, only for survivors), `mc` (Monte Carlo) |
| `explore.py` | The post-hoc diagnostics (deviation D1 in the case file): other readings of the paper and the second random-walk world |
| `mc.py` | The Monte Carlo used to show why the paper's "100% probability of profit" means nothing |
| `test_engine.py` | Hand-checked tests of the profile, the 1-minute execution and tape speed, on toy inputs (no data needed) |

## Running it

Python 3.11 or newer with `numpy`, `pandas`, `scipy` and `pandas_market_calendars`.

```
python test_engine.py                 # no data needed
set MNQ_1M_CSV=path\to\your\mnq_1m.csv   (Windows)   or   export MNQ_1M_CSV=path/to/your/mnq_1m.csv
python run.py screen                  # writes reports/screen_D.md
python explore.py                     # writes reports/explore_D.md
python run.py mc                      # writes reports/monte_carlo.md
```

`run.py robust` and `run.py validate` stop by design when there are no survivors, which is what
happened: no version passed, so the validation period was never opened.

## Expected data format

One continuous MNQ series of 1-minute bars from September 2019 to September 2026:

- semicolon-separated, one header row;
- column 1: the bar's **open** time in UTC, formatted `YYYY-MM-DD HH:MM:SS.fff`;
- columns 3, 4, 6, 7 and 9: open, high, low, close and volume (counting from 1). Other columns are ignored.

This is the layout of a Quantower history export. For another source, change `load_1m` in `data.py`.

## License

MIT, like all code in this repository: see `LICENSE` at the repository root.
