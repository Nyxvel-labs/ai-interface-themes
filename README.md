# AI-Interface-Themes

Two independent Stylus themes by **NYXVEL** with separate versioning, visual palettes, and display typography. **Nocturne** frames ChatGPT with a snow ridge, the Milky Way, serif display type, and an obsidian-navy frosted composer. **Event Horizon** places Gemini inside a blue-violet nebula with `"Segoe UI Light"` display type, a translucent glass composer, and violet reading accents.

| Nocturne · ChatGPT (`v1.0.6`) | Event Horizon · Gemini (`v1.0.2`) |
| --- | --- |
| ![Milky Way above the snow ridge](assets/nocturne.webp) | ![Blue-violet nebula above a planetary horizon](assets/event-horizon.webp) |
| **Into the Unknown** · Serif wordmark (`Bodoni MT` / `Didot` / `Times New Roman`), obsidian-navy frosted composer, compact Work grid, mode-toggle styling, and a cool-blue tint for the native usage ring. | **Beyond the Known** · Light sans display type (`Segoe UI Light` / `Segoe UI`), viewport-anchored nebula sky, translucent `0.45` glass composer, blue-violet spark toggle slider, and a typeset reading surface with violet accents. |
| [styles/chatgpt.user.css](styles/chatgpt.user.css) · `chatgpt.com` | [styles/gemini.user.css](styles/gemini.user.css) · `gemini.google.com` |

Each installable file embeds its own WebP wallpaper directly. Neither theme adds page scripts, external fonts, remote images, or network requests.

## Current versions

| Theme | Host | Version | Canonical installer | Standalone versioned artifact |
| --- | --- | --- | --- | --- |
| **NYXVEL · Nocturne for ChatGPT** | `https://chatgpt.com/` | `1.0.6` | [styles/chatgpt.user.css](styles/chatgpt.user.css) | `chatgpt-v1.0.6.user.css` |
| **NYXVEL · Event Horizon for Gemini** | `https://gemini.google.com/` | `1.0.2` | [styles/gemini.user.css](styles/gemini.user.css) | `gemini-v1.0.2.user.css` |

Versions are managed independently per theme in [themes.toml](themes.toml). See [CHANGELOG.md](CHANGELOG.md) for the complete version history.

## Install

Install either file from `styles/` (or the corresponding versioned release file) with the **Stylus** browser extension. On Chromium browsers, drag the `.user.css` file onto the open Stylus manager page. On Firefox, open the file in a new tab. Confirm the style name and choose **Install style**. Set ChatGPT and Gemini to dark appearance and disable earlier NYXVEL styles (including legacy V7 FINAL) for the same host.

[Installation, updates and rollback](docs/INSTALL.md) · [Version changelog](CHANGELOG.md) · [Stylus installation reference](https://github.com/openstyles/stylus/wiki/Writing-UserCSS#installation)

## Verification status

- **Automated build & static tests:** Passed locally (`tools/build.py --check`, `unittest` release invariants, CSS syntax parsing, WebP decode/SHA-256 checks, and asset integrity checks).
- **Real browser & DevTools checks:**
  - *Nocturne for ChatGPT:* The maintainer verified the standalone `v1.0.5` home layout and mode toggle in Stylus. `v1.0.6` adds a utility-rail cascade fix; live-site regression of this new build is pending.
  - *Event Horizon for Gemini:* The maintainer verified standalone `v1.0.2` in Stylus: home typography, greeting, mode toggle, long editor text, image attachment, sending and receiving a reply, and reading a long conversation. Deep Research and menus remain unverified.
- **Playwright fixture suite:** Chromium synthetic fixtures passed locally; Firefox and live-site cross-browser verification remain pending.

Full evidence, boundaries, and known caveats are documented in [docs/TESTING.md](docs/TESTING.md).

## What the styles change

| Surface | Behavior |
| --- | --- |
| Home | Each site keeps its own wallpaper, display typography, subtitle, and corner signature. Native home greetings are visually hidden without removing layout flow or blocking controls. Corner signatures hide on narrow or very short viewports. |
| ChatGPT composer & Work | Obsidian-navy frosted glass composer (`prefers-reduced-transparency` fallback included), transparent utility bar, styled `[data-composer-utility-rail]`, cleared neutral gray-black thread-bottom backplates, compact 3-cell stacked grid for simple single-block input, and `26px` Work minimum block height. |
| ChatGPT navigation & usage | Midnight sidebar, `#081322` shell base surface, styled mode-toggle track (`#122139`) and sibling active slider (`#263B56`), and cool-blue styling on the identifiable native usage meter without altering quota data. |
| Gemini composer & toggle | Translucent `rgba(11, 22, 43, 0.45)` glass container with ice/violet edge glow, transparent `input-area-v2`, and blue-violet `chat-spark-toggle` slider (`rgba(75, 100, 180, 0.65)`) revealed dynamically across `[aria-pressed="true"]` switches. |
| Gemini reading | Replies and supported reports use `1.0625rem` (`17px` at `16px` root), `1.85` line height, distinct heading colors, code/quote/table styling, citation chips, and a `920px` desktop reading column. |
| Gemini navigation & cleanup | Selected sidebar shortcuts, download/Ultra prompts, named disclaimers, and same-document email fields are hidden. Toggle the style off for the native view. Same-document CSS hiding does not redact account data. |
| Accessibility preferences | Both themes yield to `print` and `forced-colors: active`. `prefers-reduced-motion: reduce` zeros transitions. ChatGPT also respects `prefers-reduced-transparency: reduce`. Wallpapers are static. |

## Maintain and build

Python **3.10+** builds both packages reproducibly from the repository root using only the standard library. Python 3.11+ uses `tomllib`. To retain Python 3.10 compatibility, keep `themes.toml` to simple section headers and single-line assignments with quoted strings or lists of quoted strings. In particular, keep each module list on one line.

```sh
python tools/build.py
python tools/build.py --check
python -m unittest discover -s tests -v
```

To also export standalone versioned installers (`chatgpt-v1.0.6.user.css`, `gemini-v1.0.2.user.css`) into a release folder:

```sh
python tools/build.py --release-dir dist
```

The builder renders, validates destinations, and stages every output before replacing files. Versioned installers are replaced before the canonical files in `styles/`, so an export failure leaves canonical files intact. Each replacement is atomic for its own file. A later replacement failure can leave earlier files replaced, and the build can leave newly created output directories in place.

| Path | Responsibility |
| --- | --- |
| [themes.toml](themes.toml) | Independent theme versions, stable install identities, exact HTTPS hosts, wallpaper paths, and module order |
| [src/shared](src/shared) | Shared dark palette tokens, base typography tokens, selection/scrollbar styles, and reduced-motion rule |
| [src/chatgpt](src/chatgpt) | ChatGPT-specific obsidian-navy glass tokens, canvas, composer, Work grid, mode toggle, and usage meter |
| [src/gemini](src/gemini) | Gemini-specific `"Segoe UI Light"` override, nebula canvas, translucent composer, spark toggle, reading hierarchy, and cleanup |
| [assets](assets) | Runtime WebP artwork, preserved lossless Gemini original, SHA-256 hashes, and rights status |
| [styles](styles) | Committed, self-contained canonical UserCSS packages |
| [tests](tests) | Release invariant unit tests, minimal DOM fixtures, and optional Playwright browser smoke suite |
| [CHANGELOG.md](CHANGELOG.md) | Independent version history for Nocturne and Event Horizon |
| [docs/TESTING.md](docs/TESTING.md) · [docs/REVIEW.md](docs/REVIEW.md) | Honest verification log, live-site checklist, source lineage, and audit brief |

## License and artwork notice

The CSS source, build tooling, tests, and documentation are licensed under the [MIT License](LICENSE).

**Artwork:** Custom AI-assisted artwork, retained from the original themes. See [assets/README.md](assets/README.md) for provenance, scope of permission and limitations.

ChatGPT and Gemini are trademarks of their respective owners; these are independent community themes.
