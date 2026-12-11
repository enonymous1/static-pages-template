"""Guards for the pages, theme picker, and workflows."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import check_site  # noqa: E402


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def test_check_site_passes():
    assert check_site.check(ROOT) == []


def test_both_pages_carry_theme_picker():
    for page in ["index.html", "404.html"]:
        text = read(page)
        assert '<meta name="color-scheme" content="light dark">' in text
        assert "data-theme-picker-button" in text
        assert text.count('role="menuitemradio"') == 3
        for mode in ["light", "dark", "auto"]:
            assert f'data-theme-option="{mode}"' in text
        # Auto is the markup default.
        assert 'data-theme-mode="auto"' in text
        assert 'aria-checked="true" data-theme-option="auto"' in text


def test_prepaint_script_stores_mode_not_resolved_theme():
    for page in ["index.html", "404.html"]:
        text = read(page)
        assert "localStorage.getItem" in text
        assert "data-theme-mode" in text
        assert "prefers-color-scheme: dark" in text


def test_theme_js_helpers_and_keyboard():
    js = read("assets/js/theme-picker.js")
    for marker in [
        "normalizeThemeMode",
        "resolveThemeMode",
        "localStorage.setItem",
        "ArrowDown",
        "ArrowUp",
        "Home",
        "End",
        "Escape",
        "addEventListener",
    ]:
        assert marker in js, marker
    # The stored value is the mode: setItem gets the normalized mode.
    assert "setItem(STORAGE_KEY, normalized)" in js


def test_theme_js_pure_helpers_in_node():
    node = shutil.which("node")
    if node is None:
        return  # node --check in CI still covers syntax
    script = (
        "const t = require(process.argv[1]);"
        "const assert = require('assert');"
        "assert.strictEqual(t.normalizeThemeMode('dark'), 'dark');"
        "assert.strictEqual(t.normalizeThemeMode('bogus'), 'auto');"
        "assert.strictEqual(t.normalizeThemeMode(null), 'auto');"
        "assert.strictEqual(t.resolveThemeMode('auto', true), 'dark');"
        "assert.strictEqual(t.resolveThemeMode('auto', false), 'light');"
        "assert.strictEqual(t.resolveThemeMode('light', true), 'light');"
        "assert.strictEqual(t.resolveThemeMode('dark', false), 'dark');"
    )
    result = subprocess.run(
        [node, "-e", script, str(ROOT / "assets/js/theme-picker.js")],
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr


def test_scrollbar_styling_present():
    css = read("assets/css/site.css")
    assert "scrollbar-gutter: stable" in css
    assert "scrollbar-width: thin" in css
    assert "::-webkit-scrollbar" in css
    assert 'html[data-theme="dark"]' in css


def test_no_external_assets():
    for page in ["index.html", "404.html"]:
        text = read(page)
        for ref in check_site.ASSET_REF.findall(text):
            assert not ref.startswith(("http://", "https://", "//")), ref


def test_pages_workflow_split_jobs():
    text = read(".github/workflows/pages.yml")
    jobs = check_site._job_blocks(text)
    assert {"validate", "build", "deploy"} <= set(jobs)
    assert "upload-pages-artifact" in jobs["build"]
    assert "deploy-pages" in jobs["deploy"]
    assert "deploy-pages" not in jobs["build"]
    assert "upload-pages-artifact" not in jobs["deploy"]


def test_pinned_action_versions():
    workflows = ""
    for path in sorted((ROOT / ".github/workflows").glob("*.yml")):
        workflows += path.read_text(encoding="utf-8")
    for action in check_site.EXPECTED_ACTIONS:
        assert action in workflows, action
    # No stale major versions of the paired Pages actions.
    assert not re.search(r"upload-pages-artifact@v[0-4][^0-9]", workflows)
    assert not re.search(r"deploy-pages@v[0-4][^0-9]", workflows)


def test_dependabot_grouped_monthly_actions_only():
    text = read(".github/dependabot.yml")
    assert "package-ecosystem: github-actions" in text
    assert "interval: monthly" in text
    assert "groups:" in text
    assert "package-ecosystem: pip" not in text


def test_hero_actions_flex_and_mobile_stack():
    assert 'class="hero-actions"' in read("index.html")
    css = read("assets/css/site.css")
    assert ".hero-actions {" in css
    assert "display: flex" in css
    assert "flex-wrap: wrap" in css
    assert "gap: 0.6rem" in css
    # Equal heights: both buttons carry a 1px border.
    assert "border: 1px solid transparent" in css
    assert "margin-right: 0.6rem" not in css
    # Narrow screens: stacked, full-width buttons.
    assert "@media (max-width: 30rem)" in css
    assert "flex-direction: column" in css
    assert ".hero-actions .button {" in css
    assert "width: 100%" in css


def test_standard_screenshot_set():
    import json

    expected = {
        "desktop-dark.png": ("dark", 1440, 900),
        "desktop-light.png": ("light", 1440, 900),
        "mobile-dark.png": ("dark", 390, 844),
        "mobile-light.png": ("light", 390, 844),
    }
    for name in expected:
        assert (ROOT / "screenshots" / name).is_file(), name
    manifest = json.loads(read("screenshots/manifest.json"))
    shots = {shot["file"]: shot for shot in manifest["shots"]}
    assert set(shots) == set(expected)
    for name, (theme, width, height) in expected.items():
        assert shots[name]["theme"] == theme
        assert shots[name]["width"] == width
        assert shots[name]["height"] == height
    readme = read("README.md")
    for name in expected:
        assert f"screenshots/{name}" in readme, name
    assert "screenshots/desktop.png" not in readme
    assert "screenshots/mobile.png" not in readme
