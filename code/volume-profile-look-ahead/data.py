"""Protocol section 1: back-adjusted 1-min stream -> clock-aligned 5-min bars, day definitions.

`load_1m`, `back_adjust`, `full_sessions`, `expiry_week` are shared with the author's earlier
studies on the same data.

DATA IS NOT INCLUDED. Market data cannot be republished, so point the environment variable
MNQ_1M_CSV at your own 1-minute MNQ export (see README.md for the expected format).

World = everything the engine needs, for the real data or a synthetic path:
  m1: o h l c v (float64), tmin (int64 minutes since epoch, ET wall clock)
  b5: o h l c v, i0 i1 (1-min index range of each 5-min bar), tmin (bar open, ET)
  days: dict name -> list of Day (RTH or Globex definition)
No strategy returns are computed here.
"""
from __future__ import annotations

import os
import pickle
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache"
SRC = Path(os.environ.get("MNQ_1M_CSV", ""))      # your own 1-minute MNQ export; see README.md
ET = "America/New_York"
QUARTERLY = (3, 6, 9, 12)
TICK = 0.25


def expiry_week(d: date) -> bool:
    if d.month not in QUARTERLY:
        return False
    first = date(d.year, d.month, 1)
    third_friday = first + pd.Timedelta(days=(4 - first.weekday()) % 7 + 14)
    return third_friday - pd.Timedelta(days=4) <= d <= third_friday


def load_1m() -> pd.DataFrame:
    if not SRC.is_file():
        raise SystemExit("Set MNQ_1M_CSV to your own 1-minute MNQ CSV export (see README.md).")
    df = pd.read_csv(SRC, sep=";", usecols=[0, 2, 3, 5, 6, 8],
                     names=["t", "open", "high", "low", "close", "volume"], header=0)
    df["t"] = pd.to_datetime(df["t"], format="%Y-%m-%d %H:%M:%S.%f").dt.tz_localize("UTC")
    df = df.sort_values("t").reset_index(drop=True)
    if df["t"].duplicated().any():
        raise ValueError("duplicate timestamps")
    return df


def back_adjust(df: pd.DataFrame) -> pd.DataFrame:
    et = df["t"].dt.tz_convert(ET)
    is_start = (et.dt.hour == 18) & (et.dt.minute == 0)
    trade_day = (et + pd.Timedelta(hours=6)).dt.date
    starts = np.flatnonzero(is_start.to_numpy() & trade_day.map(expiry_week).to_numpy())
    starts = starts[starts > 0]
    gaps = df["open"].to_numpy()[starts] - df["close"].to_numpy()[starts - 1]
    print(f"expiry-week session starts: {len(starts)}, |gap| mean {np.abs(gaps).mean():.2f} pts")
    offset = np.zeros(len(df))
    for s, g in zip(starts, gaps):
        offset[:s] += g              # shift everything before the switch onto the new contract
    out = df.copy()
    for c in ("open", "high", "low", "close"):
        out[c] = out[c] + offset
    return out


def full_sessions() -> set[date]:
    sched = mcal.get_calendar("NYSE").schedule(start_date="2019-09-01", end_date="2026-09-30")
    close_et = sched["market_close"].dt.tz_convert(ET)
    full = sched[(close_et.dt.hour == 16) & (close_et.dt.minute == 0)]
    return set(full.index.date)


def nyse_days() -> list[date]:
    sched = mcal.get_calendar("NYSE").schedule(start_date="2019-09-01", end_date="2026-09-30")
    return list(sched.index.date)


@dataclass
class Day:
    day: date
    s: int            # first 5-min bar of the trading window
    e: int            # one past the last 5-min bar of the trading window
    ps: int           # prior day's window (for the prior value area)
    pe: int
    sigma: float      # daily log-return sd from the prior <= 60 sessions (nan if < 20)
    bh: float = 0.0   # buy and hold over the window, points (open of s -> last close)


@dataclass
class World:
    m1: dict
    b5: dict
    days: dict = field(default_factory=dict)


def _bars5(m1: dict) -> dict:
    key = m1["tmin"] // 5
    brk = np.r_[0, np.flatnonzero(np.diff(key)) + 1]
    end = np.r_[brk[1:], len(key)]
    b5 = {
        "o": m1["o"][brk], "c": m1["c"][end - 1],
        "h": np.maximum.reduceat(m1["h"], brk), "l": np.minimum.reduceat(m1["l"], brk),
        "v": np.add.reduceat(m1["v"], brk), "i0": brk, "i1": end, "tmin": key[brk] * 5,
    }
    return b5


def _dates(tmin: np.ndarray) -> np.ndarray:
    return (tmin // 1440).astype(np.int64)          # ET calendar day number


def define_days(w: World, full: set[date], nyse: list[date]) -> None:
    """RTH days: 5-min bars opening 09:30..15:55 ET on a full NYSE session.
    Globex days: bars opening 18:00 ET (prior evening) .. 16:55 ET of the trade date."""
    b5 = w.b5
    tod = b5["tmin"] % 1440
    dnum = _dates(b5["tmin"])
    epoch = date(1970, 1, 1)
    nyse_num = np.array([(d - epoch).days for d in nyse])
    prev_nyse = {int(nyse_num[i]): int(nyse_num[i - 1]) for i in range(1, len(nyse_num))}
    full_num = {(d - epoch).days for d in full}

    # --- RTH windows
    rth = (tod >= 570) & (tod <= 955)
    idx = np.flatnonzero(rth)
    win: dict[int, tuple[int, int]] = {}
    brk = np.r_[0, np.flatnonzero(np.diff(dnum[idx])) + 1, len(idx)]
    for a, b in zip(brk[:-1], brk[1:]):
        s, e = idx[a], idx[b - 1] + 1
        d = int(dnum[s])
        if d in full_num and tod[s] == 570 and tod[e - 1] == 955 and e - s == 78:
            win[d] = (int(s), int(e))
    # --- Globex windows (trade date = ET date + 6 h)
    gnum = _dates(b5["tmin"] + 360)
    gtod = tod
    gidx = np.flatnonzero((gtod >= 1080) | (gtod <= 1015))       # 18:00..23:55 and 00:00..16:55
    gwin: dict[int, tuple[int, int]] = {}
    brk = np.r_[0, np.flatnonzero(np.diff(gnum[gidx])) + 1, len(gidx)]
    for a, b in zip(brk[:-1], brk[1:]):
        s, e = gidx[a], gidx[b - 1] + 1
        d = int(gnum[s])
        if d in full_num and gtod[s] == 1080 and gtod[e - 1] == 1015:
            gwin[d] = (int(s), int(e))

    # --- daily sigma from 16:00 closes of full RTH sessions (back-adjusted)
    rth_days = sorted(win)
    closes = np.array([b5["c"][win[d][1] - 1] for d in rth_days])
    lr = np.r_[np.nan, np.diff(np.log(closes))]
    sig = {}
    for i, d in enumerate(rth_days):
        past = lr[max(1, i - 60):i]
        sig[d] = float(np.std(past, ddof=1)) if len(past) >= 20 else float("nan")

    for name, wins in (("rth", win), ("globex", gwin)):
        out = []
        for d in sorted(wins):
            p = prev_nyse.get(d)
            if p is None or p not in wins or d not in sig:
                continue
            s, e = wins[d]
            ps, pe = wins[p]
            out.append(Day(epoch + pd.Timedelta(days=d), s, e, ps, pe, sig[d],
                           float(b5["c"][e - 1] - b5["o"][s])))
        w.days[name] = out
    print(f"RTH windows {len(win)}, tradable RTH days {len(w.days['rth'])}; "
          f"Globex windows {len(gwin)}, tradable Globex days {len(w.days['globex'])}")


def build_real() -> World:
    path = CACHE / "world_real.pkl"
    if path.exists():
        m1, b5, days = pickle.loads(path.read_bytes())
        return World(m1, b5, {k: [Day(**d) for d in v] for k, v in days.items()})
    df = back_adjust(load_1m())
    et = df["t"].dt.tz_convert(ET).dt.tz_localize(None)
    m1 = {"o": df["open"].to_numpy(float), "h": df["high"].to_numpy(float),
          "l": df["low"].to_numpy(float), "c": df["close"].to_numpy(float),
          "v": df["volume"].to_numpy(float), "tmin": et.to_numpy().astype("datetime64[m]").astype(np.int64)}
    order = np.argsort(m1["tmin"], kind="stable")          # DST fall-back repeats an hour in ET
    if not np.all(order == np.arange(len(order))):
        print("note: ET clock not monotone (DST fall-back hour); bars kept in UTC order")
    w = World(m1, _bars5(m1))
    define_days(w, full_sessions(), nyse_days())
    CACHE.mkdir(exist_ok=True)
    path.write_bytes(pickle.dumps((w.m1, w.b5, {k: [vars(d) for d in v] for k, v in w.days.items()})))
    return w


if __name__ == "__main__":
    w = build_real()
    r = w.days["rth"]
    print(f"first {r[0].day} last {r[-1].day}; sigma nan days {sum(np.isnan(d.sigma) for d in r)}")
    print(f"median sigma {np.nanmedian([d.sigma for d in r]):.4f}; 5-min bars {len(w.b5['o'])}")
