"""Run the training server with private, session-only Telegram pairing."""

import getpass
import json
import os
import secrets
import time
from urllib.request import urlopen
from .telegram import send


def pair(token, staff):
    def call(method):
        with urlopen(
            "https://api.telegram.org/bot" + token + "/" + method, timeout=15
        ) as r:
            return json.load(r)["result"]

    if call("getMe")["username"].lower() != "vaxguardbot":
        raise ValueError("Unexpected bot")
    contacts = {}
    offset = 0
    for login in staff:
        nonce = secrets.token_urlsafe(15)
        print(
            f"{login} — open https://t.me/VaxGuardBot?start={nonce} in the intended recipient's private chat and tap Start within 3 minutes."
        )
        until = time.monotonic() + 180
        while time.monotonic() < until:
            for update in call(f"getUpdates?offset={offset}&timeout=5"):
                offset = update["update_id"] + 1
                msg = update.get("message", {})
                chat = msg.get("chat", {})
                if (
                    chat.get("type") == "private"
                    and msg.get("text") == "/start " + nonce
                ):
                    if not send(
                        token,
                        chat["id"],
                        f"VaxGuard · {login} connected for simulated training alerts.",
                    ):
                        raise ValueError()
                    contacts[login] = chat["id"]
                    break
            if login in contacts:
                break
        if login not in contacts:
            raise TimeoutError()
    return contacts


def main():
    import uvicorn

    token = getpass.getpass("New @VaxGuardBot token (hidden, this session only): ")
    try:
        staff = input(
            "Training staff IDs, space separated [TOEast COEast FMEast]: "
        ).split() or ["TOEast", "COEast", "FMEast"]
        contacts = pair(token, staff)
    except Exception:
        raise SystemExit(
            "Pairing failed. Verify bot token, chat opt-in and connectivity."
        ) from None
    os.environ["VAXGUARD_TELEGRAM_TOKEN"] = token
    os.environ["VAXGUARD_TELEGRAM_CHATS"] = json.dumps(contacts)
    uvicorn.run("vaxguard.demo:app", host="127.0.0.1", port=8010)


if __name__ == "__main__":
    main()
