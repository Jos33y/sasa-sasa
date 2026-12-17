"""Section patterns shared by the inner sheets (Landlords, Find a home, and the pages after them).

  calm_hero(...)       the opening: headline, lead, two actions, and a glass "at a glance" box (optionally over a drawing)
  numbered_steps(...)  a real sequence, numbered
  keyed_split(...)     a drawing beside lists whose items light their part of the drawing (15-link-hover.js)
  protections(...)     registrations explained in plain words, with hexagon icons

Content always comes from a data file; these functions only decide the markup. Styles: src/css/38-sheet-parts.css.
On pages with the new look (look.py) each pattern writes its new-house-style markup instead (nh- classes, styles in
src/css/50-look.css): a photo hero, plain lists instead of drawings, plain numbers and icons, no drafting grid.
"""
from html import escape

from . import drawing
from .components import section_head
from .config import wa_url
from .icons import icon
from .look import is_new


def _btn(spec, cls):
    href, label, ic, attrs = spec
    return f'<a class="btn {cls}" href="{href}"{attrs}>{icon(ic) if ic else ""}{escape(label)}</a>'


def calm_hero(hero_id, title, lead, primary, secondary, glance_title, rows, drawing_name="", photo=None, eyebrow=""):
    """primary and secondary are (href, label, icon name or "", extra attributes).
    rows are (href, name, detail): each row of the glance box links to the section that explains it.
    drawing_name puts a drawing in the side panel, with the glance box floating over its lower edge (Nigeria).
    New look: photo is a dict (src without extension, alt) for the photo on the right, with the glance box as a
    dark panel over its corner; eyebrow is the small line above the title. drawing_name is ignored."""
    if is_new():
        return _photo_hero(hero_id, title, lead, primary, secondary, glance_title, rows, photo, eyebrow)
    btn = _btn

    art = f'<div class="calm-hero__art">{drawing.build(drawing_name)}</div>' if drawing_name else ""
    side_cls = " calm-hero__side--drawing" if drawing_name else ""
    items = "".join(f'<li><a href="{href}"><span class="glance__name">{escape(name)}</span>'
                    f'<span class="glance__detail">{escape(detail)}</span></a></li>' for href, name, detail in rows)
    return (f'<section class="calm-hero" aria-labelledby="{hero_id}">'
            f'<div class="calm-hero__copy"><h1 id="{hero_id}" class="calm-hero__title">{escape(title)}</h1>'
            f'<p class="calm-hero__lead">{escape(lead)}</p>'
            f'<div class="actions">{btn(primary, "btn--solid")}{btn(secondary, "btn--line")}</div></div>'
            f'<div class="calm-hero__side drafting-grid{side_cls}">{art}<div class="glance glass"><p class="glass__title">{escape(glance_title)}</p>'
            f'<ul class="glance__rows">{items}</ul></div></div></section>')


def _photo_hero(hero_id, title, lead, primary, secondary, glance_title, rows, photo, eyebrow):
    """The new-look opening, the same layout as Home: copy on the left, a real photo on the right with the
    glance panel layered over its lower corner. The photo is 1320 x 880, WebP with a JPEG fallback."""
    if not photo:
        raise SystemExit(f"{hero_id}: a page on the new look needs a hero photo (photo=...)")
    items = "".join(f'<li><a href="{href}"><span>{escape(name)}</span><strong>{escape(detail)}</strong></a></li>'
                    for href, name, detail in rows)
    top = f'<p class="nh-eyebrow">{escape(eyebrow)}</p>' if eyebrow else ""
    return (f'<section class="nh-hero" aria-labelledby="{hero_id}"><div class="nh-hero__inner">'
            f'<div class="nh-hero__copy">{top}<h1 id="{hero_id}" class="nh-hero__title">{escape(title.rstrip(" ."))}</h1>'
            f'<p class="nh-hero__lead">{escape(lead)}</p>'
            f'<div class="actions">{_btn(primary, "btn--solid")}{_btn(secondary, "btn--line")}</div></div>'
            f'<div class="nh-hero__media"><picture><source srcset="{photo["src"]}.webp" type="image/webp">'
            f'<img class="nh-hero__photo" src="{photo["src"]}.jpg" alt="{escape(photo["alt"])}" width="1320" height="880"></picture>'
            f'<aside class="nh-promise nh-glance" aria-label="{escape(glance_title)}">'
            f'<p class="nh-promise__eyebrow">{escape(glance_title)}</p><ul class="nh-glance__rows">{items}</ul></aside>'
            f'</div></div></section>')


def plain_hero(hero_id, title, lead_html, crumbs=(), facts=None, extra=""):
    """New look: the header for pages without a photo (guides, FAQ, privacy, 404). Title and lead on the soft
    green; optional breadcrumb [(href or "", label)], a white facts card (label, [(name, value)]) beside them,
    and extra markup under the lead (the FAQ search). lead_html is already escaped. Styles: nh-head in 50-look.css."""
    nav = ""
    if crumbs:
        nav = ('<nav class="crumbs" aria-label="Breadcrumb"><ol>'
               + "".join(f'<li><a href="{h}">{escape(label)}</a></li>' if h else f'<li aria-current="page">{escape(label)}</li>'
                         for h, label in crumbs) + '</ol></nav>')
    aside = ""
    if facts:
        label, rows = facts
        aside = (f'<aside class="nh-head__facts" aria-label="{escape(label)}"><p class="nh-head__label">{escape(label)}</p>'
                 f'<dl>{"".join(f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>" for k, v in rows)}</dl></aside>')
    return (f'<section class="nh-head{" nh-head--facts" if aside else ""}" aria-labelledby="{hero_id}"><div class="nh-head__inner">'
            f'<div class="nh-head__copy">{nav}<h1 class="nh-head__title" id="{hero_id}">{escape(title.rstrip(" ."))}</h1>'
            f'<p class="nh-head__lead">{lead_html}</p>{extra}</div>{aside}</div></section>')


def trust_strip(name):
    """New look: the soft-green strip of registrations under the hero. The list for each page is in
    data/site.json, trust.strips (Home shows the Lagos bodies too; Landlords shows the UK ones and the insurers)."""
    from .config import SITE
    items = "".join(f"<li>{escape(i)}</li>" for i in SITE["trust"]["strips"][name])
    return (f'<section class="nh-trust" aria-label="Accreditations and insurers"><div class="nh-trust__inner">'
            f'<span class="nh-trust__label">Accredited and insured</span>'
            f'<ul class="nh-trust__badges">{items}</ul></div></section>')


def wa_action(label, text, team="uk"):
    """A WhatsApp button spec for calm_hero."""
    return (wa_url(team, text), label, "whatsapp", f' data-wa="{team}"')


def numbered_steps(letter, data, section_id):
    """A real sequence, so the steps are numbered. data: title, lead?, items [{title, text}], note?, note_link?."""
    link = data.get("note_link")
    more = f' <a href="{escape(link["href"])}">{escape(link["text"])}</a>' if link else ""
    if is_new():
        items = "".join(
            f'<li class="nh-step"><span class="nh-step__no" aria-hidden="true">{n}</span>'
            f'<h3 class="nh-step__title">{escape(i["title"])}</h3><p class="nh-step__text">{escape(i["text"])}</p></li>'
            for n, i in enumerate(data["items"], 1))
        note = f'<p class="nh-steps__note">{escape(data["note"])}{more}</p>' if data.get("note") else ""
        return (f'<section class="nh-steps" id="{section_id}" aria-labelledby="{section_id}-title">'
                f'{section_head(letter, data["title"], data.get("lead", ""), heading_id=f"{section_id}-title")}'
                f'<ol class="nh-steps__list">{items}</ol>{note}</section>')
    items = "".join(
        f'<li class="step"><span class="step__no" aria-hidden="true">{n}</span>'
        f'<h3 class="step__title">{escape(i["title"])}</h3><p class="step__text">{escape(i["text"])}</p></li>'
        for n, i in enumerate(data["items"], 1))
    note = f'<p class="steps__note">{escape(data["note"])}{more}</p>' if data.get("note") else ""
    return (f'<section class="steps" id="{section_id}" aria-labelledby="{section_id}-title">'
            f'{section_head(letter, data["title"], data.get("lead", ""), heading_id=f"{section_id}-title")}'
            f'<ol class="steps__list">{items}</ol>{note}</section>')


def keyed_split(letter, data, drawing_name, section_id):
    """data: title, lead, groups [{label, swatch (sand, mint, sky or none), items [{key?, name}]}, note?, note_link?].
    Items with a key light the drawing parts carrying the same data-for. Groups without a swatch are plain lists.
    New look: no drawing. The groups sit side by side as two cards, the mint group on soft green."""
    if is_new():
        return _split_cards(letter, data, section_id)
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


def _split_cards(letter, data, section_id):
    def group(g):
        items = "".join(f'<li>{icon("check")}<span>{escape(i["name"])}</span></li>' for i in g["items"])
        return (f'<div class="nh-split__group nh-split__group--{g.get("swatch", "none")}">'
                f'<h3 class="nh-split__label">{escape(g["label"])}</h3><ul class="nh-split__items">{items}</ul></div>')

    link = data.get("note_link")
    more = f' <a href="{escape(link["href"])}">{escape(link["text"])}</a>' if link else ""
    note = f'<p class="nh-split__note">{escape(data["note"])}{more}</p>' if data.get("note") else ""
    return (f'<section class="nh-split" id="{section_id}" aria-labelledby="{section_id}-title">'
            f'{section_head(letter, data["title"], data["lead"], heading_id=f"{section_id}-title")}'
            f'<div class="nh-split__groups">{"".join(group(g) for g in data["groups"])}</div>{note}</section>')


def protections(letter, data, section_id):
    """data: title, lead, items [{icon, title, text, link?: {href, text}}].
    New look: cards with a plain icon on soft green instead of the hexagon frame."""
    def text(i, cls="protect__text"):
        link = i.get("link")
        more = f' <a href="{escape(link["href"])}">{escape(link["text"])}</a>' if link else ""
        return f'<p class="{cls}">{escape(i["text"])}{more}</p>'

    if is_new():
        items = "".join(f'<li class="nh-protect__item"><span class="nh-protect__icon">{icon(i["icon"])}</span>'
                        f'<h3 class="nh-protect__title">{escape(i["title"])}</h3>{text(i, "nh-protect__text")}</li>'
                        for i in data["items"])
        return (f'<section class="nh-protect" id="{section_id}" aria-labelledby="{section_id}-title">'
                f'{section_head(letter, data["title"], data["lead"], heading_id=f"{section_id}-title")}'
                f'<ul class="nh-protect__list">{items}</ul></section>')
    items = "".join(f'<li>{icon(i["icon"], "hex")}<div><h3 class="protect__title">{escape(i["title"])}</h3>{text(i)}</div></li>'
                    for i in data["items"])
    return (f'<section class="protect" id="{section_id}" aria-labelledby="{section_id}-title">'
            f'{section_head(letter, data["title"], data["lead"], heading_id=f"{section_id}-title")}'
            f'<ul class="protect__list">{items}</ul></section>')
