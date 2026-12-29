#!/usr/bin/env python3
"""Anti-slop design scan: flag coloured edge stripes, decorative display serifs and italics in front-end code.

  python3 design_slop_scan.py src/                    scan a folder (CSS, SCSS, HTML, JSX, TSX, Vue, Svelte, Astro)
  python3 design_slop_scan.py src/ --json             machine-readable findings
  python3 design_slop_scan.py src/ --serif-list fonts.txt   your own list of display serifs to flag
  python3 design_slop_scan.py src/ --skip italic      turn one rule off (stripe, pseudo-bar, tailwind, serif, italic)
  python3 design_slop_scan.py src/ --profile strict   also flag display serifs and italics (house style rules)

Profiles: "default" flags one-sided edge stripes only (stripe, pseudo-bar, tailwind). "strict" adds serif and italic.
These are style choices. Turn off any rule your brand owns.
Common affordances are never flagged: an underline on an active, selected or current tab or link, borders in focus
states and italic on cite, blockquote, em, i, q and var.

Exit 1 when anything is found, 0 when clean (or with --warn-only). Silence one line on purpose with a comment that
contains `design-slop: allow` on that line or the line above. Standard library only. Read only.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

EXTS = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".jsx", ".tsx", ".js", ".ts", ".vue", ".svelte", ".astro"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "out", "vendor", "coverage"}
ALLOW = "design-slop: allow"
DEFAULT_SERIFS = ["Playfair Display", "DM Serif Display", "Abril Fatface", "Cormorant", "Cormorant Garamond",
                  "Bodoni Moda", "Libre Caslon Display", "Gloock", "Young Serif", "Fraunces", "Rozha One", "Yeseva One",
                  "Instrument Serif"]
ALL_RULES = frozenset({"stripe", "pseudo-bar", "tailwind", "serif", "italic"})
PROFILES = {"default": frozenset({"stripe", "pseudo-bar", "tailwind"}), "strict": ALL_RULES}

SIDE = r"(?:left|right|top|bottom|inline-start|inline-end|block-start|block-end)"
CAMEL = r"(?:Left|Right|Top|Bottom|InlineStart|InlineEnd|BlockStart|BlockEnd)"
STRIPE = re.compile(rf"\bborder(?:-{SIDE}|{CAMEL})\s*:\s*['\"]?\s*(\d+(?:\.\d+)?)(px|rem|em)\b([^;'\"\n}}]*)", re.I)
INSET = re.compile(r"\binset\s+(-?\d+(?:\.\d+)?)(?:px)?\s+(-?\d+(?:\.\d+)?)(?:px)?\s+0(?:px)?\b", re.I)
TW_INSET = re.compile(r"shadow-\[inset_(-?\d+)(?:px)?_(-?\d+)(?:px)?_0")
TW_SIDE = re.compile(r"(?<![\w-])border-[lrtbse]-(?:[2-8]|\[\d+(?:\.\d+)?px\])(?![\w-])")
FONT_FAMILY = re.compile(r"\bfont-?family\s*:\s*([^;}\n]+)", re.I)
TW_SERIF = re.compile(r"(?<![\w-])font-serif(?![\w-])")
ITALIC_CSS = re.compile(r"\bfont-?style\s*:\s*['\"]?italic\b", re.I)
CLASS_ATTR = re.compile(r"\bclass(?:Name)?\s*=\s*[{\"'`]([^\"'`}]*)")
TW_ITALIC = re.compile(r"(?<![\w:-])italic(?![\w-])")
AFFORDANCE = re.compile(r"(?<![a-z])(active|selected|current|tabs?|underline)(?![a-z])", re.I)
FOCUS = re.compile(r"focus", re.I)
BOTTOM = re.compile(r"\bborder(?:-bottom|-block-end|Bottom|BlockEnd)\b|(?<![\w-])border-b-", re.I)
SEMANTIC_ITALIC_TAG = re.compile(r"<(cite|blockquote|em|i|q|var)[\s>/]", re.I)
SEMANTIC_ITALIC_SEL = re.compile(r"(?:^|[\s,>+~(])(cite|blockquote|em|i|q|var)(?=$|[\s,.:#\[>+~)])", re.I)
PSEUDO_BLOCK = re.compile(r"([^{}]*::?(?:before|after)[^{}]*)\{([^{}]*)\}", re.I)


def px(value: float, unit: str) -> float:
    return value * 16 if unit.lower() in ("rem", "em") else value


def scan_text(text: str, path: str = "<text>", serifs=DEFAULT_SERIFS, skip=frozenset()) -> list[dict]:
    lines = text.splitlines()
    found = []

    def add(n, rule, msg):
        here = lines[n - 1] if 0 < n <= len(lines) else ""
        above = lines[n - 2] if n > 1 else ""
        if ALLOW in here or ALLOW in above:
            return
        found.append({"file": path, "line": n, "rule": rule, "message": msg, "text": here.strip()[:120]})

    def context(n):
        """The line plus its CSS selector: lines back to the one that opens the block."""
        here = lines[n - 1]
        if "{" in here:
            return here
        for k in range(n - 2, max(-1, n - 30), -1):
            if "}" in lines[k]:
                break
            if "{" in lines[k]:
                return lines[k] + "\n" + here
        return here

    def selector(ctx):
        return ctx.split("{")[0] if "{" in ctx else ""

    for n, line in enumerate(lines, 1):
        ctx = context(n)
        if FOCUS.search(ctx):
            stripe_ok = True
        elif BOTTOM.search(line) and AFFORDANCE.search(ctx):
            stripe_ok = True
        else:
            stripe_ok = False
        italic_ok = bool(SEMANTIC_ITALIC_TAG.search(line) or SEMANTIC_ITALIC_SEL.search(selector(ctx)))
        if "stripe" not in skip and not stripe_ok:
            for m in STRIPE.finditer(line):
                rest = m.group(3).lower()
                if px(float(m.group(1)), m.group(2)) >= 2 and "transparent" not in rest and "none" not in rest:
                    add(n, "stripe", "coloured border on one edge only")
            for m in list(INSET.finditer(line)) + list(TW_INSET.finditer(line)):
                x, y = abs(float(m.group(1))), abs(float(m.group(2)))
                if (x == 0) != (y == 0) and max(x, y) >= 2:
                    add(n, "stripe", "inset shadow drawn on one edge only")
        if "tailwind" not in skip and not stripe_ok and TW_SIDE.search(line):
            add(n, "tailwind", "one-side border utility (edge stripe)")
        if "serif" not in skip:
            for m in FONT_FAMILY.finditer(line):
                fam = m.group(1).lower()
                hit = next((s for s in serifs if s.lower() in fam), None)
                if hit:
                    add(n, "serif", f"decorative display serif: {hit}")
            if TW_SERIF.search(line):
                add(n, "serif", "font-serif utility")
        if "italic" not in skip and not italic_ok:
            if ITALIC_CSS.search(line):
                add(n, "italic", "italic text style")
            for m in CLASS_ATTR.finditer(line):
                if TW_ITALIC.search(m.group(1)):
                    add(n, "italic", "italic utility class")
    if "pseudo-bar" not in skip:
        for m in PSEUDO_BLOCK.finditer(text):
            body = re.sub(r"\s+", "", m.group(2).lower())
            if "position:absolute" not in body:
                continue
            w = re.search(r"(?<![-\w])width:(\d+(?:\.\d+)?)px", body)
            h = re.search(r"(?<![-\w])height:(\d+(?:\.\d+)?)px", body)
            tall = "height:100%" in body or ("top:0" in body and "bottom:0" in body) or "inset-block:0" in body
            wide = "width:100%" in body or ("left:0" in body and "right:0" in body) or "inset-inline:0" in body
            if (w and 1 <= float(w.group(1)) <= 6 and tall) or (h and 1 <= float(h.group(1)) <= 6 and wide):
                start = text.count("\n", 0, m.start(2)) + 1
                add(start, "pseudo-bar", "thin absolutely-placed bar on an edge (::before or ::after)")
    return sorted(found, key=lambda f: (f["line"], f["rule"]))


def walk(paths):
    for p in map(pathlib.Path, paths):
        if p.is_file():
            yield p
            continue
        for f in sorted(p.rglob("*")):
            if f.is_file() and f.suffix.lower() in EXTS and not (set(f.parts) & SKIP_DIRS):
                yield f


MEMBER = "design-qa-reviewer-agent"


def load_profile(path, member=MEMBER):
    """Key: value facts from the crew profile and this member's file beside it (.crew/<member>.md).

    A missing folder or file gives an empty dict, so the script runs the same with no .crew/ at all.
    Only plain keys are read; secrets never belong in these files.
    """
    import os
    import re
    facts = {}
    if not path:
        return facts
    folder = os.path.dirname(os.path.abspath(path))
    for p in (path, os.path.join(folder, member + ".md")):
        try:
            with open(p, encoding="utf-8") as fh:
                for line in fh:
                    m = re.match(r"^([a-z][a-z0-9_]*):[ \t]*(.*?)\s*$", line)
                    if m and m.group(2):
                        facts[m.group(1)] = m.group(2)
        except (OSError, UnicodeDecodeError):
            continue
    return facts


def _choice(*allowed):
    """A cast that accepts one of the allowed words (the first word of the value, any case)."""
    def cast(value):
        word = str(value).split()[0].lower() if str(value).split() else ""
        if word not in allowed:
            raise ValueError(value)
        return word
    return cast


def _pick(cli, facts, key, cast, default):
    """Command-line value first, then the profile key, then the built-in default."""
    if cli is not None:
        return cli
    try:
        return cast(facts[key])
    except (KeyError, ValueError, TypeError):
        return default


def main(argv=None, out=sys.stdout) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--serif-list", help="file with one font family per line (replaces the default list)")
    ap.add_argument("--skip", action="append", default=[], choices=("stripe", "pseudo-bar", "tailwind", "serif", "italic"))
    ap.add_argument("--warn-only", action="store_true")
    ap.add_argument("--profile", choices=sorted(PROFILES), default=None,
                    help="default: edge stripes only; strict: also display serifs and italics")
    ap.add_argument("--crew-profile", default=".crew/profile.md", help="crew profile (keys look_off and scan_level; a missing file is fine)")
    a = ap.parse_args(argv)
    facts = load_profile(a.crew_profile)
    a.profile = _pick(a.profile, facts, "scan_level", _choice(*sorted(PROFILES)), "default")
    off = {x.strip().lower() for x in str(facts.get("look_off", "")).split(",")}
    if "edge-strip" in off:
        a.skip += ["stripe", "pseudo-bar", "tailwind"]
    if "display-type" in off:
        a.skip += ["serif", "italic"]
    serifs = DEFAULT_SERIFS
    if a.serif_list:
        serifs = [s.strip() for s in pathlib.Path(a.serif_list).read_text(encoding="utf-8").splitlines() if s.strip() and not s.startswith("#")]
    findings = []
    for f in walk(a.paths):
        findings += scan_text(f.read_text(encoding="utf-8", errors="ignore"), str(f), serifs, frozenset(a.skip) | (ALL_RULES - PROFILES[a.profile]))
    if a.json:
        print(json.dumps(findings, indent=2), file=out)
    else:
        for f in findings:
            print(f"{f['file']}:{f['line']}: [{f['rule']}] {f['message']}  | {f['text']}", file=out)
        print(f"{len(findings)} finding(s)", file=out)
    return 1 if findings and not a.warn_only else 0


if __name__ == "__main__":
    sys.exit(main())
