import os
import requests
from dotenv import load_dotenv

load_dotenv()

WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")


def send_discord(message: str) -> bool:
    """Post a message to Discord via webhook. Returns True on success."""
    if not WEBHOOK_URL:
        print("[alerts] DISCORD_WEBHOOK_URL not set -- printing locally instead")
        print(message)
        return False

    # Discord max message length is 2000 chars; split if needed
    chunks = [message[i : i + 1990] for i in range(0, len(message), 1990)]
    for chunk in chunks:
        resp = requests.post(WEBHOOK_URL, json={"content": chunk}, timeout=10)
        if resp.status_code not in (200, 204):
            print(f"[alerts] Discord returned {resp.status_code}: {resp.text}")
            return False
    return True
