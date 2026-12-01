# Release audit & independent review brief

This historical integration audit records the source lineage and architectural boundaries for **AI-Interface-Themes** (**Nocturne for ChatGPT `1.0.5`** and **Event Horizon for Gemini `1.0.2`**). Static builds cannot substitute for live signed-in browser checks.

## Source lineage

| Reference artifact | Identifying content | SHA-256 |
| --- | --- | --- |
| `Chatgpt-current.txt` (original) | Nocturne 2.2 header, Work patches, Nocturne 3.0 finishing rules, transparent utility bar reset | `b4d1a8b5315f294951d3f5f3f3c54d6cb4630835d76514ea0c88111dae8ab2b2` |
| `Gemini-current.txt` (original) | Event Horizon V6.1 header with earlier layers and V7 FINAL block | `580de8f7792cc72fea351b9578ef3190c5f275717e9b5016ec310f5d14b103bd` |
| `chatgpt-v1.0.5.user.css` (pre-integration baseline) | Nocturne `1.0.5` with obsidian-navy glass, `#081322` shell base, `[data-composer-utility-rail]`, and sibling mode-toggle slider `.bg-background-mode-toggle-track + span[aria-hidden="true"]` | `51b2e63d8fa4bc6903dd891830dfa2e15ba99d5bf34080d142d3c8e45bd72aa3` |
| `gemini-v1.0.2.user.css` (pre-integration baseline) | Event Horizon `1.0.2` with `input-area-v2` transparency, `chat-spark-toggle` slider/active rule, `rgba(11, 22, 43, 0.45)` composer glass, `"Segoe UI Light"` display font, and `modular-zero-state` greeting hiding | `e1165e752b67d928c130f771f05700e78f77532e62093368ea287a2ef48e9fce` |

## Architectural boundaries across the two themes

| Area | Nocturne for ChatGPT (`1.0.5`) | Event Horizon for Gemini (`1.0.2`) |
| --- | --- | --- |
| Independent version | `themes.chatgpt.version = "1.0.5"` | `themes.gemini.version = "1.0.2"` |
| Display typography | Shared serif (`"Bodoni MT", Didot, "Times New Roman", serif`) from `src/shared/foundation.css` | Gemini-only override `"Segoe UI Light", "Segoe UI", sans-serif` in `src/gemini/canvas.css` |
| Surface & glass tokens | Obsidian-navy glass overrides (`--nx-edge`, `--nx-focus`, `--nx-focus-fill`, `--nx-glass*`) and reduced-transparency fallback isolated in `src/chatgpt/canvas.css` | Shared blue-ice focus/edge tokens from `src/shared/foundation.css` (`#b7d5ff` focus) + translucent `rgba(11, 22, 43, 0.45)` composer in `src/gemini/composer.css` |
| Wallpaper | `assets/nocturne.webp` (`3840x2161`, `954,212` bytes, exact original) | `assets/event-horizon.webp` (`3840x2160`, `726,434` bytes, quality-92 derivative of `assets/originals/event-horizon.webp`) |
| Controls & toggles | `[data-composer-utility-rail]`, `.bg-background-mode-toggle-track`, `.bg-background-mode-toggle-track + span[aria-hidden="true"]`, native usage ring tint | `input-area-v2`, `chat-spark-toggle .gem-segmented-button-row-slider`, `chat-spark-toggle button.gem-segmented-button-action[aria-pressed="true"]` |
| Home greeting suppression | Innermost welcome/heading text collapse (`font-size: 0`) + hidden `[data-home-below-composer]` subtree | Opacity-0 legacy selectors + `visibility: hidden` on `modular-zero-state assistant-messages-primary h1` (excluding interactive controls) |

## Verification & release readiness pointers

- Run `python tools/build.py --check` and `python -m unittest discover -s tests -v`.
- Review honest test status and unverified live-site items in [TESTING.md](TESTING.md).
- Review artwork provenance and redistribution scope in [assets/README.md](../assets/README.md) for the current public release.
