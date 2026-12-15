"""Draws the link preview image (WhatsApp, Facebook, LinkedIn): public/assets/img/og-image.png, 1200 x 630.

Three things only: the logo, the tagline, and a slice of the Home terrace drawing, with the domain at the foot.
It uses the built site's own stylesheet and fonts, so run tools/build.py first. Needs Playwright for Python:
    pip install playwright && python -m playwright install chromium
    python tools/og_image.py
"""
import asyncio
import functools
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sasa import drawing  # noqa: E402
from sasa.config import DIST, PUBLIC, SITE  # noqa: E402

OUT = PUBLIC / "assets" / "img" / "og-image.png"
W, H = 1200, 630
COLS = "ABCDEF"


def page():
    domain = SITE["url"].split("//", 1)[-1].rstrip("/")
    refs = "".join(f"<span>{c}</span>" for c in COLS)
    return f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8">
<link rel="stylesheet" href="/assets/css/site.css">
<style>
  html,body{{margin:0;padding:0;width:{W}px;height:{H}px;overflow:hidden;background:var(--paper)}}
  .og{{position:absolute;inset:18px;border:2px solid var(--ink)}}
  .og__clip{{position:absolute;inset:0;overflow:hidden}}
  .og__refs{{position:absolute;left:0;right:0;display:flex;justify-content:space-around;font:500 13px/1 var(--font-draft);color:var(--muted)}}
  .og__refs span{{background:var(--paper);padding:0 5px;transform:translateY(-55%)}}
  .og__refs--top{{top:0}} .og__refs--bottom{{bottom:0}} .og__refs--bottom span{{transform:translateY(45%)}}
  .og__copy{{position:absolute;left:62px;top:58px;width:640px}}
  .og__logo{{width:230px;height:auto;display:block;margin-left:-17px}}  /* clear space, so the ink meets the text edge */
  .og__tag{{margin-top:44px;font:800 76px/.98 var(--font-head);letter-spacing:-.035em;color:var(--ink)}}
  .og__tag span{{display:block}}
  .og__domain{{position:absolute;left:62px;bottom:46px;font:500 22px var(--font-draft);color:var(--leaf-text)}}
  .og__drawing{{position:absolute;right:-120px;bottom:-62px;width:720px}}
  .og__drawing .d-note,.og__drawing .d-dim,.og__drawing .d-north{{display:none}}
</style></head><body>
<div class="og">
  <div class="og__refs og__refs--top">{refs}</div>
  <div class="og__copy">
    <img class="og__logo" src="/assets/img/sasa-horizontal-colour.svg" alt="">
    <p class="og__tag"><span>Your Property,</span><span>Our Priority.</span></p>
  </div>
  <div class="og__clip"><div class="og__drawing">{drawing.build("terrace")}</div></div>
  <p class="og__domain">{domain}</p>
  <div class="og__refs og__refs--bottom">{refs}</div>
</div>
</body></html>"""


async def main():
    from playwright.async_api import async_playwright
    if not (DIST / "assets" / "css" / "site.css").exists():
        sys.exit("Run python tools/build.py first.")
    tmp = DIST / "_og.html"
    tmp.write_text(page(), encoding="utf-8")
    # Serve dist/ so the stylesheet's /assets/... paths (fonts included) resolve as they do on the site.
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(DIST))
    handler.log_message = lambda *a: None
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            # Reduced motion shows every drawing in its finished state (board reads "Let by SASA").
            pg = await browser.new_page(viewport={"width": W, "height": H}, reduced_motion="reduce")
            await pg.goto(f"http://127.0.0.1:{server.server_port}/_og.html")
            await pg.evaluate("document.fonts.ready")
            await pg.wait_for_timeout(600)
            await pg.screenshot(path=str(OUT))
            await browser.close()
    finally:
        server.shutdown()
        tmp.unlink(missing_ok=True)
    print(f"Wrote {OUT.relative_to(PUBLIC.parent)} ({W} x {H})")


if __name__ == "__main__":
    asyncio.run(main())
