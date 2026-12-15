"""The Landlords sheet (/uk-services/). One function per section; content lives in data/landlords.json and
data/faq.json. Used from the page as {{landlords:hero}}, {{landlords:options:B}} and so on."""
import json
from html import escape

from .components import faq, section_head
from .config import DATA, wa_url
from .sheet_parts import calm_hero, keyed_split, protections, wa_action

DATA_LL = json.loads((DATA / "landlords.json").read_text(encoding="utf-8"))


def hero():
    """A calm cover: the promise, the two actions, and the three options with their price at a glance."""
    h, items = DATA_LL["hero"], DATA_LL["options"]["items"]
    return calm_hero("ll-hero-title", h["title"], h["lead"],
                     wa_action("Message us on WhatsApp", h["wa"]), ("#options", h["compare"], "", ""),
                     h["glance"], [(f'#option-{o["key"]}', o["name"], o["price"]) for o in items])


def options(letter="B"):
    """The comparison. One column per option; rows line up across columns with subgrid, and every value
    carries its own label, so the same markup reads as a table on wide screens and as cards on phones."""
    o = DATA_LL["options"]
    cols = []
    for it in o["items"]:
        rows = "".join(f'<div class="option__row"><dt>{escape(r["label"])}</dt><dd>{escape(it[r["key"]])}</dd></div>'
                       for r in o["rows"])
        cols.append(
            f'<article class="option" id="option-{it["key"]}" data-panel aria-labelledby="option-{it["key"]}-title">'
            f'<header class="option__head"><h3 class="option__name" id="option-{it["key"]}-title">{escape(it["name"])}</h3>'
            f'<p class="option__price">{escape(it["price"])}</p></header>'
            f'<dl class="option__rows">{rows}</dl>'
            f'<a class="option__ask" href="{wa_url("uk", it["wa"])}" data-wa="uk">{escape(it["ask"])}</a></article>')
    # Phones: a switch shows one option at a time (17-switch.js). Without script every option shows.
    switch = "".join(f'<button type="button" class="switch__btn" data-show="option-{it["key"]}" '
                     f'aria-pressed="{"true" if n == 0 else "false"}">{escape(it["name"])}</button>'
                     for n, it in enumerate(o["items"]))
    return (f'<section class="options" id="options" aria-labelledby="options-title" data-switch>'
            f'{section_head(letter, o["title"], o["lead"], heading_id="options-title")}'
            f'<div class="switch" role="group" aria-label="Show one option">{switch}</div>'
            f'<div class="options__grid" style="--rows:{len(o["rows"])};--span:{len(o["rows"]) + 2}">{"".join(cols)}</div></section>')


def split(letter="C"):
    """Who looks after what on guaranteed rent: the section drawing beside the owner's and our lists."""
    return keyed_split(letter, DATA_LL["split"], "section", "who-looks-after")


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
    return protections(letter, DATA_LL["protected"], "protected")


PARTS = {"hero": hero, "options": options, "split": split, "steps": steps, "protected": protected,
         "faq": lambda letter="F": faq(letter, "landlords", "Landlord questions.")}


def render(arg):
    part, _, letter = arg.partition(":")
    fn = PARTS[part]
    return fn(letter) if letter else fn()
