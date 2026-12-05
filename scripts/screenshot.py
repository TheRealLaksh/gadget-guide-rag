"""Capture demo screenshots of the live app for the deck and the backup demo.
Usage: python scripts/screenshot.py [url]"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "https://gadgetguide-group2.streamlit.app/"
OUT = Path(__file__).resolve().parents[1] / "docs"
QUESTIONS = [
    ("app_screenshot.png", "Which wireless earbuds under $50 have the best rating?"),
    ("app_decline.png", "What is the price of the iPhone 17 Pro in India?"),
]


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=2)
        for name, q in QUESTIONS:
            pg.goto(URL, wait_until="networkidle", timeout=120000)
            app = pg.frame_locator("iframe[title='streamlitApp']") if pg.locator(
                "iframe[title='streamlitApp']").count() else pg
            box = app.locator("textarea").first
            box.wait_for(timeout=120000)
            box.fill(q)
            box.press("Enter")
            app.locator("span.pill").first.wait_for(timeout=120000)
            pg.wait_for_timeout(2000)
            app.locator("span.pill").first.scroll_into_view_if_needed()
            pg.wait_for_timeout(500)
            pg.screenshot(path=str(OUT / name))
            print("saved", name)
        b.close()


if __name__ == "__main__":
    main()
