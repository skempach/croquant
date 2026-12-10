"""Statistics: Newey-West t, Holm, HAC alpha, DSR, per-cell summary. (nw/holm/alpha shared with the
author's earlier studies.)"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats as sps

COSTS = {"C0": 0.0, "C1": 1.25, "C2": 2.50}


def nw_var_mean(x: np.ndarray, lags: int = 5) -> float:
    n = len(x)
    u = x - x.mean()
    s = u @ u / n
    for l in range(1, lags + 1):
        s += 2 * (1 - l / (lags + 1)) * (u[l:] @ u[:-l]) / n
    return s / n


def nw_t(x: np.ndarray) -> float:
    if len(x) < 3:
        return float("nan")
    v = nw_var_mean(x)
    return float(x.mean() / math.sqrt(v)) if v > 0 else 0.0


def norm_sf(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2))


def alpha_t(y: np.ndarray, x: np.ndarray, lags: int = 5) -> tuple[float, float, float]:
    X = np.column_stack([np.ones_like(x), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    u = y - X @ beta
    xu = X * u[:, None]
    S = xu.T @ xu
    for l in range(1, lags + 1):
        g = xu[l:].T @ xu[:-l]
        S += (1 - l / (lags + 1)) * (g + g.T)
    bread = np.linalg.inv(X.T @ X)
    cov = bread @ S @ bread
    return float(beta[0]), float(beta[1]), float(beta[0] / math.sqrt(cov[0, 0]))


def holm(pvals: list[float], alpha: float) -> list[bool]:
    order = np.argsort(pvals)
    m = len(pvals)
    reject = [False] * m
    for rank, i in enumerate(order):
        if pvals[i] <= alpha / (m - rank):
            reject[i] = True
        else:
            break
    return reject


def dsr(x: np.ndarray, n_trials: int, var_sr: float) -> float:
    """Deflated Sharpe ratio (Bailey & Lopez de Prado 2014), per-observation Sharpe."""
    sr = x.mean() / x.std(ddof=1)
    g = 0.5772156649
    z = sps.norm.ppf
    sr0 = math.sqrt(var_sr) * ((1 - g) * z(1 - 1 / n_trials) + g * z(1 - 1 / (n_trials * math.e)))
    sk, ku = sps.skew(x), sps.kurtosis(x, fisher=False)
    den = math.sqrt(max(1e-12, 1 - sk * sr + (ku - 1) / 4 * sr * sr))
    return float(sps.norm.cdf((sr - sr0) * math.sqrt(len(x) - 1) / den))


def summarize(name: str, tr: pd.DataFrame, days: list, ctrl: dict | None = None) -> dict:
    """tr: trades of one cell; days: the eligible Day list of the period (for the daily series)."""
    r: dict = {"cell": name, "n": len(tr), "days": len(days)}
    if len(tr) == 0:
        return r
    years = (days[-1].day - days[0].day).days / 365.25
    r["per_year"] = len(tr) / years
    g = tr["gross"].to_numpy()
    for k, c in COSTS.items():
        r[f"mean_{k}"] = float((g - c).mean())
    net = g - COSTS["C1"]
    r["t"] = nw_t(net)
    r["p"] = norm_sf(r["t"])
    r["t_C0"] = nw_t(g)
    r["win"] = float((net > 0).mean())
    wins, losses = net[net > 0], net[net <= 0]
    r["avg_win"] = float(wins.mean()) if len(wins) else 0.0
    r["avg_loss"] = float(losses.mean()) if len(losses) else 0.0
    r["pf"] = float(wins.sum() / -losses.sum()) if losses.sum() < 0 else float("inf")
    mix = tr["why"].value_counts(normalize=True)
    r["target"], r["stop"], r["eod"] = (float(mix.get(k, 0.0)) for k in ("target", "stop", "eod"))
    r["long"] = float((tr["dir"] > 0).mean())
    r["stop_pts"] = float(tr["stop_d"].median())
    r["tgt_pts"] = float(tr["tgt_d"].median())
    yrs = pd.Series(net, index=[d.year for d in tr["day"]])
    r["years"] = {int(y): float(v) for y, v in yrs.groupby(level=0).mean().items()}
    r["years_n"] = {int(y): int(v) for y, v in yrs.groupby(level=0).size().items()}
    # daily series (no-trade days = 0)
    pnl = dict(zip(tr["day"], net))
    daily = np.array([pnl.get(d.day, 0.0) for d in days])
    bh = np.array([d.bh for d in days])
    r["sharpe"] = float(daily.mean() / daily.std(ddof=1) * math.sqrt(252)) if daily.std() > 0 else 0.0
    eq = np.cumsum(daily)
    r["maxdd"] = float((np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]).max())
    r["total"] = float(eq[-1])
    a, b, ta = alpha_t(daily, bh)
    r.update(alpha=a, beta=b, t_alpha=ta)
    if ctrl:
        for k, draws in ctrl.items():
            obs = r["mean_C1"]
            r[f"{k}_p"] = float((1 + (draws >= obs).sum()) / (len(draws) + 1))
            r[f"{k}_q95"] = float(np.quantile(draws, 0.95))
            r[f"{k}_mean"] = float(draws.mean())
    r["_net"] = net
    r["_daily"] = daily
    return r


def fmt_main(rows: list[dict], extra: list[str] = ()) -> str:
    head = ("| cell | n | /yr | C1 mean | t | p | C0 mean | C2 mean | win | PF | tgt/stop/eod | stop pts | "
            "tgt pts | Sharpe | maxDD | alpha t |" + "".join(f" {e} |" for e in extra))
    out = [head, "|" + "---|" * (16 + len(extra))]
    for r in rows:
        if r["n"] == 0:
            out.append(f"| {r['cell']} | 0 |" + " |" * (14 + len(extra)))
            continue
        out.append(
            f"| {r['cell']} | {r['n']} | {r['per_year']:.0f} | {r['mean_C1']:+.2f} | {r['t']:+.2f} | "
            f"{r['p']:.3f} | {r['mean_C0']:+.2f} | {r['mean_C2']:+.2f} | {r['win']:.0%} | {r['pf']:.2f} | "
            f"{r['target']:.0%}/{r['stop']:.0%}/{r['eod']:.0%} | {r['stop_pts']:.1f} | {r['tgt_pts']:.1f} | "
            f"{r['sharpe']:+.2f} | {r['maxdd']:.0f} | {r['t_alpha']:+.2f} |"
            + "".join(f" {r.get(e, '')} |" for e in extra))
    return "\n".join(out)


def fmt_years(rows: list[dict]) -> str:
    ys = sorted({y for r in rows for y in r.get("years", {})})
    out = ["| cell | " + " | ".join(str(y) for y in ys) + " |", "|" + "---|" * (len(ys) + 1)]
    for r in rows:
        if r["n"] == 0:
            continue
        out.append(f"| {r['cell']} | " + " | ".join(
            f"{r['years'][y]:+.1f} ({r['years_n'][y]})" if y in r["years"] else "-" for y in ys) + " |")
    return "\n".join(out)
