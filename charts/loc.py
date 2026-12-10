"""Language helpers for the chart scripts: number formats, file names and CSV dialect.

English: 1,857 / 10.64 / 79.4% / +$9.09 / CSV with "," between fields.
Croatian: 1.857 / 10,64 / 79,4 % / +9,09 $ / CSV with ";" between fields (the decimal comma needs it),
          written next to the English file as name.hr.svg / name.hr.csv. Hugo uses the .hr files on
          the Croatian page automatically.
Only the formatting changes: every chart is drawn twice from the same numbers.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

LANGS = ("en", "hr")
_SWAP = str.maketrans({",": ".", ".": ","})
NBSP = "\u00a0"
# Croatian puts a space between a number and its unit; it must not break across lines.
_UNIT = re.compile(r"(\d) (%|\$|p\.[ \u00a0]b\.|bod\.)")
_PB = re.compile(r"p\. b\.")


def nbsp(text: str) -> str:
    """79,4 % -> 79,4<nbsp>%, also before $, p. b. and bod.; and p. b. itself never splits."""
    return _UNIT.sub(lambda m: m.group(1) + NBSP + m.group(2), _PB.sub("p." + NBSP + "b.", text))


def suffix(lang: str) -> str:
    return "" if lang == "en" else f".{lang}"


def num(v: float, spec: str, lang: str) -> str:
    """format(v, spec) with the language's decimal and thousands separators."""
    s = format(v, spec)
    return s if lang == "en" else s.translate(_SWAP)


def pct(v: float, spec: str, lang: str) -> str:
    s = num(v, spec, lang)
    return f"{s}%" if lang == "en" else f"{s}{NBSP}%"


def usd(v: float, lang: str, dec: int = 0, sign: bool = True) -> str:
    """+$1,177 / -$540 (en) and +1.177 $ / -540 $ (hr)."""
    body = num(abs(v), f",.{dec}f", lang)
    sg = ("+" if v > 0 else "-" if v < 0 else "") if sign else ("-" if v < 0 else "")
    return f"{sg}${body}" if lang == "en" else f"{sg}{body}{NBSP}$"


def write_svg(out: Path, name: str, lang: str, svg: str) -> None:
    (out / f"{name}{suffix(lang)}.svg").write_text(svg if lang == "en" else nbsp(svg), encoding="utf-8")


def write_csv(out: Path, name: str, lang: str, header: list[str], rows: list[list[object]]) -> None:
    with open(out / f"{name}{suffix(lang)}.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="," if lang == "en" else ";")
        fix = (lambda c: c) if lang == "en" else (lambda c: nbsp(c) if isinstance(c, str) else c)
        wr.writerow([fix(c) for c in header])
        wr.writerows([[fix(c) for c in r] for r in rows])


def fix_content(root: Path) -> list[Path]:
    """Apply nbsp() to the Croatian text files: content/**/*.hr.md, i18n/hr.toml, *_hr lines of data/checklist.toml."""
    changed = []
    for p in [*sorted((root / "content").rglob("*.hr.md")), root / "i18n" / "hr.toml"]:
        t = p.read_text(encoding="utf-8")
        if nbsp(t) != t:
            p.write_text(nbsp(t), encoding="utf-8")
            changed.append(p)
    p = root / "data" / "checklist.toml"
    t = p.read_text(encoding="utf-8")
    n = "\n".join(nbsp(x) if re.match(r"(question|why|example)_hr = ", x) else x for x in t.split("\n"))
    if n != t:
        p.write_text(n, encoding="utf-8")
        changed.append(p)
    return changed


if __name__ == "__main__":
    # python charts/loc.py : put non-breaking spaces before units in the Croatian content
    for p in fix_content(Path(__file__).resolve().parents[1]):
        print("fixed", p.name)
