"""Section patterns shared by the inner sheets (Landlords, Find a home, and the pages after them).

  calm_hero(...)       the opening: headline, lead, two actions, and a glass "at a glance" box
  keyed_split(...)     a drawing beside lists whose items light their part of the drawing (15-link-hover.js)
  protections(...)     registrations explained in plain words, with hexagon icons

Content always comes from a data file; these functions only decide the markup. Styles: src/css/38-sheet-parts.css.
"""
from html import escape

from . import drawing
from .components import section_head
from .config import wa_url
from .icons import icon


def calm_hero(hero_id, title, lead, primary, secondary, glance_title, rows):
    """primary and secondary are (href, label, icon name or "", extra attributes).
    rows are (href, name, detail): each row of the glance box links to the section that explains it."""
    def btn(spec, cls):
        href, label, ic, attrs = spec
        return f'<a class="btn {cls}" href="{href}"{attrs}>{icon(ic) if ic else ""}{escape(label)}</a>'

    items = "".join(f'<li><a href="{href}"><span class="glance__name">{escape(name)}</span>'
                    f'<span class="glance__detail">{escape(detail)}</span></a></li>' for href, name, detail in rows)
    return (f'<section class="calm-hero" aria-labelledby="{hero_id}">'
            f'<div class="calm-hero__copy"><h1 id="{hero_id}" class="calm-hero__title">{escape(title)}</h1>'
            f'<p class="calm-hero__lead">{escape(lead)}</p>'
            f'<div class="actions">{btn(primary, "btn--solid")}{btn(secondary, "btn--line")}</div></div>'
            f'<div class="calm-hero__side drafting-grid"><div class="glance glass"><p class="glass__title">{escape(glance_title)}</p>'
            f'<ul class="glance__rows">{items}</ul></div></div></section>')


def wa_action(label, text, team="uk"):
    """A WhatsApp button spec for calm_hero."""
    return (wa_url(team, text), label, "whatsapp", f' data-wa="{team}"')


def keyed_split(letter, data, drawing_name, section_id):
    """data: title, lead, groups [{label, swatch (sand, mint, sky or none), items [{key?, name}]}, note?, note_link?].
    Items with a key light the drawing parts carrying the same data-for. Groups without a swatch are plain lists."""
    def group(g):
        swatch = g.get("swatch", "none")
        items = "".join(
            (f'<li data-for="{escape(i["key"])}">' if i.get("key") else "<li>") + f'{escape(i["name"])}</li>'
            for i in g["items"])
        return (f'<div class="split__group split__group--{swatch}"><h3 class="split__label">{escape(g["label"])}</h3>'
                f'<ul class="split__items">{items}</ul></div>')

    link = data.get("note_link")
    more = f' <a href="{escape(link["href"])}">{escape(link["text"])}</a>' if link else ""
    note = f'<p class="split__note">{escape(data["note"])}{more}</p>' if data.get("note") else ""
    return (f'<section class="split" id="{section_id}" aria-labelledby="{section_id}-title" data-link-hover>'
            f'{section_head(letter, data["title"], data["lead"], heading_id=f"{section_id}-title")}'
            f'<div class="split__body"><div class="split__plan drafting-grid">{drawing.build(drawing_name)}</div>'
            f'<div class="split__lists">{"".join(group(g) for g in data["groups"])}{note}</div></div></section>')


def protections(letter, data, section_id):
    """data: title, lead, items [{icon, title, text, link?: {href, text}}]."""
    def text(i):
        link = i.get("link")
        more = f' <a href="{escape(link["href"])}">{escape(link["text"])}</a>' if link else ""
        return f'<p class="protect__text">{escape(i["text"])}{more}</p>'

    items = "".join(f'<li>{icon(i["icon"], "hex")}<div><h3 class="protect__title">{escape(i["title"])}</h3>{text(i)}</div></li>'
                    for i in data["items"])
    return (f'<section class="protect" id="{section_id}" aria-labelledby="{section_id}-title">'
            f'{section_head(letter, data["title"], data["lead"], heading_id=f"{section_id}-title")}'
            f'<ul class="protect__list">{items}</ul></section>')
