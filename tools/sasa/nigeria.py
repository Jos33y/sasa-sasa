"""The Nigeria sheet (/nigeria-services/). One function per section; content lives in data/nigeria.json,
data/listings.json (Lagos) and data/faq.json. Used from the page as {{nigeria:hero}}, {{nigeria:abroad:B}} ...
The hero carries the one Lagos picture on the site: the Lekki-Ikoyi Link Bridge (new look: a licensed photo of it),
with the glance box over it."""
import json
from html import escape

from .components import faq, section_head
from .config import DATA, wa_url
from .icons import icon
from .sheet_parts import calm_hero, numbered_steps, protections, wa_action

NG = json.loads((DATA / "nigeria.json").read_text(encoding="utf-8"))


def hero():
    h = NG["hero"]
    return calm_hero("nigeria-hero-title", h["title"], h["lead"],
                     wa_action(h["lagos"], h["lagos_wa"], "ng"), (wa_url("uk", h["uk_wa"]), h["uk"], "", ' data-wa="uk"'),
                     h["glance"], [(r["href"], r["name"], r["detail"]) for r in h["rows"]], "bridges:lekki",
                     photo=h["photo"], eyebrow=h["eyebrow"])


def abroad(letter="B"):
    """Owning from abroad: the four steps that answer 'who looks after it when I am not there?'."""
    return numbered_steps(letter, NG["abroad"], "from-abroad")


def services(letter="C"):
    """What we do in Lagos: one plain line per service, no prices. Each service has an icon tile from the shared set."""
    s = NG["services"]
    rows = "".join(f'<div class="ng-services__row"><dt><span class="ng-services__icon">{icon(i["icon"])}</span>'
                   f'<span class="ng-services__name">{escape(i["name"])}</span></dt><dd>{escape(i["text"])}</dd></div>' for i in s["items"])
    return (f'<section class="ng-services" id="services" aria-labelledby="services-title">'
            f'{section_head(letter, s["title"], heading_id="services-title")}'
            f'<dl class="ng-services__list">{rows}</dl></section>')


def areas(letter="D"):
    """Where in Lagos: the areas, plain, with one ask on the Lagos team's WhatsApp."""
    a = NG["areas"]
    items = "".join(
        f'<li><span class="ng-areas__pin">{icon("pin")}</span><span class="ng-areas__name">{escape(i["name"])}</span>'
        + (f'<span class="ng-areas__towns">{escape(i["towns"])}</span>' if i["towns"] else "") + "</li>"
        for i in a["items"])
    return (f'<section class="ng-areas" id="areas" aria-labelledby="areas-title">'
            f'{section_head(letter, a["title"], a["lead"], heading_id="areas-title")}'
            f'<ul class="ng-areas__list">{items}</ul>'
            f'<p class="ng-areas__ask"><a class="btn btn--line" href="{wa_url("ng", a["ask_wa"])}" data-wa="ng">{escape(a["ask"])}</a></p></section>')


def protected(letter="F"):
    return protections(letter, NG["protected"], "registered")


PARTS = {"hero": hero, "abroad": abroad, "services": services, "areas": areas, "protected": protected,
         "faq": lambda letter="G": faq(letter, "nigeria", "Questions about Lagos.")}


def render(arg):
    part, _, letter = arg.partition(":")
    fn = PARTS[part]
    return fn(letter) if letter else fn()
