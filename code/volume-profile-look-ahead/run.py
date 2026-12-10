"""Stages (protocol sections 6-9):

  python run.py screen      D only: 12 cells + controls + diagnostics -> reports/screen_D.md
  python run.py robust      D only: neighbours of the survivors       -> reports/robust_D.md
  python run.py validate    V, once, survivors only                    -> reports/validate_V.md
  python run.py mc          Monte Carlo on the stored trade lists      -> reports/monte_carlo.md
"""
from __future__ import annotations

import json
import math
import pickle
import sys
import time
from datetime import date

import numpy as np

from data import CACHE, ROOT, World, _bars5, build_real
from engine import FAMILY, PRIMARY, STOP_GRID, Cell, control_draws, eligible_days, prepare, run_cell, with_
from stats import COSTS, dsr, fmt_main, fmt_years, holm, summarize

REPORTS = ROOT / "reports"
D_RANGE = (date(2019, 9, 13), date(2022, 12, 30))
V_RANGE = (date(2023, 1, 3), date(2026, 9, 18))
N_CTRL = 199


def seed_of(name: str, kind: str) -> int:
    return sum(ord(ch) * 31 ** i for i, ch in enumerate(name + kind)) % 2**31


def evaluate(w: World, cell: Cell, period, controls: bool, tag: str) -> tuple[dict, object]:
    tr = run_cell(w, cell, period, prepare(w, cell))
    days = eligible_days(w, cell, period)
    ctrl = None
    if controls and len(tr) >= 10:
        ctrl = {k: control_draws(w, tr, k, N_CTRL, seed_of(cell.name, k), COSTS["C1"]) for k in ("F1", "F2")}
    r = summarize(cell.name, tr, days, ctrl)
    tr.to_pickle(CACHE / f"trades_{tag}_{cell.name}.pkl")
    return r, tr


# ------------------------------------------------------------------ synthetic world (diagnostic SYN)
def synthetic_world(w: World, seed: int) -> World:
    """Each RTH session's 1-min bars permuted (gap, high/low/close vs open, volume move together),
    path rebuilt from the real 09:29 close. Day totals are unchanged; the path order is random."""
    rng = np.random.default_rng(seed)
    m1 = {k: v.copy() for k, v in w.m1.items()}
    b5 = w.b5
    for dy in w.days["rth"]:
        a, z = int(b5["i0"][dy.s]), int(b5["i1"][dy.e - 1])
        if a == 0:
            continue
        o, h, l, c, v = (w.m1[k][a:z] for k in ("o", "h", "l", "c", "v"))
        prev_c = np.r_[w.m1["c"][a - 1], c[:-1]]
        gap, dh, dl, dc = o - prev_c, h - o, l - o, c - o
        p = rng.permutation(z - a)
        gap, dh, dl, dc, v = gap[p], dh[p], dl[p], dc[p], v[p]
        start = w.m1["c"][a - 1]
        cl = start + np.cumsum(gap + dc)
        op = cl - dc
        m1["o"][a:z], m1["c"][a:z], m1["h"][a:z], m1["l"][a:z], m1["v"][a:z] = op, cl, op + dh, op + dl, v
    sw = World(m1, _bars5(m1), w.days)
    assert len(sw.b5["o"]) == len(b5["o"])
    return sw


# ------------------------------------------------------------------ stages
def screen() -> None:
    t0 = time.time()
    w = build_real()
    rows = []
    for cell in FAMILY:
        r, _ = evaluate(w, cell, D_RANGE, True, "D")
        rows.append(r)
        print(f"  {cell.name}: n {r['n']} C1 {r.get('mean_C1', float('nan')):+.2f} t {r.get('t', float('nan')):+.2f}"
              f"  ({time.time() - t0:.0f}s)")
    rej = holm([r.get("p", 1.0) for r in rows], 0.10)
    for r, h in zip(rows, rej):
        yrs = [r.get("years", {}).get(y, -1) for y in (2020, 2021, 2022)]
        checks = {"C2>0": r.get("mean_C2", -1) > 0, "2of3yrs": sum(v > 0 for v in yrs) >= 2,
                  ">=100": r["n"] >= 100, "F1": r.get("F1_p", 1) <= 0.05, "F2": r.get("F2_p", 1) <= 0.05}
        r["holm"] = "yes" if h else "no"
        r["verdict"] = "SURVIVOR" if h and all(checks.values()) else (
            "holm pass, fails " + ",".join(k for k, v in checks.items() if not v) if h else "-")
    survivors = [r["cell"] for r in rows if r["verdict"] == "SURVIVOR"]
    (CACHE / "survivors.json").write_text(json.dumps(survivors))
    sh = [r["_net"].mean() / r["_net"].std(ddof=1) for r in rows if r["n"] > 2]
    (CACHE / "d_trial_sharpes.json").write_text(json.dumps(sh))

    # ---- diagnostics (information only)
    diag = []
    for name, pct in STOP_GRID.items():
        r, _ = evaluate(w, Cell("LA-" + name, pct, lookahead=True), D_RANGE, False, "D")
        diag.append(r)
    for cell in (Cell("LIT", 2.0, stop_mode="literal"), Cell("THRU", 2.0, thru=True)):
        diag.append(evaluate(w, cell, D_RANGE, False, "D")[0])
    print(f"  diagnostics done ({time.time() - t0:.0f}s)")
    syn = []
    for i in range(5):
        sw = synthetic_world(w, 1000 + i)
        for cell in (Cell(f"SYN{i}-K200", 2.0), Cell(f"SYN{i}-LA-K200", 2.0, lookahead=True),
                     Cell(f"SYN{i}-LA-K500", 5.0, lookahead=True)):
            syn.append(evaluate(sw, cell, D_RANGE, False, "D")[0])
    print(f"  synthetic done ({time.time() - t0:.0f}s)")

    lines = [f"# Screen on D ({D_RANGE[0]} .. {D_RANGE[1]}) -- 12 cells, Holm 10%",
             "", f"Generated {date.today()} by code/run.py screen. Points per trade, 1 MNQ; C1 = 1.25 pt RT.",
             "p = one-sided NW p of the C1 mean. Sharpe = annualised daily series (no-trade days = 0).",
             "maxDD in points at 1 contract (x $2). F1/F2 = random-control p (199 draws).", "",
             fmt_main(rows, ["F1_p", "F2_p", "holm", "verdict"]), "", "## Yearly mean C1 per trade (trades)", "",
             fmt_years(rows), "", f"Survivors: {survivors or 'none'}", "",
             "## Controls (C1 mean of the 199 draws, and their 95th percentile)", "",
             "| cell | obs C1 | F1 mean | F1 q95 | F1 p | F2 mean | F2 q95 | F2 p | long share | median stop | median target |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "F1_p" in r:
            lines.append(f"| {r['cell']} | {r['mean_C1']:+.2f} | {r['F1_mean']:+.2f} | {r['F1_q95']:+.2f} | "
                         f"{r['F1_p']:.3f} | {r['F2_mean']:+.2f} | {r['F2_q95']:+.2f} | {r['F2_p']:.3f} | "
                         f"{r['long']:.0%} | {r['stop_pts']:.1f} | {r['tgt_pts']:.1f} |")
    lines += ["", "## Diagnostics (NOT hypotheses)", "",
              "LA-* = paper's look-ahead target (final full-session POC). LIT = literal 2% of price stop. "
              "THRU = target needs a trade 1 tick through.", "", fmt_main(diag), "",
              "## Synthetic random walk (5 permutation seeds, D sessions)", "",
              "Each session's 1-min bars randomly reordered: same day open/close, same bars, no real "
              "intraday structure. Any profit here is a construction artefact.", "", fmt_main(syn)]
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "screen_D.md").write_text("\n".join(lines) + "\n", encoding="ascii")
    pickle.dump({"family": [{k: v for k, v in r.items()} for r in rows], "diag": diag, "syn": syn},
                open(CACHE / "screen_D.pkl", "wb"))
    print(f"survivors: {survivors}  ({time.time() - t0:.0f}s)")


def neighbours(cell: Cell) -> list[Cell]:
    out = [with_(cell, name=f"{cell.name} bins25", bins=25), with_(cell, name=f"{cell.name} bins100", bins=100),
           with_(cell, name=f"{cell.name} va60", va=0.60), with_(cell, name=f"{cell.name} va80", va=0.80)]
    if cell.tape:
        out += [with_(cell, name=f"{cell.name} thr0.25", tape_thr=0.25),
                with_(cell, name=f"{cell.name} thr1.0", tape_thr=1.0),
                with_(cell, name=f"{cell.name} len3", tape_len=3), with_(cell, name=f"{cell.name} len10", tape_len=10)]
    for f in (0.75, 1.33):
        if cell.stop_mode == "atr":
            out.append(with_(cell, name=f"{cell.name} stop x{f}", atr_mult=cell.atr_mult * f))
        else:
            out.append(with_(cell, name=f"{cell.name} stop x{f}", stop_pct=cell.stop_pct * f))
    return out


def robust() -> None:
    w = build_real()
    survivors = json.loads((CACHE / "survivors.json").read_text())
    cells = {c.name: c for c in FAMILY}
    ok, lines, n_trials = [], ["# Robustness on D (survivors only)", ""], 0
    for name in survivors:
        rows = [evaluate(w, nb, D_RANGE, False, "Drob")[0] for nb in neighbours(cells[name])]
        n_trials += len(rows)
        bad = sum(r.get("mean_C1", -1) <= 0 for r in rows)
        passed = bad <= len(rows) / 2
        if passed:
            ok.append(name)
        lines += [f"## {name}: {bad}/{len(rows)} neighbours <= 0 -> {'PASS' if passed else 'REJECTED'}", "",
                  fmt_main(rows), ""]
    (CACHE / "robust_ok.json").write_text(json.dumps({"ok": ok, "n_trials": n_trials}))
    (REPORTS / "robust_D.md").write_text("\n".join(lines) + "\n", encoding="ascii")
    print("robust ok:", ok)


def validate() -> None:
    out = REPORTS / "validate_V.md"
    if out.exists():
        sys.exit("validate_V.md exists: V has been run once already. Refusing.")
    rob = json.loads((CACHE / "robust_ok.json").read_text())
    if not rob["ok"]:
        sys.exit("no robust survivors: V stays closed (protocol section 10)")
    w = build_real()
    cells = {c.name: c for c in FAMILY}
    rows = [evaluate(w, cells[n], V_RANGE, True, "V")[0] for n in rob["ok"]]
    rej = holm([r["p"] for r in rows], 0.05)
    var_sr = float(np.var(json.loads((CACHE / "d_trial_sharpes.json").read_text()), ddof=1))
    for r, h in zip(rows, rej):
        r["holm"] = "yes" if h else "no"
        r["dsr12"] = f"{dsr(r['_net'], 12, var_sr):.2f}"
        r["dsrall"] = f"{dsr(r['_net'], 12 + rob['n_trials'], var_sr):.2f}"
        checks = {"holm": h, "C2>0": r["mean_C2"] > 0, "alpha": r["t_alpha"] >= 1.645,
                  "F1": r["F1_p"] <= 0.05, "F2": r["F2_p"] <= 0.05}
        r["verdict"] = "PASS" if all(checks.values()) else "FAIL (" + ",".join(k for k, v in checks.items() if not v) + ")"
    out.write_text("\n".join([f"# Validation on V ({V_RANGE[0]} .. {V_RANGE[1]}) -- run once", "",
                              fmt_main(rows, ["F1_p", "F2_p", "holm", "dsr12", "dsrall", "verdict"]), "",
                              fmt_years(rows)]) + "\n", encoding="ascii")
    print(out.read_text())


def mc() -> None:
    from mc import fmt, run_mc
    scr = pickle.load(open(CACHE / "screen_D.pkl", "rb"))
    fam = scr["family"]
    best = max((r for r in fam if r["n"] > 30), key=lambda r: r["t"])["cell"]
    targets = [("D", PRIMARY, "primary cell, causal target"), ("D", best, "best t on D (selected, biased up)"),
               ("D", "LA-K200", "paper's look-ahead target -- NOT tradable"),
               ("D", "LA-K500", "look-ahead, 5% stop -- NOT tradable")]
    for n in json.loads((CACHE / "robust_ok.json").read_text())["ok"] if (CACHE / "robust_ok.json").exists() else []:
        if (CACHE / f"trades_V_{n}.pkl").exists():
            targets.append(("V", n, "validation trades"))
    years = {"D": (D_RANGE[1] - D_RANGE[0]).days / 365.25, "V": (V_RANGE[1] - V_RANGE[0]).days / 365.25}
    lines = ["# Monte Carlo (protocol section 9) -- descriptive, not evidence", "",
             "R = net C1 points / stop points. 2% risk per trade, compounding, as the paper. "
             "A bootstrap can only redistribute the sample it is given: if the sample mean is positive, "
             "MC1 will show ~100% 'probability of profit' whether or not the edge is real. MC3 and MC4 "
             "show how much of that is sampling luck.", ""]
    seen = set()
    for per, name, label in targets:
        if (per, name) in seen:
            continue
        seen.add((per, name))
        import pandas as pd
        tr = pd.read_pickle(CACHE / f"trades_{per}_{name}.pkl")
        res = run_mc(tr, COSTS["C1"], seed_of(name, per), years[per])
        lines.append(fmt(f"{name} on {per} -- {label}", res))
        print(f"{per} {name}: MC1 p50 {res['MC1']['final'][2]:+.0f}%  P(profit) {res['MC1']['p_profit']:.1%}  "
              f"MC3 P(profit) {res['MC3']['p_profit']:.1%}")
    (REPORTS / "monte_carlo.md").write_text("\n".join(lines) + "\n", encoding="ascii")


if __name__ == "__main__":
    {"screen": screen, "robust": robust, "validate": validate, "mc": mc}[sys.argv[1]]()
