# Install, update or remove a theme

Use a desktop browser with the **Stylus** extension. The styles target modern Chromium browsers and Firefox with native CSS nesting and `:has()` relational selectors. Set the signed-in ChatGPT and Gemini web apps to **dark appearance** so native icons and text match the dark surfaces. Current verification coverage is tracked in [docs/TESTING.md](TESTING.md).

## Current release files

| Theme | Version | Canonical path in archive | Standalone versioned filename |
| --- | --- | --- | --- |
| **NYXVEL · Nocturne for ChatGPT** | `1.0.6` | [styles/chatgpt.user.css](../styles/chatgpt.user.css) | `chatgpt-v1.0.6.user.css` |
| **NYXVEL · Event Horizon for Gemini** | `1.0.2` | [styles/gemini.user.css](../styles/gemini.user.css) | `gemini-v1.0.2.user.css` |

Both the canonical `styles/*.user.css` files and the standalone versioned files contain identical bytes for their respective versions.

## Install locally from a release archive or standalone file

1. Extract the release archive (or use the standalone `chatgpt-v1.0.6.user.css` / `gemini-v1.0.2.user.css` files directly). You can install either theme or both.
2. Install **Stylus** from the official browser-store links maintained by its authors, then open the Stylus manager. [Official Stylus releases](https://github.com/openstyles/stylus#releases)
3. Open the `.user.css` file in Stylus:

   | Browser | Local installation method |
   | --- | --- |
   | Chrome, Edge, and other Chromium browsers | Drag the `.user.css` file from your file manager onto the open **Stylus manager page**. This works without enabling local file URL permissions. |
   | Firefox | Open the `.user.css` file with **Ctrl+O** (Windows/Linux) or **Cmd+O** (macOS), or drop it onto the tab strip. Stylus opens its installer tab automatically. |

4. Confirm the style name (**NYXVEL · Nocturne for ChatGPT** `1.0.6` or **NYXVEL · Event Horizon for Gemini** `1.0.2`) and click **Install style** (or **Reinstall** when upgrading).
5. In Stylus, **disable any older Nocturne or Event Horizon style** (such as earlier Nocturne `1.0.x` builds or Gemini `V7 FINAL`) for the same host to avoid cascade conflicts.
6. Open `https://chatgpt.com/` or `https://gemini.google.com/` in dark appearance and refresh.

[Stylus local installation guide](https://github.com/openstyles/stylus/wiki/Writing-UserCSS#installing-local-files)

## Install from a GitHub repository (if published later)

Open `styles/chatgpt.user.css` or `styles/gemini.user.css` and click **Raw**. Stylus detects raw URLs ending in `.user.css`. Because canonical filenames in `styles/` stay stable while `@version` increments independently per theme, Stylus recognizes upgrades cleanly without duplicating entries. This project does not hardcode an `@updateURL`. [Stylus hosting guide](https://github.com/openstyles/stylus/wiki/Writing-UserCSS#hosting-a-usercss)

## Independent upgrade and rollback

- Nocturne (`1.0.6`) and Event Horizon (`1.0.2`) use separate `@name` metadata and separate host scopes (`chatgpt.com` vs `gemini.google.com`). Updating, disabling, or deleting one never affects the other.
- To upgrade locally, drag or open the newer `.user.css` file in Stylus and choose **Reinstall**. Keep the previous versioned `.user.css` file if you want quick offline rollback.
- To revert to an older manually pasted style, disable the UserCSS entry and re-enable the older style in Stylus, then refresh the tab.
- To remove a theme completely, delete its entry in Stylus and refresh the site. [Stylus reinstallation guide](https://github.com/openstyles/stylus/wiki/Writing-UserCSS#reinstallation)

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Both a native greeting and `NYXVEL` appear | Verify legacy styles (e.g., Gemini V7 FINAL) are disabled. On Gemini, check whether the greeting still lives under `modular-zero-state assistant-messages-primary h1` or `zero-state h1`. |
| No Stylus installer opens | Confirm the file ends with `.user.css` and is extracted from the `.zip`. On Chromium, drop it onto the Stylus manager page rather than a regular tab. |
| ChatGPT mode-toggle slider or utility rail shows native gray | Confirm **NYXVEL · Nocturne for ChatGPT** is at `1.0.6`. Check DevTools to see if `.bg-background-mode-toggle-track + span[aria-hidden="true"]` or `[data-composer-utility-rail]` changed in an upstream ChatGPT update. |
| Gemini spark toggle slider is hidden behind the active button | Confirm **NYXVEL · Event Horizon for Gemini** is at `1.0.2` and verify whether the active button still carries `aria-pressed="true"` inside `chat-spark-toggle`. |
| Gemini display font differs on macOS/Linux | Event Horizon `1.0.2` uses `"Segoe UI Light", "Segoe UI", sans-serif`. Systems without `Segoe UI Light` fall back to the system `sans-serif`. |
| Gemini's controls are styled but the nebula sky is missing | Confirm OS high-contrast / `forced-colors` is off. A new opaque container or strict site CSP blocking `data:image/webp` can cover or block the backdrop. |
| A Gemini shortcut, disclaimer, or email field is missing | Cleanup selectors intentionally hide specific named elements. Toggle Event Horizon off to restore native elements. Same-document email hiding is cosmetic only and does not redact data. |
