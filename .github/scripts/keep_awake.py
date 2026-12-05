"""Open the deployed Streamlit app in a headless browser so Community Cloud never puts it to sleep.

A plain HTTP ping does not count as traffic (the app only runs over a browser websocket), so this
loads the page with Playwright and, if the app is already asleep, clicks the wake-up button.

Run: python .github/scripts/keep_awake.py [URL]
"""
from __future__ import annotations

import os
import sys

from playwright.sync_api import TimeoutError as PwTimeout
from playwright.sync_api import sync_playwright

URL = (sys.argv[1] if len(sys.argv) > 1 else
       os.environ.get("APP_URL", "https://jalebi-i8vhn3zaxkasaffkdckz7n.streamlit.app/"))
WAKE_TEXT = "get this app back up"   # button on Streamlit Cloud's sleeping page


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=90_000)
        page.wait_for_timeout(8_000)
        wake = page.get_by_role("button", name=WAKE_TEXT, exact=False)
        if wake.count():
            print("app was asleep: clicking wake-up button")
            wake.first.click()
            page.wait_for_timeout(5_000)
        else:
            print("app was awake")
        # The app itself renders inside an iframe on *.streamlit.app; wait until it reports ready.
        try:
            frame = page.frame_locator("iframe[title='streamlitApp']")
            frame.locator("[data-testid='stApp']").wait_for(timeout=180_000)
            print("app is up:", page.title())
        except PwTimeout:
            print("warning: app did not finish loading within 3 min (it may still be booting)")
        page.wait_for_timeout(10_000)   # keep the session open briefly so it counts as a visit
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
