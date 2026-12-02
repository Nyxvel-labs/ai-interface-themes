# Install, update or remove a theme

Use a desktop browser with the **Stylus** extension. The styles target modern Chromium browsers and Firefox with native CSS nesting and `:has()` relational selectors. Set the signed-in ChatGPT and Gemini web apps to **dark appearance** so native icons and text match the dark surfaces. Current verification coverage is tracked in [docs/TESTING.md](TESTING.md).

## Install from GitHub

| Theme | Host | Stylus installer |
| --- | --- | --- |
| **NYXVEL · Nocturne for ChatGPT** | `chatgpt.com` | [Install Nocturne](https://raw.githubusercontent.com/Nyxvel-labs/ai-interface-themes/main/styles/chatgpt.user.css) |
| **NYXVEL · Event Horizon for Gemini** | `gemini.google.com` | [Install Event Horizon](https://raw.githubusercontent.com/Nyxvel-labs/ai-interface-themes/main/styles/gemini.user.css) |

1. Install **Stylus** using its official browser-store links. [Stylus downloads](https://github.com/openstyles/stylus#releases)
2. Open the installer link above. In the Stylus installer, check the theme name and leave the update URL selected. Choose **Install style**, or confirm **Reinstall** for an existing copy.
3. Open the matching site, set dark appearance, and refresh.

## Updates and migration

- If Stylus already shows the installer URL above as the update URL, use **Check for update** in the Stylus manager. Each theme has its own version and updates independently.
- If the entry came from a local file, a versioned URL, or an old update location, reopen the GitHub installer above and confirm the update URL. Stylus recognizes the same UserCSS `@name` and `@namespace` and offers to reinstall in place. [Stylus reinstallation guide](https://github.com/openstyles/stylus/wiki/Writing-UserCSS#reinstallation)
- A manually pasted style or an older style with a different name or namespace can remain as a separate entry. In the Stylus manager, disable earlier copies for that host, including legacy V7 FINAL. Refresh with only the current entry enabled. Once it works, remove the disabled copies you no longer need.

## Offline install and rollback

- For offline installation, save the linked `.user.css` file. Drag it onto the Stylus manager in Chromium, or open it in Firefox. Reopen the GitHub installer when you want to subscribe to updates from `main`. [Stylus local installation guide](https://github.com/openstyles/stylus/wiki/Writing-UserCSS#installing-local-files)
- For rollback, retrieve the canonical file at the desired version's commit from Git history, or use a saved offline snapshot. Open it in Stylus and confirm the downgrade, then turn off updates for that entry in its Stylus settings while you use it. To return to the latest version, reinstall from the GitHub link above and re-enable updates.
- To remove either theme, delete its entry in the Stylus manager and refresh the site.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Both a native greeting and `NYXVEL` appear | Verify legacy styles (e.g., Gemini V7 FINAL) are disabled. On Gemini, check whether the greeting still lives under `modular-zero-state assistant-messages-primary h1` or `zero-state h1`. |
| No Stylus installer opens | Enable opening UserCSS installers from URLs in Stylus options. For a saved file on Chromium, drop it onto the Stylus manager page. |
| A black strip appears around the ChatGPT conversation composer | Check that Nocturne is at `1.0.8` or newer and that only one Nocturne entry is enabled. Refresh the conversation. [Footer verification](TESTING.md#nocturne-108-conversation-footer-backplates) |
| ChatGPT mode-toggle slider or utility rail shows native gray | Confirm Nocturne is at `1.0.7` or newer. Check DevTools to see if `.bg-background-mode-toggle-track + span[aria-hidden="true"]` or `[data-composer-utility-rail]` changed in an upstream ChatGPT update. |
| Gemini spark toggle slider is hidden behind the active button | Confirm **NYXVEL · Event Horizon for Gemini** is at `1.0.2` and verify whether the active button still carries `aria-pressed="true"` inside `chat-spark-toggle`. |
| Gemini display font differs on macOS/Linux | Event Horizon `1.0.2` uses `"Segoe UI Light", "Segoe UI", sans-serif`. Systems without `Segoe UI Light` fall back to the system `sans-serif`. |
| Gemini's controls are styled but the nebula sky is missing | Confirm OS high-contrast / `forced-colors` is off. A new opaque container or strict site CSP blocking `data:image/webp` can cover or block the backdrop. |
| A Gemini shortcut, disclaimer, or email field is missing | Cleanup selectors intentionally hide specific named elements. Toggle Event Horizon off to restore native elements. Same-document email hiding is cosmetic only and does not redact data. |
