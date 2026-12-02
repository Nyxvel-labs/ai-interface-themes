# AI-Interface-Themes

Two independent Stylus themes by **NYXVEL** with separate versioning, visual palettes, and display typography. **Nocturne** frames ChatGPT with a snow ridge, the Milky Way, serif display type, and an obsidian-navy frosted composer. **Event Horizon** places Gemini inside a blue-violet nebula with `"Segoe UI Light"` display type, a translucent glass composer, and violet reading accents.

| Nocturne · ChatGPT | Event Horizon · Gemini |
| --- | --- |
| ![Milky Way above the snow ridge](assets/nocturne.webp) | ![Blue-violet nebula above a planetary horizon](assets/event-horizon.webp) |
| **Into the Unknown** · Serif wordmark (`Bodoni MT` / `Didot` / `Times New Roman`), obsidian-navy frosted composer, compact Work grid, mode-toggle styling, and a cool-blue tint for the native usage ring. | **Beyond the Known** · Light sans display type (`Segoe UI Light` / `Segoe UI`), viewport-anchored nebula sky, translucent `0.45` glass composer, blue-violet spark toggle slider, and a typeset reading surface with violet accents. |

Each installable file embeds its own WebP wallpaper directly. Neither theme adds page scripts, external fonts, remote images, or network requests.

## Install

| Theme | Host | Version | Stylus installer |
| --- | --- | --- | --- |
| **NYXVEL · Nocturne for ChatGPT** | `chatgpt.com` | `1.0.7` | [Install Nocturne](https://raw.githubusercontent.com/Nyxvel-labs/ai-interface-themes/main/styles/chatgpt.user.css) |
| **NYXVEL · Event Horizon for Gemini** | `gemini.google.com` | `1.0.2` | [Install Event Horizon](https://raw.githubusercontent.com/Nyxvel-labs/ai-interface-themes/main/styles/gemini.user.css) |

Install **Stylus**, open the link for your site, and choose **Install style** or **Reinstall**. Keep the update URL selected in Stylus and set the site to dark appearance. Installers on `main` retain the same URLs, names, and namespaces between versions.

### Migrate older Stylus entries

If your existing entry already updates from the installer URL above, check for updates in Stylus. For an entry installed from a local file or a versioned URL, open the link above and choose **Reinstall** when Stylus recognizes it. In the Stylus manager, disable earlier or manually pasted copies for that site, including legacy V7 FINAL. Refresh the site with one enabled NYXVEL theme for that host, then remove the disabled copies if you no longer need them.

[Installation, updates and rollback](docs/INSTALL.md) · [Version changelog](CHANGELOG.md)

## Verification status

- **Static checks:** Release tests cover generated installers, host scopes, local documentation links, and wallpaper integrity.
- **Browser fixtures:** The ChatGPT fixture exercises the footer fade over the wallpaper, history scrolling, sidebar layout, and drafts with attachments. The Gemini fixture covers wallpaper paint, mode toggles, and reading layout.
- **Live sites:** Nocturne `1.0.7` failed live acceptance because the footer strip persisted. The maintainer previously verified Event Horizon `1.0.2` in Stylus, including image attachments, sending and receiving a reply, and reading a long conversation.

Full evidence, boundaries, and known caveats are documented in [docs/TESTING.md](docs/TESTING.md).

## What the styles change

| Surface | Behavior |
| --- | --- |
| Home | Each site keeps its own wallpaper, display typography, subtitle, and corner signature. Native home greetings are visually hidden without removing layout flow or blocking controls. Corner signatures hide on narrow or very short viewports. |
| ChatGPT composer & Work | Obsidian-navy frosted glass composer (`prefers-reduced-transparency` fallback included), transparent utility bar, styled `[data-composer-utility-rail]`, translucent navy conversation footer fade, compact 3-cell stacked grid for simple single-block input, and `26px` Work minimum block height. |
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

To export versioned snapshots for offline use or rollback:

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
| [assets](assets) | Runtime WebP artwork, SHA-256 hashes, and provenance |
| [styles](styles) | Committed, self-contained canonical UserCSS packages |
| [tests](tests) | Release invariant unit tests, minimal DOM fixtures, and optional Playwright browser smoke suite |
| [CHANGELOG.md](CHANGELOG.md) | Independent version history for Nocturne and Event Horizon |
| [docs/TESTING.md](docs/TESTING.md) · [docs/REVIEW.md](docs/REVIEW.md) | Honest verification log, live-site checklist, source lineage, and audit brief |

## License and artwork notice

The CSS source, build tooling, tests, and documentation are licensed under the [MIT License](LICENSE).

**Artwork:** Custom AI-assisted artwork, retained from the original themes. See [assets/README.md](assets/README.md) for provenance, scope of permission and limitations.

ChatGPT and Gemini are trademarks of their respective owners; these are independent community themes.
