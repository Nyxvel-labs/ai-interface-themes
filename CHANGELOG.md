# Changelog

Each theme in **AI-Interface-Themes** manages its own semantic version independently in [themes.toml](themes.toml). Version bumps apply only to the modified theme.

---

## Nocturne for ChatGPT (`chatgpt.com`)

### 1.0.8 — 2026-12-03
- Clear solid background colors from the conversation footer wrapper, footer, and decorative backplates. Recognize the timeline and thread composer hooks while retaining the existing fade, bottom padding, and composer layout. The newer-layout browser fixture passes. Signed-in verification is pending.

### 1.0.7 — 2026-12-03
- Tinted the native fade on the wrapper immediately above `[data-thread-scroll-footer]` in conversations with translucent navy. Wallpaper visibility through the fade improved in the fixture. The strip persisted in signed-in ChatGPT, and its paint source is under investigation.

### 1.0.6 — 2026-12-02
- Excluded the utility rail from transparent composer resets to preserve its navy fill.
- Corrected the Work editor fixture line-height expectation (26px); updated verification and artwork provenance records.

### 1.0.5 — 2026-12-02
- Fixed the active slider selector for the mode toggle to use the adjacent sibling `.bg-background-mode-toggle-track + span[aria-hidden="true"]` (`#263B56 !important`), replacing the mismatched descendant/empty-element selector from `1.0.4`.
- Synchronized all `1.0.1`–`1.0.5` changes into `src/chatgpt/` modules during final release integration. ChatGPT's obsidian-navy glass token overrides (`--nx-edge`, `--nx-focus`, `--nx-focus-fill`, `--nx-glass*`) and `@media (prefers-reduced-transparency: reduce)` block are scoped to `src/chatgpt/canvas.css` so `src/shared/foundation.css` does not overwrite Gemini's palette.

### 1.0.4 — 2026-12-02
- Added base shell background `#081322 !important` on `main[data-app-shell-main-surface="browser"]` so the top navigation region matches the night canvas.
- Styled `.bg-background-mode-toggle-track` (`#122139 !important`) and added an initial mode-toggle active slider rule.
- Verified in a real browser install that top navigation and mode-toggle track colors took effect, while the active slider remained native dark gray (resolved in `1.0.5`).

### 1.0.3 — 2026-12-02
- Styled `[data-composer-utility-rail]` with `rgba(8, 17, 31, 0.78) !important` to eliminate the native gray-black utility rail bar.

### 1.0.2 — 2026-12-01
- Tuned obsidian-navy frosted glass composer tokens (`--nx-glass`, `--nx-glass-focused`, `--nx-glass-border`, `--nx-glass-border-focused`, `--nx-glass-highlight`) and added a `prefers-reduced-transparency: reduce` fallback.
- Cleared neutral gray-black backplates and bottom-fade pseudo-elements on `#thread-bottom-container`, `#thread-bottom`, composer wrappers, and non-interactive toolbar/footer containers while preserving buttons, popups, and attachments.
- Switched composer/utility-bar button hover and focus cues to clean edge outlines (`outline`) so native send/stop/voice/disabled button contrasts remain intact.
- Refined left sidebar fill and hairline border (`rgb(7 17 31 / 88%)`).

### 1.0.1 — 2026-12-01
- Extended home greeting child reset to include `div` and `p` descendants.
- Added `pointer-events: none !important` across `[data-home-below-composer]` and its descendants.
- Gated conversation backplate transparency behind `:has(#thread, [data-message-author-role], [data-testid^="conversation-turn-"])`.
- Hardened the 3-cell compact stacked composer grid guards (ignoring `[hidden]` placeholders, yielding on extra visible rows, attachments, or multiline blocks) and narrowed Work minimum height (`min-block-size: max(26px, 1.5em)`) to the editor element.

### 1.0.0 — 2026-12-01
- Initial modular UserCSS release for `https://chatgpt.com/`.

---

## Event Horizon for Gemini (`gemini.google.com`)

### 1.0.2 — 2026-12-02
- Overrode Gemini-specific `--nx-display-font` to `"Segoe UI Light", "Segoe UI", sans-serif` in `src/gemini/canvas.css`, applying uniformly to `NYXVEL`, `BEYOND THE KNOWN`, and `INTELLIGENCE LAB` without changing `src/shared/foundation.css` or ChatGPT's serif typography.
- Adjusted `.input-area-container` background to `rgba(11, 22, 43, 0.45) !important` to restore translucent glass over the nebula backdrop.
- Added a home-only rule hiding `modular-zero-state assistant-messages-primary h1` via `visibility: hidden !important` (preserving layout spacing and excluding interactive elements).

### 1.0.1 — 2026-12-02
- Added `input-area-v2 { background-color: transparent !important; }` to clear the inner composer host fill.
- Styled `chat-spark-toggle .gem-segmented-button-row-slider` with blue-violet `rgba(75, 100, 180, 0.65) !important` and made `chat-spark-toggle button.gem-segmented-button-action[aria-pressed="true"]` transparent so the slider shows dynamically across mode switches.

### 1.0.0 — 2026-12-01
- Initial modular UserCSS release for `https://gemini.google.com/`.

---

## Installer and artwork cleanup — 2026-12-03
- Documented one stable GitHub installer URL per theme and how to migrate or remove older Stylus entries. Theme names and namespaces remain stable.
- Removed the unused lossless Gemini original from the current tree and pinned its provenance to Git history. Both shipped wallpapers and the Event Horizon `1.0.2` installer are byte-identical to the preceding revision.

## Project & Tooling Integration — 2026-12-02
- Moved version configuration from `[project]` to per-theme `version` keys under `[themes.chatgpt]` (`1.0.5`) and `[themes.gemini]` (`1.0.2`) in `themes.toml`.
- Updated `tools/build.py` to build per-theme `@version` headers, support optional `--release-dir` versioned exports, and keep clean compatibility across Python 3.10+ (`tomllib` on 3.11+ with a stdlib fallback).
- Updated release unit tests, DOM fixtures, Playwright smoke tests, README, installation guide, review brief, and verification checklist.
