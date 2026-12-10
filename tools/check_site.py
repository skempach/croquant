"""Pre-publish gate for the site. Standard library only. Prints ASCII only.

    python tools/check_site.py            # check working tree, built site (public/) and git history
    python tools/check_site.py --publish  # also fail on TODO markers and placeholder settings

Checks
  1. privacy   : generic patterns below + tools/private_patterns.txt (gitignored, one regex per
                 line, "warn:" prefix = warning only). Scans every file that would be committed,
                 the built site, every commit diff, and commit author/committer names and emails.
  2. raw data  : no data files (.pkl .parquet .db ...), no large CSVs.
  3. case files: required front matter, verdict from data/verdicts.toml, sources + corrections sections.
  4. built site: every HTML page carries the disclaimer; links and anchors resolve.
  5. Croatian  : every English page has a .hr.md translation, the same numbers appear in both
                 (1,857.5 in English = 1.857,5 in Croatian), and the i18n files have the same keys.
Exit code 0 = pass, 1 = errors found.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tomllib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "tools" / "private_patterns.txt"
SELF = "tools/check_site.py"

# Generic patterns only: this file is public, so it must not itself contain anything private.
PUBLIC_PATTERNS = [
    (r"[A-Za-z]:\\+(Users|dev|Quantower)\b", "local Windows path"),
    (r"[A-Za-z]:/(Users|dev|Quantower)/", "local Windows path"),
    (r"/c/(Users|dev)/", "local path"),
    (r"\bAppData\b", "local path"),
    (r"\bLFE\d", "prop account number"),
    (r"\bntfy\b", "alert topic"),
    (r"history\.db\b", "local database name"),
]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
EMAIL_OK = re.compile(r"(^|[.+])noreply@|@users\.noreply\.github\.com$|^noreply@anthropic\.com$", re.I)
PUBLIC_EMAIL = "research@croquant.org"  # the project's own public contact address (allowed in content, never as a commit author)

DATA_EXT = {".pkl", ".pickle", ".parquet", ".feather", ".db", ".sqlite", ".h5", ".hdf5", ".scid", ".npz", ".npy"}
CSV_MAX_BYTES = 100_000
CSV_MAX_ROWS = 2_000
SCAN_SKIP_EXT = {".woff", ".woff2", ".ico"}

CASE_REQUIRED = ["title", "date", "tested", "claim", "verdict", "verdict_line", "summary", "market",
                 "data", "source", "preregistration", "trials", "code", "ticker", "readout"]
PREREG_STATUS = {"public", "internal", "none"}
# The sections every case file needs, per language (content/cases/<case>/index.md and index.hr.md).
CASE_SECTIONS = {
    "en": ("## Sources for every number", "## Corrections", "## What this does not rule out"),
    "hr": ("## Izvori svih brojeva", "## Ispravci", "## Što ovo ne isključuje"),
}
# Front matter that must be identical in both languages.
CASE_SAME = ("date", "tested", "verdict")

errors: list[str] = []
warnings: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def ascii_safe(s: str) -> str:
    return s.encode("ascii", "replace").decode("ascii")


def load_patterns() -> list[tuple[re.Pattern[str], str, bool]]:
    pats = [(re.compile(p, re.I), why, False) for p, why in PUBLIC_PATTERNS]
    if PRIVATE.exists():
        for line in PRIVATE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            is_warn = line.startswith("warn:")
            rx = line[5:] if is_warn else line
            pats.append((re.compile(rx, re.I), "private pattern", is_warn))
    else:
        warn("tools/private_patterns.txt not found: only generic privacy patterns were checked")
    return pats


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.stdout if r.returncode == 0 else ""


def scan_text(text: str, where: str, pats: list[tuple[re.Pattern[str], str, bool]]) -> None:
    for i, line in enumerate(text.splitlines(), 1):
        for rx, why, is_warn in pats:
            if rx.search(line):
                (warn if is_warn else err)(f"{why}: {where}:{i}: {ascii_safe(line.strip()[:100])}")
        for m in EMAIL.finditer(line):
            if not EMAIL_OK.search(m.group(0)) and m.group(0).lower() != PUBLIC_EMAIL:
                err(f"email address: {where}:{i}: {ascii_safe(m.group(0))}")


def tree_files() -> list[Path]:
    out = git("ls-files", "-co", "--exclude-standard", "-z")
    if out:
        return [ROOT / p for p in out.split("\0") if p]
    return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]


def check_files(files: list[Path], pats: list[tuple[re.Pattern[str], str, bool]], label: str) -> None:
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        if rel == SELF:
            continue  # this file holds the generic patterns themselves
        ext = f.suffix.lower()
        if ext in DATA_EXT:
            err(f"data file must not be published: {rel}")
            continue
        if ext in SCAN_SKIP_EXT or not f.exists():
            continue
        raw = f.read_bytes()
        if ext == ".csv":
            rows = raw.count(b"\n")
            if len(raw) > CSV_MAX_BYTES or rows > CSV_MAX_ROWS:
                err(f"CSV looks like raw data ({len(raw)} bytes, {rows} rows): {rel}")
        # latin-1 never fails, so binary files (PNG/JPEG metadata) are scanned too
        scan_text(raw.decode("latin-1"), rel, pats)


def check_git_history(pats: list[tuple[re.Pattern[str], str, bool]]) -> None:
    if not git("rev-parse", "--verify", "HEAD").strip():
        warn("no commits yet: git history not scanned")
        return
    for line in git("log", "--all", "--format=%H|%an|%ae|%cn|%ce").splitlines():
        h, an, ae, cn, ce = line.split("|")
        for name in (an, cn):
            scan_text(name, f"commit {h[:10]} name", pats)
        for mail in (ae, ce):
            if not EMAIL_OK.search(mail):
                err(f"commit {h[:10]} uses a non-noreply email")
    scan_text(git("log", "--all", "-p", "--format=commit %H%n%B", "--", ".", f":(exclude){SELF}"),
              "git history", pats)
    tracked = git("ls-files").splitlines()
    if "tools/private_patterns.txt" in tracked or "START_PROMPT.md" in tracked:
        err("a private file is tracked by git (private_patterns.txt or START_PROMPT.md)")


def front_matter(text: str) -> dict[str, object]:
    """Tiny YAML subset: top-level 'key: value' and one level of nested 'key:' blocks."""
    m = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        return {}
    fm: dict[str, object] = {}
    parent: str | None = None
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        val_part = re.sub(r"\s+#.*$", "", line)
        km = re.match(r"^(\s*)([A-Za-z_][\w-]*):\s*(.*)$", val_part)
        if not km:
            continue
        indent, key, val = km.groups()
        val = val.strip().strip('"').strip("'")
        if indent and parent:
            sub = fm.setdefault(parent, {})
            if isinstance(sub, dict):
                sub[key] = val
        else:
            fm[key] = val if val else {}
            parent = key if not val else None
    return fm


def allowed_verdicts() -> set[str]:
    txt = (ROOT / "data" / "verdicts.toml").read_text(encoding="utf-8")
    return set(re.findall(r"^\[([A-Z-]+)\]", txt, re.M))


def check_cases(publish: bool) -> None:
    verdicts = allowed_verdicts()
    for f in sorted((ROOT / "content" / "cases").glob("*/index*.md")):
        rel = f.relative_to(ROOT).as_posix()
        lang = "hr" if f.name == "index.hr.md" else "en"
        if f.name not in ("index.md", "index.hr.md"):
            err(f"{rel}: unexpected case file name (want index.md or index.hr.md)")
            continue
        text = f.read_text(encoding="utf-8")
        fm = front_matter(text)
        for k in CASE_REQUIRED:
            if k not in fm or fm[k] in ("", {}):
                err(f"{rel}: missing front matter '{k}'")
        if fm.get("verdict") not in verdicts:
            err(f"{rel}: verdict '{fm.get('verdict')}' not in {sorted(verdicts)}")
        pre = fm.get("preregistration")
        if isinstance(pre, dict) and pre.get("status") not in PREREG_STATUS:
            err(f"{rel}: preregistration.status must be one of {sorted(PREREG_STATUS)}")
        for heading in CASE_SECTIONS[lang]:
            if heading not in text:
                err(f"{rel}: missing section '{ascii_safe(heading)}'")
        if "YYYY-MM-DD" in text:
            err(f"{rel}: template placeholder YYYY-MM-DD left in")
        if fm.get("draft") == "true":
            warn(f"{rel}: draft (not built without -D)")
        if lang == "hr" and (f.parent / "index.md").exists():
            en = front_matter((f.parent / "index.md").read_text(encoding="utf-8"))
            for k in CASE_SAME:
                if fm.get(k) != en.get(k):
                    err(f"{rel}: front matter '{k}' differs from the English page")
            if fm.get("draft") != en.get("draft"):
                err(f"{rel}: draft setting differs from the English page")


# ----------------------------------------------------------------------------- Croatian translation

EN_NUM = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")
# Croatian: 1.857,25 (thousands dot, decimal comma). A dot followed by one or two digits is not a
# number format in Croatian, so it is an identifier that stays as written: section 5.4, CC BY 4.0.
HR_NUM = re.compile(r"(?P<num>\d{1,3}(?:\.\d{3})+(?:,\d+)?(?!\d))|(?P<ident>\d+\.\d{1,2}(?!\d))|(?P<plain>\d+(?:,\d+)?)")


def numbers(text: str, lang: str) -> Counter[str]:
    """Every number in the text, written the English way without thousands separators.

    English 1,857.25 and Croatian 1.857,25 both become "1857.25"; signs and units are ignored, so
    "+10.64 pts" and "+10,64 bod." match. Digits inside words and links count too (K200, 2019-09-13),
    which is what we want: they must survive translation unchanged.
    """
    if lang == "en":
        found = [m.replace(",", "") for m in EN_NUM.findall(text)]
    else:
        found = [m.group(0) if m.group("ident") else m.group(0).replace(".", "").replace(",", ".")
                 for m in HR_NUM.finditer(text)]
    return Counter(found)


def compare_numbers(en_text: str, hr_text: str, where: str) -> None:
    a, b = numbers(en_text, "en"), numbers(hr_text, "hr")
    if a == b:
        return
    only_en = sorted((a - b).elements())
    only_hr = sorted((b - a).elements())
    msg = []
    if only_en:
        msg.append("only in English: " + " ".join(only_en[:12]) + (" ..." if len(only_en) > 12 else ""))
    if only_hr:
        msg.append("only in Croatian: " + " ".join(only_hr[:12]) + (" ..." if len(only_hr) > 12 else ""))
    err(f"{where}: numbers differ between English and Croatian; " + "; ".join(msg))


# Croatian writes "79,4 %", "9,09 $", "0,7 p. b.": the space must be non-breaking (U+00A0), or the unit
# can wrap onto the next line on its own. charts/loc.py nbsp() fixes text in place.
HR_BREAKABLE_UNIT = re.compile(r"\d (?:%|\$|p\.[ \u00a0]b\.|bod\.)|p\. b\.")


def check_hr_spacing(text: str, where: str) -> None:
    for i, line in enumerate(text.splitlines(), 1):
        if HR_BREAKABLE_UNIT.search(line):
            err(f"{where}:{i}: use a non-breaking space before the unit (python charts/loc.py fixes it): "
                f"{ascii_safe(line.strip()[:80])}")


def check_translations(publish: bool) -> None:
    """Every English page has a Croatian file, with the same numbers in it; checklist and i18n match too."""
    for f in sorted((ROOT / "content").rglob("*.md")):
        if f.name.endswith(".hr.md"):
            continue
        rel = f.relative_to(ROOT).as_posix()
        hr = f.with_name(f.name[:-3] + ".hr.md")
        if not hr.exists():
            (err if publish else warn)(f"{rel}: no Croatian translation ({hr.name})")
            continue
        compare_numbers(f.read_text(encoding="utf-8"), hr.read_text(encoding="utf-8"),
                        hr.relative_to(ROOT).as_posix())
    for f in sorted((ROOT / "content").rglob("*.hr.md")):
        check_hr_spacing(f.read_text(encoding="utf-8"), f.relative_to(ROOT).as_posix())
        if not f.with_name(f.name[:-6] + ".md").exists():
            err(f"{f.relative_to(ROOT).as_posix()}: Croatian page without an English original")

    checklist = tomllib.loads((ROOT / "data" / "checklist.toml").read_text(encoding="utf-8"))
    for q in checklist.get("q", []):
        for k in ("question", "why", "example"):
            if not q.get(f"{k}_hr"):
                err(f"data/checklist.toml: question '{q.get('id')}' has no {k}_hr")
            else:
                compare_numbers(q.get(k, ""), q[f"{k}_hr"], f"data/checklist.toml [{q.get('id')}] {k}_hr")
                check_hr_spacing(q[f"{k}_hr"], f"data/checklist.toml [{q.get('id')}] {k}_hr")

    for key, v in tomllib.loads((ROOT / "data" / "verdicts.toml").read_text(encoding="utf-8")).items():
        if isinstance(v, dict):
            for k in ("label", "short"):
                if k in v and not v.get(f"{k}_hr"):
                    err(f"data/verdicts.toml: [{key}] has {k} but no {k}_hr")

    check_hr_spacing((ROOT / "i18n" / "hr.toml").read_text(encoding="utf-8"), "i18n/hr.toml")
    for f in sorted((ROOT / "content").rglob("*.hr.csv")) + sorted((ROOT / "content").rglob("*.hr.svg")):
        check_hr_spacing(f.read_text(encoding="utf-8"), f.relative_to(ROOT).as_posix())
    en = tomllib.loads((ROOT / "i18n" / "en.toml").read_text(encoding="utf-8"))
    hr = tomllib.loads((ROOT / "i18n" / "hr.toml").read_text(encoding="utf-8"))
    for k in sorted(set(en) - set(hr)):
        err(f"i18n/hr.toml: key '{k}' is missing (it is in i18n/en.toml)")
    for k in sorted(set(hr) - set(en)):
        err(f"i18n/en.toml: key '{k}' is missing (it is in i18n/hr.toml)")


def check_cards() -> None:
    """Every case needs a link-preview card drawn from its current front matter (tools/make_cards.py)."""
    import make_cards
    for png, want in make_cards.expected().items():
        rel = png.relative_to(ROOT).as_posix()
        got = make_cards.stored_fields(png)
        if got is None:
            err(f"{rel}: link-preview card missing; run: python tools/make_cards.py")
        elif got != want:
            err(f"{rel}: card is out of date with its page; run: python tools/make_cards.py")


def check_todos(publish: bool) -> None:
    for f in [*(ROOT / "content").rglob("*.md"), *(ROOT / "code").rglob("*.md"), *(ROOT / "code").rglob("*.py"),
              ROOT / "hugo.toml"]:
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if "TODO" in line:
                msg = f"TODO: {f.relative_to(ROOT).as_posix()}:{i}: {ascii_safe(line.strip()[:90])}"
                (err if publish else warn)(msg)
    if "example.org" in (ROOT / "hugo.toml").read_text(encoding="utf-8"):
        (err if publish else warn)("hugo.toml: baseURL is still the example.org placeholder")


def check_built_site(pats: list[tuple[re.Pattern[str], str, bool]], publish: bool) -> None:
    pub = ROOT / "public"
    if not pub.exists():
        (err if publish else warn)("public/ not built: run 'hugo --gc --minify' first")
        return
    # Hugo's language redirect (public/en/index.html -> the site root) is a bare meta-refresh page
    pages = [p for p in pub.rglob("*.html") if not is_redirect(p)]
    for p in pages:
        if "data-disclaimer" not in p.read_text(encoding="utf-8", errors="replace"):
            err(f"page without disclaimer: {p.relative_to(ROOT).as_posix()}")
    check_files([p for p in pub.rglob("*") if p.is_file()], pats, "")
    check_links_and_structure(pub, pages)


def is_redirect(p: Path) -> bool:
    t = p.read_text(encoding="utf-8", errors="replace")
    # Minified output drops the quotes (http-equiv=refresh), so match both forms.
    return len(t) < 1000 and re.search(r"http-equiv=[\"']?refresh", t) is not None and "<body" not in t


ATTR = re.compile(r"""\b(href|src|content)=(?:"([^"]*)"|'([^']*)'|([^\s>"']+))""")
IDS = re.compile(r"""\bid=(?:"([^"]*)"|'([^']*)'|([^\s>"']+))""")


def check_links_and_structure(pub: Path, pages: list[Path]) -> None:
    """Internal links and #anchors resolve; one h1 per page; lang set; no oversized pages."""
    from urllib.parse import unquote, urlparse
    home = (pub / "index.html").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"""property=["']?og:url["']?\s+content=["']?([^"'\s>]+)""", home)
    base = urlparse(m.group(1) if m else "/")
    prefix = base.path if base.path.endswith("/") else base.path + "/"
    ids: dict[Path, set[str]] = {}

    def page_ids(f: Path) -> set[str]:
        if f not in ids:
            t = f.read_text(encoding="utf-8", errors="replace")
            ids[f] = {next(g for g in mm.groups() if g is not None) for mm in IDS.finditer(t)}
        return ids[f]

    def target(path: str) -> Path | None:
        rel = unquote(path[len(prefix):]) if path.startswith(prefix) else None
        if rel is None:
            return None
        f = pub / rel
        if rel == "" or rel.endswith("/") or f.is_dir():
            f = f / "index.html"
        return f

    for p in pages:
        where = p.relative_to(ROOT).as_posix()
        t = p.read_text(encoding="utf-8", errors="replace")
        n_h1 = len(re.findall(r"<h1[\s>]", t))
        if n_h1 != 1 and p.name != "404.html" or (p.name == "404.html" and n_h1 != 1):
            err(f"{where}: {n_h1} <h1> elements (want exactly 1)")
        lang = re.search(r"<html[^>]*\blang=[\"']?([A-Za-z-]+)", t)
        if not lang:
            err(f"{where}: <html> has no lang attribute")
        elif p.relative_to(pub).parts[0] == "hr" and lang.group(1) != "hr":
            err(f"{where}: Croatian page with <html lang=\"{lang.group(1)}\">")
        if len(t.encode("utf-8")) > 400_000:
            warn(f"{where}: page is {len(t.encode('utf-8')) // 1000} KB")
        for mm in ATTR.finditer(t):
            kind = mm.group(1)
            url = next(g for g in mm.groups()[1:] if g is not None)
            if kind == "content" and not url.startswith(("http://", "https://", "/")):
                continue
            u = urlparse(url)
            if u.scheme in ("mailto", "data", "javascript") or (u.netloc and u.netloc != base.netloc):
                continue
            if u.scheme in ("http", "https") and u.netloc == base.netloc:
                path = u.path or "/"
            elif url.startswith("#"):
                if url[1:] and unquote(url[1:]) not in page_ids(p):
                    err(f"{where}: anchor {url} not found on the page")
                continue
            elif url.startswith("/"):
                if u.path.endswith("/livereload.js"):              # injected by the local preview server only
                    continue
                path = u.path
            else:
                continue                                    # relative links: none are generated
            f = target(path)
            if f is None:
                if kind != "content":
                    err(f"{where}: link outside the site's base path: {url}")
                continue
            if not f.exists():
                err(f"{where}: broken link {url}")
            elif u.fragment and f.suffix == ".html" and unquote(u.fragment) not in page_ids(f):
                err(f"{where}: broken anchor {url}")


def main() -> int:
    publish = "--publish" in sys.argv
    pats = load_patterns()
    check_files(tree_files(), pats, "")
    check_git_history(pats)
    check_cases(publish)
    check_translations(publish)
    check_cards()
    check_todos(publish)
    check_built_site(pats, publish)
    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"check_site: {len(errors)} error(s), {len(warnings)} warning(s)"
          f"{' [publish mode]' if publish else ''}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
