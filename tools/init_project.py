"""Turn a fresh copy of this template into a named project.

Replaces the placeholder tokens across the repo's text files,
rewrites the README's template identity (heading, description,
badge/live-site URLs) to the new project, sets the theme defaults
(--mode / --palette), resets CHANGELOG.md to a fresh Unreleased
entry, removes the template-only TEMPLATE.md (unless
--keep-template), then scans again and fails loudly if any
placeholder token or template-identity string remains.

Token names and the template identity are built dynamically below
so this script (and the tests) never contain a literal token or
identity string for the scan to trip over.

Usage (single line, PowerShell-safe):
    python tools/init_project.py --name "My Site" --description "Desc" --owner me --repo my-site
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

TOKEN_NAMES = ["PROJECT_NAME", "PROJECT_DESCRIPTION", "GITHUB_OWNER", "REPO_NAME"]
TOKEN_PATTERN = re.compile(r"__[A-Z][A-Z_]*__")
TEXT_SUFFIXES = {
    ".html", ".css", ".js", ".md", ".txt", ".xml", ".svg",
    ".yml", ".yaml", ".toml", ".py", ".json", ".gitignore",
}
SKIP_DIRS = {".git", "_site", "__pycache__", ".pytest_cache", ".ruff_cache", ".venv"}

MODES = ("auto", "light", "dark")
PALETTES = ("slate", "ocean", "forest", "ember", "plum")

# The template presents as itself in the README (real badges, real
# live-site link) so its GitHub landing page is not broken; init
# rewrites these exact strings to the generated project's identity.
TEMPLATE_SLUG = "enonymous1" + "/" + "static-pages-template"
TEMPLATE_PAGES = "enonymous1" + ".github.io/" + "static-pages-template"
TEMPLATE_HEADING = "# " + "static-pages-template"
TEMPLATE_DESCRIPTION = (
    "GitHub template for static Pages sites: vanilla HTML/CSS/JS, "
    "Light/Dark/Auto modes with five accessible color palettes, "
    "stdlib Python build/check/init tools, and a split "
    "validate/build/deploy Pages workflow."
)

# Files carrying the DEFAULT_MODE / DEFAULT_PALETTE constants.
THEME_DEFAULT_FILES = ["index.html", "404.html", "assets/js/theme-picker.js"]


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def token(name: str) -> str:
    return "__" + name + "__"


def text_files(root: Path) -> list[Path]:
    files = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.suffix in TEXT_SUFFIXES or path.name == ".gitignore":
            files.append(path)
    return files


def find_tokens(root: Path) -> dict[Path, list[str]]:
    found: dict[Path, list[str]] = {}
    for path in text_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        matches = TOKEN_PATTERN.findall(text)
        if matches:
            found[path] = matches
    return found


def find_template_identity(
    root: Path, new_slug: str, new_description: str
) -> dict[Path, list[str]]:
    """Template slug/description leftovers, unless they ARE the new
    project's identity (initializing a copy as the template itself)."""
    needles = []
    if new_slug != TEMPLATE_SLUG:
        needles.append(TEMPLATE_SLUG)
        needles.append(TEMPLATE_PAGES)
    if new_description != TEMPLATE_DESCRIPTION:
        needles.append(TEMPLATE_DESCRIPTION)
    found: dict[Path, list[str]] = {}
    if not needles:
        return found
    for path in text_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        matches = [needle for needle in needles if needle in text]
        if matches:
            found[path] = matches
    return found


def reset_changelog(root: Path, name: str) -> None:
    (root / "CHANGELOG.md").write_text(
        "# Changelog\n\n"
        "All notable changes to " + name + " are documented here.\n"
        "The format follows Keep a Changelog, and versions follow\n"
        "Semantic Versioning where the project is versioned.\n\n"
        "## [Unreleased]\n\n"
        "### Added\n\n"
        "- Initial site, created from the static Pages template.\n",
        encoding="utf-8",
    )


def rewrite_theme_defaults(root: Path, mode: str, palette: str) -> None:
    for name in THEME_DEFAULT_FILES:
        path = root / name
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        new_text = text
        for old_mode in MODES:
            new_text = new_text.replace(
                f'DEFAULT_MODE = "{old_mode}"', f'DEFAULT_MODE = "{mode}"')
        for old_palette in PALETTES:
            new_text = new_text.replace(
                f'DEFAULT_PALETTE = "{old_palette}"',
                f'DEFAULT_PALETTE = "{palette}"')
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")


def init(root: Path, values: dict[str, str], keep_template: bool = False,
         remove_init: bool = False, force: bool = False,
         mode: str = "auto", palette: str = "slate") -> int:
    before = find_tokens(root)
    if not before and not force:
        print("init_project: WARNING no placeholder tokens found — this copy "
              "looks already initialized, so nothing was changed. "
              "Re-run with --force to reset the changelog anyway.")
        return 0

    owner = values["GITHUB_OWNER"]
    repo = values["REPO_NAME"]
    # Order matters: the Pages host contains the repo name, and the
    # heading must not be eaten by a shorter replacement.
    replacements = [
        (TEMPLATE_PAGES, f"{owner}.github.io/{repo}"),
        (TEMPLATE_SLUG, f"{owner}/{repo}"),
        (TEMPLATE_HEADING, "# " + values["PROJECT_NAME"]),
        (TEMPLATE_DESCRIPTION, values["PROJECT_DESCRIPTION"]),
    ]
    replacements += [(token(name), values[name]) for name in TOKEN_NAMES]
    changed = 0
    for path in text_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        new_text = text
        for old, new in replacements:
            new_text = new_text.replace(old, new)
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            changed += 1

    rewrite_theme_defaults(root, mode, palette)
    reset_changelog(root, values["PROJECT_NAME"])

    template_md = root / "TEMPLATE.md"
    if template_md.exists() and not keep_template:
        template_md.unlink()
        print("init_project: removed template-only TEMPLATE.md")

    if remove_init:
        Path(__file__).resolve().unlink()
        print("init_project: removed tools/init_project.py")

    remaining = find_tokens(root)
    # This script builds token names dynamically, so it never matches
    # its own scan; anything left is a real leftover.
    if remaining:
        for path, matches in remaining.items():
            print(f"init_project: ERROR leftover token(s) {sorted(set(matches))} "
                  f"in {path.relative_to(root)}", file=sys.stderr)
        print("init_project: FAILED — replace the leftover token(s) above "
              "by hand, then re-run.", file=sys.stderr)
        return 1

    identity_left = find_template_identity(
        root, f"{owner}/{repo}", values["PROJECT_DESCRIPTION"])
    if identity_left:
        for path, matches in identity_left.items():
            print(f"init_project: ERROR template identity {matches} "
                  f"still in {path.relative_to(root)}", file=sys.stderr)
        print("init_project: FAILED — replace the template identity "
              "above by hand, then re-run.", file=sys.stderr)
        return 1

    print(f"init_project: replaced tokens in {changed} file(s); "
          f"theme defaults mode={mode} palette={palette}; "
          "CHANGELOG.md reset; no placeholder tokens remain.")
    print("Next steps:")
    print("  python tools/check_site.py")
    print("  python tools/build_site.py")
    print("  git add -A")
    print('  git commit -m "Initialize ' + values["PROJECT_NAME"] + '"')
    print("  Create the empty GitHub repo, add it as origin, and push main.")
    print("  In the repo settings, set Pages source to GitHub Actions.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="display name, e.g. 'My Site'")
    parser.add_argument("--description", required=True, help="one-line description")
    parser.add_argument("--owner", required=True, help="GitHub owner/user name")
    parser.add_argument("--repo", required=True, help="GitHub repository name")
    parser.add_argument("--mode", choices=MODES, default="auto",
                        help="default theme mode (visitor choice still wins)")
    parser.add_argument("--palette", choices=PALETTES, default="slate",
                        help="default color palette (visitor choice still wins)")
    parser.add_argument("--root", type=Path, default=repo_root())
    parser.add_argument("--keep-template", action="store_true",
                        help="keep TEMPLATE.md instead of removing it")
    parser.add_argument("--remove-init", action="store_true",
                        help="also delete tools/init_project.py when done")
    parser.add_argument("--force", action="store_true",
                        help="run even if no placeholder tokens are found")
    args = parser.parse_args(argv)
    values = {
        "PROJECT_NAME": args.name,
        "PROJECT_DESCRIPTION": args.description,
        "GITHUB_OWNER": args.owner,
        "REPO_NAME": args.repo,
    }
    return init(args.root, values, keep_template=args.keep_template,
                remove_init=args.remove_init, force=args.force,
                mode=args.mode, palette=args.palette)


if __name__ == "__main__":
    raise SystemExit(main())
