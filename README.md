<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Design QA Reviewer Agent: Find the button nobody can press and the text nobody can read on your page. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Design QA Reviewer: catch design mistakes before your visitors do

AI agent skill for any AI assistant or agent.

<h3>Find the button nobody can press and the text nobody can read on your page.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.3" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/design-qa-reviewer-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="From the worked example: an invented pricing page is measured, with a covered link and grey text on a dark card, then it is measured again after the fixes." width="100%"></picture></p>

</div>

**Design QA Reviewer Agent** (job title: Design QA Reviewer) is a free, open-source AI agent skill. It measures the rendered page in light and dark, on phone, desktop and short laptop. Each visual defect gets its number and a fix. Ships a code scanner plus a checklist for social images. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>Defects with a number and a fix</h3>

<img align="right" src="assets/row-1.svg" alt="Defects with a number and a fix: quoted from the worked example" width="470">

It names what is off, by how much and what to change, on phone and desktop, in light and dark.

<br clear="all">

<h3>Edge stripes, found in the code</h3>

<img align="right" src="assets/row-2.svg" alt="Edge stripes, found in the code: a captured run" width="470">

A second script names each coloured stripe by file and line. The same meaning fits in a chip or a tint.

<br clear="all">

<h3>Your brand rules win</h3>

<img align="right" src="assets/row-3.svg" alt="Your brand rules win: a captured run" width="470">

A strict profile also flags display serifs and italics. It is off until you ask for it.

<br clear="all">

<h3>Leaves useful lines alone</h3>

<img align="right" src="assets/row-4.svg" alt="Leaves useful lines alone: a captured run" width="470">

The underline on an active tab and the border on a focused field are not reported. The fixed files are clean too.

<br clear="all">

**What it won't do:** the words on a page (use the [Copy Editor Agent](https://github.com/bhaweshtibrewal/copy-editor-agent)), building the fix (use the [UI Engineer Agent](https://github.com/bhaweshtibrewal/ui-engineer-agent)) or deciding the brand look (use the [Design Lead Agent](https://github.com/bhaweshtibrewal/design-lead-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

The skill makes your agent a design QA reviewer. It:

1. Measures the page at 390, 1440 and 1470 x 700 px in both themes: contrast with a colour that passes, sideways scroll, cut text,
   covered buttons, small targets, edges, gaps, cards and images. One picture for each finding.
2. Walks a visual QA checklist: grid alignment, spacing scale, type scale, computed AA contrast, focus, hover and
   active states, empty, loading and error states, long and translated text, phone layout, dark mode and images.
3. Catches defects no text check sees: overlap, clipping, uneven gaps and low contrast over images.
4. Runs a code scanner for one-sided edge stripes. A strict house-style profile also flags display serifs and
   italics. Active tab underlines, focus states and italic on quotes and citations are never flagged.
5. Runs a generated-look pass by eye: identical card grids, default gradients, gradient text, glass and glow, mixed
   radii, emoji icons, abstract 3D art, fake product screens and invented proof. A pattern the brand owns is skipped.
6. Hands back findings with Critical, Major or Minor severity and a marked screenshot for each. Words found in images
   go to Copy Editor Agent, which owns the text tells.
7. **Real windows.** Phone widths through device emulation and a short laptop window with the browser bar showing,
   because both hide bugs.
8. **Self-setup.** On first use it reads `.crew/profile.md` and `.crew/design-qa-reviewer-agent.md`, detects what it
   can and asks at most 3 questions with defaults (never a secret, never over your edits).

**Which of your buttons can nobody press?** One command measures the page as people get it, on phone, desktop and short laptop, light and
dark:

```text
$ node skills/design-qa-reviewer-agent/scripts/page_measure.mjs examples/pricing/before.html
CRITICAL  covered: a.end "Read the terms"
          div.bar lies over it at the end of the page
CRITICAL  contrast: div.plan > p "9 a month", 3 times
          #6b7280 on #111827 is 3.67:1, needs 4.5:1. #7d838f passes
MINOR     left edge off: section.faq > h3 "Which cards do you take?"
          3 px off the line of 4 neighbours
```

Shortened, from `examples/pricing/`. It uses the Chrome, Edge or Chromium you have, with nothing to install. No Node, or a page behind a login? Paste
`page_measure.js` into your browser's console.

**What the scripts do not see:** `page_measure` sees the page as it loads: no open menus and no forms. Text on pictures is counted as not
measured. A clean run is no accessibility certificate. `design_slop_scan.py` reads code, not the screen: it does not see a stripe made from a separate element, a background gradient, a width in a CSS variable or `before:` utility classes.
It reads CSS, SCSS, Sass, Less, HTML, JS, TS, Vue, Svelte and Astro files only.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/design-qa-reviewer-agent
cd design-qa-reviewer-agent/examples
python3 ../skills/design-qa-reviewer-agent/scripts/design_slop_scan.py before/notes.css
python3 ../skills/design-qa-reviewer-agent/scripts/design_slop_scan.py tabs.css after/
python3 ../skills/design-qa-reviewer-agent/scripts/design_slop_scan.py hero.css --profile strict
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/design-qa-reviewer-agent
```

It works in any AI assistant or agent that loads the open Agent Skills format. The routes are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only design-qa-reviewer-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

You get a first result from what you paste or point at, before any question. Then the skill reads `.crew/profile.md` (shared by
every crew member) and `.crew/design-qa-reviewer-agent.md` if they exist, asks at most 3 short questions with defaults and offers to
save the answers. Skip any question, or say "reconfigure" later. No secrets are stored, only environment variable names.

## How it works

1. The skill is one folder: `skills/design-qa-reviewer-agent/SKILL.md`.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is Markdown, one standard-library Python script and one measurement for the browser (Node 22 or your console). It opens only the
   address you give. No background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Measured beats judged. Never write "contrast looks fine": give the ratio or say it was not measured.
- Every finding names the element, the screen, the number and one fix.
- A pattern the brand chose and wrote down is not a finding. Name the rule you left out.
- Replace a stripe with something that carries the same meaning. Never just delete the signal.
- "0 findings" means the measured things are fine. It does not mean the page looks good.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- Before shipping a page, a component library change or a redesign.
- After a UI change, before the lead reviews it.
- Before posting a social image, carousel, slide or ad.
- "Check this page for visual defects on phone and desktop."
- "Remove the coloured side bars from our cards."
- "Does this landing page look like a generated template? Tell me what gives it away."
- As a CI check on a front-end repo (the scanner).

## Example prompts

```text
Review the new pricing page at localhost:3000/pricing on desktop and phone in both themes. List visual defects with severity.

Scan src/ for one-sided edge stripes and replace each with something that keeps its meaning.

Check these five carousel images before we post them: contrast, crop, labels and element count.
```

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

Design QA Reviewer Agent is one folder in the open Agent Skills format (`skills/design-qa-reviewer-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/design-qa-reviewer-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install design-qa-reviewer-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/design-qa-reviewer-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only design-qa-reviewer-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/design-qa-reviewer-agent
mkdir -p ~/.agents/skills && cp -R design-qa-reviewer-agent/skills/design-qa-reviewer-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Design QA Reviewer Agent?

Design QA Reviewer Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It measures the rendered page in light and dark, on phone, desktop and short laptop. Each visual defect gets its number and a fix.

### Does Design QA Reviewer Agent work with my AI assistant?

Yes. Design QA Reviewer Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can Design QA Reviewer Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

### How is Design QA Reviewer Agent installed?

Run `npx skills add bhaweshtibrewal/design-qa-reviewer-agent`. The other routes are under [Install](#install): a plugin marketplace, a manual copy or `AGENTS.md`.

### Is Design QA Reviewer Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install design-qa-reviewer-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/design-qa-reviewer-agent
/plugin install design-qa-reviewer-agent@design-qa-reviewer-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/design-qa-reviewer-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/design-qa-reviewer-agent
cp -R design-qa-reviewer-agent/skills/design-qa-reviewer-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/design-qa-reviewer-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/design-qa-reviewer-agent/SKILL.mdthe workflow (Agent Skills format)
AGENTS.md                         the same workflow for other agents
skills/design-qa-reviewer-agent/scripts/page_measure.mjs   measures a page at three sizes in two themes
skills/design-qa-reviewer-agent/scripts/page_measure.js   the same measurement for a browser console
skills/design-qa-reviewer-agent/scripts/design_slop_scan.py   the code scanner (read only)
skills/design-qa-reviewer-agent/references/                  replacements, social checklist, rules and limits
tests/                            plain-assert tests (python3 tests/run_all.py)
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
python3 tests/run_all.py   # the tests: standard library only, no network
pip install skills-ref && agentskills validate skills/design-qa-reviewer-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/design-qa-reviewer-agent/issues/new?template=agent-got-it-wrong.yml&agent=Design%20QA%20Reviewer%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/design-qa-reviewer-agent/edit/main/skills/design-qa-reviewer-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Design QA Reviewer Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
