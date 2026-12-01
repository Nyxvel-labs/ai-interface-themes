#!/usr/bin/env python3
"""Build self-contained Stylus styles from ordinary CSS and local WebP files."""

import argparse
import ast
import base64
import os
import re
import sys
import tempfile
import textwrap
from contextlib import ExitStack
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 fallback for simple themes.toml
    tomllib = None

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "themes.toml"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def load_manifest(path=MANIFEST):
    text = Path(path).read_text(encoding="utf-8")
    if tomllib is not None:
        return tomllib.loads(text)
    data = {}
    section = data
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = data
            for part in line[1:-1].split("."):
                section = section.setdefault(part.strip(), {})
            continue
        key, sep, value = line.partition("=")
        if not sep:
            raise ValueError(f"Invalid manifest line: {raw_line}")
        section[key.strip()] = ast.literal_eval(value.strip())
    return data


def render(project, theme, root=ROOT):
    version = theme["version"]
    if not SEMVER.match(version):
        raise ValueError(f"{theme['name']} has invalid version {version!r}")
    asset = root / theme["wallpaper"]
    data_uri = "data:image/webp;base64," + base64.b64encode(asset.read_bytes()).decode("ascii")
    parts = []
    references = 0
    for name in [*project["shared"], *theme["modules"]]:
        path = root / name
        source = path.read_text(encoding="utf-8").rstrip()
        relative_asset = Path(os.path.relpath(asset, path.parent)).as_posix()
        local_url = f'url("{relative_asset}")'
        references += source.count(local_url)
        source = source.replace(local_url, f'url("{data_uri}")')
        parts.append(f"/* Source: {name} */\n{source}")
    if references != 1:
        raise ValueError(f"{theme['name']} must reference {asset.name} exactly once (got {references})")

    metadata = [
        "/* ==UserStyle==",
        f"@name         {theme['name']}",
        f"@namespace    {project['namespace']}",
        f"@version      {version}",
        f"@description  {theme['description']}",
        f"@author       {project['author']}",
        "==/UserStyle== */",
    ]
    license_text = (root / "LICENSE").read_text(encoding="utf-8").rstrip()
    rules = textwrap.indent("\n\n".join(parts), "    ")
    return "\n".join(metadata) + (
        "\n/* Generated from src/ and assets/.\n"
        "   This license covers the CSS. Wallpaper rights are documented separately in assets/README.md.\n\n"
        f"{license_text}\n*/\n"
        f'@-moz-document url-prefix("https://{theme["host"]}/") {{\n'
        f"  @media screen and (forced-colors: none) {{\n{rules}\n  }}\n}}\n"
    )


def validate_output(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_dir():
        raise IsADirectoryError(f"Output target is a directory: {path}")


def stage_style(path, data, cleanup):
    temp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp_path = Path(temp.name)
    cleanup.callback(temp_path.unlink, missing_ok=True)
    with temp:
        temp.write(data)
    temp_path.chmod(0o644)
    return temp_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify committed styles without writing")
    parser.add_argument(
        "--release-dir",
        type=Path,
        help="also export versioned standalone installers (<slug>-v<version>.user.css) into this directory",
    )
    args = parser.parse_args()
    if args.check and args.release_dir is not None:
        raise ValueError("--check cannot be combined with --release-dir")

    config = load_manifest(MANIFEST)
    # Resolve all packages first. A missing module in one theme should leave
    # the previous release outputs intact.
    outputs = {}
    versioned = {}
    for key, theme in config["themes"].items():
        data = render(config["project"], theme, ROOT).encode("utf-8")
        outputs[ROOT / "styles" / f"{key}.user.css"] = data
        if args.release_dir is not None:
            versioned[args.release_dir / f"{key}-v{theme['version']}.user.css"] = data

    if args.check:
        stale = False
        for path, expected in outputs.items():
            current = path.is_file() and path.read_bytes() == expected
            print(f"{'OK' if current else 'STALE OR MISSING'}  {path.relative_to(ROOT)}")
            stale |= not current
        return int(stale)

    destinations = {**versioned, **outputs}
    for path in destinations:
        validate_output(path)

    # Stage every file before publishing. Finish exports before touching canonical styles.
    with ExitStack() as cleanup:
        staged = {path: stage_style(path, data, cleanup) for path, data in destinations.items()}
        for path in versioned:
            staged[path].replace(path)
            print(f"Exported {path} ({len(versioned[path]):,} bytes)")
        for path in outputs:
            staged[path].replace(path)
            print(f"Built {path.relative_to(ROOT)} ({len(outputs[path]):,} bytes)")

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Build failed: {error}")
