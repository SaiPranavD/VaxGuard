from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import expect, sync_playwright


def test_public_preview():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory="public"))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="msedge")
            page = browser.new_page(reduced_motion="reduce")
            page.set_default_timeout(3000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(f"http://127.0.0.1:{server.server_port}/preview/")
            for width in (1440, 768, 390, 320):
                page.set_viewport_size({"width": width, "height": 850})
                assert page.evaluate("document.documentElement.scrollWidth") <= width
            page.locator("#menu").click()
            page.locator("#links button").click()
            page.get_by_label("Tracking code").fill("VG-001")
            page.locator("dialog form button").click()
            expect(page.locator("output")).to_contain_text("Handling review")
            page.keyboard.press("Escape")
            page.locator("article button").last.click()
            page.locator("dialog .cta").click()
            assert page.locator("select").input_value()=="Transport and storage"
            page.get_by_label("From",exact=True).fill("East")
            page.get_by_label("To",exact=True).fill("West")
            page.locator("dialog form button").click()
            page.locator("dialog .cta").click()
            expect(page.locator("#drafts")).to_contain_text("East → West")
            assert not errors
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(3)
