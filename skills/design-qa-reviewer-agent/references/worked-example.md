# Worked example: a pricing page review at Company A

Invented company, invented numbers. It shows one review from screenshots to hand-back.

## Scope

The pricing page was rebuilt. Three plan cards, a comparison table and a FAQ. Light and dark themes.

## Render

Headless screenshots at 1440 and 390 px in both themes: 4 shots.

## Visual QA pass (findings only)

| Where | Severity | Defect | Fix |
|---|---|---|---|
| 390, dark, plan cards | Critical | Price text #6B7280 on #111827 is 3.67:1, under 4.5:1 | use the muted-on-dark token (#9CA3AF, 6.99:1) |
| 1440, plan cards | Major | The middle card is 24 px taller because its feature list is longer, so the buttons do not line up | fix the card height to the tallest and pin the button to the bottom |
| 390, comparison table | Major | The table scrolls the whole page sideways | wrap it in a scroll container with a visible edge fade |
| 1440, FAQ | Minor | 20 px gap between items 3 and 4, 16 px elsewhere | use the 16 px step |

## Scanner

```text
$ python3 scripts/design_slop_scan.py src/pricing
src/pricing/Plan.tsx:14: [tailwind] one-side border utility (edge stripe)  | <div className="border-l-4 border-blue-600 ...">
1 finding(s)
```

The blue left stripe marked the recommended plan. Replaced with a filled "Recommended" chip and a uniform 2 px border.
The active tab underline in the comparison table was not flagged (it is an affordance).

## Hand-back

```text
Findings: 1 Critical, 2 Major, 1 Minor (visual), 1 scanner finding
Shots: shots/pricing/ (4), each finding marked
Rules off: none
Next: builder fixes, then one re-check of these five items only
```
