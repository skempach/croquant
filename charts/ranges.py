"""Shared drawing code for range charts (Monte Carlo percentiles, bootstrap intervals).

Two kinds of row:
  box  - five percentiles (p5, p25, p50, p75, p95): a line from p5 to p95, a box from p25 to p75,
         and a light tick at the median. Used for Monte Carlo results.
  ci   - an estimate with its 95% interval: a line across the interval and a dot at the estimate.
         Used for bootstrap confidence intervals.

Standard library only. Nothing here computes a result; it only places the numbers it is given.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from xml.sax.saxutils import escape


@dataclass
class Row:
    name: str
    cls: str                       # "s1" (black) or "s2" (red)
    vals: tuple[float, ...]        # box: (p5, p25, p50, p75, p95); ci: (lo, est, hi)
    tip: str
    right: str = ""                # short label printed in the right margin
    group: str = ""                # optional group heading drawn above the row
    extra: list[str] = field(default_factory=list)


def svg_open(w: int, h: int, title: str, desc: str, uid: str) -> list[str]:
    """uid keeps the title/desc ids unique when several charts sit on one page."""
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="{uid}-t {uid}-d">',
            f'<title id="{uid}-t">{escape(title)}</title><desc id="{uid}-d">{escape(desc)}</desc>']


def range_chart(rows: list[Row], *, uid: str, kind: str, xmin: float, xmax: float, step: float,
                xfmt, xtitle: str, title: str, desc: str, legend: list[str],
                label_w: int = 300, right_w: int = 120, row_h: int = 46,
                ref: tuple[float, str] | None = None, right_title: str = "") -> str:
    w = 900
    top = 40 + 22 * len(legend) + (24 if right_title else 0)
    groups = sum(1 for r in rows if r.group)
    h = top + row_h * len(rows) + 30 * groups + 62
    left, right = label_w, right_w
    pw = w - left - right

    def X(v: float) -> float:
        v = min(max(v, xmin), xmax)
        return left + pw * (v - xmin) / (xmax - xmin)

    s = svg_open(w, h, title, desc, uid)
    for i, line in enumerate(legend):
        s.append(f'<text class="legend" x="20" y="{26 + 22 * i}">{escape(line)}</text>')
    if right_title:
        s.append(f'<text class="axis-title" x="{w - 12}" y="{top - 10}" text-anchor="end">{escape(right_title)}</text>')
    bottom_y = h - 62
    v = xmin
    while v <= xmax + 1e-9:
        c = "zero" if abs(v) < 1e-9 else "grid"
        s.append(f'<line class="{c}" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{top - 4}" y2="{bottom_y}"/>')
        s.append(f'<text class="tick" x="{X(v):.1f}" y="{bottom_y + 20}" text-anchor="middle">{xfmt(v)}</text>')
        v += step
    if ref:
        s.append(f'<line class="axis" x1="{X(ref[0]):.1f}" x2="{X(ref[0]):.1f}" y1="{top - 4}" y2="{bottom_y}" '
                 'stroke-dasharray="5 4" stroke-width="1.5"/>')
        s.append(f'<text class="tick" x="{X(ref[0]) + 6:.1f}" y="{top - 10}">{escape(ref[1])}</text>')
    s.append(f'<text class="axis-title" x="{left + pw / 2}" y="{h - 14}" text-anchor="middle">{escape(xtitle)}</text>')

    y = top
    for r in rows:
        if r.group:
            s.append(f'<text class="row-label" x="20" y="{y + 20}" font-weight="600">{escape(r.group)}</text>')
            y += 30
        cy = y + row_h / 2
        s.append(f'<text class="row-label" x="20" y="{cy + 5:.1f}">{escape(r.name)}</text>')
        if kind == "box":
            p5, p25, p50, p75, p95 = r.vals
            s.append(f'<line class="{r.cls} whisker" x1="{X(p5):.1f}" x2="{X(p95):.1f}" y1="{cy:.1f}" y2="{cy:.1f}"/>')
            bw = max(X(p75) - X(p25), 3)
            s.append(f'<rect class="{r.cls} box" x="{X(p25):.1f}" y="{cy - 9:.1f}" width="{bw:.1f}" height="18" rx="4">'
                     f'<title>{escape(r.tip)}</title></rect>')
            s.append(f'<line class="median" x1="{X(p50):.1f}" x2="{X(p50):.1f}" y1="{cy - 7:.1f}" y2="{cy + 7:.1f}"/>')
        else:
            lo, est, hi = r.vals
            s.append(f'<line class="{r.cls} whisker" x1="{X(lo):.1f}" x2="{X(hi):.1f}" y1="{cy:.1f}" y2="{cy:.1f}"/>')
            s.append(f'<circle class="{r.cls}" cx="{X(est):.1f}" cy="{cy:.1f}" r="5.5"><title>{escape(r.tip)}</title></circle>')
        if r.right:
            s.append(f'<text class="label" x="{w - 12}" y="{cy + 5:.1f}" text-anchor="end">{escape(r.right)}</text>')
        s += r.extra
        y += row_h
    s.append("</svg>")
    return "\n".join(s)
