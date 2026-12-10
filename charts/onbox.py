"""Charts for content/cases/onbox-overnight-high/, in English and Croatian.

Every number is copied from the study's Phase 1 report (the study archive, reports/onbox/phase1.md,
run 2 of family onbox_phase1, 2026-11-07, in-sample sessions only). Nothing is computed here.
Each chart is written twice from the same numbers: name.svg / name.csv and name.hr.svg / name.hr.csv.

Run:  python charts/onbox.py      (standard library only)
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from loc import LANGS, num, pct, write_csv, write_svg
from ranges import Row, range_chart, svg_open

OUT = Path(__file__).resolve().parents[1] / "content" / "cases" / "onbox-overnight-high"

# ---- phase1.md, "1-3 ... null matched in ATR units" (pooled / UPPER / LOWER) and "5. Time to tap" ----
# (label en, label hr, observed %, matched random level %, n, source)
ROWS = [
    ("Target touched by the close", "Target dotaknut do zatvaranja", 79.4, 79.0, 1102,
     "phase1.md 1-3 ATR null, POOLED, target touched"),
    ("Target touched before the opposite level", "Target dotaknut prije suprotne razine", 73.5, 72.8, 1102,
     "phase1.md 1-3 ATR null, POOLED, target before opposite"),
    ("Upper half, overnight high touched", "Gornja polovina, overnight high dotaknut", 83.1, 81.8, 609,
     "phase1.md 1-3 ATR null, UPPER, target touched"),
    ("Lower half, overnight low touched", "Donja polovina, overnight low dotaknut", 74.8, 75.6, 493,
     "phase1.md 1-3 ATR null, LOWER, target touched"),
    ("Touched by 10:00", "Dotaknut do 10:00", 58.4, 59.2, 1102, "phase1.md 5, P(tap by 10:00)"),
    ("Touched by 11:00", "Dotaknut do 11:00", 69.7, 69.6, 1102, "phase1.md 5, P(tap by 11:00)"),
]

# ---- phase1.md section 4: tap probability by open position p (in-box sessions, ATR null) ----
BINS = [(0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 0.7), (0.7, 0.8),
        (0.8, 0.9), (0.9, 1)]
BIN_N = [82, 117, 98, 100, 96, 90, 103, 120, 158, 138]
ONH_OBS = [25.6, 35.9, 44.9, 49.0, 62.5, 66.7, 78.6, 82.5, 87.3, 92.8]
ONH_NULL = [27.3, 32.9, 44.3, 51.3, 61.2, 66.0, 73.4, 78.3, 87.4, 95.0]
ONL_OBS = [90.2, 84.6, 69.4, 74.0, 56.2, 61.1, 50.5, 40.8, 37.3, 31.9]
ONL_NULL = [91.4, 82.4, 74.7, 67.3, 63.4, 55.2, 49.5, 40.9, 36.2, 28.2]

# ---- phase1.md "1-3 ... ATR units" POOLED and section 4c: target touched before the opposite level ----
# (subgroup, n, edge pp, CI lo, CI hi, p). Moving-block bootstrap, 20-session blocks, 2,000 draws.
PRIMARY = ("All sessions (the pre-registered test)", 1102, 0.7, -1.4, 2.5, 0.3008)
SUBGROUPS = [
    ("Box width", [("Narrow (under 105 pts)", 365, -0.7, -5.0, 3.8, 0.5847),
                   ("Middle", 369, 0.1, -3.8, 3.6, 0.5312),
                   ("Wide (168 pts or more)", 368, 2.5, -2.0, 6.2, 0.1384)]),
    ("Box width / ATR", [("Low (under 0.42)", 367, 0.7, -3.7, 5.2, 0.3743),
                         ("Middle", 367, 1.8, -1.5, 5.4, 0.1374),
                         ("High (0.61 or more)", 368, -0.5, -5.1, 3.1, 0.6717)]),
    ("Day of week", [("Monday", 203, 5.2, -0.3, 10.3, 0.0320),
                     ("Tuesday", 229, 1.8, -3.6, 7.1, 0.2699),
                     ("Wednesday", 229, 3.7, -2.1, 8.7, 0.1104),
                     ("Thursday", 224, -2.2, -7.5, 3.4, 0.7541),
                     ("Friday", 217, -4.9, -11.0, 0.4, 0.9645)]),
    ("News", [("08:30 release day", 190, 0.3, -5.6, 4.8, 0.5332),
              ("FOMC day", 30, 6.0, -8.7, 19.5, 0.2139),
              ("No event", 885, 0.6, -1.6, 3.0, 0.2819)]),
    ("Gap from prior close / ATR", [("Down (under -0.09)", 367, -0.4, -5.1, 3.3, 0.6317),
                                    ("Middle", 367, 1.7, -2.4, 6.4, 0.1914),
                                    ("Up (0.19 or more)", 368, 0.7, -2.5, 3.7, 0.3503)]),
    ("Gap direction", [("Toward the target", 887, -0.6, -2.9, 1.3, 0.7696),
                       ("Away from the target", 212, 6.6, 0.4, 13.0, 0.0205)]),
    ("Where the open sits", [("Upper half, 0.5 to 0.75", 247, 3.0, -2.1, 7.7, 0.1179),
                             ("Upper half, 0.75 to 1.0", 362, 0.2, -2.7, 3.0, 0.4413),
                             ("Lower half, 0.25 to 0.5", 250, -0.3, -6.2, 6.1, 0.5252),
                             ("Lower half, 0 to 0.25", 243, -0.1, -5.4, 4.3, 0.5607)]),
]
# The same names in Croatian, in the same order (numbers in them in Croatian format).
PRIMARY_HR = "Sve sesije (unaprijed registrirani test)"
SUBGROUPS_HR = [
    ("Širina boxa", ["Uzak (ispod 105 bod.)", "Srednji", "Širok (168 bod. ili više)"]),
    ("Širina boxa / ATR", ["Niska (ispod 0,42)", "Srednja", "Visoka (0,61 ili više)"]),
    ("Dan u tjednu", ["Ponedjeljak", "Utorak", "Srijeda", "Četvrtak", "Petak"]),
    ("Vijesti", ["Dan objave u 08:30", "Dan FOMC-a", "Bez događaja"]),
    ("Gap od prethodnog zatvaranja / ATR", ["Dolje (ispod -0,09)", "Srednji", "Gore (0,19 ili više)"]),
    ("Smjer gapa", ["Prema targetu", "Od targeta"]),
    ("Gdje je otvaranje", ["Gornja polovina, 0,5 do 0,75", "Gornja polovina, 0,75 do 1,0",
                           "Donja polovina, 0,25 do 0,5", "Donja polovina, 0 do 0,25"]),
]
assert [len(i) for _, i in SUBGROUPS] == [len(i) for _, i in SUBGROUPS_HR]

# ---- phase1.md section 6: conditional decay, pooled, ATR null ----
# (not touched by, n, observed %, CI lo, CI hi, random level %)
DECAY = [("09:45", 541, 58.0, 53.2, 61.9, 56.9), ("10:00", 458, 50.4, 45.2, 54.8, 48.7),
         ("10:30", 377, 39.8, 34.3, 44.9, 37.3), ("11:00", 334, 32.0, 25.8, 37.7, 31.0),
         ("12:00", 294, 22.8, 17.5, 27.7, 22.4), ("14:00", 259, 12.4, 8.7, 16.7, 12.7)]

T = {
    "en": {
        "legend_obs": "Observed on MNQ", "legend_null": "Random level at the same distance (matched baseline)",
        "random": "random level", "observed": "observed", "difference": "difference", "pp": "pp",
        "db_title": "Observed hit rates against a matched random level",
        "db_desc": "Six pairs of dots. In every row the observed rate and the matched random-level "
                   "rate sit within about 1.3 percentage points of each other, for example 79.4% "
                   "observed against 79.0% for random levels.",
        "db_csv": ["measure", "observed %", "matched random level %", "difference pp", "sessions", "source"],
        "bp_title": "Chance of touching each overnight level, by where the session opens in the box",
        "bp_desc": "Two panels. For every tenth of the overnight box, the observed chance of touching the "
                   "overnight high (left) and low (right) follows the matched random level closely.",
        "bp_high": "Overnight high touched", "bp_low": "Overnight low touched",
        "bp_x": "Where the 09:30 open sits in the overnight box (0 = at the low, 1 = at the high)",
        "bp_tip": "{title}, open position {bin} (n {n}): {kind} {v}",
        "bp_csv": ["open position", "sessions", "high touched %", "high random level %",
                   "low touched %", "low random level %", "source"],
        "sg_tip": "{name}, {n} sessions: edge {e} pp, 95% interval {lo} to {hi}, p {p}",
        "sg_ref": "+5 pp needed",
        "sg_x": "Edge over a random level at the same distance (percentage points)", "sg_right": "Edge",
        "sg_title": "Edge over a random level, all sessions and 22 subgroups, with 95% intervals",
        "sg_desc": "Interval chart. The pre-registered test shows +0.7 points with an interval of -1.4 to +2.5. "
                   "Of 22 subgroups only one interval stays above zero (gap away from the target, +0.4 to +13.0); "
                   "about one in 22 would by chance. None reaches the +5 points the plan required.",
        "sg_legend": ["Dot: edge measured. Line: 95% interval from 2,000 bootstrap resamples.",
                      "Red: the one subgroup whose interval stays above zero."],
        "sg_csv": ["group", "subgroup", "sessions", "edge pp", "95% low", "95% high", "p (edge<=0)", "source"],
        "dc_title": "If the level has not been touched yet, the chance it still is later",
        "dc_desc": "Line chart. Not touched by 09:45, the level is still touched later 58.0% of the time against "
                   "56.9% for a random level; by 14:00 it is 12.4% against 12.7%. The two lines fall together: "
                   "waiting for a later entry adds nothing.",
        "dc_legend": "Vertical lines: 95% interval from 2,000 bootstrap resamples",
        "dc_x": "Level not yet touched by this time (ET)", "dc_y": "Chance it is touched later in the session",
        "dc_tip_null": "Not touched by {tm}: random level {v} ({n})",
        "dc_tip_obs": "Not touched by {tm}: touched later {v}, 95% interval {lo} to {hi} ({n})",
        "dc_vs": "{a} vs {b}",
        "dc_csv": ["not touched by", "sessions", "touched later %", "95% low", "95% high", "random level %", "source"],
    },
    "hr": {
        "legend_obs": "Izmjereno na MNQ-u",
        "legend_null": "Random razina na istoj udaljenosti (usporedivi baseline)",
        "random": "random razina", "observed": "izmjereno", "difference": "razlika", "pp": "p. b.",
        "db_title": "Izmjereni hit rate prema usporedivoj random razini",
        "db_desc": "Šest parova točaka. U svakom retku izmjereni postotak i postotak usporedive random razine "
                   "razlikuju se za najviše oko 1,3 postotna boda, na primjer 79,4 % izmjereno prema 79,0 % za "
                   "random razine.",
        "db_csv": ["mjera", "izmjereno %", "usporediva random razina %", "razlika p. b.", "sesije", "izvor"],
        "bp_title": "Vjerojatnost dodira svake overnight razine prema tome gdje se sesija otvara u boxu",
        "bp_desc": "Dva panela. Za svaku desetinu overnight boxa izmjerena vjerojatnost dodira overnight higha "
                   "(lijevo) i lowa (desno) blisko prati usporedivu random razinu.",
        "bp_high": "Overnight high dotaknut", "bp_low": "Overnight low dotaknut",
        "bp_x": "Gdje je otvaranje u 09:30 unutar overnight boxa (0 = na lowu, 1 = na highu)",
        "bp_tip": "{title}, položaj otvaranja {bin} (n {n}): {kind} {v}",
        "bp_csv": ["položaj otvaranja", "sesije", "high dotaknut %", "high random razina %",
                   "low dotaknut %", "low random razina %", "izvor"],
        "sg_tip": "{name}, {n}: edge {e} p. b., 95 % interval {lo} do {hi}, p {p}",
        "sg_ref": "potrebno +5 p. b.",
        "sg_x": "Edge nad random razinom na istoj udaljenosti (postotni bodovi)", "sg_right": "Edge",
        "sg_title": "Edge nad random razinom, sve sesije i 22 podskupine, s 95 % intervalima",
        "sg_desc": "Graf intervala. Unaprijed registrirani test pokazuje +0,7 postotnog boda uz interval od -1,4 "
                   "do +2,5. Od 22 podskupine samo jedan interval ostaje iznad nule (gap od targeta, +0,4 do +13,0); "
                   "otprilike jedan od 22 bio bi takav i slučajno. Nijedna ne doseže +5 bodova koje je plan "
                   "zahtijevao.",
        "sg_legend": ["Točka: izmjereni edge. Linija: 95 % interval iz 2.000 bootstrap uzoraka.",
                      "Crveno: jedina podskupina čiji interval ostaje iznad nule."],
        "sg_csv": ["skupina", "podskupina", "sesije", "edge p. b.", "95 % donja", "95 % gornja",
                   "p (edge<=0)", "izvor"],
        "dc_title": "Ako razina još nije dotaknuta, vjerojatnost da će biti dotaknuta kasnije",
        "dc_desc": "Linijski graf. Ako nije dotaknuta do 09:45, razina bude dotaknuta kasnije u 58,0 % slučajeva, "
                   "prema 56,9 % za random razinu; do 14:00 to je 12,4 % prema 12,7 %. Dvije linije padaju "
                   "zajedno: čekanje na kasniji ulaz ne dodaje ništa.",
        "dc_legend": "Okomite linije: 95 % interval iz 2.000 bootstrap uzoraka",
        "dc_x": "Razina još nije dotaknuta do ovog vremena (ET)", "dc_y": "Vjerojatnost dodira kasnije u sesiji",
        "dc_tip_null": "Nije dotaknuta do {tm}: random razina {v} ({n})",
        "dc_tip_obs": "Nije dotaknuta do {tm}: dotaknuta kasnije {v}, 95 % interval {lo} do {hi} ({n})",
        "dc_vs": "{a} prema {b}",
        "dc_csv": ["nije dotaknuta do", "sesije", "dotaknuta kasnije %", "95 % donja", "95 % gornja",
                   "random razina %", "izvor"],
    },
}


def sessions_hr(n: int) -> str:
    """Croatian count noun: 1 sesija, 2-4 sesije, 5+ sesija (and 21 sesija, 22 sesije, 12 sesija ...)."""
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return f"{n} sesije"
    return f"{n} sesija"


def n_sessions(n: int, lang: str) -> str:
    return f"{n} sessions" if lang == "en" else sessions_hr(n)


def f1(v: float, lang: str) -> str:
    return num(v, ".1f", lang)


def s1(v: float, lang: str) -> str:
    return num(v, "+.1f", lang)


def bin_label(b: tuple[float, float], lang: str) -> str:
    return f"{num(b[0], 'g', lang)}-{num(b[1], 'g', lang)}"


def legend(x: float, y: float, t: dict) -> list[str]:
    return [
        f'<circle class="s1" cx="{x + 6}" cy="{y}" r="5"/>',
        f'<text class="legend" x="{x + 18}" y="{y + 5}">{escape(t["legend_obs"])}</text>',
        f'<circle class="s3" cx="{x + 176}" cy="{y}" r="5"/>',
        f'<text class="legend" x="{x + 188}" y="{y + 5}">{escape(t["legend_null"])}</text>',
    ]


def dumbbells(lang: str) -> None:
    t = T[lang]
    w, h = 900, 360
    left, right, top, bottom = 320, 40, 56, 50
    pw = w - left - right
    rh = (h - top - bottom) / len(ROWS)
    xmin, xmax = 50.0, 90.0

    def X(v: float) -> float:
        return left + pw * (v - xmin) / (xmax - xmin)

    s = svg_open(w, h, t["db_title"], t["db_desc"], "observed-vs-baseline")
    s += legend(20, 22, t)
    for v in range(50, 91, 10):
        s.append(f'<line class="grid" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{top - 8}" y2="{h - bottom}"/>')
        s.append(f'<text class="tick" x="{X(v):.1f}" y="{h - bottom + 20}" text-anchor="middle">{pct(v, "d", lang)}</text>')
    for r, (lab_en, lab_hr, obs, null, n, _src) in enumerate(ROWS):
        lab = lab_en if lang == "en" else lab_hr
        cy = top + rh * (r + 0.5)
        d = f"{s1(obs - null, lang)} {t['pp']}"
        s.append(f'<text class="row-label" x="20" y="{cy + 5:.1f}">{escape(lab)}</text>')
        lo, hi = sorted((X(obs), X(null)))
        s.append(f'<line class="axis" x1="{lo:.1f}" x2="{hi:.1f}" y1="{cy:.1f}" y2="{cy:.1f}" stroke-width="3"/>')
        s.append(f'<circle class="s3" cx="{X(null):.1f}" cy="{cy:.1f}" r="6"><title>'
                 + escape(f"{lab}: {t['random']} {pct(null, '.1f', lang)} (n {n})") + '</title></circle>')
        s.append(f'<circle class="s1" cx="{X(obs):.1f}" cy="{cy:.1f}" r="6"><title>'
                 + escape(f"{lab}: {t['observed']} {pct(obs, '.1f', lang)}, {t['difference']} {d} (n {n})")
                 + '</title></circle>')
        s.append(f'<text class="label" x="{max(X(obs), X(null)) + 14:.1f}" y="{cy + 5:.1f}">{escape(d)}</text>')
    s.append("</svg>")
    write_svg(OUT, "observed-vs-baseline", lang, "\n".join(s))
    write_csv(OUT, "observed-vs-baseline", lang, t["db_csv"],
              [[lab_en if lang == "en" else lab_hr, f1(obs, lang), f1(null, lang), s1(obs - null, lang), n, src]
               for lab_en, lab_hr, obs, null, n, src in ROWS])


def by_position(lang: str) -> None:
    t = T[lang]
    w, h = 900, 400
    top, bottom, gap = 80, 62, 70
    left0 = 56
    pw = (w - left0 - 30 - gap) / 2
    ph = h - top - bottom

    def panel(x0: float, title: str, obs: list[float], null: list[float]) -> list[str]:
        def X(i: int) -> float:
            return x0 + pw * (i + 0.5) / len(BINS)

        def Y(v: float) -> float:
            return top + ph * (100 - v) / 100

        out = [f'<text class="label" x="{x0}" y="{top - 14}">{escape(title)}</text>']
        for v in range(0, 101, 25):
            out.append(f'<line class="grid" x1="{x0}" x2="{x0 + pw:.1f}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
            out.append(f'<text class="tick" x="{x0 - 8}" y="{Y(v) + 5:.1f}" text-anchor="end">{pct(v, "d", lang)}</text>')
        for i, b in enumerate(BINS):
            if i % 3 == 0 or i == len(BINS) - 1:
                out.append(f'<text class="tick" x="{X(i):.1f}" y="{top + ph + 20}" text-anchor="middle">{bin_label(b, lang)}</text>')
        for cls, vals, kind in (("s3", null, t["random"]), ("s1", obs, t["observed"])):
            d = " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
            out.append(f'<path class="{cls}" d="{d}"/>')
            for i, v in enumerate(vals):
                tip = t["bp_tip"].format(title=title, bin=bin_label(BINS[i], lang), n=BIN_N[i], kind=kind,
                                         v=pct(v, ".1f", lang))
                out.append(f'<circle class="{cls}" cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4.5"><title>{escape(tip)}</title></circle>')
        return out

    s = svg_open(w, h, t["bp_title"], t["bp_desc"], "by-open-position")
    s += legend(20, 22, t)
    s += panel(left0, t["bp_high"], ONH_OBS, ONH_NULL)
    s += panel(left0 + pw + gap, t["bp_low"], ONL_OBS, ONL_NULL)
    s.append(f'<text class="axis-title" x="{w / 2}" y="{h - 10}" text-anchor="middle">{escape(t["bp_x"])}</text>')
    s.append("</svg>")
    write_svg(OUT, "by-open-position", lang, "\n".join(s))
    write_csv(OUT, "by-open-position", lang, t["bp_csv"],
              [[bin_label(b, lang), BIN_N[i], f1(ONH_OBS[i], lang), f1(ONH_NULL[i], lang), f1(ONL_OBS[i], lang),
                f1(ONL_NULL[i], lang), "phase1.md section 4 (ATR null)"] for i, b in enumerate(BINS)])


def pp_tick(v: float) -> str:
    return "0" if v == 0 else f"{v:+g}"


def subgroups(lang: str) -> None:
    t = T[lang]

    def row(name: str, n: int, e: float, lo: float, hi: float, p: float, group: str = "", cls: str = "s1") -> Row:
        tip = t["sg_tip"].format(name=name, n=n if lang == "en" else sessions_hr(n), e=s1(e, lang),
                                 lo=s1(lo, lang), hi=s1(hi, lang), p=num(p, ".4f", lang))
        return Row(name, cls, (lo, e, hi), tip, right=f"{s1(e, lang)} {t['pp']}", group=group)

    primary_name = PRIMARY[0] if lang == "en" else PRIMARY_HR
    rows = [row(primary_name, *PRIMARY[1:])]
    table = [["", primary_name, PRIMARY[1], *(s1(v, lang) for v in PRIMARY[2:5]), num(PRIMARY[5], ".4f", lang),
              "phase1.md 1-3 ATR null, POOLED, target before opposite"]]
    for (g_en, items), (g_hr, names_hr) in zip(SUBGROUPS, SUBGROUPS_HR):
        g = g_en if lang == "en" else g_hr
        for k, (it, nm_hr) in enumerate(zip(items, names_hr)):
            name = it[0] if lang == "en" else nm_hr
            rows.append(row(name, *it[1:], group=g if k == 0 else "", cls="s2" if it[3] > 0 else "s1"))
            _, n, e, lo, hi, p = it
            table.append([g, name, n, s1(e, lang), s1(lo, lang), s1(hi, lang), num(p, ".4f", lang),
                          "phase1.md 4c (target touched before opposite, ATR null)"])
    svg = range_chart(
        rows, uid="subgroups", kind="ci", xmin=-15, xmax=20, step=5, xfmt=pp_tick, label_w=290, right_w=90,
        row_h=30, ref=(5, t["sg_ref"]), xtitle=t["sg_x"], right_title=t["sg_right"], title=t["sg_title"],
        desc=t["sg_desc"], legend=t["sg_legend"])
    write_svg(OUT, "subgroups", lang, svg)
    write_csv(OUT, "subgroups", lang, t["sg_csv"], table)


def decay(lang: str) -> None:
    t = T[lang]
    w, h = 900, 420
    left, right, top, bottom = 70, 40, 78, 60
    pw, ph = w - left - right, h - top - bottom
    mins = [int(tm[:2]) * 60 + int(tm[3:]) for tm, *_ in DECAY]
    x0, x1 = 9 * 60 + 30, 14 * 60 + 30
    ymin, ymax = 0.0, 70.0

    def X(m: float) -> float:
        return left + pw * (m - x0) / (x1 - x0)

    def Y(v: float) -> float:
        return top + ph * (ymax - v) / (ymax - ymin)

    s = svg_open(w, h, t["dc_title"], t["dc_desc"], "decay")
    s += legend(20, 22, t)
    s.append(f'<text class="legend" x="20" y="{48}">{escape(t["dc_legend"])}</text>')
    for v in range(0, 71, 10):
        c = "zero" if v == 0 else "grid"
        s.append(f'<line class="{c}" x1="{left}" x2="{left + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        s.append(f'<text class="tick" x="{left - 8}" y="{Y(v) + 5:.1f}" text-anchor="end">{pct(v, "d", lang)}</text>')
    for (tm, *_), m in zip(DECAY, mins):
        s.append(f'<text class="tick" x="{X(m):.1f}" y="{top + ph + 20}" text-anchor="middle">{tm}</text>')
    s.append(f'<text class="axis-title" x="{left + pw / 2}" y="{h - 12}" text-anchor="middle">{escape(t["dc_x"])}</text>')
    s.append(f'<text class="axis-title" transform="translate(16 {top + ph / 2}) rotate(-90)" text-anchor="middle">'
             f'{escape(t["dc_y"])}</text>')
    d = " ".join(f"{'M' if i == 0 else 'L'}{X(m):.1f},{Y(r[5]):.1f}" for i, (r, m) in enumerate(zip(DECAY, mins)))
    s.append(f'<path class="s3" d="{d}"/>')
    d = " ".join(f"{'M' if i == 0 else 'L'}{X(m):.1f},{Y(r[2]):.1f}" for i, (r, m) in enumerate(zip(DECAY, mins)))
    s.append(f'<path class="s1" d="{d}"/>')
    for (tm, n, obs, lo, hi, null), m in zip(DECAY, mins):
        ns = n_sessions(n, lang)
        tip_null = t["dc_tip_null"].format(tm=tm, v=pct(null, ".1f", lang), n=ns)
        tip_obs = t["dc_tip_obs"].format(tm=tm, v=pct(obs, ".1f", lang), lo=f1(lo, lang), hi=f1(hi, lang), n=ns)
        s.append(f'<line class="s1 whisker" x1="{X(m):.1f}" x2="{X(m):.1f}" y1="{Y(lo):.1f}" y2="{Y(hi):.1f}" stroke-width="1.5"/>')
        s.append(f'<circle class="s3" cx="{X(m):.1f}" cy="{Y(null):.1f}" r="5"><title>{escape(tip_null)}</title></circle>')
        s.append(f'<circle class="s1" cx="{X(m):.1f}" cy="{Y(obs):.1f}" r="5"><title>{escape(tip_obs)}</title></circle>')
    for i in (0, 5):
        tm, n, obs, lo, hi, null = DECAY[i]
        text = escape(t["dc_vs"].format(a=pct(obs, ".1f", lang), b=pct(null, ".1f", lang)))
        if lang != "en" and i == 5:
            # the longer Croatian label would run off the right edge: put it below-left of the point
            s.append(f'<text class="label" x="{X(mins[i]) - 12:.1f}" y="{Y(obs) + 26:.1f}" text-anchor="end">{text}</text>')
        else:
            s.append(f'<text class="label" x="{X(mins[i]) + 12:.1f}" y="{Y(obs) - 10:.1f}">{text}</text>')
    s.append("</svg>")
    write_svg(OUT, "decay", lang, "\n".join(s))
    write_csv(OUT, "decay", lang, t["dc_csv"],
              [[tm, n, f1(obs, lang), f1(lo, lang), f1(hi, lang), f1(null, lang),
                "phase1.md 6, conditional decay (pooled, ATR null)"] for tm, n, obs, lo, hi, null in DECAY])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for lang in LANGS:
        dumbbells(lang)
        by_position(lang)
        subgroups(lang)
        decay(lang)
    print("charts written to", OUT.name)
