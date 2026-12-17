"""Expands placeholders in page source.

  {{icon:name}}  {{icon:name:hex}}     icons
  {{drawing:name}}                     a drawing module from sasa/drawing
  {{title_block:key}}                  title block; options :status=Text :replay
  {{founder}}  {{ledger}}               components
  {{talk:H}} {{talk:G:uk:Lead text}}  talk to us; optional team filter and lead; {{talk:H|faq}} adds the FAQ link
  {{landlords:hero}} {{landlords:options:B}} ...  Landlords sheet sections (sasa/landlords.py)
  {{rent:hero}} {{rent:shared:B}} ...            Find a home sheet sections (sasa/rent.py)
  {{investors:hero}} {{investors:how:B}} ...     Investors sheet sections (sasa/investors.py)
  {{nigeria:hero}} {{nigeria:abroad:B}} ...      Nigeria sheet sections (sasa/nigeria.py)
  {{learn:hero}} {{learn:watch:C}} ...           Learn hub sections (sasa/learn.py); guides are built by sasa/guide.py
  {{faq_page:hero}} {{faq_page:list:B}}          the FAQ hub (sasa/faq_page.py)
  {{about:hero}} {{about:founder:B}} ...         About sections (sasa/about.py)
  {{legal:privacy}}                              a legal page from src/legal/privacy.md (sasa/legal.py)
  {{guides:E:investors}}               guides for one page, with that page's copy
  {{listings:C:uk}}                    listings for one country, with that page's copy
  {{audiences:B}} {{story:C}} {{areas:D}} {{founder_section:E}} {{guides:F}} {{listings:G}} {{talk:H}}  home sections, with their detail letter
  {{sheet_edge}}                       bottom edge of the cover sheet, after a page's opening section
  {{page_head:id|Title|Lead}}          new look: the plain header without a photo (sheet_parts.plain_hero); the lead
                                       is written in the page source as HTML, so it can hold a link
  {{wa:uk}}  {{wa:ng}}                 WhatsApp URL with the default message
  {{site:a.b}}                         a value from data/site.json
"""
import re

from . import about, components, drawing, faq_page, investors, landlords, learn, legal, nigeria, rent
from .sheet_parts import plain_hero, trust_strip
from .config import SITE, wa_url
from .icons import icon
from .layout import sheet_edge, title_block


def _site(path):
    v = SITE
    for k in path.split("."):
        v = v[k]
    return str(v)


def _title_block(arg):
    key, *opts = arg.split(":")
    kw = {"replay": "replay" in opts}
    for o in opts:
        if o.startswith("status="):
            kw["status"] = o[7:]
    return title_block(key, **kw)


HANDLERS = {
    "icon": lambda a: icon(*a.split(":")),
    "drawing": drawing.build,
    "title_block": _title_block,
    "founder": lambda a: components.founder(),
    "ledger": lambda a: components.ledger(),
    "areas": lambda a: components.areas(a or "D"),
    "audiences": lambda a: components.audiences(a or "B"),
    "story": lambda a: components.story(a or "C"),
    "founder_section": lambda a: components.founder_section(a or "E"),
    "guides": lambda a: components.guides(*(a or "F").split(":", 1)),
    "listings": lambda a: components.listings(*(a or "G").split(":", 1)),
    "talk": lambda a: components.talk(*(a or "H").partition("|")[0].split(":", 2), faq=a.endswith("|faq")),
    "landlords": landlords.render,
    "rent": rent.render,
    "investors": investors.render,
    "nigeria": nigeria.render,
    "learn": learn.render,
    "faq_page": faq_page.render,
    "about": about.render,
    "legal": legal.render,
    "wa": wa_url,
    "sheet_edge": lambda a: sheet_edge(),
    "trust_strip": trust_strip,
    "page_head": lambda a: plain_hero(*a.split("|", 2)),
    "site": _site,
}
PATTERN = re.compile(r"\{\{(\w+)(?::([^}]*))?\}\}")


def render(body):
    def sub(m):
        name, arg = m.group(1), m.group(2) or ""
        if name not in HANDLERS:
            raise KeyError(f"Unknown placeholder {{{{{name}}}}}")
        return HANDLERS[name](arg)
    return PATTERN.sub(sub, body)
