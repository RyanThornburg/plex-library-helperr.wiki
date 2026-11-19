"""screenshots for the wiki: uv run --no-project --with playwright python shots.py <out dir> [name ...]"""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8790"
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
ONLY = set(sys.argv[2:])
EXE = os.environ.get("CHROME") or None  # else Playwright's own Chromium
MAX_H = 2000


def open_all(page, selector="details"):
    page.evaluate(f"document.querySelectorAll('{selector}').forEach(d => d.open = true)")


def region(top, bottom=None, pad=0):
    """clips from the top of one element to the top of another (or the first's bottom)"""
    def clip(page):
        return page.evaluate("""([t, b, pad]) => {
            const a = document.querySelector(t).getBoundingClientRect();
            const y = a.top + window.scrollY - pad;
            const end = b ? document.querySelector(b).getBoundingClientRect().top + window.scrollY : a.bottom + window.scrollY;
            return {x: a.left - pad, y: y, width: a.width + 2 * pad, height: end - y + pad};
        }""", [top, bottom, pad])
    return clip


def tick(page, selector):
    page.locator(selector).first.check()


SHOTS = [
    ("_warm", "/status?refresh=0", None, None, 1360),
    # name, path, setup(page) or None, element selector or None, width
    ("status", "/status?refresh=0", None, None, 1360),
    ("status-history", "/status/history", None, None, 1360),
    ("stuck-queue", "/status/sonarr/queue", None, None, 1360),
    ("runs", "/runs", None, None, 1360),
    ("run-confirm", "/jobs/movers/confirm", None, None, 1360),
    ("run-movers", "/runs/3", None, None, 1360),
    ("schedules", "/schedules", None, None, 1360),
    ("schedule-form", "/schedules/new", None, None, 1360),
    ("movers", "/movers", None, None, 1360),
    ("mover-form", "/settings/radarr/movers/new", None, None, 1360),
    ("mover-preview", "/settings/radarr/movers/1", lambda p: p.locator("button[value=preview]").click(), None, 1360),
    ("profiler-form", "/settings/radarr/profilers/1", None, None, 1360),
    ("removers", "/removers", None, None, 1360),
    ("remover-form-sonarr", "/settings/sonarr/removers/2", None, None, 1360),
    ("remover-form-radarr", "/settings/radarr/removers/1", None, None, 1360),
    ("removers-plan", "/runs/7", None, None, 1360),
    ("removers-apply", "/runs/7/apply?item=sonarr:102&item=radarr:6", None, None, 1360),
    ("auto-approve", "/removers/auto-approve?rule=daily", None, None, 1360),
    ("duplicates-plan", "/runs/5", lambda p: open_all(p), None, 1360),
    ("duplicates-settings", "/settings/duplicates", None, None, 1360),
    ("empty-trash-run", "/runs/2", None, None, 1360),
    ("empty-trash-settings", "/settings/trash", None, None, 1360),
    ("clear-stuck-run", "/runs/4", None, None, 1360),
    ("queue-settings", "/settings/queue", None, None, 1360),
    ("guides", "/settings/trash-guides", None, None, 1360),
    ("guides-formats", "/settings/trash-guides", lambda p: open_all(p, "#radarr details"), region("#radarr", "#radarr h3.form-heading", 8), 1360),
    ("guides-profile", "/settings/trash-guides", lambda p: open_all(p, "#radarr details"), region("#radarr .guide-links > li", None, 8), 1360),
    ("guides-import", "/settings/trash-guides", None, region("#radarr .trash-import", None, 8), 1360),
    ("guides-run", "/runs/6", None, None, 1360),
    ("guides-run-open", "/runs/6", lambda p: open_all(p), None, 1360),
    ("guides-apply", "/runs/6", lambda p: ([c.check() for c in p.locator("input[name=item]").all()], p.get_by_role("button", name="Review selected").click()), None, 1360),
    ("removers-review", "/runs/7", lambda p: (p.locator("input[name=item]").nth(1).check(), p.locator("input[name=item]").nth(3).check()), None, 1360),
    ("library", "/library?watch=all", None, None, 1360),
    
    ("requests", "/requests?period=all", None, None, 1360),
    ("playback", "/playback?window=30d", None, None, 1360),
    ("assistant", "/assistant/3", None, None, 1360),
    ("assistant-popup", "/status?refresh=0", lambda p: (p.click("[data-chat-launcher]"), p.click("[data-panel-chat]"), p.locator(".chat-popup .answer").wait_for()), "viewport", 1360),
    ("assistant-settings", "/settings/assistant", None, None, 1360),
    ("events", "/events", None, None, 1360),
    ("logs", "/logs", None, None, 1360),
    ("settings-general", "/settings", None, None, 1360),
    ("settings-connections", "/settings/connections", None, None, 1360),
    ("settings-connections-radarr", "/settings/connections#radarr", None, None, 1360),
    ("settings-webhook", "/settings/webhook", None, None, 1360),
    ("settings-history", "/settings/history", None, None, 1360),
    ("settings-version", "/settings/history/3", None, None, 1360),
    ("settings-login", "/settings/login", None, None, 1360),
    ("login", "/login", None, None, 1360),
    ("status-phone", "/status?refresh=0", None, None, 390),
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=EXE)
    for name, path, setup, element, width in SHOTS:
        if ONLY and name not in ONLY:
            continue
        page = browser.new_page(viewport={"width": width, "height": 900}, device_scale_factor=1)
        page.goto(BASE + path)
        page.wait_for_load_state("networkidle")
        if setup:
            setup(page)
            page.wait_for_load_state("networkidle")
        target = OUT / f"{name}.png"
        if element == "viewport":
            # what's on screen: a full page capture would move fixed things like the chat popup
            page.screenshot(path=str(target))
        elif callable(element):
            page.screenshot(path=str(target), full_page=True, clip=element(page))
        elif element:
            page.locator(element).screenshot(path=str(target))
        else:
            height = page.evaluate("document.documentElement.scrollHeight")
            page.screenshot(path=str(target), full_page=True,
                            clip=None if height <= MAX_H else {"x": 0, "y": 0, "width": width, "height": MAX_H})
        print(name, page.url.replace(BASE, ""), flush=True)
        page.close()
    browser.close()
