"""Charts for the case file "ssrn-indicators-intraday" (English and Croatian).

Every number below is copied from the study's reports, with the file named next to it:
  screen_D.md     - screening of all 60 rules on the development period (2019-09-13 .. 2022-12-30)
  portfolio_V.md  - the 30-min trend portfolios, validation period (2023-01-03 .. 2026-09-18), run once
  REPORT.md       - the Holm threshold (about t >= 2.94) and the best t expected from luck (about 2.3)
Nothing here computes a result; the script only draws the numbers it holds.

Run: python charts/ssrn_indicators.py
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from loc import LANGS, num, write_csv, write_svg
from ranges import svg_open

OUT = Path(__file__).resolve().parents[1] / "content" / "cases" / "ssrn-indicators-intraday"

# ---- screen_D.md: (rule, bar minutes, C1 mean, t, C0 mean, C2 mean, round trips a day) ----
# C1 = net points per session after 1.25 pt round-trip costs, 1 MNQ; C0 = before costs; C2 = 2.50 pt costs.
SCREEN = [
    ("pi_dmc", 30, 7.79, 1.67, 9.69, 5.89, 1.52),
    ("pi_rnq", 30, 7.03, 1.48, 9.61, 4.46, 2.06),
    ("pi_mii", 30, 6.38, 1.32, 8.74, 4.02, 1.88),
    ("pi_ref", 30, 5.79, 1.2, 7.41, 4.18, 1.29),
    ("pi_dri", 30, 3.91, 1.02, 5.16, 2.67, 1.0),
    ("pi_chl", 15, 4.72, 0.91, 6.86, 2.58, 1.71),
    ("pi_lso", 30, 3.99, 0.88, 6.27, 1.71, 1.83),
    ("pi_rnq", 15, 3.93, 0.83, 7.75, 0.11, 3.06),
    ("nrtz_mom", 30, 2.54, 0.77, 4.11, 0.98, 1.25),
    ("pi_lso", 15, 2.93, 0.68, 5.88, -0.02, 2.36),
    ("pi_alx", 5, 3.18, 0.66, 4.71, 1.65, 1.22),
    ("nrtz_mom", 15, 2.12, 0.63, 4.8, -0.56, 2.15),
    ("tsmom", 5, 3.06, 0.61, 7.94, -1.82, 3.9),
    ("tsmom", 15, 2.61, 0.54, 4.68, 0.54, 1.66),
    ("nrtz_ma", 30, 1.62, 0.48, 3.22, 0.03, 1.28),
    ("th_cci", 30, 2.24, 0.46, 4.32, 0.17, 1.66),
    ("pi_dri", 15, 1.79, 0.45, 3.47, 0.1, 1.34),
    ("pi_par", 30, 1.97, 0.39, 4.9, -0.96, 2.34),
    ("pi_alx", 15, 1.73, 0.35, 3.21, 0.25, 1.18),
    ("pi_drm", 15, 1.67, 0.34, 4.62, -1.27, 2.36),
    ("th_cci", 15, 1.59, 0.32, 4.24, -1.06, 2.12),
    ("pi_mab", 30, 0.74, 0.29, 1.13, 0.35, 0.32),
    ("pi_dmc", 15, 1.16, 0.23, 3.48, -1.16, 1.86),
    ("pi_mii", 15, 1.02, 0.21, 4.15, -2.11, 2.5),
    ("nrtz_ma", 15, 0.6, 0.17, 3.17, -1.96, 2.05),
    ("pi_dri", 5, 0.58, 0.16, 4.05, -2.9, 2.78),
    ("pi_drp", 15, 0.52, 0.13, 3.6, -2.55, 2.46),
    ("pi_drp", 30, 0.47, 0.11, 2.49, -1.54, 1.61),
    ("pi_alx", 30, 0.42, 0.08, 1.86, -1.03, 1.16),
    ("pi_ref", 15, 0.36, 0.08, 2.38, -1.66, 1.62),
    ("pi_chl", 30, 0.3, 0.06, 2.13, -1.54, 1.47),
    ("pi_ref", 5, -0.03, -0.01, 3.7, -3.75, 2.98),
    ("nrtz_obv", 15, -0.03, -0.01, 3.43, -3.49, 2.77),
    ("nw_ar", 30, -0.16, -0.04, 1.15, -1.47, 1.05),
    ("pi_drm", 5, -0.95, -0.2, 5.54, -7.45, 5.2),
    ("nrtz_obv", 30, -0.73, -0.21, 1.35, -2.81, 1.66),
    ("nw_ar", 15, -1.24, -0.25, 0.68, -3.16, 1.53),
    ("tsmom", 30, -1.41, -0.26, 0.26, -3.08, 1.34),
    ("pi_par", 15, -1.55, -0.29, 2.91, -6.02, 3.57),
    ("pi_mab", 15, -0.95, -0.4, -0.62, -1.27, 0.26),
    ("pi_mii", 5, -2.11, -0.43, 4.68, -8.89, 5.43),
    ("pi_rnq", 5, -2.14, -0.5, 6.94, -11.21, 7.26),
    ("pi_lso", 5, -2.2, -0.53, 4.25, -8.65, 5.16),
    ("pi_dmc", 5, -3.23, -0.67, 1.04, -7.5, 3.41),
    ("pi_chl", 5, -4.18, -0.84, -0.42, -7.94, 3.01),
    ("nrtz_mom", 5, -3.48, -0.9, 3.44, -10.39, 5.53),
    ("th_cci", 5, -4.52, -0.94, 0.79, -9.83, 4.24),
    ("pi_drp", 5, -3.62, -0.96, 3.84, -11.09, 5.97),
    ("pi_drm", 30, -6.55, -1.11, -4.44, -8.66, 1.69),
    ("th_rsi", 30, -6.65, -1.21, -5.04, -8.27, 1.29),
    ("th_cmo", 15, -6.06, -1.21, -4.11, -8.01, 1.56),
    ("th_rsi", 15, -6.56, -1.29, -4.55, -8.57, 1.6),
    ("th_cmo", 30, -6.82, -1.31, -5.26, -8.39, 1.25),
    ("pi_mab", 5, -2.26, -1.46, -2.05, -2.47, 0.17),
    ("nrtz_ma", 5, -5.95, -1.64, 0.54, -12.44, 5.19),
    ("th_cmo", 5, -8.12, -1.73, -4.89, -11.35, 2.58),
    ("nw_ar", 5, -9.05, -1.73, -7.13, -10.96, 1.54),
    ("pi_par", 5, -8.57, -1.81, 2.17, -19.31, 8.6),
    ("th_rsi", 5, -9.5, -2.02, -6.11, -12.9, 2.72),
    ("nrtz_obv", 5, -9.15, -2.55, 0.65, -18.95, 7.84),
]
assert len(SCREEN) == 60
HOLM_T, LUCK_T = 2.94, 2.3   # REPORT.md: "Holm across 60 needs about t >= 2.94"; best t expected from luck "about 2.3"

# ---- portfolio_V.md, per system, 30-min bars, C1 mean pts/day: (system, chosen for P6, D mean, V mean) ----
SYSTEMS = [
    ("pi_dmc", True, 7.79, -3.62), ("pi_rnq", True, 7.03, -5.01), ("pi_mii", True, 6.38, -4.06),
    ("pi_ref", True, 5.79, -3.58), ("pi_lso", True, 3.99, 0.12), ("pi_dri", True, 3.91, -1.69),
    ("pi_par", False, 1.97, -6.57), ("pi_mab", False, 0.74, 1.78), ("pi_drp", False, 0.47, -6.54),
    ("pi_alx", False, 0.42, 4.31), ("pi_chl", False, 0.30, -0.79), ("pi_drm", False, -6.55, -3.53),
]

# ---- portfolio_V.md, P6 yearly C1 means, pts/day: D tables (2019-2022) and V table (2023-2026) ----
P6_YEARS = [(2019, 3.6, "D"), (2020, -0.7, "D"), (2021, 3.2, "D"), (2022, 15.6, "D"),
            (2023, 0.5, "V"), (2024, 0.5, "V"), (2025, -1.4, "V"), (2026, -14.8, "V")]


# ---- Running total, month-end, pts (1 contract split across the systems, after 1.25 pt costs) ----
# NOT copied from a report: computed for this page (2026-12-10) by re-running the study's own session_pnl()
# from evaluate.py on its cached 30-min bars and positions, read-only. Check: the daily averages it gives
# match portfolio_V.md exactly (P6 +5.82 over 825 days / -2.97 over 923; P12 +2.69 / -2.43).
CUM_START = (2019, 9)   # first month; one value per month to 2026-09
P6_CUM = [
    72.9, 515.3, 364.6, 266.5, 513.1, 765.5, 669.5, 1271.8, 688.2, 928.5,
    615.4, 723.1, 575.5, 510.1, 488.1, 97.9, -458.2, -286.2, -222.5, 82.5,
    392.3, 631.6, 706.5, 666.6, 637.0, 765.8, 343.6, 907.9, 201.3, 1057.1,
    1788.3, 2967.9, 2865.0, 3676.6, 3476.9, 4082.9, 4303.8, 4810.5, 4598.9, 4798.8,
    4996.7, 4695.0, 4160.7, 3715.7, 4309.5, 4717.9, 4363.3, 4842.3, 4432.2, 4492.0,
    4879.8, 4915.0, 5479.5, 5228.3, 5135.1, 5007.9, 4225.0, 4590.4, 5503.4, 4708.6,
    3982.4, 4423.2, 4404.4, 5048.1, 4860.9, 4790.5, 5431.8, 6691.3, 5324.6, 5246.2,
    4716.0, 5309.7, 4677.5, 5283.1, 5626.9, 4695.7, 3551.4, 3122.9, 4528.6, 4821.1,
    4300.9, 3944.4, 3325.7, 2579.6, 2053.3,
]
P12_CUM = [
    81.8, 388.6, 259.3, 171.1, 358.4, 557.9, -364.5, 31.5, -313.9, 63.0,
    -31.7, 94.8, -122.7, -326.9, -299.5, -630.8, -1013.1, -958.3, -1124.3, -852.6,
    -597.5, -277.4, -302.7, -414.4, -559.6, -428.2, -760.3, -242.4, -659.6, -154.7,
    339.5, 1255.3, 1355.5, 1613.2, 1567.6, 2012.7, 2170.4, 2414.7, 2233.0, 2216.7,
    2560.1, 2144.5, 2014.4, 1797.5, 2164.0, 2353.5, 2101.5, 2458.9, 2166.0, 2105.2,
    2539.3, 2588.1, 2942.3, 2553.6, 2366.2, 2385.4, 1535.1, 1722.1, 2392.4, 1965.6,
    1110.7, 1281.6, 1168.0, 1949.2, 1725.5, 1824.8, 2037.8, 3994.6, 2987.3, 2797.9,
    2272.5, 2638.0, 1995.6, 2479.8, 2454.5, 1797.4, 804.4, 631.1, 1846.7, 2275.7,
    1779.9, 1181.5, 1001.5, 489.0, -27.6,
]
assert len(P6_CUM) == len(P12_CUM) == 85
SEALED_FROM = 40       # index of 2023-01, the first sealed month

NAMES = {"nrtz_ma": "NRTZ MA", "nrtz_mom": "NRTZ MOM", "nrtz_obv": "NRTZ OBV", "nw_ar": "Neely-Weller AR",
         "tsmom": "TSMOM", "th_rsi": "Thomann RSI", "th_cmo": "Thomann CMO", "th_cci": "Thomann CCI"}


def name(rule: str) -> str:
    return NAMES.get(rule, rule.upper().replace("_", "-"))


T = {
    "en": {
        "st_title": "All 60 rules on 2019-2022, ranked by t-statistic",
        "st_desc": "Bar chart of 60 t-statistics, sorted from +1.67 down to -2.55. None reaches the Holm "
                   "threshold of about 2.94 needed to pass, and the best is below the 2.3 that luck alone "
                   "would be expected to produce from 60 tries.",
        "st_holm": "Needed to pass: t ≈ 2.94 (Holm, 60 tests)",
        "st_luck": "Best t expected from luck alone, 60 tries: about 2.3",
        "st_x": "60 rules (20 indicators × 5, 15 and 30-minute bars), best to worst",
        "st_y": "t-statistic, after costs",
        "st_tip": "{name}, {tf} min: {c1} pts/day after costs, t {t}",
        "st_csv": ["indicator", "bar minutes", "pts/day after costs", "t", "pts/day before costs",
                   "pts/day at double costs", "round trips a day", "source"],
        "dv_title": "The 12 trend systems on 30-minute bars: chosen on 2019-2022, judged on 2023-2026",
        "dv_desc": "Dot plot. Each system's average points per day after costs on 2019-2022 (hollow) and on "
                   "the sealed years 2023-2026 (filled). The six chosen for their 2019-2022 results earned "
                   "+3.91 to +7.79; on 2023-2026 five of the six lost money.",
        "dv_leg_d": "2019-2022 (where they were chosen)", "dv_leg_v": "2023-2026 (sealed, opened once)",
        "dv_chosen": "Chosen for the portfolio (P6)", "dv_rest": "Not chosen",
        "dv_x": "Points per day after costs, 1 MNQ",
        "dv_tip": "{name}, 30 min: {d} pts/day on 2019-2022, {v} on 2023-2026",
        "dv_csv": ["system", "chosen for P6", "pts/day 2019-2022", "pts/day 2023-2026", "source"],
        "yes": "yes", "no": "no",
        "yr_title": "The chosen portfolio (P6), year by year",
        "yr_desc": "Bar chart. On the years it was chosen from, P6 averaged +15.6 points a day in 2022 and "
                   "little elsewhere. On the sealed years it made +0.5, +0.5 and -1.4, then -14.8 in 2026.",
        "yr_leg_d": "2019-2022: in-sample, the years the six systems were picked on",
        "yr_leg_v": "2023-2026: sealed, run once",
        "yr_y": "Points per day after costs",
        "yr_tip": "{yr}: {v} pts/day ({kind})", "yr_in": "in-sample", "yr_out": "sealed test",
        "yr_csv": ["year", "pts/day after costs", "period", "source"],
        "cv_title": "Running total of the two portfolios, September 2019 to September 2026",
        "cv_desc": "Line chart. The chosen portfolio P6 drifts around zero until 2022, jumps to about 4,800 "
                   "points by the end of 2022, then gives back about 2,700 points on the sealed years and ends "
                   "at +2,053. The unselected P12 ends at -28.",
        "cv_p6": "P6: six systems chosen on 2019-2022", "cv_p12": "P12: all 12 systems, no selection",
        "cv_sealed": "Sealed years: tested once →", "cv_chosen": "← Chosen on these years",
        "cv_y": "Points, running total, after costs",
        "cv_tip": "{name}, end of {m}: {v} pts",
        "cv_csv": ["month", "P6 running total pts", "P12 running total pts", "source"],
        "cv_src": "computed for this page from the study's own P&L code and cached data; averages match portfolio_V.md",
    },
    "hr": {
        "st_title": "Svih 60 pravila na razdoblju 2019.-2022., poredano po t-statistici",
        "st_desc": "Stupčasti graf 60 t-statistika, poredanih od +1,67 do -2,55. Nijedna ne doseže Holmov "
                   "prag od oko 2,94 potreban za prolaz, a najbolja je ispod 2,3 koliko bi sama sreća "
                   "očekivano dala iz 60 pokušaja.",
        "st_holm": "Potrebno za prolaz: t ≈ 2,94 (Holm, 60 testova)",
        "st_luck": "Najbolji t koji daje sama sreća iz 60 pokušaja: oko 2,3",
        "st_x": "60 pravila (20 indikatora × 5, 15 i 30-minutni barovi), od najboljeg do najgoreg",
        "st_y": "t-statistika, nakon troškova",
        "st_tip": "{name}, {tf} min: {c1} bod./dan nakon troškova, t {t}",
        "st_csv": ["indikator", "minute po baru", "bod./dan nakon troškova", "t", "bod./dan prije troškova",
                   "bod./dan uz dvostruke troškove", "round tripova dnevno", "izvor"],
        "dv_title": "12 trend sustava na 30-minutnim barovima: izabrani na 2019.-2022., ocijenjeni na 2023.-2026.",
        "dv_desc": "Točkasti graf. Prosječni bodovi po danu nakon troškova za svaki sustav na 2019.-2022. "
                   "(prazno) i na zapečaćenim godinama 2023.-2026. (puno). Šest sustava izabranih zbog "
                   "rezultata 2019.-2022. zarađivalo je od +3,91 do +7,79; na 2023.-2026. pet od šest je gubilo.",
        "dv_leg_d": "2019.-2022. (gdje su izabrani)", "dv_leg_v": "2023.-2026. (zapečaćeno, otvoreno jednom)",
        "dv_chosen": "Izabrani za portfelj (P6)", "dv_rest": "Nisu izabrani",
        "dv_x": "Bodova po danu nakon troškova, 1 MNQ",
        "dv_tip": "{name}, 30 min: {d} bod./dan na 2019.-2022., {v} na 2023.-2026.",
        "dv_csv": ["sustav", "izabran za P6", "bod./dan 2019.-2022.", "bod./dan 2023.-2026.", "izvor"],
        "yes": "da", "no": "ne",
        "yr_title": "Izabrani portfelj (P6), godinu po godinu",
        "yr_desc": "Stupčasti graf. Na godinama iz kojih je izabran P6 je 2022. imao prosjek od +15,6 bodova "
                   "dnevno, a drugdje malo. Na zapečaćenim godinama dao je +0,5, +0,5 i -1,4, a zatim -14,8 "
                   "2026.",
        "yr_leg_d": "2019.-2022.: in-sample, godine na kojima je izabrano šest sustava",
        "yr_leg_v": "2023.-2026.: zapečaćeno, pokrenuto jednom",
        "yr_y": "Bodova po danu nakon troškova",
        "yr_tip": "{yr}.: {v} bod./dan ({kind})", "yr_in": "in-sample", "yr_out": "zapečaćeni test",
        "yr_csv": ["godina", "bod./dan nakon troškova", "razdoblje", "izvor"],
        "cv_title": "Kumulativni zbroj dvaju portfelja, rujan 2019. do rujan 2026.",
        "cv_desc": "Linijski graf. Izabrani portfelj P6 vrti se oko nule do 2022., skoči na oko 4.800 bodova "
                   "do kraja 2022., a zatim na zapečaćenim godinama vrati oko 2.700 bodova i završi na +2.053. "
                   "Neizabrani P12 završava na -28.",
        "cv_p6": "P6: šest sustava izabranih na 2019.-2022.", "cv_p12": "P12: svih 12 sustava, bez izbora",
        "cv_sealed": "Zapečaćene godine: testirano jednom →", "cv_chosen": "← Izabrano na ovim godinama",
        "cv_y": "Bodovi, kumulativno, nakon troškova",
        "cv_tip": "{name}, kraj {m}: {v} bod.",
        "cv_csv": ["mjesec", "P6 kumulativno bod.", "P12 kumulativno bod.", "izvor"],
        "cv_src": "izračunato za ovu stranicu vlastitim kodom istraživanja i njegovim spremljenim podacima; prosjeci odgovaraju portfolio_V.md",
    },
}


def sg(v: float, lang: str, spec: str = "+.2f") -> str:
    return num(v, spec, lang)


def bar(x: float, y0: float, y1: float, bw: float, c: str, tip: str) -> str:
    """A bar from baseline y0 to y1; the data end is rounded when the bar is wide enough."""
    top, base = min(y0, y1), max(y0, y1)
    r = min(3.0, (base - top) / 2, bw / 2) if bw >= 6 else 0
    if r == 0:
        return (f'<rect class="{c} bar" x="{x:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(base - top, 0.5):.1f}">'
                f'<title>{escape(tip)}</title></rect>')
    if y1 <= y0:
        d = (f"M{x:.1f},{base:.1f} L{x:.1f},{top + r:.1f} Q{x:.1f},{top:.1f} {x + r:.1f},{top:.1f} "
             f"L{x + bw - r:.1f},{top:.1f} Q{x + bw:.1f},{top:.1f} {x + bw:.1f},{top + r:.1f} L{x + bw:.1f},{base:.1f} Z")
    else:
        d = (f"M{x:.1f},{top:.1f} L{x:.1f},{base - r:.1f} Q{x:.1f},{base:.1f} {x + r:.1f},{base:.1f} "
             f"L{x + bw - r:.1f},{base:.1f} Q{x + bw:.1f},{base:.1f} {x + bw:.1f},{base - r:.1f} L{x + bw:.1f},{top:.1f} Z")
    neg = " neg" if y1 > y0 else ""
    return f'<path class="{c} bar{neg}" d="{d}"><title>{escape(tip)}</title></path>'


def screen_t(lang: str) -> None:
    t = T[lang]
    w, h = 900, 420
    left, right, top, bottom = 70, 24, 40, 56
    pw, ph = w - left - right, h - top - bottom
    ymin, ymax = -3.0, 3.5
    slot = pw / len(SCREEN)
    bw = slot * 0.62

    def Y(v: float) -> float:
        return top + ph * (ymax - v) / (ymax - ymin)

    s = svg_open(w, h, t["st_title"], t["st_desc"], "screen-t")
    for v in range(-3, 4):
        c = "zero" if v == 0 else "grid"
        s.append(f'<line class="{c}" x1="{left}" x2="{left + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        s.append(f'<text class="tick" x="{left - 8}" y="{Y(v) + 5:.1f}" text-anchor="end">{num(v, "+d", lang) if v else "0"}</text>')
    for ref, label in ((HOLM_T, t["st_holm"]), (LUCK_T, t["st_luck"])):
        s.append(f'<line class="zero" x1="{left}" x2="{left + pw}" y1="{Y(ref):.1f}" y2="{Y(ref):.1f}" '
                 'stroke-dasharray="6 4" stroke-width="1.5"/>')
        s.append(f'<text class="tick" x="{left + pw - 4}" y="{Y(ref) - 7:.1f}" text-anchor="end">{escape(label)}</text>')
    for i, (rule, tf, c1, ts, *_rest) in enumerate(SCREEN):
        x = left + slot * i + (slot - bw) / 2
        tip = t["st_tip"].format(name=name(rule), tf=tf, c1=sg(c1, lang), t=sg(ts, lang))
        s.append(bar(x, Y(0), Y(ts), bw, "s1", tip))
    first, last = SCREEN[0], SCREEN[-1]
    s.append(f'<text class="label" x="{left + 2}" y="{Y(first[3]) - 8:.1f}">'
             f'{escape(f"{sg(first[3], lang)}  {name(first[0])}, {first[1]} min")}</text>')
    s.append(f'<text class="label" x="{left + pw - 2}" y="{Y(last[3]) + 20:.1f}" text-anchor="end">'
             f'{escape(f"{name(last[0])}, {last[1]} min  {sg(last[3], lang)}")}</text>')
    s.append(f'<text class="axis-title" x="{left + pw / 2}" y="{h - 14}" text-anchor="middle">{escape(t["st_x"])}</text>')
    s.append(f'<text class="axis-title" transform="translate(18 {top + ph / 2}) rotate(-90)" '
             f'text-anchor="middle">{escape(t["st_y"])}</text>')
    s.append("</svg>")
    write_svg(OUT, "screen-t", lang, "\n".join(s))
    write_csv(OUT, "screen-t", lang, t["st_csv"],
              [[name(r), tf, sg(c1, lang), sg(ts, lang), sg(c0, lang), sg(c2, lang), num(rt, ".2f", lang), "screen_D.md"]
               for r, tf, c1, ts, c0, c2, rt in SCREEN])


def d_vs_v(lang: str) -> None:
    t = T[lang]
    w = 900
    left, right, top, rh, gap = 230, 70, 70, 30, 34
    h = top + rh * len(SYSTEMS) + 2 * gap + 56
    xmin, xmax = -8.0, 10.0
    pw = w - left - right

    def X(v: float) -> float:
        return left + pw * (v - xmin) / (xmax - xmin)

    s = svg_open(w, h, t["dv_title"], t["dv_desc"], "d-vs-v")
    s.append('<circle class="s3" cx="26" cy="22" r="5"/>')
    s.append(f'<text class="legend" x="38" y="27">{escape(t["dv_leg_d"])}</text>')
    s.append('<circle class="s1" cx="386" cy="22" r="5"/>')
    s.append(f'<text class="legend" x="398" y="27">{escape(t["dv_leg_v"])}</text>')
    bottom_y = h - 56
    for v in range(-8, 11, 2):
        c = "zero" if v == 0 else "grid"
        s.append(f'<line class="{c}" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{top - 8}" y2="{bottom_y}"/>')
        s.append(f'<text class="tick" x="{X(v):.1f}" y="{bottom_y + 20}" text-anchor="middle">'
                 f'{num(v, "+d", lang) if v else "0"}</text>')
    y = top
    for i, (rule, chosen, d, v) in enumerate(SYSTEMS):
        if i == 0 or chosen != SYSTEMS[i - 1][1]:
            s.append(f'<text class="row-label" x="20" y="{y + 22}" font-weight="600">'
                     f'{escape(t["dv_chosen"] if chosen else t["dv_rest"])}</text>')
            y += gap
        cy = y + rh / 2
        s.append(f'<text class="row-label" x="36" y="{cy + 5:.1f}">{escape(name(rule))}</text>')
        lo, hi = sorted((X(d), X(v)))
        s.append(f'<line class="axis" x1="{lo:.1f}" x2="{hi:.1f}" y1="{cy:.1f}" y2="{cy:.1f}" stroke-width="2"/>')
        tip = t["dv_tip"].format(name=name(rule), d=sg(d, lang), v=sg(v, lang))
        s.append(f'<circle class="s3" cx="{X(d):.1f}" cy="{cy:.1f}" r="6"><title>{escape(tip)}</title></circle>')
        s.append(f'<circle class="s1" cx="{X(v):.1f}" cy="{cy:.1f}" r="6"><title>{escape(tip)}</title></circle>')
        s.append(f'<text class="label" x="{w - right + 60}" y="{cy + 5:.1f}" text-anchor="end">{sg(v, lang)}</text>')
        y += rh
    s.append(f'<text class="axis-title" x="{left + pw / 2}" y="{h - 14}" text-anchor="middle">{escape(t["dv_x"])}</text>')
    s.append("</svg>")
    write_svg(OUT, "d-vs-v", lang, "\n".join(s))
    write_csv(OUT, "d-vs-v", lang, t["dv_csv"],
              [[name(r), t["yes"] if c else t["no"], sg(d, lang), sg(v, lang), "portfolio_V.md, per system table"]
               for r, c, d, v in SYSTEMS])


def years(lang: str) -> None:
    t = T[lang]
    w, h = 900, 380
    left, right, top, bottom = 70, 24, 76, 50
    pw, ph = w - left - right, h - top - bottom
    ymin, ymax = -20.0, 20.0
    slot = pw / len(P6_YEARS)
    bw = slot * 0.56

    def Y(v: float) -> float:
        return top + ph * (ymax - v) / (ymax - ymin)

    s = svg_open(w, h, t["yr_title"], t["yr_desc"], "p6-years")
    s.append('<rect class="s2" x="20" y="16" width="12" height="12" rx="2"/>')
    s.append(f'<text class="legend" x="40" y="27">{escape(t["yr_leg_d"])}</text>')
    s.append('<rect class="s1" x="20" y="40" width="12" height="12" rx="2"/>')
    s.append(f'<text class="legend" x="40" y="51">{escape(t["yr_leg_v"])}</text>')
    v = ymin
    while v <= ymax + 1e-9:
        c = "zero" if abs(v) < 1e-9 else "grid"
        s.append(f'<line class="{c}" x1="{left}" x2="{left + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        s.append(f'<text class="tick" x="{left - 8}" y="{Y(v) + 5:.1f}" text-anchor="end">'
                 f'{num(v, "+.0f", lang) if v else "0"}</text>')
        v += 4
    for i, (yr, val, period) in enumerate(P6_YEARS):
        x = left + slot * i + (slot - bw) / 2
        c = "s2" if period == "D" else "s1"
        tip = t["yr_tip"].format(yr=yr, v=sg(val, lang, "+.1f"), kind=t["yr_in"] if period == "D" else t["yr_out"])
        s.append(bar(x, Y(0), Y(val), bw, c, tip))
        ly = Y(val) - 8 if val >= 0 else Y(val) + 20
        s.append(f'<text class="label" x="{x + bw / 2:.1f}" y="{ly:.1f}" text-anchor="middle">{sg(val, lang, "+.1f")}</text>')
        s.append(f'<text class="tick" x="{x + bw / 2:.1f}" y="{top + ph + 22}" text-anchor="middle">'
                 f'{yr if lang == "en" else f"{yr}."}</text>')
    s.append(f'<text class="axis-title" transform="translate(18 {top + ph / 2}) rotate(-90)" '
             f'text-anchor="middle">{escape(t["yr_y"])}</text>')
    s.append("</svg>")
    write_svg(OUT, "p6-years", lang, "\n".join(s))
    write_csv(OUT, "p6-years", lang, t["yr_csv"],
              [[yr, sg(val, lang, "+.1f"), t["yr_in"] if p == "D" else t["yr_out"],
                "portfolio_V.md, " + ("D table" if p == "D" else "V table")]
               for yr, val, p in P6_YEARS])


def month(i: int) -> tuple[int, int]:
    y, m = divmod(CUM_START[0] * 12 + CUM_START[1] - 1 + i, 12)
    return y, m + 1


def curve(lang: str) -> None:
    t = T[lang]
    w, h = 900, 420
    left, right, top, bottom = 76, 70, 70, 50
    pw, ph = w - left - right, h - top - bottom
    ymin, ymax = -2000.0, 7000.0
    n = len(P6_CUM)

    def X(i: float) -> float:
        return left + pw * i / (n - 1)

    def Y(v: float) -> float:
        return top + ph * (ymax - v) / (ymax - ymin)

    def ym(i: int) -> str:
        y, m = month(i)
        return f"{y}-{m:02d}"

    s = svg_open(w, h, t["cv_title"], t["cv_desc"], "p6-curve")
    s.append('<line class="s1" x1="20" y1="22" x2="42" y2="22" stroke-width="2.5"/>')
    s.append(f'<text class="legend" x="50" y="27">{escape(t["cv_p6"])}</text>')
    s.append('<line class="s3" x1="430" y1="22" x2="452" y2="22" stroke-width="2" stroke-dasharray="5 4"/>')
    s.append(f'<text class="legend" x="460" y="27">{escape(t["cv_p12"])}</text>')
    v = ymin
    while v <= ymax + 1e-9:
        c = "zero" if abs(v) < 1e-9 else "grid"
        s.append(f'<line class="{c}" x1="{left}" x2="{left + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        s.append(f'<text class="tick" x="{left - 8}" y="{Y(v) + 5:.1f}" text-anchor="end">'
                 f'{num(v, "+,.0f", lang) if v else "0"}</text>')
        v += 1000
    for i in range(n):
        y, m = month(i)
        if m == 1:
            s.append(f'<text class="tick" x="{X(i):.1f}" y="{top + ph + 22}" text-anchor="middle">'
                     f'{y if lang == "en" else f"{y}."}</text>')
    xs = X(SEALED_FROM - 0.5)
    s.append(f'<line class="zero" x1="{xs:.1f}" x2="{xs:.1f}" y1="{top - 14}" y2="{top + ph}" stroke-dasharray="6 4" stroke-width="1.5"/>')
    s.append(f'<text class="tick" x="{xs + 8:.1f}" y="{top - 2}">{escape(t["cv_sealed"])}</text>')
    s.append(f'<text class="tick" x="{xs - 8:.1f}" y="{top - 2}" text-anchor="end">{escape(t["cv_chosen"])}</text>')
    for vals, cls, nm in ((P12_CUM, "s3", "P12"), (P6_CUM, "s1", "P6")):
        d = "M" + " L".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
        s.append(f'<path class="{cls}" d="{d}"/>')
        tip = t["cv_tip"].format(name=nm, m=ym(n - 1), v=num(vals[-1], "+,.1f", lang))
        s.append(f'<circle class="{cls}" cx="{X(n - 1):.1f}" cy="{Y(vals[-1]):.1f}" r="5"><title>{escape(tip)}</title></circle>')
        s.append(f'<text class="label" x="{X(n - 1) + 10:.1f}" y="{Y(vals[-1]) + 5:.1f}">{num(vals[-1], "+,.0f", lang)}</text>')
    i = SEALED_FROM - 1
    tip = t["cv_tip"].format(name="P6", m=ym(i), v=num(P6_CUM[i], "+,.1f", lang))
    s.append(f'<circle class="s1" cx="{X(i):.1f}" cy="{Y(P6_CUM[i]):.1f}" r="5"><title>{escape(tip)}</title></circle>')
    s.append(f'<text class="label" x="{X(i) - 10:.1f}" y="{Y(P6_CUM[i]) - 12:.1f}" text-anchor="end">'
             f'{num(P6_CUM[i], "+,.0f", lang)}</text>')
    s.append(f'<text class="axis-title" transform="translate(18 {top + ph / 2}) rotate(-90)" '
             f'text-anchor="middle">{escape(t["cv_y"])}</text>')
    s.append("</svg>")
    write_svg(OUT, "p6-curve", lang, "\n".join(s))
    write_csv(OUT, "p6-curve", lang, t["cv_csv"],
              [[ym(i), num(a, ".1f", lang), num(b, ".1f", lang), t["cv_src"]] for i, (a, b) in enumerate(zip(P6_CUM, P12_CUM))])


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for lang in LANGS:
        screen_t(lang)
        d_vs_v(lang)
        years(lang)
        curve(lang)
    print("charts written to", OUT.name)


if __name__ == "__main__":
    main()
