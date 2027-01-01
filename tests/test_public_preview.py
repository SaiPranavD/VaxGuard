import threading
import time

import uvicorn
from playwright.sync_api import expect, sync_playwright
from test_customers import customer
from test_requests import prepare


def test_public_website(client):
    customer(client)
    prepare(client)
    server = uvicorn.Server(uvicorn.Config(client.app, host="127.0.0.1", port=0))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.05)
        root = f"http://127.0.0.1:{server.servers[0].sockets[0].getsockname()[1]}"
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="msedge")
            page = browser.new_context(reduced_motion="reduce").new_page()
            page.set_default_timeout(6000)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on(
                "request",
                lambda req: (
                    errors.append(req.url) if not req.url.startswith(root) else None
                ),
            )
            page.on("dialog", lambda dialog: dialog.accept())

            def goto(path):
                page.goto(root + path, wait_until="networkidle")

            def login(name, password):
                page.get_by_label("Username", exact=True).fill(name)
                page.get_by_label("Password", exact=True).fill(password)
                page.get_by_text("Sign in", exact=True).click()

            def button(label):
                page.get_by_role("button", name=label, exact=True).click()

            goto("/")
            expect(page.locator("h1")).to_contain_text("Cold chain")
            assert page.evaluate("document.getAnimations().length") == 0
            page.emulate_media(reduced_motion="no-preference")
            page.set_viewport_size({"width": 1440, "height": 1080})
            page.goto(root + "/")
            assert page.locator("h1 span").evaluate_all(
                "els => els.map(el => getComputedStyle(el).animationDelay)"
            ) == ["0.23s", "0.34s", "0.45s"]
            for selector in [
                ".map",
                ".cards",
                ".steps",
                ".feature .pic",
                ".dots",
                ".word",
            ]:
                page.locator(selector).first.evaluate(
                    "el => el.scrollIntoView({behavior:'instant', block:'center'})"
                )
                page.wait_for_selector(selector + ".entered")
            assert page.locator(".map .pic").evaluate_all(
                "els => els.map(el => getComputedStyle(el).animationDelay)"
            ) == ["0s", "0.12s", "0.24s"]
            page.emulate_media(reduced_motion="reduce")
            page.evaluate("scrollTo(0,0)")
            for width in (1440, 1024, 860, 768, 390, 360, 320):
                page.set_viewport_size({"width": width, "height": 850})
                assert page.evaluate("document.documentElement.scrollWidth") <= width, (
                    width
                )
            page.locator("#menu").click()
            page.locator("#links button").click()
            page.get_by_label("Tracking code").fill("000000")
            button("Send OTP →")
            expect(page.locator("output")).to_contain_text("Request")
            page.keyboard.press("Escape")
            page.locator("article button").last.click()
            page.locator("dialog .cta").first.click()
            expect(page.locator("select[name=service]")).to_have_value(
                "Transport and storage"
            )
            for field, value in dict(
                company="Acme",
                contact="demo@example.org",
                product="Training",
                packages="2",
                units="5",
                low="2",
                high="8",
                pickup="2090-01-01T08:00",
                until="2090-01-01T18:00",
            ).items():
                page.locator(f"input[name={field}]").fill(value)
            button("Submit quote request")
            expect(page.locator("main [role=status]")).to_contain_text("Quote received")
            ref = page.locator("main [role=status] b").inner_text()
            secret = page.locator("code").inner_text()
            goto("/employee")
            login("fm", "testing-only-123")
            button("Shipments")
            button("Requests")
            page.get_by_label("Verified organization name").fill("Acme")
            button("Verify")
            expect(page.get_by_text("Updated", exact=True)).to_be_visible()
            goto("/customer")
            login("acme", "test-account-123")
            page.locator("summary").first.click()
            page.get_by_label("Reference", exact=True).fill(ref)
            page.get_by_label("Claim code").fill(secret)
            button("Link request")
            expect(page.locator("h2").last).to_contain_text("Quote")
            goto("/employee")
            button("Shipments")
            button("Requests")
            page.locator("select[name=action]").select_option("Offer")
            page.get_by_label("Terms and assumptions").fill("Cold storage included")
            page.get_by_label("Price in minor units").fill("500")
            page.get_by_label("Expires (local)").fill("2089-12-31T10:00")
            button("Offer")
            expect(page.get_by_text("Updated", exact=True)).to_be_visible()
            goto("/customer")
            page.locator("select[name=action]").select_option("Accept")
            page.get_by_label("Message", exact=True).fill("Accepted")
            button("Accept")
            button("Convert to booking")
            expect(page.get_by_text("Booking · Pending")).to_be_visible()
            from vaxguard.telemetry import Reading, ingest, sql, now

            with client.app.state.engine.begin() as c:
                for name, role, site in [
                    ("carrier", "TO", "East"),
                    ("receiver", "FM", "West"),
                ]:
                    sql(
                        c,
                        "INSERT INTO users SELECT ?,hash,?,?,1 FROM users WHERE login='fm'",
                        name,
                        role,
                        site,
                    )
                for name, site in [("B", "West"), ("Van", "East")]:
                    sql(
                        c,
                        "INSERT INTO units VALUES(?,?,?,'disabled','officer',100,2,8,?)",
                        name,
                        site,
                        name,
                        name == "Van",
                    )
                    ingest(
                        c,
                        Reading(
                            sensor_id=name,
                            message_id="start",
                            observed_at=now(c),
                            temperature_c=4,
                        ),
                        "simulated",
                    )
            assert client.post(
                "/api/v1/batches",
                json=dict(
                    lot="lot",
                    product="Training",
                    manufacturer="Lab",
                    made="2020-01-01",
                    expiry="2099-01-01",
                    unit="A",
                    quantity=10,
                ),
            ).is_success
            goto("/employee")
            button("Shipments")
            button("Requests")
            page.get_by_text("Allocate shipment", exact=True).click()
            for name, value in dict(
                slice="1", vehicle="Van", destination="B", carrier="carrier"
            ).items():
                page.locator(f"input[name={name}]").fill(value)
            button("Reserve")
            expect(page.get_by_text("Reserved shipment 1")).to_be_visible()

            def custody(action):
                assert client.post(
                    "/api/v1/custody", json=dict(event=action, shipment=1)
                ).is_success

            custody("Approve")
            from test_stock import login as staff_login

            staff_login(client, "carrier")
            custody("Dispatch")
            with client.app.state.engine.begin() as c:
                ingest(
                    c,
                    Reading(
                        sensor_id="Van",
                        message_id="hot",
                        observed_at=now(c),
                        temperature_c=11,
                    ),
                    "simulated",
                )
            goto("/customer")
            page.get_by_text("Track shipment").click()
            expect(page.get_by_text("11 · Outside range")).to_be_visible()
            code = page.locator("code").inner_text()
            goto("/")
            page.locator("#menu").click()
            page.locator("#links button").click()
            owner = page.context.new_page()
            owner.goto(root + "/customer")

            def verify_tracking(send, verify):
                page.get_by_label("Tracking code").fill(code)
                button(send)
                otp = owner.locator(".otpNotice code")
                expect(otp).to_be_visible(timeout=7000)
                page.get_by_label("Owner OTP").fill(otp.inner_text())
                button(verify)
                expect(otp).to_have_count(0, timeout=7000)

            verify_tracking("Send OTP →", "Verify OTP →")
            expect(page.locator("output")).to_contain_text("Handling review")
            staff_login(client, "receiver")
            custody("Receive")
            goto("/track")
            verify_tracking("Send OTP", "Verify OTP")
            expect(page.locator("output")).to_contain_text("Received")
            goto("/book")
            expect(page.locator("h1")).to_contain_text("Book a shipment")
            goto("/support")
            expect(page.locator("h1")).to_contain_text("Customer support")
            assert not errors
            browser.close()
    finally:
        server.should_exit = True
        thread.join(5)
