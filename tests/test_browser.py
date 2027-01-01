import threading
import time

import uvicorn
from playwright.sync_api import expect, sync_playwright


def test_browser(client):
    from test_registry import register

    register(client)
    server = uvicorn.Server(uvicorn.Config(client.app, host="127.0.0.1", port=0))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.05)
        port = server.servers[0].sockets[0].getsockname()[1]
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="msedge")
            page = browser.new_page()
            page.set_default_timeout(5000)
            page.goto(f"http://127.0.0.1:{port}/employee")
            page.wait_for_load_state("networkidle")
            page.get_by_label("Username").fill("admin")
            page.get_by_label("Password").fill("testing-only-123")
            page.get_by_text("Sign in", exact=True).click()
            page.get_by_role("button", name="Monitor", exact=True).click()
            expect(page.get_by_text("● Live connection")).to_be_visible()
            expect(page.get_by_text("Stale", exact=True).last).to_be_visible()
            for name in [
                "Shipments",
                "Requests",
                "Inventory",
                "Transport",
                "Alerts & Incidents",
                "Reports",
                "Settings",
                "Registry",
                "System",
                "Access",
            ]:
                page.get_by_role("button", name=name, exact=True).click()
                expect(page.locator("main h1")).to_contain_text(
                    "Shipments"
                    if name in ["Inventory", "Transport", "Requests"]
                    else "Settings"
                    if name in ["System", "Access", "Registry"]
                    else name
                )
                expect(page.locator("main section").first).to_be_visible()
                expect(page.locator("main [role=alert]")).to_have_count(0)
            expect(page.get_by_text("Current session")).to_be_visible()
            page.set_viewport_size({"width": 390, "height": 844})
            page.get_by_role("button", name="Toggle navigation").click()
            expect(page.get_by_role("navigation")).to_be_hidden()
            page.get_by_role("button", name="Toggle navigation").click()
            expect(page.get_by_role("navigation")).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= 390")
            page.get_by_text("Sign out").click()
            expect(page.get_by_label("Password", exact=True)).to_be_visible()
            browser.close()
    finally:
        server.should_exit = True
        thread.join(5)
