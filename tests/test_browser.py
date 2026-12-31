import threading
import time
import uvicorn
from playwright.sync_api import sync_playwright, expect


def test_browser(client):
    server = uvicorn.Server(uvicorn.Config(client.app, host="127.0.0.1", port=0))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(.05)
        port = server.servers[0].sockets[0].getsockname()[1]
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="msedge")
            page = browser.new_page()
            page.set_default_timeout(5000)
            page.goto(f"http://127.0.0.1:{port}/")
            page.wait_for_load_state("networkidle")
            page.get_by_label("Username").fill("admin")
            page.get_by_label("Password").fill("testing-only-123")
            page.get_by_text("Sign in",exact=True).click()
            page.get_by_text("Access",exact=True).first.click()
            expect(page.get_by_text("Current session")).to_be_visible()
            page.get_by_text("Sign out").click()
            expect(page.get_by_label("Password")).to_be_visible()
            browser.close()
    finally:
        server.should_exit = True
        thread.join(5)
