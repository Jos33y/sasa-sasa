"""The Landlords sheet (/uk-services/). One function per section; content lives in data/landlords.json and
data/faq.json. Used from the page as {{landlords:hero}}, {{landlords:options:B}} and so on."""
import json
from html import escape

from . import drawing
from .components import faq, section_head
from .config import DATA, wa_url
from .icons import icon

DATA_LL = json.loads((DATA / "landlords.json").read_text(encoding="utf-8"))


def hero():
    """A calm cover: the promise, the two actions, and the three options with their price at a glance."""
    h, items = DATA_LL["hero"], DATA_LL["options"]["items"]
    rows = "".join(
        f'<li><a href="#option-{o["key"]}"><span class="glance__name">{escape(o["name"])}</span>'
        f'<span class="glance__price">{escape(o["price"])}</span></a></li>' for o in items)
    return (f'<section class="ll-hero" aria-labelledby="ll-hero-title">'
            f'<div class="ll-hero__copy"><h1 id="ll-hero-title" class="ll-hero__title">{escape(h["title"])}</h1>'
            f'<p class="ll-hero__lead">{escape(h["lead"])}</p>'
            f'<div class="actions"><a class="btn btn--solid" href="{wa_url("uk", h["wa"])}" data-wa="uk">{icon("whatsapp")}Message us on WhatsApp</a>'
            f'<a class="btn btn--line" href="#options">{escape(h["compare"])}</a></div></div>'
            f'<div class="ll-hero__side drafting-grid"><div class="glance glass"><p class="glass__title">{escape(h["glance"])}</p>'
            f'<ul class="glance__rows">{rows}</ul></div></div></section>')


def options(letter="B"):
    """The comparison. One column per option; rows line up across columns with subgrid, and every value
    carries its own label, so the same markup reads as a table on wide screens and as cards on phones."""
    o = DATA_LL["options"]
    cols = []
    for it in o["items"]:
        rows = "".join(f'<div class="option__row"><dt>{escape(r["label"])}</dt><dd>{escape(it[r["key"]])}</dd></div>'
                       for r in o["rows"])
        cols.append(
            f'<article class="option" id="option-{it["key"]}" aria-labelledby="option-{it["key"]}-title">'
            f'<header class="option__head"><h3 class="option__name" id="option-{it["key"]}-title">{escape(it["name"])}</h3>'
            f'<p class="option__price">{escape(it["price"])}</p></header>'
            f'<dl class="option__rows">{rows}</dl>'
            f'<a class="option__ask" href="{wa_url("uk", it["wa"])}" data-wa="uk">{escape(it["ask"])}</a></article>')
    return (f'<section class="options" id="options" aria-labelledby="options-title">'
            f'{section_head(letter, o["title"], o["lead"], heading_id="options-title")}'
            f'<div class="options__grid" style="--rows:{len(o["rows"])};--span:{len(o["rows"]) + 2}">{"".join(cols)}</div></section>')


def split(letter="C"):
    """Who looks after what on guaranteed rent: the section drawing beside two plain lists."""
    s = DATA_LL["split"]

    def group(g, kind):
        items = "".join(f'<li data-for="{i["key"]}">{escape(i["name"])}</li>' for i in g["items"])
        return (f'<div class="split__group split__group--{kind}"><h3 class="split__label">{escape(g["label"])}</h3>'
                f'<ul class="split__items">{items}</ul></div>')

    return (f'<section class="split" aria-labelledby="split-title" data-link-hover>'
            f'{section_head(letter, s["title"], s["lead"], heading_id="split-title")}'
            f'<div class="split__body"><div class="split__plan drafting-grid">{drawing.build("section")}</div>'
            f'<div class="split__lists">{group(s["yours"], "yours")}{group(s["ours"], "ours")}</div></div></section>')


def steps(letter="D"):
    """How it starts: a real sequence, so the steps are numbered."""
    st = DATA_LL["steps"]
    items = "".join(
        f'<li class="step"><span class="step__no" aria-hidden="true">{n}</span>'
        f'<h3 class="step__title">{escape(i["title"])}</h3><p class="step__text">{escape(i["text"])}</p></li>'
        for n, i in enumerate(st["items"], 1))
    return (f'<section class="steps" aria-labelledby="steps-title">'
            f'{section_head(letter, st["title"], heading_id="steps-title")}'
            f'<ol class="steps__list">{items}</ol>'
            f'<p class="steps__note">{escape(st["looking"])}</p></section>')


def protected(letter="E"):
    """What each registration means for a landlord, in plain words."""
    p = DATA_LL["protected"]
    items = "".join(f'<li>{icon(i["icon"], "hex")}<div><h3 class="protect__title">{escape(i["title"])}</h3>'
                    f'<p class="protect__text">{escape(i["text"])}</p></div></li>' for i in p["items"])
    return (f'<section class="protect" aria-labelledby="protect-title">'
            f'{section_head(letter, p["title"], p["lead"], heading_id="protect-title")}'
            f'<ul class="protect__list">{items}</ul></section>')


PARTS = {"hero": hero, "options": options, "split": split, "steps": steps, "protected": protected,
         "faq": lambda letter="F": faq(letter, "landlords", "Landlord questions.")}


def render(arg):
    part, _, letter = arg.partition(":")
    fn = PARTS[part]
    return fn(letter) if letter else fn()
