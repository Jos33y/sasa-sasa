"""The Learn hub (/learn/). Content: data/learn.json and data/guides.json. The guides themselves are built from
src/guides/*.md by sasa/guide.py. Used from the page as {{learn:hero}}, {{learn:watch:C}}, {{learn:sources:D}}.
New look (look.py): the photo hero, the law watch as cards with where, status and date, and the sources as one
card per place (lw- classes, styles in src/css/45-learn.css)."""
import json
from html import escape

from .components import section_head
from .config import DATA
from .icons import icon
from .look import is_new
from .sheet_parts import calm_hero

LEARN = json.loads((DATA / "learn.json").read_text(encoding="utf-8"))
NEW_TAB = ' target="_blank" rel="noopener"'
NEW_TAB_NOTE = '<span class="visually-hidden"> (opens in a new tab)</span>'


def hero():
    h = LEARN["hero"]
    return calm_hero("learn-hero-title", h["title"], h["lead"], ("#guides", h["read"], "", ""),
                     ("#law-watch", h["watch"], "", ""), h["glance"], [(r["href"], r["name"], r["detail"]) for r in h["rows"]],
                     photo=h.get("photo"), eyebrow=h.get("eyebrow", ""))


def watch(letter="C"):
    """Law watch: each change with where it applies, its status, the date and its official source."""
    w = LEARN["watch"]
    if is_new():
        cards = "".join(
            f'<li class="lw-watch__card"><div class="lw-watch__meta"><span class="lw-tag">{escape(i["where"])}</span>'
            f'<span class="status status--{i["state"]}">{escape(i["status"])}</span><span class="lw-watch__date">{escape(i["date"])}</span></div>'
            f'<h3 class="lw-watch__title">{escape(i["title"])}</h3><p class="lw-watch__text">{escape(i["text"])}</p>'
            f'<p class="lw-watch__source"><a href="{escape(i["source"]["href"])}"{NEW_TAB}>{escape(i["source"]["text"])}{icon("arrow")}{NEW_TAB_NOTE}</a></p></li>'
            for i in w["items"])
        return (f'<section class="lw-watch" id="law-watch" aria-labelledby="watch-title">'
                f'{section_head("", w["title"], w["lead"], heading_id="watch-title")}'
                f'<ol class="lw-watch__list">{cards}</ol><p class="lw-watch__checked">{escape(w["checked"])}</p></section>')
    items = "".join(
        f'<li class="watch__item"><div class="watch__meta"><span class="watch__where">{escape(i["where"])}</span>'
        f'<span class="status status--{i["state"]}">{escape(i["status"])}</span><span class="watch__date">{escape(i["date"])}</span></div>'
        f'<div class="watch__text"><h3 class="watch__title">{escape(i["title"])}</h3><p>{escape(i["text"])}</p>'
        f'<p class="watch__source">Source: <a href="{escape(i["source"]["href"])}"{NEW_TAB}>{escape(i["source"]["text"])}{NEW_TAB_NOTE}</a></p></div></li>'
        for i in w["items"])
    return (f'<section class="watch" id="law-watch" aria-labelledby="watch-title">'
            f'{section_head(letter, w["title"], w["lead"], heading_id="watch-title")}'
            f'<ol class="watch__list">{items}</ol><p class="watch__checked">{escape(w["checked"])}</p></section>')


def sources(letter="D"):
    """Official sources, grouped by where they apply."""
    s = LEARN["sources"]
    if is_new():
        cards = "".join(
            f'<div class="lw-sources__card"><h3 class="lw-sources__label">{escape(g["label"])}</h3><ul>'
            + "".join(f'<li><a href="{escape(i["href"])}"{NEW_TAB}>{escape(i["text"])}{icon("arrow")}{NEW_TAB_NOTE}</a>'
                      f'<span>{escape(i["what"])}</span></li>' for i in g["items"]) + "</ul></div>"
            for g in s["groups"])
        return (f'<section class="lw-sources" id="sources" aria-labelledby="sources-title">'
                f'{section_head("", s["title"], s["lead"], heading_id="sources-title")}'
                f'<div class="lw-sources__cards">{cards}</div></section>')
    groups = "".join(
        f'<div class="sources__group"><h3 class="sources__label">{escape(g["label"])}</h3><ul>'
        + "".join(f'<li><a href="{escape(i["href"])}"{NEW_TAB}>{escape(i["text"])}{NEW_TAB_NOTE}</a>'
                  f'<span>{escape(i["what"])}</span></li>' for i in g["items"]) + "</ul></div>"
        for g in s["groups"])
    return (f'<section class="sources" id="sources" aria-labelledby="sources-title">'
            f'{section_head(letter, s["title"], s["lead"], heading_id="sources-title")}'
            f'<div class="sources__groups">{groups}</div></section>')


PARTS = {"hero": hero, "watch": watch, "sources": sources}


def render(arg):
    part, _, letter = arg.partition(":")
    fn = PARTS[part]
    return fn(letter) if letter else fn()
