# Visual tells: when a page looks generated

A page can pass every alignment and contrast check and still look like a default template. People notice in a
second and trust it less. This catalogue lists the visual tells to check by eye on the rendered page or image. The
scanner (`scripts/design_slop_scan.py`) catches the few that show up in code. The rest need a look.

Words are out of scope here. Stock phrasing, hype words and other text tells go to Copy Editor Agent, which owns the
crew's shared stock-phrase list.

Every item is a default to question, not a ban. A brand that chose a pattern on purpose and wrote it down keeps it.

## Layout tells

| Tell | How to spot it | What to do instead |
|---|---|---|
| Edge stripe | A thin coloured bar on one side of a card, row or banner | A small icon or dot, a filled chip or a soft tint over the whole surface. The scanner flags it. |
| Identical card grid | Three or four cards, each icon then title then two-line blurb, same height, same weight | Vary the weight by importance. Put the most important item first. A list or table often reads better. |
| Everything centred | Hero, sections and footer all centred with the same width | Left-align body content. Centre only short, standalone moments. |
| Section sameness | Every section the same height with the same heading, sub-heading and grid rhythm | Let content set the size. Change the rhythm where the story changes. |
| Floating badge row | A strip of small pill badges above the headline saying "new" or a version | Keep one badge if it carries real news. Otherwise drop it. |

## Surface tells

| Tell | How to spot it | What to do instead |
|---|---|---|
| Default gradient | A purple-to-blue or pink-to-orange wash behind the hero or on buttons | Use the brand palette. A flat colour with good contrast is fine. |
| Gradient text | Headline words filled with a gradient | Solid text colour. Contrast is easier to prove. |
| Glass everywhere | Frosted blur panels stacked on busy backgrounds | Solid surfaces. Keep blur for one overlay, if any. |
| Glow and shadow soup | Coloured glows, many shadow depths, shadows on flat items | One or two elevation levels from the design system. |
| Mixed corner radii | Buttons, cards and inputs each rounded differently | One radius scale from the tokens. |

## Type tells

| Tell | How to spot it | What to do instead |
|---|---|---|
| Display serif plus italic accent | A decorative serif headline with one italic word for drama | One plain family in clear weights, unless the brand owns the serif. The strict scanner profile flags it. |
| Too many weights | Four or more weights or sizes in one viewport | Follow the type scale. Two or three steps per screen. |
| Emoji as icons | Emoji used as bullets, feature icons or section markers | A consistent icon set, or no icon. |

## Image tells

| Tell | How to spot it | What to do instead |
|---|---|---|
| Abstract 3D blobs | Shiny shapes that show nothing about the product | A real screen, a diagram of the real flow or nothing. |
| Fake product screen | A dashboard mock with invented charts that the product does not have | Show the real product, or label it as an illustration. |
| Melted details | Garbled text, extra fingers, warped logos or lines that do not meet | Regenerate or replace. Check every image at full size. |
| Invented proof | Logo walls, ratings or quotes with no source | Remove until real and approved. Send the claim to Fact Checker Agent. |

## How to use it in a review

1. Look at the screenshots at 1440 and 390 px first, before reading this list. Note your first impression.
2. Walk the four tables. Mark each tell found with a crop and where it is.
3. Rate it with the normal severities. Most tells are Minor. A tell that misleads (fake screen, invented proof) is
   Major. Invented proof on a public page is Critical.
4. Check the brand guide. A pattern the brand owns is not a finding. Say which ones you skipped and why.
5. Hand words found in images to Copy Editor Agent.
