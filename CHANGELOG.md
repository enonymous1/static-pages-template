# Changelog

All notable changes to this template are documented here. The
format follows Keep a Changelog. A generated project starts over:
`tools/init_project.py` resets this file to a fresh Unreleased
entry.

## [Unreleased]

### Changed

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
