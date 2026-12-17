"""The FAQ hub (/faq/): every question in data/faq.json, grouped by audience, with filters and a search
(src/js/22-faq.js). Without script every group shows in full. Each answer has its own address (#q-...), so a
single answer can be sent on WhatsApp. Page words: data/faq_page.json. Used as {{faq_page:hero}} and {{faq_page:list:B}}.
New look: the shared plain header (sheet_parts.plain_hero) with the search and filters under the lead."""
import json
import re
from html import escape

from .components import faq_questions, faq_schema, section_head
from .config import DATA, wa_url
from .icons import icon
from .look import is_new
from .sheet_parts import plain_hero

PAGE = json.loads((DATA / "faq_page.json").read_text(encoding="utf-8"))


def _slug(text):
    return "q-" + re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60].rstrip("-")


def hero():
    p = PAGE
    buttons = [f'<button type="button" class="faq-filter__btn" data-filter="all" aria-pressed="true">{escape(p["all"])}</button>']
    buttons += [f'<button type="button" class="faq-filter__btn" data-filter="{g["key"]}" aria-pressed="false">{escape(g["label"])}</button>'
                for g in p["groups"]]
    tools = (f'<div class="faq-tools" data-faq-tools hidden>'
             f'<div class="faq-search"><label class="faq-search__label" for="faq-search">{escape(p["search_label"])}</label>'
             f'<div class="faq-search__box">{icon("search")}<input id="faq-search" type="search" autocomplete="off" '
             f'placeholder="{escape(p["search_placeholder"])}" data-faq-search></div></div>'
             f'<div class="faq-filter" role="group" aria-label="{escape(p["filter_label"])}">{"".join(buttons)}</div></div>')
    if is_new():
        return plain_hero("faq-hero-title", p["title"], escape(p["lead"]), extra=tools)
    return (f'<section class="faq-hero" aria-labelledby="faq-hero-title">'
            f'<h1 class="faq-hero__title" id="faq-hero-title">{escape(p["title"])}</h1>'
            f'<p class="faq-hero__lead">{escape(p["lead"])}</p>{tools}</section>')


def listing(letter="B"):
    qs = faq_questions()
    seen, groups = set(), []
    for g in PAGE["groups"]:
        items = []
        for q in (q for q in qs if g["key"] in q["audience"]):
            qid = _slug(q["q"])
            while qid in seen:
                qid += "-2"
            seen.add(qid)
            items.append(
                f'<details class="faq__item" id="{qid}" data-faq-item><summary>{escape(q["q"])}</summary>'
                f'<p>{escape(q["a"])}</p><a class="faq__link" href="#{qid}">{escape(PAGE["link_text"])}'
                f'<span class="visually-hidden">: {escape(q["q"])}</span></a></details>')
        more = (f'<a class="faq-group__more" href="{g["more"]["href"]}">{escape(g["more"]["text"])}{icon("arrow")}</a>'
                if g.get("more") else "")
        groups.append(
            f'<section class="faq-group" id="{g["key"]}" data-faq-group="{g["key"]}" aria-labelledby="faq-g-{g["key"]}">'
            f'<div class="faq-group__head"><h2 class="faq-group__title" id="faq-g-{g["key"]}">{escape(g["label"])}</h2>{more}</div>'
            f'<div class="faq__list">{"".join(items)}</div></section>')
    empty = (f'<div class="faq-empty" data-faq-empty hidden><p>{escape(PAGE["empty"])}</p>'
             f'<a class="btn btn--solid" href="{wa_url("uk")}" data-wa="uk">{icon("whatsapp")}{escape(PAGE["empty_cta"])}</a></div>')
    head = section_head(letter, "All questions.", heading_id="faq-all-title").replace('class="section-head"', 'class="section-head visually-hidden"')
    return (f'<section class="faq-all" aria-labelledby="faq-all-title">{head}'
            f'<p class="visually-hidden" aria-live="polite" data-faq-status></p>{"".join(groups)}{empty}{faq_schema(qs)}</section>')


PARTS = {"hero": hero, "list": listing}


def render(arg):
    part, _, letter = arg.partition(":")
    fn = PARTS[part]
    return fn(letter) if letter else fn()
