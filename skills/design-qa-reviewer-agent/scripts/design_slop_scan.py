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

Exit 1 when anything is found, 0 when clean (or with --warn-only), 2 when nothing was scanned: a missing path, no
front-end file, every rule turned off or an empty --serif-list. Silence one line on purpose with a comment that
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
LEN = r"(-?\d*\.?\d+)(px|rem|em)?"
STRIPE = re.compile(rf"\bborder(?:-({SIDE})(?:-width)?|({CAMEL})(?:Width)?)\s*:\s*['\"]?\s*([^;'\"\n}}]+)", re.I)
WIDTHS = re.compile(r"\bborder-?width\s*:\s*['\"]?\s*([^;'\"\n}]+)", re.I)
WIDTH = re.compile(r"(?<![\w.(#-])(?:(\d*\.?\d+)(px|rem|em)|(thick)|(medium))(?![\w-])", re.I)
INSET = re.compile(rf"\binset\s+{LEN}\s+{LEN}(?:\s+0(?:px)?\b|(?![\w.%])(?=\s*(?:[^\s\d.-]|$)))", re.I)  # the blur may be left out
INSET_LAST = re.compile(rf"(?<![\w.-]){LEN}\s+{LEN}\s+0(?:px)?(?:\s+0(?:px)?)?(?:\s+[^,;{{}}\n]*?)?\s*\binset\b(?!\s*-?[\d.])", re.I)
TW_INSET = re.compile(rf"shadow-\[inset_{LEN}_{LEN}_(?:0|(?=[^\d._-]))")
TW_SIDE = re.compile(r"(?<![\w-])border-([lrtbse])-(?:[2-8]|\[(\d*\.?\d+)(px|rem|em)\])(?![\w-])")
FONT_FAMILY = re.compile(r"\bfont(?:-?family)?\s*:\s*([^;}\n]+)", re.I)
TW_SERIF = re.compile(r"(?<![\w-])font-serif(?![\w-])")
ITALIC_CSS = re.compile(r"\bfont(?:-?style\s*:\s*['\"]?|\s*:[^;{}\n]*?(?<![\w-]))italic\b", re.I)
CLASS_ATTR = re.compile(r"\bclass(?:Name)?\s*=\s*[{\"'`]([^\"'`}]*)")
TW_ITALIC = re.compile(r"(?<![\w:-])italic(?![\w-])")
AFFORDANCE = re.compile(r"(?<![a-z])(active|selected|current|tabs?|underline)(?![a-z])", re.I)
COLOUR_WORD = re.compile(r"(?<![a-z])(?:(?:border(?:-[a-z])?|text|bg|fill|stroke|ring|outline|decoration)-current(?![\w-])|currentcolor)", re.I)  # a colour, not a state
FOCUS = re.compile(r"(?<!on)(?<!auto)focus(?!-(?!visible|within))", re.I)
BOTTOM = {"bottom", "block-end", "blockend", "b"}
SEMANTIC_ITALIC_TAG = re.compile(r"<(cite|blockquote|em|i|q|var)[\s>/]", re.I)
SEMANTIC_ITALIC_SEL = re.compile(r"(?:^|[\s,>+~(])(cite|blockquote|em|i|q|var)(?=$|[\s,.:#\[>+~)])", re.I)
PSEUDO_BLOCK = re.compile(r"([^{}]*::?(?:before|after)[^{}]*)\{([^{}]*)\}", re.I)


def px(value: float, unit: str) -> float:
    return value * 16 if unit.lower() in ("rem", "em") else value


def width(value: str) -> float:
    """The width in a border value, wherever it stands: 4px solid red, solid 4px red, thick solid red."""
    m = WIDTH.search(value)
    if not m:
        return 0
    return px(float(m.group(1)), m.group(2)) if m.group(1) else 5 if m.group(3) else 3


def affordance(text: str) -> bool:
    """A word for an active, selected or current thing, a tab or an underline. isActive counts as well, setActive does not."""
    return bool(AFFORDANCE.search(re.sub(r"(?<![A-Za-z])is(?=[A-Z])", "is ", COLOUR_WORD.sub("", text))))


def style_widths(name: str, tail: str) -> float:
    """The widest edge in a style object value: 4, '4px solid red', on ? '4px solid red' : 'none'."""
    value = re.match(r"(?:[^,;}'\"`\n]|'[^'\n]*'|\"[^\"\n]*\"|`[^`\n]*`)*", tail).group(0)
    quoted = re.findall(r"'[^']*'|\"[^\"]*\"|`[^`]*`", value)
    bare = re.sub(r"'[^']*'|\"[^\"]*\"|`[^`]*`", " ", value)
    sizes = [width(q[1:-1]) for q in quoted if "transparent" not in q.lower() and "none" not in q.lower()]
    if name.lower().endswith("width"):  # a number without a unit is in pixels
        sizes += [float(v) for v in re.findall(r"(?:^|[?:]|&&|\|\|)\s*(\d*\.?\d+)(?![\w.%])", bare)]
    return max(sizes, default=0)


def one_edge(value: str):
    """The side of a border-width with one thick edge, such as 0 0 0 4px. None when the edges match."""
    parts = value.replace("!important", "").split()
    if not 2 <= len(parts) <= 4 or not all(re.fullmatch(r"\d*\.?\d+(?:px|rem|em)?|thin|medium|thick", p, re.I) for p in parts):
        return None
    size = [1 if p.lower() == "thin" else width(p) if re.search(r"[a-z]", p, re.I) else float(p) for p in parts]
    size = {2: [size[0], size[1]] * 2, 3: [*size, size[1]] if len(size) == 3 else size, 4: size}[len(size)]
    thick = [i for i in range(4) if size[i] >= 2]
    return ("top", "right", "bottom", "left")[thick[0]] if len(thick) == 1 else None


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

    def selector_at(n, pos):
        """The selector of the block around this place. One line can hold many rules, as minified CSS does."""
        before = lines[n - 1][:pos]
        cut = before.rfind("{")
        if cut > before.rfind("}"):
            return re.split(r"[{}]", before[:cut])[-1]
        return re.split(r"[{}]", selector(context(n)))[-1] if cut < 0 and "}" not in before else ""

    def allowed(n, m, side):
        """An underline on an active tab or link, or a border in a focus state."""
        ctx, css = context(n), "-" in m.group(0).split(":")[0] and "border-" in m.group(0).lower()
        util = re.search(r"[^\s\"'`{}]*$", lines[n - 1][:m.start()]).group(0)  # focus: in focus:border-l-4
        around = selector_at(n, m.start())
        if around.rstrip().endswith("="):  # className={...}: code in a tag, not a selector
            around = ""
        if FOCUS.search(around) or (FOCUS.search(util) and ":" in util):
            return True
        near = around if css and "{" in ctx and around.strip() else ctx
        return side.lower() in BOTTOM and affordance(near)

    for n, line in enumerate(lines, 1):
        ctx = context(n)
        italic_ok = bool(SEMANTIC_ITALIC_TAG.search(line) or SEMANTIC_ITALIC_SEL.search(selector(ctx)))
        if "stripe" not in skip:
            for m in STRIPE.finditer(line):
                rest = m.group(3).lower()
                thick = width(rest) >= 2 and "transparent" not in rest and "none" not in rest
                if m.group(2):
                    thick = thick or style_widths(m.group(0).split(":")[0].strip(), line[m.start() + m.group(0).index(":") + 1:]) >= 2
                if thick and not allowed(n, m, m.group(1) or m.group(2)):
                    add(n, "stripe", "coloured border on one edge only")
            for m in WIDTHS.finditer(line):
                side = one_edge(m.group(1))
                if side and not allowed(n, m, side):
                    add(n, "stripe", "border-width with one thick edge")
            hits = [*INSET.finditer(line), *TW_INSET.finditer(line)]
            hits += [m for m in INSET_LAST.finditer(line) if not any(h.start() < m.end() and m.start() < h.end() for h in hits)]
            for m in hits:
                x, y = (px(abs(float(m.group(i))), m.group(i + 1) or "px") for i in (1, 3))
                if (x == 0) != (y == 0) and max(x, y) >= 2 and not allowed(n, m, ""):
                    add(n, "stripe", "inset shadow drawn on one edge only")
        if "tailwind" not in skip and any(not allowed(n, m, m.group(1)) for m in TW_SIDE.finditer(line) if not m.group(2) or px(float(m.group(2)), m.group(3)) >= 2):
            add(n, "tailwind", "one-side border utility (edge stripe)")
        if "serif" not in skip:
            for m in FONT_FAMILY.finditer(line):
                fam = m.group(1).lower()
                hit = next((s for s in serifs if s.lower() in fam), None)
                if hit:
                    add(n, "serif", f"decorative display serif: {hit}")
            if TW_SERIF.search(line):
                add(n, "serif", "font-serif utility")
        if "italic" not in skip:
            tag = SEMANTIC_ITALIC_TAG.search(line)
            if not tag and any(not SEMANTIC_ITALIC_SEL.search(selector_at(n, m.start())) for m in ITALIC_CSS.finditer(line)):
                add(n, "italic", "italic text style")
            for m in [] if italic_ok else CLASS_ATTR.finditer(line):
                if TW_ITALIC.search(m.group(1)):
                    add(n, "italic", "italic utility class")
    if "pseudo-bar" not in skip:
        for m in PSEUDO_BLOCK.finditer(text):
            body = re.sub(r"\s+", "", m.group(2).lower())
            if "position:absolute" not in body:
                continue
            w = re.search(r"(?<![-\w])width:(\d*\.?\d+)(px|rem|em)", body)
            h = re.search(r"(?<![-\w])height:(\d*\.?\d+)(px|rem|em)", body)
            box = re.search(r"(?<![-\w])inset\s*:\s*([^;]+)", m.group(2), re.I)
            box = box.group(1).split() if box else []
            tall = box in (["0", "auto", "0", "0"], ["0", "0", "0", "auto"], ["0", "auto"], ["0"]) or "height:100%" in body or ("top:0" in body and "bottom:0" in body) or "inset-block:0" in body
            wide = box in (["0", "0", "auto", "0"], ["auto", "0", "0", "0"], ["auto", "0"], ["0"]) or "width:100%" in body or ("left:0" in body and "right:0" in body) or "inset-inline:0" in body
            upright = w and 1 <= px(float(w.group(1)), w.group(2)) <= 6 and tall
            if upright or (h and 1 <= px(float(h.group(1)), h.group(2)) <= 6 and wide):
                at_bottom = not upright and (box in (["auto", "0", "0", "0"], ["auto", "0"]) or bool(re.search(r"(?<![-\w])bottom:", body)) and not re.search(r"(?<![-\w])top:", body))
                names = re.sub(r"/\*.*?\*/|//[^\n]*", "", m.group(1), flags=re.S).split(";")[-1].split(",")
                if all(FOCUS.search(s) or (at_bottom and affordance(s)) for s in names):
                    continue
                start = text.count("\n", 0, m.start(2)) + 1
                add(start, "pseudo-bar", "thin absolutely-placed bar on an edge (::before or ::after)")
    return sorted(found, key=lambda f: (f["line"], f["rule"]))


class Stop(Exception):
    """Nothing was scanned: exit 2 and one line that says why."""


def read_text(path) -> str:
    """UTF-8 with or without a byte order mark, or UTF-16 with one."""
    raw = pathlib.Path(path).read_bytes()
    return raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", errors="ignore")


def walk(paths, skipped=None):
    """Front-end files at or below each path. Only folders below the path you give can be skipped."""
    for p in map(pathlib.Path, paths):
        if not p.exists():
            raise Stop(f"{p} does not exist")
        if p.is_file():
            yield p
            continue
        for f in sorted(p.rglob("*")):
            if not f.is_file() or f.suffix.lower() not in EXTS:
                continue
            inside = set(f.relative_to(p).parts[:-1]) & SKIP_DIRS
            if not inside:
                yield f
            elif skipped is not None:
                skipped.update(inside)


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
    try:
        return scan(a, out)
    except (Stop, OSError) as e:
        print(f"design_slop_scan: nothing was scanned: {e}", file=sys.stderr if a.json else out)
        return 2


def scan(a, out) -> int:
    off = frozenset(a.skip) | (ALL_RULES - PROFILES[a.profile])
    if off >= ALL_RULES:
        raise Stop("every rule is turned off by --skip, --profile or the crew profile")
    serifs = DEFAULT_SERIFS
    if a.serif_list:
        serifs = [s.strip() for s in read_text(a.serif_list).splitlines() if s.strip() and not s.startswith("#")]
        if not serifs:
            raise Stop(f"{a.serif_list} lists no fonts")
        if "serif" in off:
            print("note: --serif-list has no effect, because the serif rule is off (use --profile strict)", file=sys.stderr)
    findings, count, skipped = [], 0, set()
    for f in walk(a.paths, skipped):
        count += 1
        findings += scan_text(read_text(f), str(f), serifs, off)
    if not count:
        raise Stop(f"no front-end file in {', '.join(a.paths)}" + (f" outside {', '.join(sorted(skipped))}" if skipped else ""))
    print(f"design_slop_scan: {count} file(s) read", file=sys.stderr)
    if a.json:
        print(json.dumps(findings, indent=2), file=out)
        if skipped:
            print(f"NOT SCANNED: folders named {', '.join(sorted(skipped))}", file=sys.stderr)
    else:
        for f in findings:
            print(f"{f['file']}:{f['line']}: [{f['rule']}] {f['message']}  | {f['text']}", file=out)
        if skipped:
            print(f"NOT SCANNED: folders named {', '.join(sorted(skipped))}", file=out)
        print(f"{len(findings)} finding(s)", file=out)
    return 1 if findings and not a.warn_only else 0


if __name__ == "__main__":
    sys.exit(main())
