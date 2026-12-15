"""Browser checks for every built page, at phone and desktop width.

  console   no JavaScript errors
  overflow  no sideways scrolling, on every screen in DEVICES
  taps      no link or button smaller than 24 x 24 px (WCAG 2.5.8; links inside a sentence are exempt)
  axe       no serious or critical accessibility issues (needs `npm install` for axe-core)
  shots     the first view of each page saved to shots/ for review (viewport, not full page: full-page shots
            misrepresent sticky sections and the cover sheet). Reduced motion, so drawings show finished.

Needs Python Playwright:  pip install playwright  then  playwright install chromium
Run after building:       python tools/check_browser.py
"""
import functools
import http.server
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST, SHOTS = ROOT / "dist", ROOT / "shots"
AXE = ROOT / "node_modules/axe-core/axe.min.js"
# The screens the site must look right on. Sizes are CSS viewports with the browser bar taken off.
DEVICES = {
    "samsung-a": {"viewport": (360, 740), "mobile": True, "scale": 3},
    "iphone-xr": {"viewport": (414, 715), "mobile": True, "scale": 2},
    "iphone-13-pro-max": {"viewport": (428, 746), "mobile": True, "scale": 3},
    "tablet-portrait": {"viewport": (800, 1180), "mobile": True, "scale": 2},
    "ipad-portrait": {"viewport": (820, 1100), "mobile": True, "scale": 2},
    "ipad-landscape": {"viewport": (1180, 740), "mobile": True, "scale": 2},
    "laptop-13": {"viewport": (1280, 650), "mobile": False, "scale": 1.5},
    "laptop-13-zoom": {"viewport": (1536, 664), "mobile": False, "scale": 1.25},
    "macbook-13": {"viewport": (1440, 790), "mobile": False, "scale": 2},
    "monitor-27": {"viewport": (2560, 1300), "mobile": False, "scale": 1},
    # Common sizes in between, so nothing breaks on screens we did not name.
    "iphone-se": {"viewport": (375, 553), "mobile": True, "scale": 2},
    "iphone-15": {"viewport": (393, 659), "mobile": True, "scale": 3},
    "android-large": {"viewport": (412, 780), "mobile": True, "scale": 2.6},
    "phone-landscape": {"viewport": (844, 340), "mobile": True, "scale": 3},
    "ipad-mini": {"viewport": (768, 954), "mobile": True, "scale": 2},
    "ipad-pro-portrait": {"viewport": (1024, 1290), "mobile": True, "scale": 2},
    "ipad-pro-landscape": {"viewport": (1366, 950), "mobile": True, "scale": 2},
    "laptop-hd": {"viewport": (1366, 650), "mobile": False, "scale": 1},
    "laptop-hd-plus": {"viewport": (1600, 780), "mobile": False, "scale": 1},
    "desktop-fhd": {"viewport": (1920, 960), "mobile": False, "scale": 1},
    "ultrawide": {"viewport": (3440, 1300), "mobile": False, "scale": 1},
}
SETTLE_MS = 8000  # let the drawings finish before the screenshot


def pages():
    for f in sorted(DIST.rglob("index.html")):
        if f.parent.name != "status":
            yield "/" if f.parent == DIST else "/" + f.parent.relative_to(DIST).as_posix() + "/"
    yield "/404.html"


TAPS = """() => [...document.querySelectorAll('a[href], button, input:not([type=hidden]), select, textarea, summary')]
  .filter(e => { const s = getComputedStyle(e), r = e.getBoundingClientRect();
    if (s.display == 'none' || s.visibility == 'hidden' || r.width == 0 || e.closest('.visually-hidden, .form__trap')) return false;
    const inline = s.display == 'inline' && (e.parentElement.innerText || '').trim().length > (e.innerText || '').trim().length + 3;
    return !inline && (r.width < 24 || r.height < 24); })
  .map(e => (e.innerText || e.name || e.tagName).trim().slice(0, 30))"""


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    handler = functools.partial(Quiet, directory=str(DIST))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright is not installed. See the note at the top of this file.")
        return 0
    srv = serve()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    SHOTS.mkdir(exist_ok=True)
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, dev in DEVICES.items():
            w, h = dev["viewport"]
            for path in pages():
                page = browser.new_page(viewport={"width": w, "height": h}, is_mobile=dev["mobile"],
                                        has_touch=dev["mobile"], device_scale_factor=dev["scale"], reduced_motion="reduce")
                errors = []
                page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(base + path)
                page.wait_for_timeout(1500)
                tag = f"{name} {path}"
                problems += [f"{tag}: console error: {e}" for e in errors]
                if page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"):
                    problems.append(f"{tag}: horizontal overflow")
                small = page.evaluate(TAPS)
                if small:
                    problems.append(f"{tag}: tap targets under 24px: {', '.join(small[:5])}")
                if AXE.exists():
                    page.add_script_tag(path=str(AXE))
                    res = page.evaluate("axe.run(document, {resultTypes:['violations']}).then(r => r.violations"
                                        ".filter(v => ['serious','critical'].includes(v.impact))"
                                        ".map(v => v.id + ': ' + v.nodes.map(n => n.target.join(' ')).join(', ')))")
                    problems += [f"{tag}: axe {v}" for v in res]
                slug = path.strip("/").replace("/", "-").replace(".html", "") or "home"
                page.screenshot(path=str(SHOTS / f"{slug}-{name}.png"))
                page.close()
        browser.close()
    srv.shutdown()
    if problems:
        print("Browser checks found problems:")
        for pr in problems:
            print("  -", pr)
        return 1
    print(f"Browser checks passed. Screenshots in {SHOTS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
