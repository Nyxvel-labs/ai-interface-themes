# Verification and release audit record

## Nocturne 1.0.8 conversation footer backplates

- The reporter saw the black strip as soon as a new chat became a conversation. Disabling the footer wrapper's native `::before` gradient left the strip visible, and the wrapper's `::after` had no matching background declaration in DevTools.
- Public DOM evidence shows a positioned, bottom-padded `[data-thread-scroll-footer]` and a thread composer form. A separate theme adapter identifies an ordinary solid surface inside the newer timeline footer. These references informed the candidate fix. [DOM example](https://github.com/TimMacy/ReadAloudSpeedster/issues/4) · [Separate footer surface](https://greasyfork.org/sk/scripts/570496-ai-ux-customizer/code)
- The timeline fixture exercises an opaque wrapper, the footer itself, a neighboring backdrop, and a bottom padding layer. With `::before` disabled, changing the wallpaper still leaves the old bundle's footer pixels unchanged. The new bundle exposes the wallpaper, keeps the fade and padding, and leaves the composer and send button painted. It also verifies the timeline and thread form selector paths independently of legacy turn markers.
- **One signed-in acceptance check remains.** Install the PR's Nocturne 1.0.8 build with one active Nocturne entry. Open the same affected conversation and check whether the strip is gone and the input remains usable. If the strip persists, the [read-only collector](../tools/diagnose-nocturne-footer.js) can capture the footer, its padding, and neighboring surface candidates in one Console run. Run `copy($_)` to copy its JSON.

## Nocturne 1.0.7 and installer cleanup

| Scope | Verification |
| --- | --- |
| Static release checks | Rebuilt both installers and passed `tools/build.py --check` and all 15 release tests. The Gemini installer and both shipped wallpapers match the preceding commit byte for byte. Both canonical GitHub Raw URLs respond successfully. |
| Chromium browser fixtures | With the fixture's original `rgb(14, 14, 14)` stop restored, wallpaper changes have no effect on pixels at the bottom of the fade. Disabling only the native gradient reveals the wallpaper. The 1.0.7 fade keeps the gradient and shows the wallpaper. The fixtures also exercise home branding, history scrolling, editor growth and internal scrolling, attachment markup with a long draft, Chat/Work composer rules, utility rail, sidebar layout, and widths of 320, 390, 820 and 1440px. |
| Stylus compatibility checks | The Stylus 2.4.19 worker parses both shipped UserCSS files with their original names, namespaces, and host scopes. The installer source uses the origin URL to offer updates and matches existing UserCSS by name and namespace. The full extension install, update, and migration flows remain pending. |
| Live-site acceptance | **Nocturne 1.0.7 failed live acceptance.** The reporter verified 1.0.7 as the only enabled ChatGPT style and the black strip persisted after reload. The fixture only verifies the assumed footer structure and its gradient. Signed-in DOM and cascade evidence is required to identify the actual paint source. Gemini and full Stylus migration remain unverified for this change. |

### Diagnose the footer on the affected ChatGPT page

1. With the strip visible, use an undocked DevTools window to preserve the layout. Paste the contents of [the read-only footer diagnostic](../tools/diagnose-nocturne-footer.js) into the Console and run them. The default probe is a quarter of the way across and 10 CSS pixels from the bottom. If needed, change `x` and `y` so the point is inside the black strip and beside the composer. Set `referenceY` over the wallpaper just above it.
2. Immediately run `copy($_)` in the DevTools Console to copy the resulting JSON. It contains viewport geometry, selector matches, and computed styles for the footer, its neighbors, and elements near the probe points. It does not read conversation content, URLs, or account data. A hit-test stack can miss layers with `pointer-events: none`, so also check the sampled `before` and `after` styles.
3. In **Elements**, search for `[data-thread-scroll-footer]` and select the visible footer's direct parent. Expand its `::before`. In **Styles**, filter for `--color-surface` and note whether the Nocturne declaration appears, is crossed out, or wins. In **Computed**, expand `background-image` and `background-color` to find the source of the winning declarations. Report those declarations and their file and line numbers. If the selector matched but the winning gradient resolves to black, record the actual value and rule before touching the CSS.
4. For a temporary A/B check, uncheck the winning gradient declaration on that `::before` in **Styles**, note whether the strip disappears, partly changes, or stays the same, then recheck it. If the candidate also has an opaque `background-color`, test that independently. Repeat for any background on the parent's `::after`, the parent itself, or a nearby full-width element with a painted surface. If single toggles only partly change the strip, temporarily disable the implicated layers together once and record the result. Restore the declarations or reload. Leave positioning, visibility, and input controls untouched.

The current tree carries the two runtime wallpapers. The historical checks below include the lossless Gemini original, which remains available from the initial commit. [Artwork and provenance](../assets/README.md)

## Historical integration audit

Historical record for the **integration release** (**Nocturne `1.0.5`** / **Event Horizon `1.0.2`**), 2 December 2026. This document strictly separates executed automated checks, partial real-browser/DevTools observations, and unverified items. No unexecuted check is marked as passed.

## 1. Automated build and static verification (executed locally)

| Check | Status | Evidence and boundary |
| --- | --- | --- |
| Clean build, `--check`, and `--release-dir` export | **Passed locally** | `python tools/build.py` and `python tools/build.py --check` passed on Python 3.10.16 (`themes.toml` independent versions `1.0.5` and `1.0.2`). The release tests covered a clean temporary-tree rebuild, stale-file detection and recovery, preservation of existing styles when a source module was missing, and versioned export. |
| Baseline diff audit (`chatgpt-v1.0.5.user.css`, `gemini-v1.0.2.user.css`) | **Passed locally** | Rebuilt `styles/gemini.user.css` (`985,138` bytes) is **byte-for-byte identical** to baseline `gemini-v1.0.2.user.css`. Rebuilt `styles/chatgpt.user.css` (`1,290,125` bytes) differs from pre-integration `chatgpt-v1.0.5.user.css` (`1,289,924` bytes) **only** by relocating ChatGPT's 8 obsidian-navy `:root` token overrides and 5-line `@media (prefers-reduced-transparency: reduce)` block from `src/shared/foundation.css` into `src/chatgpt/canvas.css` so shared tokens do not leak into Gemini; effective resolved CSS tokens and rules on `chatgpt.com` are identical. |
| Metadata, scope, independent versions, and zero external resources | **Passed locally** | Verified distinct `@name`, independent `@version` (`1.0.5` / `1.0.2`), single exact `https://chatgpt.com/` and `https://gemini.google.com/` scopes, `forced-colors: none` guard, MIT license header, and zero `@import`, `@font-face`, or remote `http(s)://` URLs in CSS rules. |
| CSS syntax parsing & variable resolution | **Passed locally** | Parsed both shipped bundles with `tinycss2 1.3.0` (zero syntax error tokens), verified balanced `{}` / `()` and zero invalid pseudo-element nesting inside `:is()` / `:where()`, and verified every `var(--nx-*)` resolves within its own bundle. |
| Artwork integrity & Pillow decode | **Passed locally** | Verified SHA-256 digests for `assets/nocturne.webp`, `assets/event-horizon.webp`, and `assets/originals/event-horizon.webp`; decoded all three with Pillow 10.2.0 (`3840x2161` and `3840x2160`); verified embedded base64 WebPs match runtime files byte-for-byte with valid `RIFF`/`WEBP` lengths. |
| Palette contrast (opaque pairs) | **Passed locally** | Thirteen opaque foreground/background pairs in `src/shared/foundation.css` meet WCAG AA `>= 4.5:1`. Translucent glass (`rgba(11, 22, 43, 0.45)`, `rgb(8 17 31 / 78%)`) over live 4K artwork still requires visual inspection. |
| Privacy & link scan | **Passed locally** | All local Markdown relative links resolved. Automated repo scan found no personal emails, API tokens, or local user paths. |
| Python syntax check on Playwright runner | **Passed locally** | `python -m py_compile tools/build.py tests/test_release.py tests/browser_smoke.py` succeeded. |

## 2. Real browser & synthetic browser verification status

| Area | Status | Actual evidence / remaining gap |
| --- | --- | --- |
| **ChatGPT Nocturne `v1.0.4` real browser install** | **Partially verified** | Installed in a real desktop browser with Stylus. Top navigation bar (`main[data-app-shell-main-surface="browser"]` `#081322`) and mode-toggle track (`.bg-background-mode-toggle-track` `#122139`) rendered as expected; the active slider stayed native dark gray due to sibling DOM structure. |
| **ChatGPT Nocturne `v1.0.5` real browser install** | **Pending verification** | Replaced the slider rule with `.bg-background-mode-toggle-track + span[aria-hidden="true"]` (`#263B56 !important`) and synchronized modular sources. **Not yet installed and tested end-to-end in a real browser.** |
| **Gemini Event Horizon `v1.0.1` / `v1.0.2` DevTools check** | **Temporary DevTools verified only** | After disabling legacy `V7 FINAL`, Chrome DevTools temporary overrides verified `input-area-v2` transparency, `chat-spark-toggle` blue-violet slider & `[aria-pressed="true"]` switching, `modular-zero-state assistant-messages-primary h1` hiding, `"Segoe UI Light"` display font, and `.input-area-container` `rgba(11, 22, 43, 0.45)` glass fill. |
| **Gemini Event Horizon `v1.0.2` formal Stylus install & lower-right signature** | **Pending verification** | Lower-right `INTELLIGENCE LAB` font rendering, formal Stylus install of `gemini-v1.0.2.user.css`, conversation reading mode, Deep Research reports, and menus have **not** yet been verified after formal installation. |
| **Playwright synthetic fixture suite (`tests/browser_smoke.py`)** | **Pending execution** | Fixtures and assertions were updated for `1.0.5` / `1.0.2`, but Playwright and browser binaries are not installed in this environment. Configured in `.github/workflows/checks.yml` for Chromium and Firefox; no CI run result is claimed here. |
| **Cross-browser, mobile, IME, accessibility & performance** | **Pending verification** | Firefox, 320/390px mobile viewports, 200% zoom, CJK IME composition, screen readers, `forced-colors`, `print`, and 4K scroll performance remain unverified on live signed-in accounts. |

## 3. Known caveats and release risks

1. **Artwork provenance:** The maintainer supplied design records and authorized public inclusion. See [assets/README.md](../assets/README.md) for the known source and remaining limitations.
2. **Upstream DOM coupling:** Both themes depend on current web-app selectors (e.g., `.bg-background-mode-toggle-track + span[aria-hidden="true"]`, `[data-composer-utility-rail]`, `input-area-v2`, `chat-spark-toggle`, `modular-zero-state assistant-messages-primary h1`) that can change in future site deployments.
3. **Platform font availability on Gemini:** `"Segoe UI Light"` is preinstalled on Windows; macOS and Linux fall back to `"Segoe UI"` / system `sans-serif`.
4. **Repository size from lossless original:** `assets/originals/event-horizon.webp` is `6.34 MB` (preserved for archival re-encoding). Keep in mind if publishing to GitHub without Git LFS.
5. **Cosmetic email hiding on Gemini:** Hiding `.account-email` / `.profile-email` / `.user-email` via `visibility: hidden` affects same-document display only and provides no privacy or redaction guarantee.
6. **ChatGPT composer markup:** In a synthetic fixture, a single `form` carrying both `data-type="unified-composer"` and `data-composer-body` lost its glass fill and focus shadow. The live site's use of this markup remains unverified.

## 4. Reproduce the checks

```sh
python tools/build.py --check
python -m unittest discover -s tests -v
```

The privacy check includes project source, configuration (including dotfiles), canonical installers, and any unpacked release exports inside the checkout. It skips Git metadata, local virtual environments, common cache directories, and known binary assets. Matches report the relative file path, line number, and rule category.

The export regression tests cover an invalid destination and a failure while replacing the second export. Both preserve existing canonical styles. A late replacement failure can leave earlier outputs in place because each file is replaced separately.

Optional Playwright fixture run (requires installing Playwright and browser binaries):

```sh
python -m pip install -r tests/requirements.txt
python -m playwright install chromium firefox
python tests/browser_smoke.py --browser chromium
python tests/browser_smoke.py --browser firefox
```

## 5. Manual live-site checklist (for final pre-publish sign-off)

| Done | Theme | Scenario | Expected result |
| --- | --- | --- | --- |
| [ ] | ChatGPT `1.0.5` | Reinstall `chatgpt-v1.0.5.user.css` in Stylus (Chromium & Firefox); toggle modes on home and inside a thread. | Top bar (`#081322`), mode-toggle track (`#122139`), and active slider (`#263B56`) render cleanly with smooth native switching; `[data-composer-utility-rail]` stays obsidian-navy glass. |
| [ ] | ChatGPT `1.0.5` | Work mode & standard chat: type multiline text, CJK IME, attach files, open tools, send/stop, check usage ring. | Compact 3-cell grid yields gracefully on attachments or multiline input; buttons remain reachable; native usage ring data and tooltip match native view. |
| [ ] | Gemini `1.0.2` | Install `gemini-v1.0.2.user.css` in Stylus with legacy `V7 FINAL` disabled. Inspect home screen & lower-right corner. | Native welcome heading hidden without layout jump; `NYXVEL`, `BEYOND THE KNOWN`, and `INTELLIGENCE LAB` all render in `"Segoe UI Light"` (on Windows); `.input-area-container` shows `0.45` translucent glass; `input-area-v2` is transparent. |
| [ ] | Gemini `1.0.2` | Switch between Chat and Tasks in `chat-spark-toggle`. | Blue-violet slider (`rgba(75, 100, 180, 0.65)`) moves cleanly and remains visible under whichever button has `aria-pressed="true"`. |
| [ ] | Gemini `1.0.2` | Open a long conversation, Deep Research report, menus, and dialogs. | The composer wordmark and subtitle disappear in reports and threads. The desktop `INTELLIGENCE LAB` corner signature remains visible and hides on narrow or short viewports and while matching menus or dialogs are open. Verify the readable `17px`/violet hierarchy, opaque panels over the nebula, and working copy/citation/feedback controls. |
| [ ] | Both | Test `320px`/`390px` width, short landscape, 200% zoom, `forced-colors`, `prefers-reduced-motion`, and print preview. | No overflow or clipped controls; native presentation restored on print and forced colors. |

## 6. Public release update (Nocturne 1.0.6 / Event Horizon 1.0.2)

- Maintainer browser checks after the historical integration: Nocturne standalone 1.0.5 home and both mode selections visually verified. Earlier standalone 1.0.1 long draft scrolling and attachment coexistence verified. Full 1.0.6 live-site regression remains pending.
- Event Horizon standalone 1.0.2 formally installed with legacy style disabled; home typography, signature, both mode selections, long draft, attachment, actual send/reply and historical thread reading verified by maintainer. Deep Research, menu and task execution not verified.
- New Nocturne 1.0.6 addresses a synthetic fixture cascade failure by excluding the utility rail from transparency rules, and corrects the Work line-height assertion. No change to Gemini runtime CSS or wallpaper bytes.
- Local Chromium synthetic fixture suite passed for both themes; this is not live-site testing. Firefox and CI remain pending.
- Build consistency, 13 static unit tests and Python syntax checks rerun for this release.
