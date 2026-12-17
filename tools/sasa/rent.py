"""The Find a home sheet (/find-a-home/). One function per section; content lives in data/rent.json,
data/forms.json (the request form) and data/faq.json. Used from the page as {{rent:hero}}, {{rent:shared:B}} and so on.
No rents or prices on this sheet: rents change, so a price only ever appears on a listing."""
import json
from html import escape

from .components import faq, section_head
from .config import DATA, SITE, wa_url
from .forms import form
from .icons import icon
from .sheet_parts import calm_hero, keyed_split, protections, wa_action

RENT = json.loads((DATA / "rent.json").read_text(encoding="utf-8"))


def hero():
    h = RENT["hero"]
    return calm_hero("rent-hero-title", h["title"], h["lead"],
                     ("#request", h["request"], "clipboard", ""), wa_action(h["wa_label"], h["wa"]),
                     h["glance"], [(r["href"], r["name"], r["detail"]) for r in h["rows"]],
                     photo=h["photo"], eyebrow=h["eyebrow"])


def shared(letter="B"):
    """What is yours and what is shared in a shared house: the floor plan beside the lists (new look: cards)."""
    return keyed_split(letter, RENT["shared"], "plan", "what-you-rent")


def ready(letter="D"):
    """The documents to have ready, grouped by who needs them."""
    r = RENT["ready"]
    groups = "".join(
        f'<div class="ready__group"><h3 class="ready__label">{escape(g["label"])}</h3><ul class="ready__items">'
        + "".join(f"<li>{icon('check')}<span>{escape(i)}</span></li>" for i in g["items"]) + "</ul></div>"
        for g in r["groups"])
    return (f'<section class="ready" id="ready" aria-labelledby="ready-title">'
            f'{section_head(letter, r["title"], r["lead"], heading_id="ready-title")}'
            f'<div class="ready__groups">{groups}</div></section>')


def request(letter="E"):
    """The accommodation request: the form, with a quiet aside for people who would rather talk."""
    r, ph = RENT["request"], SITE["phones"]["uk"]
    aside = (f'<aside class="request__aside" aria-labelledby="request-aside-title">'
             f'<h3 class="request__aside-title" id="request-aside-title">{escape(r["aside_title"])}</h3>'
             f'<p>{escape(r["aside_text"])}</p>'
             f'<p class="request__number"><a href="tel:{ph["tel"]}">{escape(ph["display"])}</a></p>'
             f'<div class="actions"><a class="btn btn--line" href="{wa_url("uk", RENT["hero"]["wa"])}" data-wa="uk">{icon("whatsapp")}WhatsApp</a>'
             f'<a class="btn btn--line" href="tel:{ph["tel"]}">{icon("phone")}Call</a></div></aside>')
    return (f'<section class="request" id="request" aria-labelledby="request-title" data-hide-wa>'
            f'{section_head(letter, r["title"], r["lead"], heading_id="request-title")}'
            f'<div class="request__body"><div class="request__card">{form("request", r)}</div>{aside}</div></section>')


def protected(letter="F"):
    return protections(letter, RENT["protected"], "tenant-protection")


PARTS = {"hero": hero, "shared": shared, "ready": ready, "request": request, "protected": protected,
         "faq": lambda letter="G": faq(letter, "tenants", "Renting questions.")}


def render(arg):
    part, _, letter = arg.partition(":")
    fn = PARTS[part]
    return fn(letter) if letter else fn()
