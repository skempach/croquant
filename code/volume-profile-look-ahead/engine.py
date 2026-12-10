"""Protocol sections 2-4: volume profile, tape speed, the rule, 1-min execution, controls."""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date

import numpy as np
import pandas as pd

from data import TICK, Day, World

PAPER_VOL = 8.49     # paper Table A.1 daily volatility, %
STOP_GRID = {"K015": 0.15, "K030": 0.30, "K050": 0.50, "K075": 0.75, "K100": 1.00, "K150": 1.50,
             "K200": 2.00, "K300": 3.00, "K500": 5.00}


@dataclass(frozen=True)
class Cell:
    name: str
    stop_pct: float = 2.00          # paper %, scaled by sigma (k = pct / 8.49)
    stop_mode: str = "sigma"        # sigma | atr | literal
    atr_mult: float = 1.5
    tape: bool = True
    tape_thr: float = 0.5
    tape_len: int = 5               # momentum window and volume MA length
    day: str = "rth"                # rth | globex
    bins: int = 50
    va: float = 0.70
    lookahead: bool = False         # target = final POC (paper's bias)
    thru: bool = False              # target needs a trade 1 tick through
    fill: str = "next"              # next (next bar open) | close (signal bar close) -- post-hoc diagnostic
    target: str = "dev"             # dev (fixed at signal) | trail | prior_poc -- post-hoc diagnostics


FAMILY = [Cell(n, p) for n, p in STOP_GRID.items()] + [
    Cell("NT", tape=False), Cell("ATR", stop_mode="atr"), Cell("G", day="globex")]
PRIMARY = "K200"


# ------------------------------------------------------------------ indicators
def profile(tp: np.ndarray, v: np.ndarray, lo: float, hi: float, bins: int, va: float):
    """Paper 3.2: returns (poc_price, val, vah)."""
    if hi <= lo:
        return lo, lo, hi
    w = (hi - lo) / bins
    k = np.clip(((tp - lo) / w).astype(np.int64), 0, bins - 1)
    vol = np.bincount(k, weights=v, minlength=bins)
    poc = int(np.argmax(vol))
    order = np.argsort(-vol, kind="stable")
    cum = np.cumsum(vol[order])
    n = int(np.searchsorted(cum, va * cum[-1])) + 1
    inc = order[:n]
    return lo + (poc + 0.5) * w, lo + inc.min() * w, lo + (inc.max() + 1) * w


def developing_poc(b5: dict, s: int, e: int, bins: int) -> np.ndarray:
    tp = (b5["h"][s:e] + b5["l"][s:e] + b5["c"][s:e]) / 3
    v = b5["v"][s:e]
    lo = np.minimum.accumulate(b5["l"][s:e])
    hi = np.maximum.accumulate(b5["h"][s:e])
    out = np.empty(e - s)
    for j in range(e - s):
        out[j] = profile(tp[:j + 1], v[:j + 1], lo[j], hi[j], bins, 0.7)[0]
    return out


def tape_speed(b5: dict, n: int) -> np.ndarray:
    c = pd.Series(b5["c"])
    v = pd.Series(b5["v"])
    mom = c - c.shift(n)
    ratio = v / v.rolling(n).mean()
    raw = np.sign(mom) * ratio
    return raw.rolling(3).mean().to_numpy()


def atr(b5: dict, n: int = 14) -> np.ndarray:
    c_prev = np.r_[np.nan, b5["c"][:-1]]
    tr = np.nanmax(np.vstack([b5["h"] - b5["l"], np.abs(b5["h"] - c_prev), np.abs(b5["l"] - c_prev)]), axis=0)
    return pd.Series(tr).rolling(n).mean().to_numpy()


def rtick(x: float) -> float:
    return round(x / TICK) * TICK


# ------------------------------------------------------------------ execution
def walk(m1: dict, i: int, iend: int, d: int, entry: float, stop_d: float, tgt: float,
         thru: bool = False) -> tuple[float, str, int]:
    """Walk 1-min bars [i, iend) from a fill at m1.o[i] = entry. d = +1 long, -1 short.
    Returns (exit price, reason, exit index)."""
    if d > 0:
        o, h, l, c = m1["o"][i:iend], m1["h"][i:iend], m1["l"][i:iend], m1["c"][i:iend]
        e, t = entry, np.broadcast_to(np.asarray(tgt, float), (iend - i,))
    else:
        o, h, l, c = -m1["o"][i:iend], -m1["l"][i:iend], -m1["h"][i:iend], -m1["c"][i:iend]
        e, t = -entry, -np.broadcast_to(np.asarray(tgt, float), (iend - i,))
    sp = e - stop_d
    ht = h >= (t + TICK if thru else t)
    hs = l <= sp
    any_ = hs | ht
    if not any_.any():
        return d * c[-1], "eod", iend - 1
    j = int(np.argmax(any_))
    if o[j] <= sp:
        px, why = o[j], "stop"
    elif o[j] >= t[j]:
        px, why = o[j], "target"
    elif hs[j]:
        px, why = sp, "stop"
    else:
        px, why = t[j], "target"
    return d * px, why, i + j


# ------------------------------------------------------------------ the rule
@dataclass
class Prepared:
    """Per-cell precomputation shared by the rule and its controls."""
    tape: np.ndarray
    atr: np.ndarray


def prepare(w: World, cell: Cell) -> Prepared:
    return Prepared(tape_speed(w.b5, cell.tape_len), atr(w.b5))


def run_cell(w: World, cell: Cell, period: tuple[date, date], prep: Prepared | None = None) -> pd.DataFrame:
    prep = prep or prepare(w, cell)
    b5, m1 = w.b5, w.m1
    k = cell.stop_pct / PAPER_VOL
    rows = []
    for dy in w.days[cell.day]:
        if not (period[0] <= dy.day <= period[1]) or np.isnan(dy.sigma):
            continue
        tp_p = (b5["h"][dy.ps:dy.pe] + b5["l"][dy.ps:dy.pe] + b5["c"][dy.ps:dy.pe]) / 3
        ppoc, pval, pvah = profile(tp_p, b5["v"][dy.ps:dy.pe], b5["l"][dy.ps:dy.pe].min(),
                                b5["h"][dy.ps:dy.pe].max(), cell.bins, cell.va)
        if cell.target == "prior_poc":
            tg_all = np.full(dy.e - dy.s, ppoc)
        elif cell.lookahead:
            tp = (b5["h"][dy.s:dy.e] + b5["l"][dy.s:dy.e] + b5["c"][dy.s:dy.e]) / 3
            fpoc = profile(tp, b5["v"][dy.s:dy.e], b5["l"][dy.s:dy.e].min(), b5["h"][dy.s:dy.e].max(),
                           cell.bins, cell.va)[0]
            tg_all = np.full(dy.e - dy.s, fpoc)
        else:
            tg_all = developing_poc(b5, dy.s, dy.e, cell.bins)
        iend = int(b5["i1"][dy.e - 1])
        for t in range(dy.s, dy.e - 1):
            c = b5["c"][t]
            tg = tg_all[t - dy.s]
            ts = prep.tape[t]
            if c <= pval and (not cell.tape or ts >= cell.tape_thr) and tg > c:
                d = 1
            elif c >= pvah and (not cell.tape or -ts >= cell.tape_thr) and tg < c:
                d = -1
            else:
                continue
            f = t + 1
            entry = b5["o"][f] if cell.fill == "next" else b5["c"][t]
            tgt = rtick(tg)
            if d * (tgt - entry) <= 0:
                continue                                   # open already at/through the target
            if cell.stop_mode == "sigma":
                sd = k * dy.sigma * entry
            elif cell.stop_mode == "atr":
                sd = cell.atr_mult * prep.atr[t]
            else:
                sd = cell.stop_pct / 100 * entry
            sd = max(TICK, rtick(sd))
            i0 = int(b5["i0"][f])
            tpath = tgt
            if cell.target == "trail":        # developing POC as of the last completed 5-min bar
                tpath = np.empty(iend - i0)
                for u in range(f, dy.e):
                    a, z = int(b5["i0"][u]) - i0, int(b5["i1"][u]) - i0
                    tpath[a:z] = rtick(tg_all[u - 1 - dy.s])
            px, why, _ = walk(m1, i0, iend, d, entry, sd, tpath, cell.thru)
            rows.append({"day": dy.day, "dir": d, "sig_tmin": int(b5["tmin"][t]), "fill_bar": f,
                         "entry": entry, "stop_d": sd, "tgt_d": abs(tgt - entry), "exit": px,
                         "why": why, "gross": d * (px - entry), "s": dy.s, "e": dy.e})
            break
    return pd.DataFrame(rows)


def eligible_days(w: World, cell: Cell, period: tuple[date, date]) -> list[Day]:
    return [d for d in w.days[cell.day] if period[0] <= d.day <= period[1] and not np.isnan(d.sigma)]


# ------------------------------------------------------------------ controls (section 6)
def control_draws(w: World, trades: pd.DataFrame, kind: str, n: int, seed: int, cost: float) -> np.ndarray:
    """F1: random fill bar in the day + random direction; F2: same fill bar, random direction.
    Same stop and target distances. Returns n draws of the mean net P&L per trade."""
    rng = np.random.default_rng(seed)
    b5, m1 = w.b5, w.m1
    tr = trades.to_dict("records")
    out = np.empty(n)
    for r in range(n):
        tot = 0.0
        for x in tr:
            f = int(rng.integers(x["s"] + 1, x["e"])) if kind == "F1" else x["fill_bar"]
            d = 1 if rng.random() < 0.5 else -1
            entry = b5["o"][f]
            iend = int(b5["i1"][x["e"] - 1])
            px, _, _ = walk(m1, int(b5["i0"][f]), iend, d, entry, x["stop_d"], entry + d * x["tgt_d"])
            tot += d * (px - entry)
        out[r] = tot / len(tr) - cost
    return out


def with_(cell: Cell, **kw) -> Cell:
    return replace(cell, **kw)
