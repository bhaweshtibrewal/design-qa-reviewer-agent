# Scanner rules and limits

| Rule | Catches | Ignores |
|---|---|---|
| stripe | `border-left` (and right, top, bottom, inline, block) at 2 px or more with a colour; camelCase style objects; one-sided inset shadows | 1 px dividers, transparent or none, four-side borders |
| tailwind | `border-l-4`, `border-r-2`, `border-t-[3px]` and similar one-side width utilities; `shadow-[inset_4px_0_0_...]` | `border`, `border-b` (1 px divider) |
| pseudo-bar | a `::before` or `::after` that is absolutely placed, 1 to 6 px thick and spans the full height or width | other pseudo elements |
| serif | `font-family` lists that include a family from the display serif list; the `font-serif` utility | body serifs you do not list |
| italic | `font-style: italic`, `fontStyle: 'italic'`, the `italic` utility in a class attribute | italic on `cite`, `blockquote`, `em`, `i`, `q` and `var` (meaning, not style) |

## Profiles

- `default`: stripe, tailwind and pseudo-bar only. One-sided edge stripes on cards and callouts.
- `strict` (`--profile strict`): adds serif and italic. Use it only when your brand chose a no-serif, no-italic house
  style. These are style choices, not defects.

## Never flagged

- A bottom border or `border-b-*` on an active, selected or current tab or link (`active`, `selected`, `current`,
  `aria-selected`, `aria-current`, `tab` or `underline` in the selector or class).
- Any border inside a focus selector or a `focus:` utility. Outlines are never checked.
- Italic on the semantic tags above.

Limits:

- It reads source text, not the rendered page. A stripe built from computed styles or a canvas will be missed.
- Tailwind classes built at run time from strings are invisible to it.
- The serif list is short on purpose. Replace it with `--serif-list` for your own brand rules.
- An underline animation on a link is a thin bar too. If it is on purpose, mark the line with `design-slop: allow`.
