"""Browser checks for every built page, at phone and desktop width.

  console   no JavaScript errors
  overflow  no sideways scrolling
  axe       no serious or critical accessibility issues (needs `npm install` for axe-core)
  shots     full-page screenshots saved to shots/ for review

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
WIDTHS = {"phone": (390, 844), "desktop": (1366, 900)}
SETTLE_MS = 8000  # let the drawings finish before the screenshot


def pages():
    for f in sorted(DIST.rglob("index.html")):
        yield "/" if f.parent == DIST else "/" + f.parent.relative_to(DIST).as_posix() + "/"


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
        for name, (w, h) in WIDTHS.items():
            for path in pages():
                page = browser.new_page(viewport={"width": w, "height": h})
                errors = []
                page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(base + path)
                page.wait_for_timeout(SETTLE_MS if path == "/" else 1500)
                tag = f"{name} {path}"
                problems += [f"{tag}: console error: {e}" for e in errors]
                if page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"):
                    problems.append(f"{tag}: horizontal overflow")
                if AXE.exists():
                    page.add_script_tag(path=str(AXE))
                    res = page.evaluate("axe.run(document, {resultTypes:['violations']}).then(r => r.violations"
                                        ".filter(v => ['serious','critical'].includes(v.impact))"
                                        ".map(v => v.id + ': ' + v.nodes.map(n => n.target.join(' ')).join(', ')))")
                    problems += [f"{tag}: axe {v}" for v in res]
                slug = path.strip("/").replace("/", "-") or "home"
                page.screenshot(path=str(SHOTS / f"{slug}-{name}.png"), full_page=True)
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
