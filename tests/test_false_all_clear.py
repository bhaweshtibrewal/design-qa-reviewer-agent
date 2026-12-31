"""Hard inputs that once gave a false "0 finding(s)"."""
import contextlib
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/design-qa-reviewer-agent/scripts"))
import design_slop_scan as ds

BAD = ".card { border-left: 4px solid red; }\n"


def rules(text):
    return [f["rule"] for f in ds.scan_text(text, skip=frozenset({"serif", "italic"}))]


def run(files, *args):
    with tempfile.TemporaryDirectory() as d:
        for name, body in files.items():
            p = pathlib.Path(d, name)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(body if isinstance(body, bytes) else body.encode("utf-8"))
        out = io.StringIO()
        with contextlib.redirect_stderr(out):
            code = ds.main([a.replace("@", d + "/") for a in args] + ["--crew-profile", d + "/none"], out)
        return code, out.getvalue()


def test_nothing_scanned_is_exit_2():
    for files, args in (({}, ("@gone",)), ({"a.css": "a {}"}, ("@a.css", "@gone.css")), ({"a.txt": "x"}, ("@",)), ({"dist/a.css": BAD}, ("@",)),
                        ({"a.css": BAD, "f.txt": "\n# x\n"}, ("@a.css", "--serif-list", "@f.txt", "--profile", "strict")),
                        ({"a.css": BAD}, ("@a.css", "--skip", "stripe", "--skip", "tailwind", "--skip", "pseudo-bar"))):
        code, text = run(files, *args)
        assert code == 2 and "nothing was scanned" in text, (args, code, text)


def test_a_parent_folder_named_build_is_scanned():
    code, text = run({"build/site/a.css": BAD, "build/site/dist/b.css": BAD}, "@build/site")
    assert code == 1 and "1 finding(s)" in text and "NOT SCANNED: folders named dist" in text, text
    assert run({"build/a.css": BAD}, "@build")[0] == 1


def test_file_in_utf16():
    assert run({"a.css": BAD.encode("utf-16")}, "@a.css")[0] == 1


def test_every_way_to_write_a_stripe():
    for css in (".a { border-width: 0 0 0 4px; }", ".a { border-width: 1px 1px 1px 4px; }", ".a { border-width: 3px 0 0; }", ".a{border-left-width:4px}",
                ".a { border-left: solid 4px red; }", ".a { border-left: thick solid red; }", "const s = { borderWidth: '0 0 0 4px' }",
                "const s = { borderLeftWidth: '4px' }", ".a { box-shadow: 3px 0 0 red inset; }", ".a { box-shadow: inset 0.25rem 0 0 red; }",
                ".a { border-left: .25rem solid red; }"):
        assert rules(css) == ["stripe"], (css, rules(css))
    assert rules('<div class="border-l-[0.25rem]">') == ["tailwind"]
    for css in (".a::before { position: absolute; inset: 0 auto 0 0; width: 4px; }", ".a::after { position: absolute; top: 0; bottom: 0; width: .25rem; }"):
        assert rules(css) == ["pseudo-bar"], css


def test_even_borders_are_still_fine():
    for css in (".a { border-width: 4px; }", ".a { border-width: 0 4px; }", ".a { border-width: 0 0 1px 0; }", ".a { border-width: 2px 2px 2px 2px; }",
                ".a { border-left: 0; }", ".a { border-left-color: red; }", ".a { border-left: 1px solid rgba(0, 0, 0, 4); }", ".tab.active { border-width: 0 0 2px 0; }",
                ".a { box-shadow: 0 2px 4px red, inset 0 0 0 1px blue; }", ".a { box-shadow: 0 4px 0 red; }"):
        assert rules(css) == [], (css, rules(css))


def test_a_focus_style_on_the_line_does_not_excuse_a_stripe():
    assert rules('<div class="border-l-4 p-4 focus:outline-none">') == ["tailwind"]
    assert rules('<div onFocus={open} className="border-l-4">') == ["tailwind"]
    assert rules('<div class="p-4 focus-visible:border-l-4">') == []


def test_minified_css_is_judged_rule_by_rule():
    css = ".btn:focus{outline:0}.tab.active{border-bottom:2px solid red}.card{border-left:4px solid red}.row{border-bottom:4px solid red}"
    assert rules(css) == ["stripe", "stripe"], rules(css)
    assert rules(".card{color:red}.btn:focus{border-left:4px solid red}") == []
