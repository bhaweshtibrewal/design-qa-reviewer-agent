"""Tests for page_measure.mjs. The part without a browser needs Node, the measurement itself needs a browser and is asked for by name:
PAGE_MEASURE_BROWSER=1 python3 tests/run_all.py"""
import json
import os
import pathlib
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/design-qa-reviewer-agent/scripts/page_measure.mjs"
NODE = shutil.which("node")
SAMPLE = ROOT / "examples/pricing"


def node(code):
    r = subprocess.run([NODE, "--input-type=module", "-e", f"import * as m from {json.dumps(SCRIPT.as_uri())};\n{code}"], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def cli(*args):
    r = subprocess.run([NODE, str(SCRIPT), *map(str, args)], capture_output=True, text=True, timeout=180)
    return r.returncode, r.stdout, r.stderr


def test_bad_input_is_exit_2_with_one_line():
    if not NODE:
        return print("no Node here: page_measure.mjs was not tested")
    for args in ([], ["no-such-file.html"], ["ftp://example.com"], ["https://example.com", "--sizes", "big"], ["https://example.com", "--dark", "yes"],
                 ["https://example.com", "https://example.org"], ["https://example.com", "--nope"], ["https://example.com", "--shots"]):
        code, out, err = cli(*args)
        assert code == 2 and err.startswith("page_measure:") and err.count("\n") == 1 and not out, (args, out, err)


def test_addresses_and_sizes():
    if not NODE:
        return
    got = json.loads(node("console.log(JSON.stringify([m.options(['localhost:3000/a']).url, m.options(['example.com']).url, m.options(['https://a.b','--sizes','390x844, 768x1024']).sizes]))"))
    assert got == ["http://localhost:3000/a", "https://example.com", [[390, 844], [768, 1024]]], got


def test_one_finding_on_three_screens_is_one_line_and_critical_comes_first():
    if not NODE:
        return
    got = node("""const f = (level, kind, where, detail) => ({level, kind, where, detail, text: 'a, "b"', times: 1});
const v = (label, ...findings) => ({label, findings, unread: 2, under44: 1, sizes: [16], families: ['x'], looked: {texts: 3, targets: 1, images: 0}});
console.log(m.report({}, [v('390 light', f('Minor','uneven gap','p','4 px')), v('390 dark', f('Minor','uneven gap','p','4 px'), f('Critical','contrast','h1','2:1')), v('1440 light', f('Minor','uneven gap','p','5 px'))]).text)""")
    lines = got.splitlines()
    assert lines[0].startswith("CRITICAL  contrast: h1") and got.count("uneven gap") == 1 and "on every screen" in got and "on 390 dark" in got, got
    assert "NOT MEASURED: 2 text(s) on a picture" in got and lines[-1] == "2 finding(s): 1 critical, 0 major, 1 minor", got


def test_in_a_real_browser():
    if not NODE or os.environ.get("PAGE_MEASURE_BROWSER") != "1":
        return print("page_measure.js was not run in a browser: set PAGE_MEASURE_BROWSER=1")
    code, out, err = cli(SAMPLE / "before.html")
    assert code == 1, (out, err)
    for want in ("#6b7280 on #111827 is 3.67:1", "covered: a.end", "sideways scroll: table.table", "uneven cards: div.plan", "buttons not in line", "left edge off", "uneven gap"):
        assert want in out, (want, out)
    code, out, err = cli(SAMPLE / "after.html")
    assert code == 0 and "0 finding(s)" in out, (out, err)
    empty = ROOT / "tests/empty-page.html"
    code, out, err = cli(empty)
    assert code == 2 and "nothing was measured" in err, (out, err)
    code, out, err = cli(ROOT / "tests/hard-page.html", "--sizes", "390x844")
    assert "white on a picture" not in out and "NOT MEASURED: 1 text(s)" in out, out
    assert "#cccccc on #ffffff" in out and "cut text: p.cut" in out and "stretched image" in out and "small target" in out and "decoration" not in out, out
