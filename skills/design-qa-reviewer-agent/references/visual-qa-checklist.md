# Visual QA checklist

Run it on rendered screenshots, not on code. Mark each item pass, finding or not relevant.

## Layout

- [ ] Edges line up on a grid. Columns, cards and labels share left edges.
- [ ] Gaps come from one spacing scale (for example 4, 8, 12, 16, 24, 32). No one-off values.
- [ ] Boxes in one row share a size. Text never decides a shape's size: the text fits the box.
- [ ] Nothing overlaps, clips or sits half off the screen.
- [ ] Gaps between repeated items are even.

## Type

- [ ] Sizes come from the type scale. Headings step down in order.
- [ ] Body line length is about 45 to 80 characters.
- [ ] Long words, long names and translated strings (plan for about 30 percent longer) wrap or truncate cleanly.

## Colour and contrast

- [ ] Body text reaches 4.5:1 and large text 3:1, computed from the hex values.
- [ ] Text over images or gradients still reaches the same ratios at its worst point.
- [ ] Meaning never rests on colour alone.
- [ ] Dark mode: every surface, border and icon re-checked, not only the text.

## States

- [ ] Focus is visible on every control, in every theme.
- [ ] Hover and active states exist and differ from rest.
- [ ] Empty, loading and error states exist and look designed.
- [ ] Disabled controls say why.

## Phone (390 px)

- [ ] No sideways scroll.
- [ ] Touch targets at least 44 px tall.
- [ ] Nothing important hides behind a fixed header or footer.

## Images

- [ ] No stretched or squashed image. Aspect ratios kept.
- [ ] Sharp at 2x screens. No visible compression blocks.

## Visuals that carry claims (slides, post images, diagrams)

- [ ] Every label is a claim. It is as true and approved as body copy.
- [ ] A standalone visual makes its point with no caption.
- [ ] Count the boxes, not the words: keep a visual to about 7 elements or fewer. Split it when it needs more.

## Window sizes that hide bugs

- Headless browsers clamp the window width below about 500 px and crop the screenshot. Use device emulation
  for phone widths instead of a narrow window.
- Test at a real laptop window with the browser bar showing, about 1470 x 620 to 718 by default (key
  `review_window`). Short heights hide bugs that 900 and 800 px tall tests miss: sticky bars covering content,
  buttons below the fold, clipped dialogs.
- Record the exact sizes used in the report.
