"""Link-preview cards (og:image, 1200 x 630) for every case file and one for the site, per language.

Each card shows only what the case's front matter already says (verdict, readout, title), so
it adds no new numbers. The inputs are stored inside the PNG, and tools/check_site.py fails
when a card no longer matches its page: re-run this script after changing a case file.

English: content/cases/<case>/card.png and static/og/site.png.
Croatian: card.hr.png next to it (Hugo uses it on the /hr/ page) and static/og/site-hr.png.
The self-hosted fonts are split into a latin and a latin-ext file, so text is drawn in runs:
letters such as č ć đ š ž come from the latin-ext file.

Run:  python tools/make_cards.py      (needs Pillow; reads the self-hosted fonts in static/fonts)
"""
from __future__ import annotations

import json
import sys
import tomllib
import zlib
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_site import front_matter  # noqa: E402  (same tiny YAML reader as the checker)

W, H = 1200, 630
PAD = 72
# (latin file, latin-ext file) for each family
FONT_DISPLAY = (ROOT / "static/fonts/inter-tight-latin-wght.woff2", ROOT / "static/fonts/inter-tight-latin-ext-wght.woff2")
FONT_TEXT = (ROOT / "static/fonts/inter-latin-wght.woff2", ROOT / "static/fonts/inter-latin-ext-wght.woff2")
KEY = "card-src"
LANGS = ("en", "hr")

# background, text, lamp  (same colours as the site's readout panels)
STYLE = {
    "rejected": ("#d42419", "#ffffff", "#ffffff"),
    "noedge": ("#0d0f11", "#ffffff", "#8a949c"),
    "inconclusive": ("#0d0f11", "#ffffff", "#f2b51c"),
    "passed": ("#0d0f11", "#ffffff", "#3cc072"),
    "descriptive": ("#d5dbe0", "#0d0f11", "#4a535b"),
}


def suffix(lang: str) -> str:
    return "" if lang == "en" else f".{lang}"


def site_meta(lang: str) -> dict[str, str]:
    cfg = tomllib.loads((ROOT / "hugo.toml").read_text(encoding="utf-8"))
    lp = cfg.get("languages", {}).get(lang, {}).get("params", {})
    i18n = tomllib.loads((ROOT / f"i18n/{lang}.toml").read_text(encoding="utf-8"))
    return {"site": cfg.get("title", ""), "tagline": lp.get("tagline", ""),
            "running": i18n.get("home_running_total", ""), "passed": i18n.get("home_passed_label", "")}


def verdicts() -> dict[str, dict]:
    return tomllib.loads((ROOT / "data/verdicts.toml").read_text(encoding="utf-8"))


def case_dirs() -> list[Path]:
    return sorted(p.parent for p in (ROOT / "content/cases").glob("*/index.md"))


def case_fields(fm: dict, meta: dict, vds: dict, lang: str) -> dict[str, str]:
    v = vds.get(str(fm.get("verdict", "")), {})
    ro = fm.get("readout") if isinstance(fm.get("readout"), dict) else {}
    return {
        "lang": lang,
        "site": meta["site"],
        "verdict": v.get(f"label_{lang}", v.get("label", v.get("key", ""))),
        "class": v.get("class", "noedge"),
        "value": ro.get("value", ""),
        "label": ro.get("label", ""),
        "title": str(fm.get("title", "")),
    }


def site_fields(meta: dict, lang: str) -> dict[str, str]:
    cases = [front_matter((d / "index.md").read_text(encoding="utf-8")) for d in case_dirs()]
    cases = [fm for fm in cases if str(fm.get("draft", "false")).lower() != "true"]
    passed = sum(1 for fm in cases if fm.get("verdict") == "PASSED")
    return {"lang": lang, "site": meta["site"], "tagline": meta["tagline"], "running": meta["running"],
            "passed": meta["passed"], "total": f"{passed} / {len(cases)}"}


def expected() -> dict[Path, dict[str, str]]:
    """Every card that should exist, with the inputs it must have been drawn from.

    A Croatian case card is expected only where the case has its index.hr.md.
    """
    vds = verdicts()
    out: dict[Path, dict[str, str]] = {}
    for lang in LANGS:
        meta = site_meta(lang)
        for d in case_dirs():
            md = d / f"index{suffix(lang)}.md"
            if md.exists():
                out[d / f"card{suffix(lang)}.png"] = case_fields(front_matter(md.read_text(encoding="utf-8")),
                                                                  meta, vds, lang)
        out[ROOT / ("static/og/site.png" if lang == "en" else f"static/og/site-{lang}.png")] = site_fields(meta, lang)
    return out


def stored_fields(png: Path) -> dict | None:
    """Read the inputs back from the PNG's text chunk (standard library only, for the checker)."""
    try:
        data = png.read_bytes()
    except OSError:
        return None
    i = 8
    while i + 8 <= len(data):
        n = int.from_bytes(data[i:i + 4], "big")
        kind = data[i + 4:i + 8]
        body = data[i + 8:i + 8 + n]
        if kind == b"tEXt" and body.startswith(KEY.encode() + b"\0"):
            return json.loads(body.split(b"\0", 1)[1].decode("latin-1"))
        if kind == b"zTXt" and body.startswith(KEY.encode() + b"\0"):
            return json.loads(zlib.decompress(body.split(b"\0", 1)[1][1:]).decode("latin-1"))
        i += 12 + n
    return None


# ----------------------------------------------------------------------------- drawing

# Code points the latin files leave out but the latin-ext files carry (Latin Extended-A/B and spacing
# modifiers, minus the few the latin subset includes). Croatian needs č ć đ š ž from this range.
_IN_LATIN = {0x131, 0x152, 0x153, 0x2BB, 0x2BC, 0x2C6, 0x2DA, 0x2DC}


def is_ext(ch: str) -> bool:
    c = ord(ch)
    return 0x100 <= c <= 0x2FF and c not in _IN_LATIN


@lru_cache(maxsize=None)
def _one(path: Path, size: int, weight: int):
    from PIL import ImageFont
    f = ImageFont.truetype(str(path), size)
    f.set_variation_by_axes([weight])
    return f


def font(pair: tuple[Path, Path], size: int, weight: int) -> tuple:
    """(latin font, latin-ext font) at one size and weight."""
    return _one(pair[0], size, weight), _one(pair[1], size, weight)


def runs(text: str) -> list[tuple[str, int]]:
    """Split text into (run, 0 = latin file | 1 = latin-ext file)."""
    out: list[tuple[str, int]] = []
    for ch in text:
        k = 1 if is_ext(ch) else 0
        if out and out[-1][1] == k:
            out[-1] = (out[-1][0] + ch, k)
        else:
            out.append((ch, k))
    return out


def tlen(draw, text: str, f: tuple) -> float:
    return sum(draw.textlength(r, font=f[k]) for r, k in runs(text))


def dtext(draw, xy: tuple[float, float], text: str, f: tuple, fill: str) -> None:
    """Draw text with its left end on the baseline at xy, switching font file per run."""
    x, y = xy
    for r, k in runs(text):
        draw.text((x, y), r, font=f[k], fill=fill, anchor="ls")
        x += draw.textlength(r, font=f[k])


def wrap(draw, text: str, f: tuple, width: int, max_lines: int) -> list[str]:
    # split on plain spaces only: a non-breaking space (79,4<nbsp>%) keeps its words on one line
    words, lines, cur = [w for w in text.split(" ") if w], [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if tlen(draw, trial, f) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while tlen(draw, lines[-1] + "...", f) > width:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] += "..."
    return lines


def brand(draw, x_right: int | None, y: int, name: str, ink: str, mark: str, x_left: int | None = None) -> None:
    f = font(FONT_DISPLAY, 28, 700)
    tw = tlen(draw, name, f)
    x = x_left + 34 if x_left is not None else x_right - tw
    dtext(draw, (x, y), name, f, ink)
    draw.rectangle((x - 34, y - 21, x - 14, y - 1), fill=mark)


def save(img, path: Path, fields: dict) -> None:
    from PIL.PngImagePlugin import PngInfo
    info = PngInfo()
    info.add_text(KEY, json.dumps(fields, sort_keys=True, ensure_ascii=True))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", pnginfo=info, optimize=True)


def draw_case(fields: dict, path: Path) -> None:
    from PIL import Image, ImageDraw
    bg, ink, lamp = STYLE.get(fields["class"], STYLE["noedge"])
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    # verdict lamp + label, brand on the right
    d.ellipse((PAD, 58, PAD + 18, 76), fill=lamp)
    dtext(d, (PAD + 32, 76), fields["verdict"], font(FONT_TEXT, 28, 700), ink)
    brand(d, W - PAD, 78, fields["site"], ink, ink)
    # the readout, as large as fits
    size = 210
    while size > 90 and tlen(d, fields["value"], font(FONT_DISPLAY, size, 600)) > W - 2 * PAD:
        size -= 6
    fv = font(FONT_DISPLAY, size, 600)
    dtext(d, (PAD - 6, 282), fields["value"], fv, ink)
    fl = font(FONT_TEXT, 32, 500)
    for i, line in enumerate(wrap(d, fields["label"], fl, 900, 2)):
        dtext(d, (PAD, 374 + i * 40), line, fl, ink)
    # title band
    band_top = 452
    d.rectangle((0, band_top, W, H), fill="#ffffff")
    d.rectangle((0, band_top, W, band_top + 6), fill="#e8251a" if fields["class"] == "rejected" else "#0d0f11")
    ft = font(FONT_DISPLAY, 38, 600)
    lines = wrap(d, fields["title"], ft, W - 2 * PAD, 3)
    y0 = band_top + 6 + (H - band_top - 6 - len(lines) * 46) / 2 + 34
    for i, line in enumerate(lines):
        dtext(d, (PAD, y0 + i * 46), line, ft, "#0d0f11")
    save(img, path, fields)


def draw_site(fields: dict, path: Path) -> None:
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), "#d5dbe0")
    d = ImageDraw.Draw(img)
    for x in range(0, W, 56):  # the faint instrument grid of the site's steel bands
        d.line((x, 0, x, H), fill="#c9d0d6")
    for y in range(0, H, 56):
        d.line((0, y, W, y), fill="#c9d0d6")
    brand(d, None, 92, fields["site"], "#0d0f11", "#e8251a", x_left=PAD)
    # the tagline in at most 4 lines: step the size down until it fits rather than cut it off
    for size in range(58, 37, -4):
        ft = font(FONT_DISPLAY, size, 600)
        lines = wrap(d, fields["tagline"], ft, 640, 99)
        if len(lines) <= 4:
            break
    lines = wrap(d, fields["tagline"], ft, 640, 4)
    step = round(size * 66 / 58)
    for i, line in enumerate(lines):
        dtext(d, (PAD, 200 + i * step), line, ft, "#0d0f11")
    # the running total panel
    x0, y0, x1, y1 = 740, 150, 1128, 540
    d.rectangle((x0, y0, x1, y1), fill="#0d0f11")
    d.ellipse((x0 + 32, y0 + 34, x0 + 46, y0 + 48), fill="#8a949c")
    dtext(d, (x0 + 58, y0 + 48), fields["running"], font(FONT_TEXT, 24, 600), "#ffffff")
    size = 130
    while tlen(d, fields["total"], font(FONT_DISPLAY, size, 600)) > x1 - x0 - 64:
        size -= 6
    dtext(d, (x0 + 28, y0 + 230), fields["total"], font(FONT_DISPLAY, size, 600), "#ffffff")
    fl = font(FONT_TEXT, 26, 500)
    for i, line in enumerate(wrap(d, fields["passed"], fl, x1 - x0 - 64, 3)):
        dtext(d, (x0 + 32, y0 + 290 + i * 34), line, fl, "#ffffff")
    save(img, path, fields)


def main() -> None:
    for path, fields in expected().items():
        if "tagline" in fields:
            draw_site(fields, path)
        else:
            draw_case(fields, path)
        print("card:", path.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
