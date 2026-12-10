"""Protocol section 9: Monte Carlo on stored trade lists (descriptive, not evidence).

MC1 paper replication  iid bootstrap, 420 trades, 2% fixed-fractional risk (equity x (1 + 0.02 R))
MC2 block bootstrap    blocks of 20 consecutive trades (circular), same sizing
MC3 edge uncertainty   resample the whole trade list first (a plausible true world), then 420 from it
MC4 null               gross edge removed (trades demeaned before costs), costs kept
MC5 1 MNQ, one year    fixed size, trades/yr from the sample, $ P&L
"""
from __future__ import annotations

import numpy as np
import pandas as pd

N_SIMS, N_TRADES, RISK, BLOCK = 10_000, 420, 0.02, 20
PCTS = (5, 25, 50, 75, 95)


def _paths_iid(R: np.ndarray, rng, n_sims=N_SIMS, n=N_TRADES) -> np.ndarray:
    return R[rng.integers(0, len(R), size=(n_sims, n))]


def _paths_block(R: np.ndarray, rng, n_sims=N_SIMS, n=N_TRADES, b=BLOCK) -> np.ndarray:
    k = -(-n // b)
    starts = rng.integers(0, len(R), size=(n_sims, k))
    idx = (starts[:, :, None] + np.arange(b)[None, None, :]) % len(R)
    return R[idx.reshape(n_sims, -1)[:, :n]]


def _paths_double(R: np.ndarray, rng, n_sims=N_SIMS, n=N_TRADES) -> np.ndarray:
    world = rng.integers(0, len(R), size=(n_sims, len(R)))
    pick = rng.integers(0, len(R), size=(n_sims, n))
    return R[np.take_along_axis(world, pick, axis=1)]


def _equity_stats(Rp: np.ndarray) -> dict:
    growth = np.clip(1 + RISK * Rp, 0.0, None)
    eq = np.cumprod(growth, axis=1)
    eq0 = np.hstack([np.ones((len(eq), 1)), eq])
    dd = 1 - eq0 / np.maximum.accumulate(eq0, axis=1)
    final = eq[:, -1] - 1
    return {"final": np.percentile(final, PCTS) * 100, "maxdd": np.percentile(dd.max(axis=1), PCTS) * 100,
            "win": np.percentile((Rp > 0).mean(axis=1), PCTS) * 100, "p_profit": float((final > 0).mean()),
            "p_dd30": float((dd.max(axis=1) >= 0.30).mean()), "ruin50": float((eq0.min(axis=1) <= 0.5).mean())}


def run_mc(tr: pd.DataFrame, cost: float, seed: int, years: float) -> dict:
    rng = np.random.default_rng(seed)
    g = tr["gross"].to_numpy()
    stop = tr["stop_d"].to_numpy()
    R = (g - cost) / stop
    R0 = (g - g.mean() - cost) / stop
    out = {"n": len(tr), "mean_R": float(R.mean()), "mean_pts": float((g - cost).mean())}
    out["MC1"] = _equity_stats(_paths_iid(R, rng))
    out["MC2"] = _equity_stats(_paths_block(R, rng))
    out["MC3"] = _equity_stats(_paths_double(R, rng))
    out["MC4"] = _equity_stats(_paths_iid(R0, rng))
    # MC5: 1 MNQ, one year of trades, dollars
    per_year = max(1, int(round(len(tr) / years)))
    net = (g - cost) * 2.0
    yr = net[rng.integers(0, len(net), size=(N_SIMS, per_year))]
    cum = np.cumsum(yr, axis=1)
    dd = (np.maximum.accumulate(np.hstack([np.zeros((N_SIMS, 1)), cum]), axis=1)
          - np.hstack([np.zeros((N_SIMS, 1)), cum])).max(axis=1)
    out["MC5"] = {"trades": per_year, "pnl": np.percentile(cum[:, -1], PCTS), "maxdd": np.percentile(dd, PCTS),
                  "p_loss": float((cum[:, -1] < 0).mean())}
    # probability the TRUE mean is > 0, from the bootstrap of the mean (same information as the t-test)
    means = (g - cost)[rng.integers(0, len(g), size=(N_SIMS, len(g)))].mean(axis=1)
    out["p_mean_pos"] = float((means > 0).mean())
    return out


def fmt(label: str, res: dict) -> str:
    L = [f"### {label}", "", f"n = {res['n']} trades, mean {res['mean_pts']:+.2f} pts net C1 per trade, "
         f"mean R {res['mean_R']:+.3f}; bootstrap P(true mean > 0) = {res['p_mean_pos']:.1%}", "",
         "| sim (10,000 x 420 trades, 2% risk) | final return p5 / p25 / p50 / p75 / p95 | max DD p5 / p50 / p95 | "
         "win rate p50 | P(profit) | P(DD >= 30%) | P(equity <= 50%) |", "|---|---|---|---|---|---|---|"]
    names = {"MC1": "MC1 iid (paper method)", "MC2": "MC2 block 20", "MC3": "MC3 edge uncertainty",
             "MC4": "MC4 null (no gross edge)"}
    for k, nm in names.items():
        s = res[k]
        L.append(f"| {nm} | " + " / ".join(f"{x:+.0f}%" for x in s["final"]) + " | "
                 + " / ".join(f"{s['maxdd'][i]:.0f}%" for i in (0, 2, 4)) + f" | {s['win'][2]:.0f}% | "
                 f"{s['p_profit']:.1%} | {s['p_dd30']:.1%} | {s['ruin50']:.1%} |")
    m = res["MC5"]
    L += ["", f"MC5, 1 MNQ for one year ({m['trades']} trades): P&L p5 / p25 / p50 / p75 / p95 = "
          + " / ".join(f"${x:,.0f}" for x in m["pnl"]) + f"; max DD p50 ${m['maxdd'][2]:,.0f}, p95 "
          f"${m['maxdd'][4]:,.0f}; P(losing year) {m['p_loss']:.1%}", ""]
    return "\n".join(L)
