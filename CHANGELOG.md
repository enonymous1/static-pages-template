# Changelog

All notable changes to this template are documented here. The
format follows Keep a Changelog. A generated project starts over:
`tools/init_project.py` resets this file to a fresh Unreleased
entry.

## [Unreleased]

### Added

- Five color palettes (Slate, Ocean, Forest, Ember, Plum), each
  with light and dark variants, previewable live from the theme
  picker's new Palette group with swatches. All text, muted, and
  accent-text colors meet WCAG AA contrast in both modes, guarded
  by a test that computes the ratios from the CSS tokens.
  `tools/init_project.py` gains `--mode` and `--palette` to set a
  generated project's theme defaults.

### Changed

- The README now presents as the finished template (real heading,
  description, CI/Pages badges, and live-site link) instead of
  placeholder tokens that rendered as broken badge images on
  GitHub; `tools/init_project.py` rewrites that identity to the
  generated project and fails if any of it survives.

- README "What it looks like" now shows light and dark screenshots
  side by side (desktop and mobile pairs), and
  `tools/capture_screenshots.py` captures all four standard shots
  (desktop/mobile x dark/light) in one run, with the manifest
  listing each shot's theme. Screenshot files are now named
  `desktop-dark.png`, `desktop-light.png`, `mobile-dark.png`, and
  `mobile-light.png`.
- Hero buttons are now a flex row with even gap and equal heights,
  stacking full-width on narrow screens instead of wrapping at
  unequal widths.

### Added

- Initial static Pages template: Light/Dark/Auto theme picker,
  split validate/build/deploy Pages workflow, stdlib-only build /
  check / init / screenshot tools, and pytest guards.
