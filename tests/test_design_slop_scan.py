import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/design-qa-reviewer-agent/scripts"))
import design_slop_scan as ds


def rules(text):
    return [f["rule"] for f in ds.scan_text(text)]


def test_one_side_border_flagged():
    assert rules(".card { border-left: 4px solid #e0a030; }") == ["stripe"]
    assert rules(".x { border-inline-start: 0.25rem solid var(--accent); }") == ["stripe"]
    assert rules("const s = { borderLeft: '3px solid red' }") == ["stripe"]


def test_dividers_and_uniform_borders_allowed():
    assert rules(".row { border-bottom: 1px solid #ddd; }") == []
    assert rules(".card { border: 2px solid #222; }") == []
    assert rules(".tab { border-top: 3px solid transparent; }") == []


def test_inset_shadow_one_side():
    assert rules(".a { box-shadow: inset 3px 0 0 #36c; }") == ["stripe"]
    assert rules(".b { box-shadow: inset 0 0 0 1px #ccc; }") == []
    assert rules('<div class="shadow-[inset_4px_0_0_#f00]">') == ["stripe"]


def test_tailwind_side_border():
    assert rules('<div class="rounded border-l-4 border-amber-500 p-4">') == ["tailwind"]
    assert rules('<div class="border border-gray-200">') == []
    assert rules('<li class="border-b">') == []


def test_pseudo_bar():
    css = ".note { position: relative; }\n.note::before {\n  content: '';\n  position: absolute;\n  left: 0; top: 0; bottom: 0;\n  width: 3px;\n  background: teal;\n}"
    found = ds.scan_text(css)
    assert [f["rule"] for f in found] == ["pseudo-bar"] and found[0]["line"] == 2


def test_serif_and_italic():
    assert rules("h1 { font-family: 'Playfair Display', serif; }") == ["serif"]
    assert rules("body { font-family: Inter, system-ui, sans-serif; }") == []
    assert rules(".lead { font-style: italic; }") == ["italic"]
    assert rules('<p className="italic text-sm">') == ["italic"]
    assert rules('<h2 class="font-serif">') == ["serif"]


def test_allow_comment_and_skip():
    assert rules("/* design-slop: allow */\n.quote { border-left: 4px solid #999; }") == []
    assert ds.scan_text("em { font-style: italic; }", skip=frozenset({"italic"})) == []


def test_cli_exit_codes_and_vendor_dirs():
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        (root / "ok.css").write_text(".a { border: 1px solid #000; }")
        (root / "node_modules").mkdir()
        (root / "node_modules" / "lib.css").write_text(".b { border-left: 5px solid red; }")
        assert ds.main([d], io.StringIO()) == 0
        (root / "bad.css").write_text(".c { border-right: 4px solid red; }")
        assert ds.main([d], io.StringIO()) == 1
        assert ds.main([d, "--warn-only"], io.StringIO()) == 0


# Common affordances found flagged in review. Each failed before the exemptions.

def test_active_tab_underline_is_allowed():
    assert rules(".tab.active { border-bottom: 2px solid var(--accent); }") == []
    assert rules(".nav a[aria-current] {\n  border-bottom: 2px solid #36c;\n}") == []
    assert rules('<a class="border-b-2 border-blue-600" aria-current="page">Home</a>') == []


def test_table_row_bottom_stripe_still_flagged():
    assert rules(".table-row { border-bottom: 4px solid red; }") == ["stripe"]
    assert rules(".card { border-bottom: 3px solid #e0a030; }") == ["stripe"]


def test_focus_state_border_is_allowed():
    assert rules(".btn:focus-visible { border-left: 3px solid blue; }") == []
    assert rules('<button class="focus:border-l-4 p-2">') == []


def test_italic_on_semantic_tags_is_allowed():
    assert rules("<cite style={{ fontStyle: 'italic' }}>Source</cite>") == []
    assert rules("blockquote { font-style: italic; }") == []
    assert rules("article em, q { font-style: italic; }") == []
    assert rules('<i className="italic">x</i>') == []


def test_instrument_serif_is_in_default_list():
    assert rules("h1 { font-family: 'Instrument Serif', serif; }") == ["serif"]


def test_default_profile_flags_stripes_only():
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        (root / "a.css").write_text("h1 { font-family: 'Playfair Display'; }\n.lead { font-style: italic; }\n")
        assert ds.main([str(root)], out=io.StringIO()) == 0
        assert ds.main([str(root), "--profile", "strict"], out=io.StringIO()) == 1
        (root / "b.css").write_text(".card { border-left: 4px solid red; }\n")
        assert ds.main([str(root)], out=io.StringIO()) == 1


def _in_empty_dir(body):
    import os
    import tempfile
    old = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            assert not os.path.exists(".crew")
            body(tmp)
        finally:
            os.chdir(old)


def test_scripts_run_with_no_crew_folder():
    import os
    import subprocess
    import sys as _sys
    scripts = sorted((pathlib.Path(__file__).resolve().parents[1] / "skills").glob("*/scripts/*.py"))
    assert scripts
    def body(tmp):
        for s in scripts:
            r = subprocess.run([_sys.executable, "-I", str(s), "--help"], capture_output=True, text=True, cwd=tmp,
                               timeout=60)
            assert r.returncode == 0, (s.name, r.stderr)
        assert not os.path.exists(".crew")
    _in_empty_dir(body)


def test_crew_profile_look_off_skips_rules():
    import os
    def body(tmp):
        pathlib.Path("a.css").write_text(".card { border-left: 4px solid #c00; }\n", encoding="utf-8")
        assert ds.main(["a.css"], out=io.StringIO()) == 1
        os.makedirs(".crew")
        pathlib.Path(".crew/profile.md").write_text("look_off: edge-strip, theme\n", encoding="utf-8")
        assert ds.main(["a.css"], out=io.StringIO()) == 2  # no rule is left, so nothing was checked
        pathlib.Path("b.css").write_text("h1 { font-family: 'Playfair Display'; border-left: 4px solid #c00; }\n", encoding="utf-8")
        out = io.StringIO()
        assert ds.main(["b.css", "--profile", "strict"], out=out) == 1 and "[serif]" in out.getvalue() and "[stripe]" not in out.getvalue()
    _in_empty_dir(body)
