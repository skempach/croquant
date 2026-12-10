"""POST-HOC diagnostics on D only (DEVIATIONS.md D1). Information, not hypotheses; V is not touched.

  - regression: K200 re-run must reproduce the frozen screen number exactly
  - reading variants of the paper: fill at the signal close, trailing developing POC target,
    prior-day POC target (the classic 'return to value' reading)
  - SYN-B: i.i.d. bootstrap world (each RTH session's 1-min bars drawn WITH replacement), a true
    martingale up to the day's mean increment, unlike the permutation world (a bridge)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from data import World, _bars5, build_real
from engine import Cell, eligible_days, run_cell
from run import CACHE, D_RANGE, REPORTS
from stats import fmt_main, summarize


def bootstrap_world(w: World, seed: int) -> World:
    rng = np.random.default_rng(seed)
    m1 = {k: v.copy() for k, v in w.m1.items()}
    b5 = w.b5
    carry = 0.0                                   # keep the synthetic path continuous day to day
    last_z = 0
    for dy in w.days["rth"]:
        a, z = int(b5["i0"][dy.s]), int(b5["i1"][dy.e - 1])
        if a == 0:
            continue
        for k in ("o", "h", "l", "c"):            # shift the overnight stretch by the running carry
            m1[k][last_z:a] = w.m1[k][last_z:a] + carry
        o, h, l, c, v = (w.m1[k][a:z] for k in ("o", "h", "l", "c", "v"))
        prev_c = np.r_[w.m1["c"][a - 1], c[:-1]]
        gap, dh, dl, dc = o - prev_c, h - o, l - o, c - o
        p = rng.integers(0, z - a, size=z - a)
        gap, dh, dl, dc, v = gap[p], dh[p], dl[p], dc[p], v[p]
        start = m1["c"][a - 1]
        cl = start + np.cumsum(gap + dc)
        op = cl - dc
        m1["o"][a:z], m1["c"][a:z], m1["h"][a:z], m1["l"][a:z], m1["v"][a:z] = op, cl, op + dh, op + dl, v
        carry = cl[-1] - w.m1["c"][z - 1]
        last_z = z
    return World(m1, _bars5(m1), w.days)


def main() -> None:
    w = build_real()
    frozen = pd.read_pickle(CACHE / "trades_D_K200.pkl")
    again = run_cell(w, Cell("K200", 2.0), D_RANGE)
    assert np.allclose(frozen["gross"].to_numpy(), again["gross"].to_numpy()), "engine edit changed K200!"
    print("regression OK: K200 identical after the engine edit")

    rows = []
    days = eligible_days(w, Cell("x"), D_RANGE)
    for cell in (Cell("K200 (frozen reading)", 2.0), Cell("CLOSEFILL K200", 2.0, fill="close"),
                 Cell("TRAIL K200", 2.0, target="trail"), Cell("PPOC K200", 2.0, target="prior_poc"),
                 Cell("PPOC K500", 5.0, target="prior_poc"), Cell("PPOC NT", 2.0, target="prior_poc", tape=False),
                 Cell("CLOSEFILL LA-K200", 2.0, fill="close", lookahead=True)):
        tr = run_cell(w, cell, D_RANGE)
        rows.append(summarize(cell.name, tr, days))
        print(f"  {cell.name}: n {len(tr)} C1 {rows[-1]['mean_C1']:+.2f} t {rows[-1]['t']:+.2f}")
    syn = []
    for i in range(5):
        sw = bootstrap_world(w, 2000 + i)
        for cell in (Cell(f"SYNB{i}-K200", 2.0), Cell(f"SYNB{i}-LA-K200", 2.0, lookahead=True)):
            tr = run_cell(sw, cell, D_RANGE)
            syn.append(summarize(cell.name, tr, days))
            print(f"  {cell.name}: n {len(tr)} C0 {syn[-1]['mean_C0']:+.2f} t0 {syn[-1]['t_C0']:+.2f}")
    k = [r for r in syn if "LA" not in r["cell"]]
    la = [r for r in syn if "LA" in r["cell"]]
    lines = ["# Post-hoc diagnostics on D (DEVIATIONS D1) -- information only, not hypotheses", "",
             "Regression: K200 reproduced exactly after the engine edit.", "",
             "## Other readings of the paper's rule", "", fmt_main(rows), "",
             "## SYN-B: i.i.d. bootstrap random walk (5 seeds)", "",
             f"Mean over seeds, gross (C0) per trade: causal K200 {np.mean([r['mean_C0'] for r in k]):+.2f} pts, "
             f"look-ahead LA-K200 {np.mean([r['mean_C0'] for r in la]):+.2f} pts.", "", fmt_main(syn)]
    (REPORTS / "explore_D.md").write_text("\n".join(lines) + "\n", encoding="ascii")


if __name__ == "__main__":
    main()
