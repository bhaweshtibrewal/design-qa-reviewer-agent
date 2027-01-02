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


# Found by running the script on ordinary React, Tailwind and minified code on 2 January 2027.
def test_react_stripes_with_a_number_or_a_condition():
    for js in ("const s = { borderLeftWidth: 4, borderLeftColor: 'red' }", "const s = { borderLeftWidth: on ? 4 : 0 }", "<p style={{ borderLeft: on ? '4px solid red' : 'none' }}>",
               "const s = { borderLeft: on ? '4px solid transparent' : '4px solid red' }", "const s = { borderLeft: on && `4px solid ${c}` }"):
        assert rules(js) == ["stripe"], (js, rules(js))
    for js in ("const s = { borderLeftWidth: 1, padding: 4 }", "const s = { borderLeft: on ? 'none' : '1px solid red', margin: '4px' }", "const s = { borderLeft: '4px solid transparent' }", "const s = { borderLeftWidth: rows > 2 ? 1 : 0 }",
               "const s = { borderBottom: isActive ? '2px solid blue' : 'none' }", "const s = { borderBottomWidth: tab === activeTab ? 2 : 0 }"):
        assert rules(js) == [], (js, rules(js))


def test_inset_shadow_without_a_blur():
    for css in (".a { box-shadow: inset 4px 0 red; }", ".a { box-shadow: inset 0 -3px var(--x); }", ".a{box-shadow:inset 4px 0}", '<div class="shadow-[inset_4px_0_#f00]">'):
        assert rules(css) == ["stripe"], (css, rules(css))
    for css in (".a { box-shadow: inset 3px 0px 5px red; }", ".a { box-shadow: inset 0 2px 4px red; }", ".a { box-shadow: inset 0 3px .5em red; }", ".a { box-shadow: inset 0 0 red; }", '<div class="shadow-[inset_0_2px_4px_red]">'):
        assert rules(css) == [], (css, rules(css))


def test_words_that_only_look_like_a_state_do_not_excuse_a_stripe():
    assert rules("<input autoFocus className={cn('border-l-4 border-red-500')} />") == ["tailwind"]
    assert rules('<div class="border-b-4 border-current">') == ["tailwind"]
    assert rules("<div style={{ borderBottom: '4px solid currentColor' }}>") == ["stripe"]
    assert rules(".focus-areas .card { border-left: 4px solid red; }") == ["stripe"]
    assert rules("<div style={{ borderBottom: '4px solid red' }} onClick={() => setActive(1)}>") == ["stripe"]
    assert rules(".a:focus-within { border-left: 4px solid red; }") == []


def test_one_pixel_dividers_in_brackets_are_fine():
    assert rules('<li class="border-b-[1px] border-gray-200">') == [] and rules('<li class="border-l-[0.05rem]">') == []
    assert rules('<li class="border-b-[1px] border-l-[3px]">') == ["tailwind"]


def test_active_tab_underline_in_react_and_as_a_pseudo_element():
    bar = "{ content: ''; position: absolute; left: 0; right: 0; bottom: 0; height: 2px; background: blue; }"
    assert rules("<a className={active ? 'border-b-2 border-blue-600' : ''}>Home</a>") == []
    assert rules("<a className={isActive ? 'border-b-2 border-blue-600' : ''}>Home</a>") == []
    assert rules(".tab.active::after " + bar) == [] and rules(".nav a[aria-current]::after " + bar) == []
    assert rules(".field:focus::before { position: absolute; left: 0; top: 0; bottom: 0; width: 3px; }") == []
    assert rules(".card::after " + bar) == ["pseudo-bar"] and rules("/* tab bar */\n.card::after " + bar) == ["pseudo-bar"]
    assert rules(".tab.active::after " + bar.replace("bottom", "top")) == ["pseudo-bar"]
    assert rules(".card::after, .tab.active::after " + bar) == ["pseudo-bar"]
    assert rules(".tab.active::before { position: absolute; left: 0; top: 0; bottom: 0; width: 3px; }") == ["pseudo-bar"]


def test_strict_reads_the_font_shorthand_and_minified_italics():
    def strict(text):
        return [f["rule"] for f in ds.scan_text(text)]
    assert strict("h1 { font: 700 3rem/1 'Playfair Display', serif; }") == ["serif"]
    assert strict(".lead { font: italic 1rem Inter; }") == ["italic"]
    assert strict("em{font-style:italic}.lead{font-style:italic}") == ["italic"]
    assert strict("em{font-style:italic}.lead{color:red}") == [] and strict("em { font: italic 1rem Inter; }") == []


def test_json_says_which_folders_were_not_scanned():
    code, text = run({"a.css": "a {}", "dist/b.css": BAD}, "@", "--json")
    assert code == 0 and "NOT SCANNED: folders named dist" in text, text
