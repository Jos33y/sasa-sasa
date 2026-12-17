"""Legal pages written as text files: src/legal/<key>.md, in the guide format (sasa/guide.py: header, :::key,
## Title {#id}, lists, :::note). Company facts are never typed into the text: [[name]] is filled from site.json
(legal_name, company_number, registered_office, nigeria_rc, email, uk_phone, ng_phone, office).
Used from a page as {{legal:privacy}}; the page reads like a guide (In short, On this page, sections).
New look: the shared plain header (sheet_parts.plain_hero) with the date and who is responsible, and no sheet edge."""
import json
import re
from html import escape

from .config import SITE, SRC
from .guide import _inline, in_short_box, parse, sections, toc_nav
from .layout import sheet_edge
from .look import is_new
from .sheet_parts import plain_hero

LEGAL_DIR = SRC / "legal"


def facts():
    a = SITE["address"]
    return {"legal_name": SITE["legal_name"], "name": SITE["name"], "company_number": SITE["company_number"],
            "registered_office": SITE["registered_office"], "nigeria_rc": SITE["nigeria_rc"],
            "email": f'[{SITE["email"]}](mailto:{SITE["email"]})', "uk_phone": SITE["phones"]["uk"]["display"],
            "ng_phone": SITE["phones"]["ng"]["display"], "office": f'{a["street"]}, {a["locality"]} {a["postcode"]}'}


def fill(text):
    values = facts()

    def one(m):
        if m.group(1) not in values:
            raise SystemExit(f"legal: unknown fact [[{m.group(1)}]]")
        return values[m.group(1)]
    return re.sub(r"\[\[([a-z_]+)\]\]", one, text)


def render(key):
    meta, blocks = parse(fill((LEGAL_DIR / f"{key}.md").read_text(encoding="utf-8")))
    key_points, _, toc, body = sections(blocks)
    if is_new():
        hero = plain_hero("legal-title", meta["title"], _inline(meta["lead"]), facts=(
            "About this notice", [("Last updated", meta["updated"]), ("Responsible", SITE["legal_name"])]))
    else:
        hero = (f'<section class="guide-hero legal-hero" aria-labelledby="legal-title"><div class="guide-hero__copy">'
                f'<h1 class="guide-hero__title" id="legal-title">{escape(meta["title"])}</h1>'
                f'<p class="guide-hero__lead">{_inline(meta["lead"])}</p>'
                f'<dl class="guide-hero__facts"><div><dt>Last updated</dt><dd>{escape(meta["updated"])}</dd></div>'
                f'<div><dt>Responsible</dt><dd>{escape(SITE["legal_name"])}</dd></div></dl></div></section>')
    schema = {"@context": "https://schema.org", "@type": "WebPage", "name": meta["title"], "inLanguage": "en-GB",
              "dateModified": meta.get("updated_iso", ""), "url": SITE["url"] + meta.get("path", "")}
    edge = "" if is_new() else sheet_edge()
    return (f'{hero}{edge}<div class="guide legal">{in_short_box(key_points)}{toc_nav(toc)}'
            f'<article class="guide__body">{body}</article></div>'
            f'<script type="application/ld+json">{json.dumps(schema, separators=(",", ":"))}</script>')
