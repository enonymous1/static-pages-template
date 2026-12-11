# Using this template

This repo is a GitHub **template repository** for static GitHub
Pages sites: vanilla HTML/CSS/JS, stdlib-only Python tools, the
Light/Dark/Auto mode + five-palette theme picker, and the split
validate/build/deploy
Pages workflow. `tools/init_project.py` deletes this file from a
generated project (keep it with `--keep-template`).

## Create a project from it

1. On GitHub, use **Use this template** to create the new repo, or
   copy this directory.
2. Run the init script (single line, PowerShell-safe):

```powershell
python tools/init_project.py --name "My Site" --description "What it does" --owner myuser --repo my-site --mode auto --palette slate
```

`--mode` (`auto` / `light` / `dark`, default `auto`) and
`--palette` (`slate` / `ocean` / `forest` / `ember` / `plum`,
default `slate`) set the generated project's theme defaults;
preview the palettes live in this template's demo picker first.
A visitor's own picker choice still wins over the defaults.

That replaces every placeholder token, rewrites the README's
template identity (heading, description, badge and live-site
URLs) to the new project, resets `CHANGELOG.md`, removes this
file, and fails loudly if any token or template-identity string
remains.

3. Replace the placeholder copy in `index.html`, swap
   `favicon.svg`, and recapture screenshots:

```powershell
python tools/capture_screenshots.py
```

4. Run the gates:

```powershell
python tools/check_site.py
```

```powershell
python -m pytest
```

5. Commit and push `main`. In the new repo's settings, set
   **Pages source to GitHub Actions**.

## What the placeholders are

The init script replaces the project name, description, GitHub
owner, and repo name tokens wherever they appear (pages, sitemap,
robots, pyproject, docs). The README is the exception: it presents
as the finished template (real heading, description, badges, and
live-site link, so the template's GitHub landing page works), and
init rewrites those exact identity strings to the new project.
The site renders fine before init, so you can preview the
template as-is.

## Notes and gotchas

- **404 asset paths are relative.** GitHub Pages serves `404.html`
  at whatever URL missed, so on a project site
  (`owner.github.io/repo/deep/path`) the relative CSS/JS paths on
  the 404 page will not resolve. If the site moves to a custom
  domain root, switch the 404 page's asset links to root-relative
  (`/assets/...`). The home page is unaffected either way.
- **Adding a page:** add it to the allowlist in
  `tools/build_site.py`, give it the same pre-paint theme script
  and picker markup, and add it to `PAGES` in
  `tools/check_site.py` so the guards cover it.
- **No external assets.** `check_site.py` fails on external
  script/style/image references. That is deliberate: the site
  makes no third-party requests. Add analytics or fonts only as
  an explicit decision, and update the check in the same commit.
- **Dependabot is Actions-only** because the Python tools are
  stdlib-only. If a pip dependency ever lands, add the pip
  ecosystem (grouped monthly) in the same commit.

## Sync checklist vs the Flask dashboard template

The static and Flask templates share pieces by copy, not by
inheritance, so they can drift. When any of these change in one
template, apply the same change to the other in the same sitting:

- [ ] Theme picker markup, icons (sun / moon / half-circle), and
      keyboard behavior
- [ ] Palette table (five palettes x light/dark token values),
      palette swatches, and AA contrast guard
- [ ] Pre-paint theme script, stored mode/palette semantics, and
      the init `--mode` / `--palette` default flags
- [ ] README template identity (heading, description, badges,
      live-site link) and init's identity rewrite
- [ ] Scrollbar styling (thin, themed, stable gutter, site-wide)
- [ ] Action versions (checkout, setup-python, setup-node,
      configure-pages, upload-pages-artifact + deploy-pages pair)
- [ ] Pages split-jobs shape (validate / build / deploy)
- [ ] Dependabot grouped-monthly shape
- [ ] `docs/workflows.md` entries for shared actions
- [ ] README badge row and the standard screenshot set
      (desktop/mobile x dark/light, manifest listing all four)
- [ ] Ruff pin and line-length
