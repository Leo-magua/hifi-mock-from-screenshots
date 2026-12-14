---
name: hifi-mock-from-screenshots
description: Rebuild a UI from reference screenshots as a high-fidelity, interactive, self-contained HTML mock (plus 2x PNG exports) using real pixel assets instead of hand-drawn approximations. Use when the user supplies screenshots/mockups and asks for a 高保真 / pixel-faithful / interactive prototype, or says a first draft "长得不像".
---

# High-fidelity interactive mock from screenshots

Repo: https://github.com/Leo-magua/hifi-mock-from-screenshots — worked example in `examples/feishu-yoyo-foldable/` (read its README, then run the build below to see the loop work). Scripts live next to this file:

- `scripts/extract_helpers.py` — screenshot → asset tools (feathered crop, zoom for icon tracing, blurred wallpaper, 3D orb)
- `scripts/record_video.py PROJECT_DIR --state <state>` — frame-exact demo video (seek(t) → screenshot → ffmpeg). Needs the `window.__demo` contract in the page.
- `scripts/build_mock.py PROJECT_DIR [--png] [--diff]` — `template.html` + `assets/` → single-file offline HTML, 2x PNG per state, reference-vs-render diff images. `PROJECT_DIR` needs `template.html` (with `__ASSETS_JSON__`), `assets/`, `project.json`; see the example.

## Core rule
"Looks similar" fails. Generic icons, flat gradients and invented chrome are exactly what users reject. Fidelity comes from **real pixels for bitmaps, CSS only for geometry, traced SVG for brand glyphs**, and from **comparing against the reference after every pass**.

## Workflow
1. **Clarify the focus.** Ask/infer which regions must be exact (e.g. "left-page buttons and the right chat column"). Spend effort there; keep the rest plausible.
2. **Decompose the reference** into layers and write the list down:
   - real bitmaps: app icons, avatars, wallpaper/blurred glass, 3D mascot
   - CSS-able: radii, borders, frosted pills, bubbles, shadows, selection fills
   - must-trace: brand glyphs (zoom with `scripts/extract_helpers.py zoom`, hand-trace as SVG, overlay to check)
3. **Source pixels in this order:** (a) existing real-device cuts in the repo (e.g. `benchmark/generator/pad_assets/`), (b) crop from the user's screenshot (`scripts/extract_helpers.py crop`, use `--circle --feather` for round items), (c) render (`extract_helpers.py orb`) or trace. Never substitute Feather/Material icons for brand icons.
4. **Wallpapers/glass:** crop a glyph-free region, resize, blur (`extract_helpers.py wall`). Don't paste the whole screenshot as background — text would ghost through.
5. **Build a state-driven single page:** `mode-*` classes on one root, a scene/copy table (`SCENES`), render function, `?capture=<state>` for headless export. Interaction (tabs, contenteditable text, toggles) and PNG export share the same code. Inline images as base64; **no CDN** (check offline).
6. **Loop with measurement:** `python3 scripts/build_mock.py <project> --png --diff` → open `_diff/*_side_by_side.png` and `*_blend.png`; fix block by block (top bar, rail, selection, bubbles, bottom bar). Re-render and re-view after every batch — don't batch blind edits.
7. **Micro-artifact pass:** stray pixels on cropped circles, square corners under translucent veils, overlap/clipping between floating buttons and toolbar icons, 1px seams between panes (overlap panes over a shared background instead of butting them).
8. **Deliver reproducibly:** commit template + assets + reference + build script + README (not just the output). State honestly what is traced/approximate and what is official.

## Starting a new project from the example
```bash
cp -r examples/feishu-yoyo-foldable projects/my-mock     # keep project.json / template.html skeleton
rm projects/my-mock/assets/* projects/my-mock/dist/*      # drop the example's pixels
# put the user's screenshots in reference/, cut assets into assets/ with extract_helpers.py,
# rewrite template.html (keep: __ASSETS_JSON__, ?capture=<state> support, #mainShell root), update project.json
python3 skills/hifi-mock-from-screenshots/scripts/build_mock.py projects/my-mock --diff
```
Template conventions the builder relies on: assets are read as `ASSETS.<file-stem>`; `?capture=<state>` hides all page chrome and shows only the device shell; the shell has a stable selector (`shell_selector` in `project.json`).

## Later requests: change the content, make a demo video
Plan for these from the start — they are the usual follow-ups after the mock is accepted.
- **Keep content separate from look.** All copy/scenes live in one data table (`SCENES`); the render function only reads it. Changing the text must never require touching CSS. Details: `docs/改展示内容.md`.
- **Make the page a pure function of time** for video: expose `window.__demo = {durations:{state:sec}, seek(t)->signature}` and `?capture=<state>&demo=1`. Compute fades/typing from `t` in `seek` (no `setTimeout`/`rAF`/CSS transitions on the recorded path). Then `record_video.py` renders every frame exactly. Details: `docs/做演示视频.md`.
- Keep the timeline as an editable table (`DEMO`: selector, nth, appearAt, typeUntil) so the user can retime without code changes; typing speed scales with text length, so lengthen the window when copy gets longer.
- Don't promise what isn't built: the example has no finger-tap animation or cross-state transition; say so and offer to add them.

## Pitfalls seen in practice
- Scripts left in a scratch dir ⇒ nobody else can regenerate. Commit template + assets + reference + builder, not only the output.
- Editing the template without re-running the build ⇒ committed output drifts from source. Always rebuild before commit and verify `git status` shows the regenerated files.
- Placeholder replaced in template but not in build script (or vice-versa) leaks literal `__X__` into output; grep for `__` after build.
- Pillow only may be available (no numpy); the helpers are Pillow-only.
- Typography: match wrap points of the reference text (line breaks reveal wrong font-size/padding faster than eyeballing).

## Reporting
Show the user the interactive HTML and the PNGs; say what was real pixels vs traced vs approximated, and what you did *not* re-verify.
