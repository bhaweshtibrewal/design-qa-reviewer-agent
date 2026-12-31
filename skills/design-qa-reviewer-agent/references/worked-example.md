# Worked example: a pricing page review at Company A

Invented company, invented page. Both versions are in `examples/pricing/` of the repo, so you can run it again.

## 1. Measure

```text
$ node skills/design-qa-reviewer-agent/scripts/page_measure.mjs examples/pricing/before.html
CRITICAL  covered: a.end "Read the terms"
          div.bar lies over it at the end of the page
          on 390 light, 390 dark, 1470 light, 1470 dark
CRITICAL  contrast: div.plan > p "9 a month", 3 times
          #6b7280 on #111827 is 3.67:1, needs 4.5:1. #7d838f passes
          on 390 dark, 1440 dark, 1470 dark
MAJOR     sideways scroll: table.table "What Start Team House De"
          ends 150 px outside a 390 px screen
          on 390 light, 390 dark
MAJOR     uneven cards: div.plan "Start 9 a month One desk"
          269.8 px tall beside 293.8 px in one row
          on 1440 light, 1440 dark, 1470 light, 1470 dark
MAJOR     buttons not in line: div.plan > a "Choose Start"
          24 px higher than the lowest one in the row
          on 1440 light, 1440 dark, 1470 light, 1470 dark
MINOR     left edge off: section.faq > h3 "Which cards do you take?"
          3 px off the line of 4 neighbours
          on every screen
MINOR     uneven gap: section.faq > h3 "Is there a trial?"
          20 px above it, 16 px between the others
          on every screen
Measured 6 screens: 390 light, 390 dark, 1440 light, 1440 dark, 1470 light, 1470 dark
Up to 32 texts, 4 targets, 0 images. Font sizes: 16, 18, 24, 32 px. Families: system-ui
7 finding(s): 2 critical, 3 major, 2 minor
```

On a screenshot the eye finds the uneven cards. It does not find the covered link: that shows only at the very end of the page on a
short window. Nor the 3 px and the dark theme's grey, which looks fine on a bright screen.

## 2. Decide

| Where | Severity | Defect | Fix |
|---|---|---|---|
| Terms link | Critical | The blue bar lies over it and no scrolling helps | room at the end of the page, as high as the bar |
| Dark, plan cards | Critical | Price text #6b7280 on #111827 is 3.67:1, under 4.5:1 | the muted token for dark, #9ca3af, is 6.99:1. The script's #7d838f is the nearest colour that passes, a token you have is better |
| 390, table | Major | The table makes the whole page scroll sideways | its own scroll box |
| 1440, plan cards | Major | One card is 24 px taller because its list is longer, so the buttons do not line up | equal height, button at the bottom |
| Questions | Minor | One heading 3 px to the right, one gap 20 px beside 16 px | two stray lines of CSS out |

Then the look with the eye (`references/ai-tells-visual.md`): three equal cards, no gradient, no invented proof. Three plans side by
side are a comparison, so the equal cards stay.

## 3. After the fix

```text
$ node skills/design-qa-reviewer-agent/scripts/page_measure.mjs examples/pricing/after.html
Measured 6 screens: 390 light, 390 dark, 1440 light, 1440 dark, 1470 light, 1470 dark
Up to 32 texts, 4 targets, 0 images. Font sizes: 16, 18, 24, 32 px. Families: system-ui
0 finding(s): 0 critical, 0 major, 0 minor
```

## 4. Scanner

```text
$ python3 scripts/design_slop_scan.py src/pricing
src/pricing/Plan.tsx:14: [tailwind] one-side border utility (edge stripe)  | <div className="border-l-4 border-blue-600 ...">
1 finding(s)
```

The blue left stripe marked the recommended plan. Replaced with a filled "Recommended" chip and a uniform border.

## 5. Hand-back

```text
Fixed: 2 critical, 2 major (uneven cards and buttons are one cause), 2 minor, 1 stripe
Measured again: 6 screens, 0 findings
Not measured: hover, focus and error states. Looked at by hand: focus ring visible, no error state on this page
```
