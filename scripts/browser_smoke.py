"""Exercise the real UI against a local server and capture a screenshot."""
import csv
import io
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

URL = "http://127.0.0.1:8765"

def main():
    server = subprocess.Popen([sys.executable, "-m", "routelab.server", "--port", "8765"])
    try:
        for _ in range(50):
            try:
                with urllib.request.urlopen(URL, timeout=1):
                    break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Local server did not start")
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 1000}, accept_downloads=True)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(URL)
            expect(page.locator("#grid button")).to_have_count(540)
            page.locator("#clear").click()
            first = page.locator("#grid button").first
            first.focus()
            page.keyboard.press("ArrowRight")
            page.keyboard.press("Enter")
            expect(page.locator("#grid button").nth(1)).to_have_class("cell wall")
            expect(page.locator("#grid button[tabindex='0']")).to_have_count(1)
            page.locator("#run").click()
            expect(page.locator("#results tr")).to_have_count(3)
            page.locator("#skip").click()
            expect(page.locator("#status")).to_contain_text("found a route")
            assert page.locator("#grid .path").count() > 0
            for algorithm in ("bfs", "dijkstra", "astar"):
                page.locator("#algorithm").select_option(algorithm)
                page.locator("#skip").click()
                expect(page.locator("#status")).to_contain_text("found a route")
            with page.expect_download() as event:
                page.locator("#export").click()
            with open(event.value.path(), encoding="utf-8") as f:
                rows = list(csv.DictReader(io.StringIO(f.read())))
            assert {r["algorithm"] for r in rows} == {"bfs", "dijkstra", "astar"}
            # Keep a reproducible example with seeded obstacles and terrain.
            page.locator("#seed").fill("42")
            page.locator("#seed").dispatch_event("change")
            page.locator("#run").click()
            expect(page.locator("#results tr")).to_have_count(3)
            page.locator("#skip").click()
            Path("artifacts").mkdir(exist_ok=True)
            page.screenshot(path="artifacts/routelab.png", full_page=True)
            assert not errors, errors
            browser.close()
        print("Browser smoke test passed; screenshot captured.")
    finally:
        server.terminate()
        server.wait(timeout=10)

if __name__ == "__main__":
    main()
