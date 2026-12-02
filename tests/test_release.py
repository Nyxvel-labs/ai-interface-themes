"""Release invariants. Run with python -m unittest discover -s tests -v."""

import base64
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]

_BUILD_SPEC = importlib.util.spec_from_file_location("nyxvel_build", ROOT / "tools/build.py")
_BUILD_MOD = importlib.util.module_from_spec(_BUILD_SPEC)
_BUILD_SPEC.loader.exec_module(_BUILD_MOD)

CONFIG = _BUILD_MOD.load_manifest(ROOT / "themes.toml")
HOSTS = {"chatgpt": "chatgpt.com", "gemini": "gemini.google.com"}
IMAGE = re.compile(r'url\("data:image/webp;base64,([A-Za-z0-9+/=]+)"\)')
LOCAL_DIRECTORIES = {
    ".git", ".venv", "venv", "__pycache__", ".cache", ".pytest_cache", ".mypy_cache", ".ruff_cache",
}
BINARY_SUFFIXES = {".webp", ".png", ".jpg", ".pyc"}
PRIVACY_RULES = {
    "local path": re.compile(r"[A-Za-z]:\\Users\\|/(?:Users|home)/[A-Za-z0-9._-]+/"),
    "email address": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "API token": re.compile(r"ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}"),
}


def style(slug):
    return (ROOT / "styles" / f"{slug}.user.css").read_text(encoding="utf-8")


def build_at(root, *options):
    return subprocess.run(
        [sys.executable, str(root / "tools/build.py"), *options],
        cwd=root, text=True, capture_output=True, check=False,
    )


def copy_build_inputs(tree):
    for directory in ("src", "assets", "tools"):
        shutil.copytree(ROOT / directory, tree / directory)
    for name in ("themes.toml", "LICENSE"):
        shutil.copy2(ROOT / name, tree)


def privacy_violations(root):
    # Include project dotfiles, canonical installers and exports even when untracked.
    # Walk past only Git metadata, local environment/cache directories and known binary assets.
    for directory, children, files in os.walk(root):
        folder = Path(directory)
        if folder != root and "pyvenv.cfg" in files:
            children.clear()
            continue
        children[:] = sorted(set(children) - LOCAL_DIRECTORIES)
        for name in sorted(files):
            path = folder / name
            if name == ".git" or path.suffix.lower() in BINARY_SUFFIXES or not path.is_file():
                continue
            text = IMAGE.sub("", path.read_text(encoding="utf-8", errors="ignore"))
            for line_number, line in enumerate(text.splitlines(), start=1):
                for category, pattern in PRIVACY_RULES.items():
                    if pattern.search(line):
                        yield f"{path.relative_to(root).as_posix()}:{line_number}: {category}"


class ReleaseTests(unittest.TestCase):
    def test_dist_is_current(self):
        result = build_at(ROOT, "--check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_complete_module_manifest(self):
        shared = CONFIG["project"]["shared"]
        paths = set(shared)
        for slug, target in CONFIG["themes"].items():
            entry = [*shared, *target["modules"]]
            self.assertEqual(len(set(entry)), len(entry), slug)
            self.assertEqual(re.findall(r"/\* Source: (src/[^*]+?) \*/", style(slug)), entry)
            paths.update(entry)
        sources = {p.relative_to(ROOT).as_posix() for p in (ROOT / "src").rglob("*.css")}
        self.assertEqual(sources, paths)

    def test_independent_theme_versions_and_metadata(self):
        self.assertNotIn("version", CONFIG["project"], "Versions must be managed independently per theme")
        self.assertEqual(set(CONFIG["themes"]), set(HOSTS))
        packages = {p.relative_to(ROOT).as_posix() for p in (ROOT / "styles").rglob("*.css")}
        self.assertEqual(packages, {f"styles/{slug}.user.css" for slug in HOSTS})
        names = set()
        for slug, host in HOSTS.items():
            with self.subTest(slug=slug):
                css = style(slug)
                head, end, body = css.partition("==/UserStyle== */")
                self.assertTrue(head.startswith("/* ==UserStyle==\n") and end)
                fields = dict(re.findall(r"^@(\w+)\s+(.+)$", head, re.M))
                self.assertEqual(fields["author"], "NYXVEL")
                self.assertEqual(fields["namespace"], CONFIG["project"]["namespace"])
                self.assertEqual(fields["version"], CONFIG["themes"][slug]["version"])
                self.assertRegex(fields["version"], r"^\d+\.\d+\.\d+$")
                names.add(fields["name"])
                self.assertEqual(body.count("@-moz-document"), 1)
                scope = f'@-moz-document url-prefix("https://{host}/") {{'
                self.assertIn(scope + "\n  @media screen and (forced-colors: none) {", body)
                self.assertTrue(body.rstrip().endswith("  }\n}"))
        self.assertEqual(len(names), len(HOSTS))

    def test_one_inline_image_per_style_and_no_external_resources(self):
        for slug, target in CONFIG["themes"].items():
            with self.subTest(slug=slug):
                css = style(slug)
                matches = IMAGE.findall(css)
                self.assertEqual(len(matches), 1)
                data = base64.b64decode(matches[0], validate=True)
                self.assertEqual(data, (ROOT / target["wallpaper"]).read_bytes())
                self.assertEqual(data[:4], b"RIFF")
                self.assertEqual(data[8:12], b"WEBP")
                self.assertEqual(int.from_bytes(data[4:8], "little") + 8, len(data))
                remainder = css[css.index("@media screen"):]
                remainder = IMAGE.sub("", remainder)
                self.assertNotRegex(remainder, r"(?i)@import\b|\burl\s*\(|https?://|@font-face")

    def test_shipped_wallpapers_match_recorded_hashes(self):
        wallpapers = {
            "assets/nocturne.webp": "52918b07881a792154db7a2b46561130092ce7f69a51ad45708acf20672cd83c",
            "assets/event-horizon.webp": "f69295343a481ee5883eeed980d208fc2f6e11b9c3fe94bf3e838110458abf49",
        }
        shipped = {p.relative_to(ROOT).as_posix() for p in (ROOT / "assets").rglob("*.webp")}
        self.assertEqual(shipped, set(wallpapers))
        for path, digest in wallpapers.items():
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)

    def test_installers_ship_the_code_license(self):
        notice = (ROOT / "LICENSE").read_text(encoding="utf-8").strip()
        for slug in HOSTS:
            self.assertIn(notice, style(slug))
            self.assertIn("Wallpaper rights", style(slug))

    def test_nyxvel_variables_resolve_within_each_bundle(self):
        for slug in HOSTS:
            css = IMAGE.sub("", style(slug))
            declared = set(re.findall(r"(--nx-[\w-]+)\s*:", css))
            used = set(re.findall(r"var\((--nx-[\w-]+)", css))
            self.assertFalse(used - declared, (slug, used - declared))

    def test_theme_isolation_and_key_rules(self):
        foundation = (ROOT / "src/shared/foundation.css").read_text(encoding="utf-8")
        self.assertIn('--nx-display-font: "Bodoni MT", Didot, "Times New Roman", serif;', foundation)
        self.assertIn("--nx-focus: #b7d5ff;", foundation)
        self.assertNotIn("Segoe UI Light", foundation)

        cgpt = IMAGE.sub("", style("chatgpt"))
        for snippet in (
            'main[data-app-shell-main-surface="browser"]',
            "background-color: #081322 !important;",
            "[data-composer-utility-rail]",
            "background-color: rgba(8, 17, 31, 0.78) !important;",
            ".bg-background-mode-toggle-track",
            "background-color: #122139 !important;",
            '.bg-background-mode-toggle-track + span[aria-hidden="true"]',
            "background-color: #263B56 !important;",
        ):
            self.assertIn(snippet, cgpt)
        self.assertNotIn("Segoe UI Light", cgpt)

        gem = IMAGE.sub("", style("gemini"))
        for snippet in (
            '--nx-display-font: "Segoe UI Light", "Segoe UI", sans-serif;',
            "background: rgba(11, 22, 43, 0.45) !important;",
            "input-area-v2",
            "chat-spark-toggle .gem-segmented-button-row-slider",
            "background-color: rgba(75, 100, 180, 0.65) !important;",
            'chat-spark-toggle button.gem-segmented-button-action[aria-pressed="true"]',
            "modular-zero-state assistant-messages-primary h1",
            "visibility: hidden !important;",
        ):
            self.assertIn(snippet, gem)
        self.assertNotIn("--nx-glass-border:", gem)

    def test_balanced_css_syntax_and_no_invalid_pseudo_nesting(self):
        for slug in HOSTS:
            with self.subTest(slug=slug):
                css = IMAGE.sub("", style(slug))
                doc = css[css.index("@-moz-document"):]
                stripped = re.sub(r"/\*.*?\*/", "", doc, flags=re.S)
                depth = pdepth = 0
                for ch in stripped:
                    if ch == "{":
                        depth += 1
                    elif ch == "}":
                        depth -= 1
                    elif ch == "(":
                        pdepth += 1
                    elif ch == ")":
                        pdepth -= 1
                    self.assertGreaterEqual(depth, 0)
                    self.assertGreaterEqual(pdepth, 0)
                self.assertEqual(depth, 0)
                self.assertEqual(pdepth, 0)
                self.assertNotRegex(stripped, r":(?:is|where)\([^)]*::(?:before|after)")

    def test_opaque_reading_palette_contrast(self):
        tokens = dict(re.findall(
            r"--nx-([\w-]+): (#[a-f0-9]{6});",
            (ROOT / "src/shared/foundation.css").read_text(encoding="utf-8"),
        ))

        def luminance(hex_color):
            srgb = (int(hex_color[i:i+2], 16) / 255 for i in (1, 3, 5))
            linear = (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in srgb)
            return sum(weight * value for weight, value in zip((0.2126, 0.7152, 0.0722), linear))

        pairs = [(name, bg) for name in ("ink", "muted", "ice", "violet") for bg in ("night", "deep", "panel")]
        colors = dict(tokens, white="#ffffff")
        for fg, bg in [*pairs, ("white", "selection")]:
            hi, lo = sorted([luminance(colors[fg]), luminance(colors[bg])], reverse=True)
            self.assertGreaterEqual((hi + 0.05) / (lo + 0.05), 4.5, (fg, bg))

    def test_relative_document_links(self):
        pages = list(ROOT.rglob("*.md"))
        self.assertTrue(pages, "missing project documentation")
        for page in pages:
            links = re.findall(r"!?\[[^\]\n]*\]\(([^)\s]+)\)", page.read_text(encoding="utf-8"))
            for url in links:
                if "://" in url or url.startswith("#"):
                    continue
                self.assertTrue((page.parent / url.split("#", 1)[0]).exists(), (page.name, url))

    def test_no_accidental_personal_data_or_local_paths(self):
        self.assert_privacy_scan_clean(ROOT)

    def assert_privacy_scan_clean(self, root):
        violations = list(privacy_violations(root))
        if violations:
            self.fail("\n".join(violations))

    def test_privacy_scan_includes_release_files_and_redacts_failures(self):
        email = "example" + "@" + "sample.test"
        local_path = "/".join(("", "home", "someone", "draft"))
        token = "ghp_" + "A" * 20
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp)
            fixtures = {
                ".git/config": email,
                "nested/.git": local_path,
                ".venv/lib/package.py": email,
                "venv/lib/package.py": email,
                "custom-env/pyvenv.cfg": local_path,
                "custom-env/lib/package.py": email,
                "tests/__pycache__/cache.txt": token,
                ".cache/tool.txt": token,
                ".github/workflows/checks.yml": f"first line\nprivate context {email}",
                "themes.toml": f"private context {local_path}",
                "styles/chatgpt.user.css": f"first line\nsecond line\nprivate context {token}",
                "dist/gemini-v1.0.2.user.css": email,
            }
            for name, content in fixtures.items():
                path = tree / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")

            with self.assertRaises(AssertionError) as failure:
                self.assert_privacy_scan_clean(tree)
            self.assertEqual(
                str(failure.exception).splitlines(),
                [
                    "themes.toml:1: local path",
                    ".github/workflows/checks.yml:2: email address",
                    "dist/gemini-v1.0.2.user.css:1: email address",
                    "styles/chatgpt.user.css:3: API token",
                ],
            )

    def test_clean_build_independent_bump_and_release_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp)
            copy_build_inputs(tree)
            self.assertNotEqual(build_at(tree, "--check").returncode, 0)
            self.assertFalse((tree / "styles").exists())

            dist = tree / "dist"
            result = build_at(tree, "--release-dir", str(dist))
            self.assertEqual(result.returncode, 0, result.stderr)
            for slug, target in CONFIG["themes"].items():
                canonical = tree / "styles" / f"{slug}.user.css"
                versioned = dist / f"{slug}-v{target['version']}.user.css"
                self.assertEqual(canonical.read_bytes(), (ROOT / "styles" / f"{slug}.user.css").read_bytes())
                self.assertEqual(versioned.read_bytes(), canonical.read_bytes())

            # Independent version bump on Gemini must leave ChatGPT bytes untouched
            manifest = tree / "themes.toml"
            manifest.write_text(
                manifest.read_text(encoding="utf-8").replace('version = "1.0.2"', 'version = "1.0.3"', 1),
                encoding="utf-8",
            )
            before_cgpt = (tree / "styles/chatgpt.user.css").read_bytes()
            before_gem = (tree / "styles/gemini.user.css").read_bytes()
            self.assertEqual(build_at(tree).returncode, 0)
            self.assertEqual((tree / "styles/chatgpt.user.css").read_bytes(), before_cgpt)
            self.assertNotEqual((tree / "styles/gemini.user.css").read_bytes(), before_gem)
            self.assertIn("@version      1.0.3", (tree / "styles/gemini.user.css").read_text(encoding="utf-8"))

            # Restore the manifest and check stale detection and render-failure handling.
            shutil.copy2(ROOT / "themes.toml", manifest)
            self.assertEqual(build_at(tree).returncode, 0)
            generated = tree / "styles/chatgpt.user.css"
            generated.write_bytes(b"changed by hand")
            self.assertNotEqual(build_at(tree, "--check").returncode, 0)
            self.assertEqual(generated.read_bytes(), b"changed by hand")
            self.assertEqual(build_at(tree).returncode, 0)
            self.assertEqual(build_at(tree, "--check").returncode, 0)

            before = {p.name: p.read_bytes() for p in (tree / "styles").glob("*.user.css")}
            with (tree / "src/chatgpt/composer.css").open("a", encoding="utf-8") as css:
                css.write("\n/* queued change */\n")
            (tree / "src/gemini/canvas.css").unlink()
            self.assertNotEqual(build_at(tree).returncode, 0)
            for name, expected in before.items():
                self.assertEqual((tree / "styles" / name).read_bytes(), expected)

    def test_export_failure_preserves_canonical_styles(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp)
            copy_build_inputs(tree)
            self.assertEqual(build_at(tree).returncode, 0)
            canonical = {path: path.read_bytes() for path in (tree / "styles").iterdir()}
            with (tree / "src/chatgpt/composer.css").open("a", encoding="utf-8") as css:
                css.write("\n/* queued change */\n")
            dist = tree / "dist"
            dist.write_text("not a directory", encoding="utf-8")
            result = build_at(tree, "--release-dir", str(dist))
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Build failed:", result.stderr)
            self.assertEqual(dist.read_text(encoding="utf-8"), "not a directory")
            self.assertEqual({path: path.read_bytes() for path in (tree / "styles").iterdir()}, canonical)

            dist.unlink()
            dist.mkdir()
            first_export = dist / f"chatgpt-v{CONFIG['themes']['chatgpt']['version']}.user.css"
            second_export = dist / f"gemini-v{CONFIG['themes']['gemini']['version']}.user.css"
            replace = Path.replace

            def replace_with_export_failure(source, target):
                if target == second_export:
                    raise OSError("simulated export replacement failure")
                return replace(source, target)

            with (
                mock.patch.object(_BUILD_MOD, "ROOT", tree),
                mock.patch.object(_BUILD_MOD, "MANIFEST", tree / "themes.toml"),
                mock.patch.object(sys, "argv", ["build.py", "--release-dir", str(dist)]),
                mock.patch.object(Path, "replace", replace_with_export_failure),
                mock.patch("builtins.print"),
            ):
                with self.assertRaisesRegex(OSError, "simulated export replacement failure"):
                    _BUILD_MOD.main()
            self.assertIn(b"/* queued change */", first_export.read_bytes())
            self.assertEqual(set(dist.iterdir()), {first_export})
            self.assertEqual({path: path.read_bytes() for path in (tree / "styles").iterdir()}, canonical)


if __name__ == "__main__":
    unittest.main()
