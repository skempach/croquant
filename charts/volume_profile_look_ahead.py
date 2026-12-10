"""Charts for the case file content/cases/volume-profile-look-ahead/, in English and Croatian.

Every number below is copied from the study's own reports (study folder "Volume profile study",
reports/screen_D.md, reports/explore_D.md and reports/monte_carlo.md, generated 2026-09-30).
Nothing is computed or rounded here; the CSVs written next to the SVGs carry the source of each value.
Each chart is written twice from the same numbers: name.svg / name.csv and name.hr.svg / name.hr.csv.

Run:  python charts/volume_profile_look_ahead.py      (standard library only)
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from loc import LANGS, num, pct, write_csv, write_svg
from ranges import Row, range_chart, svg_open

OUT = Path(__file__).resolve().parents[1] / "content" / "cases" / "volume-profile-look-ahead"

# ---- data: reports/screen_D.md, main table (family) and Diagnostics table (LA-*) ----
STOPS = [0.15, 0.3, 0.5, 0.75, 1, 1.5, 2, 3, 5]          # the paper's stop sizes, % of price
CELLS = ["K015", "K030", "K050", "K075", "K100", "K150", "K200", "K300", "K500"]
CAUSAL_C1 = [-2.34, -2.95, -1.64, -1.90, -2.17, -2.89, -1.45, -1.48, -4.96]
CAUSAL_T = [-5.32, -5.02, -1.89, -1.73, -1.71, -1.90, -0.93, -0.82, -2.25]
CAUSAL_N = [620] * 9
LA_C1 = [0.87, 1.70, 5.09, 9.22, 11.50, 14.40, 19.83, 23.06, 23.71]
LA_T = [0.85, 1.39, 3.48, 5.16, 5.62, 5.86, 7.48, 8.36, 7.96]
LA_N = [625] * 9

# ---- data: K200 in three worlds, C1 pts/trade ----
# real MNQ: screen_D.md (K200, LA-K200)
# random walk A (each session's 1-min bars permuted): screen_D.md, SYN0..SYN4 rows
# random walk B (i.i.d. bootstrap): explore_D.md, SYNB0..SYNB4 rows
WORLDS = [
    ({"en": "Real MNQ, 2019-09 to 2022-12", "hr": "Stvarni MNQ, 2019-09 do 2022-12"}, [-1.45], [19.83],
     "screen_D.md: K200, LA-K200"),
    ({"en": "Random walk A, 5 seeds", "hr": "Random walk A, 5 seedova"},
     [-0.66, -3.10, -2.25, -2.47, -5.40], [22.26, 16.95, 16.49, 21.29, 18.49],
     "screen_D.md: SYN0..SYN4-K200, SYN0..SYN4-LA-K200"),
    ({"en": "Random walk B, 5 seeds", "hr": "Random walk B, 5 seedova"},
     [-8.62, -4.61, -6.30, -5.81, -4.25], [18.56, 22.18, 27.05, 21.80, 29.05],
     "explore_D.md: SYNB0..SYNB4-K200, SYNB0..SYNB4-LA-K200"),
]

# ---- data: reports/monte_carlo.md (10,000 simulations each) ----
# MC1-MC4: final return after 420 trades risking 2% per trade, compounding, p5 / p25 / p50 / p75 / p95,
# and P(profit). Cell K200 on D (tradable rule, 2% stop).
MC_K200 = [
    ({"en": "Reshuffle the trades (the paper's method)", "hr": "Miješanje tradeova (metoda iz rada)"},
     "MC1 iid (paper method)", (-65, -51, -39, -23, 7), 7.9),
    ({"en": "Reshuffle blocks of 20 trades", "hr": "Miješanje blokova od 20 tradeova"},
     "MC2 block 20", (-65, -51, -38, -22, 7), 7.1),
    ({"en": "Also allow for luck in the sample", "hr": "Uz to i sreća u uzorku"},
     "MC3 edge uncertainty", (-70, -54, -39, -17, 28), 13.7),
    ({"en": "No edge: gross average set to 0", "hr": "Bez edgea: bruto prosjek na 0"},
     "MC4 null (no gross edge)", (-63, -49, -36, -19, 12), 9.2),
]
# MC5: 1 MNQ for one year, $ P&L p5 / p25 / p50 / p75 / p95, trades per year, P(losing year)
MC_YEAR = [
    ({"en": "Tradable rule, 2% stop", "hr": "Pravilo za trgovanje, stop 2 %"}, "K200", "s1", 188,
     (-2235, -1243, -540, 181, 1177), 69.6),
    ({"en": "Look-ahead target, 2% stop", "hr": "Look-ahead target, stop 2 %"}, "LA-K200", "s2", 190,
     (4913, 6398, 7475, 8648, 10397), 0.0),
    ({"en": "Look-ahead target, 5% stop", "hr": "Look-ahead target, stop 5 %"}, "LA-K500", "s2", 190,
     (5973, 7755, 8981, 10228, 12155), 0.0),
]

T = {
    "en": {
        "legend_causal": "Causal target (developing POC, tradable)",
        "legend_la": "Look-ahead target (final POC, as in the paper)",
        "causal": "Causal target", "la": "Look-ahead target", "kind_causal": "causal target", "kind_la": "look-ahead target",
        "ptr": "pts/trade",
        "sweep_title": "Net points per trade by stop size, MNQ development period",
        "sweep_desc": "Two lines over the paper's nine stop sizes. The look-ahead target rises from +0.87 to "
                      "+23.71 points per trade. The causal target stays negative at every stop, between -1.45 and -4.96.",
        "sweep_x": "Stop size in the paper (carried over to MNQ in units of daily volatility)",
        "sweep_y": "Net points per trade, after costs",
        "sweep_csv": ["paper stop", "cell", "causal pts/trade", "causal t", "look-ahead pts/trade", "look-ahead t", "source"],
        "worlds_title": "Same rule, three worlds: points per trade at the paper's 2% stop",
        "worlds_desc": "Dot plot. On real MNQ the causal target loses 1.45 points per trade and the look-ahead "
                       "target makes 19.83. On two kinds of random walk, where no edge can exist, the look-ahead "
                       "target still makes +16.49 to +29.05 per trade.",
        "worlds_x": "Net points per trade, after costs (2% stop, K200)",
        "seed": "seed", "real": "real",
        "worlds_csv": ["world", "run", "causal pts/trade", "look-ahead pts/trade", "source"],
        "box_legend": "Box: the middle half of the 10,000 runs. Line: 90% of runs (5th to 95th percentile). Light tick: the median.",
        "mcm_title": "The tradable rule under four Monte Carlo methods",
        "mcm_desc": "Range chart. Fed the tradable 2% stop version, every method gives a median loss between "
                    "36% and 39% and a chance of profit between 7.1% and 13.7%. The run with the edge removed "
                    "looks the same as the others.",
        "mcm_x": "Final return after 420 trades, risking 2% per trade", "mcm_right": "Chance of profit",
        "mcm_tip": "{name} ({src}): final return p5 {p5}, median {p50}, p95 {p95}; P(profit) {pp}",
        "mcm_csv": ["method", "final return p5", "p25", "median", "p75", "p95", "P(profit)", "source"],
        "mcy_title": "One year with one MNQ contract: the tradable rule against the look-ahead target",
        "mcy_desc": "Range chart. The tradable 2% version has a median year of -$540 and a 69.6% chance of a "
                    "losing year. The look-ahead versions show a median year of +$7,475 and +$8,981 and never lose, "
                    "because their target is only known after the close.",
        "mcy_legend2": "Black: tradable. Red: uses data from later in the day, cannot be traded.",
        "mcy_x": "Profit or loss after one year, 1 MNQ contract, after costs", "mcy_right": "Chance of a losing year",
        "mcy_tip": "{name} ({cell}), {n} trades a year: p5 {p5}, median {p50}, p95 {p95}; chance of a losing year {ply}",
        "mcy_csv": ["version", "cell", "trades a year", "P&L p5", "p25", "median", "p75", "p95",
                    "chance of a losing year", "source"],
    },
    "hr": {
        "legend_causal": "Kauzalni target (developing POC, za trgovanje)",
        "legend_la": "Look-ahead target (konačni POC, kao u radu)",
        "causal": "Kauzalni target", "la": "Look-ahead target", "kind_causal": "kauzalni target", "kind_la": "look-ahead target",
        "ptr": "bod./trade",
        "sweep_title": "Neto bodova po tradeu po veličini stopa, MNQ razvojno razdoblje",
        "sweep_desc": "Dvije linije preko devet veličina stopa iz rada. Look-ahead target raste od +0,87 do "
                      "+23,71 boda po tradeu. Kauzalni target ostaje negativan na svakom stopu, između -1,45 i -4,96.",
        "sweep_x": "Veličina stopa u radu (prenesena na MNQ u jedinicama dnevne volatilnosti)",
        "sweep_y": "Neto bodova po tradeu, nakon troškova",
        "sweep_csv": ["stop iz rada", "ćelija", "kauzalno bod./trade", "kauzalno t", "look-ahead bod./trade",
                      "look-ahead t", "izvor"],
        "worlds_title": "Isto pravilo, tri svijeta: bodova po tradeu uz stop od 2 % iz rada",
        "worlds_desc": "Točkasti graf. Na stvarnom MNQ-u kauzalni target gubi 1,45 boda po tradeu, a look-ahead "
                       "target zarađuje 19,83. Na dvije vrste random walka, gdje edge ne može "
                       "postojati, look-ahead target i dalje zarađuje od +16,49 do +29,05 po tradeu.",
        "worlds_x": "Neto bodova po tradeu, nakon troškova (stop 2 %, K200)",
        "seed": "seed", "real": "stvarno",
        "worlds_csv": ["svijet", "pokretanje", "kauzalno bod./trade", "look-ahead bod./trade", "izvor"],
        "box_legend": "Kutija: srednja polovina od 10.000 simulacija. Linija: 90 % simulacija (5. do 95. percentil). Svijetla crtica: medijan.",
        "mcm_title": "Pravilo za trgovanje kroz četiri Monte Carlo metode",
        "mcm_desc": "Graf raspona. Uz verziju sa stopom od 2 % svaka metoda daje medijan gubitka između 36 % i 39 % "
                    "i vjerojatnost profita između 7,1 % i 13,7 %. Simulacija bez edgea izgleda isto kao ostale.",
        "mcm_x": "Konačni povrat nakon 420 tradeova, uz rizik od 2 % po tradeu",
        "mcm_right": "Vjerojatnost profita",
        "mcm_tip": "{name} ({src}): konačni povrat p5 {p5}, medijan {p50}, p95 {p95}; vjerojatnost profita {pp}",
        "mcm_csv": ["metoda", "konačni povrat p5", "p25", "medijan", "p75", "p95", "vjerojatnost profita", "izvor"],
        "mcy_title": "Jedna godina s jednim MNQ ugovorom: pravilo za trgovanje prema look-ahead targetu",
        "mcy_desc": "Graf raspona. Verzija za trgovanje sa stopom od 2 % ima medijan godine od -540 $ i 69,6 % "
                    "vjerojatnosti gubitničke godine. Look-ahead verzije imaju medijan godine od "
                    "+7.475 $ i +8.981 $ i nikad ne gube, jer je njihov target poznat tek nakon zatvaranja.",
        "mcy_legend2": "Crno: za trgovanje. Crveno: koristi podatke iz kasnijeg dijela dana, ne može se trgovati.",
        "mcy_x": "Profit ili gubitak nakon jedne godine, 1 MNQ ugovor, nakon troškova (USD)",
        "mcy_right": "Vjerojatnost gubitničke godine",
        "mcy_tip": "{name} ({cell}), {n} tradeova godišnje: p5 {p5}, medijan {p50}, p95 {p95}; "
                   "vjerojatnost gubitničke godine {ply}",
        "mcy_csv": ["verzija", "ćelija", "tradeova godišnje", "P&L p5", "p25", "medijan", "p75", "p95",
                    "vjerojatnost gubitničke godine", "izvor"],
    },
}


def sg(v: float, lang: str) -> str:
    """Signed, 2 decimals: +19.83 / +19,83."""
    return num(v, "+.2f", lang)


def stop_label(v: float, lang: str) -> str:
    return pct(v, "g", lang)


def signed_pct(v: float, lang: str) -> str:
    return "0" if v == 0 else pct(v, "+.0f", lang)


def usd_whole(v: float, lang: str) -> str:
    body = num(abs(v), ",.0f", lang)
    s = "+" if v > 0 else "-" if v < 0 else ""
    return f"{s}${body}" if lang == "en" else f"{s}{body} $"


def usd_k(v: float, lang: str) -> str:
    if v == 0:
        return "$0" if lang == "en" else "0"
    s = "+" if v > 0 else "-"
    return f"{s}${abs(v) / 1000:g}k" if lang == "en" else f"{s}{abs(v) / 1000:g} tis."


def legend(x: float, y: float, t: dict) -> list[str]:
    return [
        f'<line class="s1" x1="{x}" y1="{y}" x2="{x + 22}" y2="{y}" stroke-width="2"/>',
        f'<circle class="s1" cx="{x + 11}" cy="{y}" r="4"/>',
        f'<text class="legend" x="{x + 30}" y="{y + 4}">{escape(t["legend_causal"])}</text>',
        f'<line class="s2" x1="{x + 345}" y1="{y}" x2="{x + 367}" y2="{y}" stroke-width="2"/>',
        f'<circle class="s2" cx="{x + 356}" cy="{y}" r="4"/>',
        f'<text class="legend" x="{x + 375}" y="{y + 4}">{escape(t["legend_la"])}</text>',
    ]


def stop_sweep(lang: str) -> None:
    t = T[lang]
    w, h = 900, 400
    left, right, top, bottom = 64, 150, 48, 56
    pw, ph = w - left - right, h - top - bottom
    ymin, ymax = -6.0, 26.0

    def X(i: int) -> float:
        return left + pw * i / (len(STOPS) - 1)

    def Y(v: float) -> float:
        return top + ph * (ymax - v) / (ymax - ymin)

    s = svg_open(w, h, t["sweep_title"], t["sweep_desc"], "stop-sweep")
    s += legend(left, 20, t)
    for v in range(-5, 26, 5):
        cls = "zero" if v == 0 else "grid"
        s.append(f'<line class="{cls}" x1="{left}" x2="{left + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        s.append(f'<text class="tick" x="{left - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{f"{v:+d}" if v else "0"}</text>')
    for i, st in enumerate(STOPS):
        s.append(f'<text class="tick" x="{X(i):.1f}" y="{top + ph + 20}" text-anchor="middle">{stop_label(st, lang)}</text>')
    s.append(f'<text class="axis-title" x="{left + pw / 2}" y="{h - 10}" text-anchor="middle">{escape(t["sweep_x"])}</text>')
    s.append(f'<text class="axis-title" transform="translate(16 {top + ph / 2}) rotate(-90)" '
             f'text-anchor="middle">{escape(t["sweep_y"])}</text>')
    for cls, vals, ts, ns, name in (("s2", LA_C1, LA_T, LA_N, t["la"]),
                                    ("s1", CAUSAL_C1, CAUSAL_T, CAUSAL_N, t["causal"])):
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
        s.append(f'<path class="{cls}" d="{d}"/>')
        for i, v in enumerate(vals):
            tip = (f"{name}, stop {stop_label(STOPS[i], lang)} ({CELLS[i]}): {sg(v, lang)} {t['ptr']}, "
                   f"t {num(ts[i], '+.2f', lang)}, n {ns[i]}")
            s.append(f'<circle class="{cls}" cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4.5"><title>{escape(tip)}</title></circle>')
        s.append(f'<text class="label" x="{X(8) + 12:.1f}" y="{Y(vals[-1]) + 4:.1f}">{escape(name)}</text>')
    # selective labels: the paper's "optimal" 2% stop (primary cell K200)
    s.append(f'<text class="label" x="{X(6):.1f}" y="{Y(LA_C1[6]) - 12:.1f}" text-anchor="middle">{sg(LA_C1[6], lang)}</text>')
    s.append(f'<text class="label" x="{X(6):.1f}" y="{Y(CAUSAL_C1[6]) + 22:.1f}" text-anchor="middle">{sg(CAUSAL_C1[6], lang)}</text>')
    s.append("</svg>")
    write_svg(OUT, "stop-sweep", lang, "\n".join(s))
    write_csv(OUT, "stop-sweep", lang, t["sweep_csv"],
              [[stop_label(STOPS[i], lang), CELLS[i], sg(CAUSAL_C1[i], lang), sg(CAUSAL_T[i], lang),
                sg(LA_C1[i], lang), sg(LA_T[i], lang), f"screen_D.md: {CELLS[i]}, LA-{CELLS[i]}"]
               for i in range(len(STOPS))])


def worlds(lang: str) -> None:
    t = T[lang]
    w, h = 900, 300
    left, right, top, bottom = 250, 30, 52, 50
    pw = w - left - right
    rh = (h - top - bottom) / len(WORLDS)
    xmin, xmax = -10.0, 32.0

    def X(v: float) -> float:
        return left + pw * (v - xmin) / (xmax - xmin)

    s = svg_open(w, h, t["worlds_title"], t["worlds_desc"], "worlds")
    s += legend(20, 20, t)
    for v in range(-10, 31, 10):
        cls = "zero" if v == 0 else "grid"
        s.append(f'<line class="{cls}" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{top - 6}" y2="{h - bottom}"/>')
        s.append(f'<text class="tick" x="{X(v):.1f}" y="{h - bottom + 18}" text-anchor="middle">'
                 f'{"0" if v == 0 else f"{v:+d}"}</text>')
    s.append(f'<text class="axis-title" x="{left + pw / 2}" y="{h - 8}" text-anchor="middle">{escape(t["worlds_x"])}</text>')
    for r, (names, causal, la, _src) in enumerate(WORLDS):
        name = names[lang]
        cy = top + rh * (r + 0.5)
        if r:
            s.append(f'<line class="grid" x1="20" x2="{w - right}" y1="{top + rh * r:.1f}" y2="{top + rh * r:.1f}"/>')
        s.append(f'<text class="row-label" x="20" y="{cy + 4:.1f}">{escape(name)}</text>')
        for cls, vals, kind in (("s1", causal, t["kind_causal"]), ("s2", la, t["kind_la"])):
            for k, v in enumerate(vals):
                seed = f", {t['seed']} {k}" if len(vals) > 1 else ""
                tip = f"{name}: {kind}{seed}: {sg(v, lang)} {t['ptr']}"
                s.append(f'<circle class="{cls}" cx="{X(v):.1f}" cy="{cy:.1f}" r="5"><title>{escape(tip)}</title></circle>')
        if len(causal) == 1:
            s.append(f'<text class="label" x="{X(causal[0]):.1f}" y="{cy - 12:.1f}" text-anchor="middle">{sg(causal[0], lang)}</text>')
            s.append(f'<text class="label" x="{X(la[0]):.1f}" y="{cy - 12:.1f}" text-anchor="middle">{sg(la[0], lang)}</text>')
    s.append("</svg>")
    write_svg(OUT, "worlds", lang, "\n".join(s))
    rows = []
    for names, causal, la, src in WORLDS:
        for k in range(len(causal)):
            run = t["real"] if len(causal) == 1 else f"{t['seed']} {k}"
            rows.append([names[lang], run, sg(causal[k], lang), sg(la[k], lang), src])
    write_csv(OUT, "worlds", lang, t["worlds_csv"], rows)


def mc_methods(lang: str) -> None:
    t = T[lang]
    rows = []
    for names, src, vals, pp in MC_K200:
        f = [signed_pct(v, lang) for v in vals]
        rows.append(Row(names[lang], "s1", vals,
                        t["mcm_tip"].format(name=names[lang], src=src, p5=f[0], p50=f[2], p95=f[4],
                                            pp=pct(pp, ".1f", lang)),
                        right=pct(pp, ".1f", lang)))
    svg = range_chart(rows, uid="mc-methods", kind="box", xmin=-80, xmax=40, step=20,
                      xfmt=lambda v: signed_pct(v, lang), label_w=330, xtitle=t["mcm_x"],
                      right_title=t["mcm_right"], title=t["mcm_title"], desc=t["mcm_desc"], legend=[t["box_legend"]])
    write_svg(OUT, "mc-methods", lang, svg)
    write_csv(OUT, "mc-methods", lang, t["mcm_csv"],
              [[names[lang], *(signed_pct(v, lang) for v in vals), pct(pp, ".1f", lang),
                f"monte_carlo.md: K200 on D, {src}"] for names, src, vals, pp in MC_K200])


def mc_year(lang: str) -> None:
    t = T[lang]
    rows = []
    for names, cell, cls, n, vals, ply in MC_YEAR:
        f = [usd_whole(v, lang) for v in vals]
        rows.append(Row(names[lang], cls, vals,
                        t["mcy_tip"].format(name=names[lang], cell=cell, n=n, p5=f[0], p50=f[2], p95=f[4],
                                            ply=pct(ply, ".1f", lang)),
                        right=pct(ply, ".1f", lang)))
    svg = range_chart(rows, uid="mc-year", kind="box", xmin=-4000, xmax=14000, step=2000,
                      xfmt=lambda v: usd_k(v, lang), label_w=270, xtitle=t["mcy_x"], right_title=t["mcy_right"],
                      title=t["mcy_title"], desc=t["mcy_desc"], legend=[t["box_legend"], t["mcy_legend2"]])
    write_svg(OUT, "mc-year", lang, svg)
    write_csv(OUT, "mc-year", lang, t["mcy_csv"],
              [[names[lang], cell, n, *(usd_whole(v, lang) for v in vals), pct(ply, ".1f", lang),
                f"monte_carlo.md: {cell} on D, MC5"] for names, cell, _cls, n, vals, ply in MC_YEAR])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for lang in LANGS:
        stop_sweep(lang)
        worlds(lang)
        mc_methods(lang)
        mc_year(lang)
    print("charts written to", OUT.name)
