#!/usr/bin/env python3
"""Exercise the shipped CSS in synthetic DOMs. No account, server or network."""

import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CASES = {"chatgpt": "chatgpt.com", "gemini": "gemini.google.com"}


def load_fixture(page, slug):
    page.set_content((ROOT / "tests/fixtures" / f"{slug}.html").read_text(encoding="utf-8"))
    # Stylus consumes the site wrapper. Exercise its exact contents, including @media.
    package = (ROOT / "styles" / f"{slug}.user.css").read_text(encoding="utf-8")
    marker = f'@-moz-document url-prefix("https://{CASES[slug]}/") {{'
    before, found, inner = package.partition(marker)
    assert found and "==/UserStyle== */" in before and inner.rstrip().endswith("}")
    page.add_style_tag(content=inner.rstrip()[:-1])


def computed(page, selector, prop, pseudo=None):
    return page.locator(selector).evaluate(
        "(el, args) => getComputedStyle(el, args[1]).getPropertyValue(args[0])",
        [prop, pseudo],
    )


def has_wallpaper(page, selector, pseudo=None):
    return page.locator(selector).evaluate(
        "(el, pseudo) => getComputedStyle(el, pseudo).backgroundImage.includes('data:image/webp;base64,')",
        pseudo,
    )


def assert_mobile_width(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def chatgpt(page):
    home = '[role="main"].home-main-content'
    assert has_wallpaper(page, home) and not has_wallpaper(page, "main")
    assert computed(page, 'main[data-app-shell-main-surface="browser"]', "background-color") == "rgb(8, 19, 34)"
    assert computed(page, ".bg-background-mode-toggle-track", "background-color") == "rgb(18, 33, 57)"
    assert computed(page, "#mode-slider", "background-color") == "rgb(38, 59, 86)"
    assert computed(page, "[data-composer-utility-rail]", "background-color") == "rgba(8, 17, 31, 0.78)"
    assert "NYXVEL" in computed(page, "#greeting", "content", "::before")
    assert "INTO THE UNKNOWN" in computed(page, "#greeting", "content", "::after")
    assert "NYXVEL" not in computed(page, '[data-testid="welcome-message"]', "content", "::before")
    expect(page.locator("[data-home-below-composer]")).to_be_hidden()
    # Keep headings editable if the host inserts a pasted heading into the editor.
    page.locator("#prompt-textarea").evaluate("el => el.insertAdjacentHTML('beforeend', '<h1>Draft</h1>')")
    assert "NYXVEL" not in computed(page, "#prompt-textarea h1", "content", "::before")
    page.locator("#prompt-textarea h1").evaluate("el => el.remove()")
    page.locator("#prompt-textarea").click()
    expect(page.locator("#prompt-textarea")).to_be_focused()
    assert computed(page, "#prompt-textarea p", "font-size") == "16px"
    assert computed(page, "#prompt-textarea p", "line-height") == "26px"
    assert computed(page, "#prompt-textarea", "min-height") == "26px"

    row = page.locator("[data-composer-rows]")
    for selector, column in [("[data-composer-leading-controls]", "1"), ("#editor-cell", "2"),
                             ("[data-composer-trailing-controls]", "3")]:
        assert computed(page, selector, "grid-row-start") == "1"
        assert computed(page, selector, "grid-column-start") == column
    # Four children indicate a different layout. Both the grid and its items must yield.
    row.evaluate("el => el.append(document.createElement('footer'))")
    assert computed(page, "#editor-cell", "grid-column-start") == "auto"
    row.locator("footer").evaluate("el => el.remove()")
    # Some Work layouts expose a recognizable editor but omit the input hook.
    page.locator("[data-composer-input]").evaluate("el => el.removeAttribute('data-composer-input')")
    assert computed(page, "#editor-cell", "grid-column-start") == "2"
    page.locator('[aria-label="使用 ChatGPT Work"]').evaluate("el => el.setAttribute('aria-label','Voice')")
    assert computed(page, "#prompt-textarea p", "line-height") == "24px"
    assert computed(page, "#prompt-textarea", "min-height") in ("0px", "auto")
    page.locator("#prompt-textarea").fill("First line")
    page.keyboard.press("End")
    for text in ("Second line", "Third line"):
        page.keyboard.press("Enter")
        page.keyboard.insert_text(text)
    height = page.locator("#prompt-textarea").bounding_box()["height"]
    assert height >= 60
    assert computed(page, "#ring", "stroke") == "rgb(139, 202, 255)"
    assert page.locator("#ring").get_attribute("stroke-dasharray") == "13 42"
    assert computed(page, "[data-responsive-home-utility-bar]", "box-shadow") == "none"

    page.locator(home).evaluate("el => el.classList.remove('home-main-content')")
    assert has_wallpaper(page, "main")
    page.locator('section[role="main"]').evaluate("el => el.classList.add('home-main-content')")
    page.set_viewport_size({"width": 320, "height": 568})
    assert_mobile_width(page)
    assert computed(page, home, "display", "::after") == "none"
    expect(page.get_by_role("button", name="Attach a file")).to_be_visible()

    page.locator("main").evaluate(
        """el => {
          const thread = document.querySelector('#thread-template').content.cloneNode(true);
          thread.querySelector('[data-thread-scroll-footer]').append(el.querySelector('[data-composer-body]'));
          el.replaceChildren(thread);
        }"""
    )
    assert has_wallpaper(page, "main")
    assert page.locator("main").evaluate("el => getComputedStyle(el).backgroundImage.startsWith('linear-gradient')")
    assert "NYXVEL" not in computed(page, "#thread h1", "content", "::before")
    assert computed(page, "#ordinary-path", "stroke") != "rgb(139, 202, 255)"
    chatgpt_thread_footer(page)
    page.locator("main").evaluate("el => el.replaceChildren(el.querySelector('#footer-backdrop'))")
    assert has_wallpaper(page, "main"), "The active-page fallback should survive while the thread is absent"
    assert "rgb(14, 14, 14)" in computed(page, "#footer-backdrop", "background-image", "::before")
    # A non-active, unidentified shell keeps its host treatment.
    page.locator("#layout").evaluate("el => el.removeAttribute('data-app-shell-active-page')")
    assert not has_wallpaper(page, "main")
    chatgpt_timeline_footer(page)


def chatgpt_thread_footer(page):
    page.set_viewport_size({"width": 1440, "height": 900})
    footer = "#footer-backdrop"
    composer = "[data-composer-body]"
    editor = page.locator("#prompt-textarea")
    editor.fill("Short draft")
    editor.blur()

    # Re-enable the host stop as an A/B control. At the foot of the fade, a
    # wallpaper change must be invisible until the opaque gradient is removed.
    box = page.locator(footer).bounding_box()
    sample = {"x": box["x"] + 24, "y": box["y"] + box["height"] - 20, "width": 16, "height": 10}

    def patch():
        return page.screenshot(clip=sample, animations="disabled", caret="hide")

    def wallpaper(visible):
        page.locator("html").evaluate(
            "(el, on) => on ? el.style.removeProperty('--nx-wallpaper') : el.style.setProperty('--nx-wallpaper','none')",
            visible,
        )

    page.evaluate(r"""async () => {
      const url = getComputedStyle(document.querySelector('main')).backgroundImage.match(/url\(["']?(.*?)["']?\)/)[1];
      const image = new Image(); image.src = url; await image.decode();
    }""")
    native_stop = page.add_style_tag(content=(
        f"@layer fixture-controls {{ {footer}::before {{ --color-surface: inherit !important; }} }}"
    ))
    assert "rgb(14, 14, 14)" in computed(page, footer, "background-image", "::before")
    opaque = patch()
    wallpaper(False)
    assert opaque == patch(), "The native stop should hide the wallpaper at the foot of the fade"
    wallpaper(True)
    no_gradient = page.add_style_tag(content=f"{footer}::before {{ background-image: none !important; }}")
    assert opaque != patch(), "Disabling only the native gradient should reveal the wallpaper"
    no_gradient.evaluate("el => el.remove()")
    native_stop.evaluate("el => el.remove()")

    assert computed(page, footer, "--color-surface").strip() == "rgb(14 14 14)"
    assert "color-mix(in srgb, #081322 55%, transparent)" in computed(page, footer, "--color-surface", "::before")
    assert computed(page, footer, "background-image", "::before").startswith("linear-gradient(")
    assert computed(page, footer, "pointer-events", "::before") == "none"
    assert computed(page, "#thread", "background-color") == "rgba(0, 0, 0, 0)"
    themed_fade = patch()
    assert opaque != themed_fade
    wallpaper(False)
    assert themed_fade != patch(), "The themed fade should let the wallpaper reach the foot of the thread"
    wallpaper(True)

    expect(page.locator(composer)).to_have_count(1)
    expect(page.locator(composer)).to_have_css("background-color", "rgba(8, 17, 31, 0.78)")
    expect(page.locator("[data-composer-utility-rail]")).to_have_css("background-color", "rgba(8, 17, 31, 0.78)")
    expect(page.locator("aside")).to_be_visible()
    page.locator("#layout").evaluate("el => el.setAttribute('data-sidebar-collapsed', '')")
    expect(page.locator("aside")).to_be_hidden()
    assert page.locator(footer).bounding_box()["width"] > box["width"]
    page.locator("#layout").evaluate("el => el.removeAttribute('data-sidebar-collapsed')")
    expect(page.locator("aside")).to_be_visible()

    history = page.locator("#history")
    history.locator("article").evaluate("el => el.insertAdjacentHTML('beforeend', '<p>Earlier message</p>'.repeat(30))")
    height = editor.bounding_box()["height"]
    for width in (1440, 820, 390, 320):
        page.set_viewport_size({"width": width, "height": 720})
        editor.fill("First line")
        for _ in range(12):
            editor.press("End")
            editor.press("Enter")
            page.keyboard.insert_text("A line in a long draft")
        assert editor.bounding_box()["height"] > height
        assert editor.evaluate("el => el.scrollHeight > el.clientHeight")
        editor.evaluate("el => { el.scrollTop = el.scrollHeight; }")
        assert editor.evaluate("el => el.scrollTop > 0")
        history.evaluate("el => { el.scrollTop = el.scrollHeight; }")
        assert history.evaluate("el => el.scrollTop > 0")
        assert history.bounding_box()["y"] + history.bounding_box()["height"] <= page.locator(footer).bounding_box()["y"]
        assert_mobile_width(page)

    # Simulate the host inserting an image attachment alongside the draft.
    page.locator("[data-composer-rows]").evaluate("""el => el.insertAdjacentHTML('afterbegin',
      '<figure data-composer-attachments><img width="36" height="36" alt="Attached image" '
      + 'src="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 36 36%27%3E'
      + '%3Crect width=%2736%27 height=%2736%27 fill=%27navy%27/%3E%3C/svg%3E"></figure>')""")
    expect(page.get_by_role("img", name="Attached image")).to_be_visible()
    expect(editor).to_contain_text("A line in a long draft")
    assert computed(page, "#editor-cell", "grid-column-start") == "auto"
    page.get_by_role("button", name="Attach a file").click()
    assert_mobile_width(page)


def chatgpt_timeline_footer(page):
    page.set_viewport_size({"width": 1440, "height": 900})
    page.locator("main").evaluate(
        "el => el.replaceChildren(document.querySelector('#timeline-template').content.cloneNode(true))"
    )
    layout = page.locator("#layout")
    layout.evaluate("el => el.setAttribute('data-app-shell-active-page', 'true')")
    assert has_wallpaper(page, "main")
    dock = page.locator("#timeline-dock")
    box = dock.bounding_box()
    sample = {"x": box["x"] + 24, "y": box["y"] + box["height"] - 18, "width": 12, "height": 8}

    # Reproduce the live A/B on the newer layout: remove only the gradient.
    # The shipped theme must also clear the ordinary paint in the padding area.
    no_gradient = page.add_style_tag(content="#timeline-dock::before { background-image: none !important; }")
    page.evaluate(r"""async () => {
      const url = getComputedStyle(document.querySelector('main')).backgroundImage.match(/url\(["']?(.*?)["']?\)/)[1];
      const image = new Image(); image.src = url; await image.decode();
    }""")
    background = page.screenshot(clip=sample, animations="disabled")
    page.locator("html").evaluate("el => el.style.setProperty('--nx-wallpaper', 'none')")
    assert background != page.screenshot(clip=sample, animations="disabled"), "A solid footer layer still covers the wallpaper"
    page.locator("html").evaluate("el => el.style.removeProperty('--nx-wallpaper')")
    no_gradient.evaluate("el => el.remove()")

    for selector in ("#timeline-dock", "[data-thread-scroll-footer]", "#timeline-neighbor", "#timeline-padding"):
        expect(page.locator(selector)).to_have_css("background-color", "rgba(0, 0, 0, 0)")
    assert computed(page, "#timeline-dock", "background-image", "::before").startswith("linear-gradient(")
    expect(page.locator("[data-thread-scroll-footer]")).to_have_css("padding-bottom", "24px")
    expect(page.locator("#timeline-composer-surface")).to_have_css("background-color", "rgb(14, 14, 14)")
    expect(page.get_by_role("button", name="Send")).to_have_css("background-color", "rgb(14, 14, 14)")
    expect(page.locator("[data-composer-body]")).to_have_css("background-color", "rgba(8, 17, 31, 0.78)")
    page.get_by_role("button", name="Send").click()

    # The new semantic hooks identify a conversation without legacy turn markers.
    layout.evaluate("el => el.removeAttribute('data-app-shell-active-page')")
    form = page.locator("form[data-chatgpt-composer]")
    form.evaluate("el => el.removeAttribute('data-composer-placement')")
    assert has_wallpaper(page, "main")
    expect(dock).to_have_css("background-color", "rgba(0, 0, 0, 0)")
    form.evaluate("el => el.setAttribute('data-composer-placement', 'thread')")
    page.locator("[data-app-action-timeline-scroll]").evaluate("el => el.removeAttribute('data-app-action-timeline-scroll')")
    assert has_wallpaper(page, "main")
    expect(dock).to_have_css("background-color", "rgba(0, 0, 0, 0)")
    form.evaluate("el => el.removeAttribute('data-composer-placement')")
    assert not has_wallpaper(page, "main")
    expect(dock).to_have_css("background-color", "rgb(14, 14, 14)")


def gemini(page):
    composer = ".input-area-container"
    assert has_wallpaper(page, "body", "::after")
    assert computed(page, "body", "z-index", "::after") == "-1"
    assert computed(page, "body", "pointer-events", "::after") == "none"
    assert computed(page, "body", "animation-name", "::after") == "none"
    assert "Segoe UI Light" in computed(page, "html", "--nx-display-font")
    assert computed(page, "input-area-v2", "background-color") == "rgba(0, 0, 0, 0)"
    assert computed(page, composer, "background-color") == "rgba(11, 22, 43, 0.45)"
    assert computed(page, "chat-spark-toggle .gem-segmented-button-row-slider", "background-color") == "rgba(75, 100, 180, 0.65)"
    assert computed(page, "#spark-chat", "background-color") == "rgba(0, 0, 0, 0)"
    assert computed(page, "#spark-task", "background-color") == "rgb(40, 51, 68)"
    # Dynamic toggle between Chat and Tasks
    page.locator("#spark-chat").evaluate("el => el.setAttribute('aria-pressed', 'false')")
    page.locator("#spark-task").evaluate("el => el.setAttribute('aria-pressed', 'true')")
    assert computed(page, "#spark-task", "background-color") == "rgba(0, 0, 0, 0)"
    assert computed(page, "#spark-chat", "background-color") == "rgb(40, 51, 68)"

    assert "NYXVEL" in computed(page, composer, "content", "::before")
    assert "BEYOND THE KNOWN" in computed(page, composer, "content", "::after")
    assert computed(page, "zero-state h1", "opacity") == "0"
    assert computed(page, "#modular-greeting", "visibility") == "hidden"
    page.locator("main").evaluate(
        """el => el.insertAdjacentHTML('beforeend', '<section id="other"><h1>Preferences</h1>'
           + '<button aria-label="Videos">Videos</button></section>')"""
    )
    expect(page.locator("#other h1")).to_be_visible()
    assert computed(page, "#other h1", "opacity") == "1"
    expect(page.locator('#other [aria-label="Videos"]')).to_be_visible()
    expect(page.locator('side-navigation-v2 [aria-label="Videos"]')).to_be_hidden()
    page.locator("body").evaluate("el => el.classList.add('sidenav-open')")
    assert float(computed(page, composer, "left").removesuffix("px")) < 0
    page.get_by_role("textbox").click()
    expect(page.get_by_role("textbox")).to_be_focused()
    expect(page.locator(composer)).to_have_css("border-top-color", "rgb(183, 213, 255)")

    # Verify actual paint, including an opaque popup. Sample the same region in both states.
    sample = {"x": 1050, "y": 50, "width": 48, "height": 48}
    def patch():
        return page.screenshot(clip=sample, animations="disabled", caret="hide")
    def toggle_image(visible):
        page.locator("html").evaluate(
            "(el, on) => on ? el.style.removeProperty('--nx-wallpaper') : el.style.setProperty('--nx-wallpaper','none')",
            visible,
        )
    page.evaluate(r"""async () => {
      const url = getComputedStyle(document.body, '::after').backgroundImage.match(/url\(["']?(.*?)["']?\)/)[1];
      const image = new Image(); image.src = url; await image.decode();
    }""")
    scenery = patch()
    toggle_image(False)
    assert scenery != patch(), "An opaque shell covers the wallpaper"
    toggle_image(True)
    page.locator("body").evaluate("""el => el.insertAdjacentHTML('beforeend',
      '<div class="mat-mdc-dialog-surface" role="dialog" style="position:fixed;left:1030px;top:35px;width:120px;height:100px">Menu</div>')""")
    panel = patch()
    toggle_image(False)
    assert panel == patch(), "The wallpaper changes pixels inside an opaque dialog"
    assert computed(page, "body", "display", "::before") == "none"
    toggle_image(True)
    page.locator('[role="dialog"]').evaluate("el => el.remove()")

    page.set_viewport_size({"width": 390, "height": 640})
    assert_mobile_width(page)
    assert computed(page, "body", "display", "::before") == "none"
    assert computed(page, composer, "left") in ("0px", "auto")
    page.set_viewport_size({"width": 1440, "height": 900})
    page.locator("main").evaluate("el => el.prepend(document.querySelector('#response-template').content.cloneNode(true))")
    assert "NYXVEL" not in computed(page, composer, "content", "::before")
    assert computed(page, ".conversation-container", "max-width") == "920px"
    assert computed(page, ".markdown p", "font-size") == "17px"
    expect(page.locator(".markdown a")).to_be_visible()
    assert computed(page, ".markdown h3", "color") == "rgb(201, 187, 246)"
    feedback = page.locator('.response-actions button')
    feedback.focus()
    expect(feedback).to_have_css("opacity", "1")
    page.locator(".conversation-container").evaluate("el => el.remove()")
    page.locator("main").evaluate("el => el.prepend(document.createElement('immersive-panel'))")
    assert "NYXVEL" not in computed(page, composer, "content", "::before")
    assert computed(page, "immersive-panel", "background-color") == "rgb(12, 25, 44)"


def preferences(page, slug):
    page.emulate_media(reduced_motion="reduce")
    control = "[data-composer-body]" if slug == "chatgpt" else ".input-area-container"
    assert all(v.strip() == "0s" for v in computed(page, control, "transition-duration").split(","))
    for media, forced in [("print", "none"), ("screen", "active")]:
        page.emulate_media(media=media, forced_colors=forced)
        assert not computed(page, "html", "--nx-wallpaper").strip()
        if slug == "gemini":
            expect(page.locator('side-navigation-v2 [aria-label="Videos"]')).to_be_visible()
        else:
            expect(page.locator("[data-home-below-composer]")).to_be_visible()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", choices=("chromium", "firefox"), default="chromium")
    parser.add_argument("--executable", help="use a locally installed test browser")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser_type = getattr(playwright, args.browser)
        browser = browser_type.launch(executable_path=args.executable)
        print(f"{browser_type.name} {browser.version}")
        try:
            for slug, check in [("chatgpt", chatgpt), ("gemini", gemini)]:
                context = browser.new_context(viewport={"width": 1440, "height": 900}, offline=True)
                try:
                    page = context.new_page()
                    requests = []
                    page.on("request", lambda req: requests.append(req.url))
                    load_fixture(page, slug)
                    check(page)
                    page.set_viewport_size({"width": 1440, "height": 900})
                    load_fixture(page, slug)
                    preferences(page, slug)
                    assert not any(url.startswith(("http:", "https:")) for url in requests), slug
                    print(f"PASS {slug}: layout, interactions, preferences and offline resources")
                finally:
                    context.close()
        finally:
            browser.close()


if __name__ == "__main__":
    main()
