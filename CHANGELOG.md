# Changelog

All notable changes to Design QA Reviewer Agent are listed here. Versions follow semantic versioning.

## v0.5.4

- The code scanner now finds stripes in React styles that use a plain number (`borderLeftWidth: 4`) and styles that depend on a condition (`on ? '4px solid red' : 'none'`). It also finds an inset shadow written without a blur (`inset 4px 0 red`). All three passed as clean before.
- `currentColor`, `border-current`, `autoFocus` and a class such as `focus-areas` no longer excuse a stripe.
- An underline on an active tab is no longer flagged when it is drawn with `::after` or stands in a React condition. A 1 px divider such as `border-b-[1px]` is no longer flagged.
- `--profile strict` reads the short `font:` line. In minified CSS an `em` rule no longer hides an italic rule on the same line.
- `--json` says on the error channel which folders were not scanned.
- `page_measure.mjs 127.0.0.1:5173` opens with http. Before, it asked for https and stopped.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Design QA Reviewer: catch design mistakes before your visitors do". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

- Fixed: `page_measure.mjs` started the browser with a switch that let a local `.html` file read any other file of yours and send it out. The switch is gone. If you measured a page file with v0.5.0 that came from somebody else, think of what it could have read.
- Fixed: a page that keeps the browser busy hung the script for good. After 30 seconds without an answer it stops now with exit code 2.
- Fixed: an error page (404, 500) was measured and could pass with 0 findings. It stops with exit code 2 now. When the page ended at another address, for example a sign-in page, the result says so.
- Fixed: the browser profile was one fixed folder that stayed, so cookies of one run were there in the next. Each run has a new one now and removes it at the end. You can delete the old folder `page-measure-profile` in your temporary folder.
- Fixed: a second run with the same `--shots` folder wrote over the pictures of the first. The folder must be new or empty now.

## v0.5.0

- New: `page_measure.mjs` measures the rendered page on phone, desktop and short laptop, light and dark. It finds low contrast (and
  names a colour that passes), sideways scroll, buttons under a fixed bar, cut text, small targets, edges off by a few pixels, uneven gaps
  and cards and stretched images. It uses the browser you have, with nothing to install.
- New: `page_measure.js` is the same measurement to paste into a browser console, also behind a login.
- New example: `examples/pricing/`, an invented page before and after.
- Changed: the checklist holds only what the measurement does not reach.
- `SKILL.md` is shorter and gives a first result before it asks anything.

## v0.4.1

Fixes to `design_slop_scan.py`. Some of these gave a false "0 finding(s)", so run it again on projects you passed before, above all on Tailwind and minified CSS.

- Fixed: a path that does not exist and a project inside a folder named `build` gave "0 finding(s)" although no file was read. Nothing scanned is now exit 2, only folders below your path are skipped and skipped folders are named.
- Fixed: `border-width: 0 0 0 4px`, `border-left-width: 4px`, `border-left: solid 4px red`, an inset shadow with `inset` at the end and widths in rem were not seen.
- Fixed: a `focus:` class anywhere on the line excused every stripe on it. Only the class that carries `focus:` is excused now.
- Fixed: in minified CSS one focus or active tab rule excused the whole file. Each rule is judged by its own selector now.
- Fixed: an empty `--serif-list` or a run with every rule turned off passed. That is now exit 2.

## v0.4.0

- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `design-qa-reviewer-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
