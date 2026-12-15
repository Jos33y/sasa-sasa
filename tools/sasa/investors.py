"""The Investors sheet (/investors/). One function per section; content lives in data/investors.json,
data/guides.json (pages.investors) and data/faq.json. Used from the page as {{investors:hero}}, {{investors:how:B}} ...
Nothing here promises returns or finds deals: those stay off until Baba confirms them (see the data file)."""
import json
from html import escape

from .components import faq, founder, section_head
from .config import DATA, SITE
from .icons import icon
from .sheet_parts import calm_hero, keyed_split

INV = json.loads((DATA / "investors.json").read_text(encoding="utf-8"))
NEW_TAB = ' target="_blank" rel="noopener"'


def hero():
    h = INV["hero"]
    return calm_hero("investors-hero-title", h["title"], h["lead"],
                     (SITE["social"]["calendly"], h["book"], "calendar", NEW_TAB),
                     (SITE["social"]["telegram"], h["hub"], "telegram", NEW_TAB),
                     h["glance"], [(r["href"], r["name"], r["detail"]) for r in h["rows"]])


def how(letter="B"):
    """How rent to rent works: the site plan beside the three parties."""
    return keyed_split(letter, INV["how"], "siteplan", "how-it-works")


def rules(letter="C"):
    """The rules that apply, by country, with the official sources and the date they were checked."""
    r = INV["rules"]
    cols = "".join(
        f'<div class="rules__col"><h3 class="rules__label">{escape(c["label"])}</h3><dl class="rules__items">'
        + "".join(f'<div class="rules__item"><dt>{escape(i["title"])}</dt><dd>{escape(i["text"])}</dd></div>' for i in c["items"])
        + "</dl></div>" for c in r["columns"])
    sources = "".join(f'<li><a href="{escape(s["href"])}"{NEW_TAB}>{escape(s["text"])}'
                      f'<span class="visually-hidden"> (opens in a new tab)</span></a></li>' for s in r["sources"])
    return (f'<section class="rules" id="rules" aria-labelledby="rules-title">'
            f'{section_head(letter, r["title"], r["lead"], heading_id="rules-title")}'
            f'<div class="rules__cols">{cols}</div>'
            f'<div class="rules__foot"><p class="rules__checked">{escape(r["checked"])}</p>'
            f'<ul class="rules__sources" aria-label="Official sources">{sources}</ul></div></section>')


def consult(letter="D"):
    """The consultation: what to bring, who it is with, and the booking link. No price until it is confirmed."""
    c = INV["consult"]
    bring = "".join(f"<li>{icon('check')}<span>{escape(b)}</span></li>" for b in c["bring"])
    return (f'<section class="consult" id="consultation" aria-labelledby="consult-title">'
            f'{section_head(letter, c["title"], c["lead"], heading_id="consult-title")}'
            f'<div class="consult__body"><div class="consult__bring"><h3 class="consult__label">{escape(c["bring_label"])}</h3>'
            f'<ul class="consult__list">{bring}</ul></div>'
            f'<div class="consult__with">{founder()}'
            f'<a class="btn btn--solid" href="{SITE["social"]["calendly"]}"{NEW_TAB}>{icon("calendar")}{escape(c["book"])}'
            f'<span class="visually-hidden"> (opens Calendly in a new tab)</span></a></div></div></section>')


def hub(letter="E"):
    """The Investors Hub: one plain row with the join link."""
    h = INV["hub"]
    return (f'<section class="hub" id="hub" aria-labelledby="hub-title">'
            f'<div class="hub__row"><span class="callout" aria-hidden="true">{letter}</span>'
            f'<span class="hub__icon">{icon("telegram")}</span>'
            f'<div class="hub__text"><h2 class="hub__title" id="hub-title">{escape(h["title"])}</h2><p>{escape(h["text"])}</p></div>'
            f'<a class="btn btn--line" href="{SITE["social"]["telegram"]}"{NEW_TAB}>{escape(h["join"])}'
            f'<span class="visually-hidden"> (opens Telegram in a new tab)</span></a></div></section>')


PARTS = {"hero": hero, "how": how, "rules": rules, "consult": consult, "hub": hub,
         "faq": lambda letter="G": faq(letter, "investors", "Investor questions.")}


def render(arg):
    part, _, letter = arg.partition(":")
    fn = PARTS[part]
    return fn(letter) if letter else fn()
