"""Reusable page components. Pages call them through placeholders (see render.py)."""
from html import escape

from .config import SITE

MONTHS = ["January", "February", "March", "April", "May", "June"]
TICK = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3 3 7-7"/></svg>'


def ledger(start=6.0, step=0.35):
    """Glass panel: an example guaranteed rent ledger that ticks Paid month by month."""
    rows = "".join(f'<li><span>{m}</span><span class="ledger__paid" style="--r:{start + k * step:.2f}s">{TICK}Paid</span></li>'
                   for k, m in enumerate(MONTHS))
    return (f'<aside class="glass ledger" aria-label="Example guaranteed rent ledger">'
            f'<h2 class="glass__title">Guaranteed rent</h2><p class="glass__note">Example landlord ledger</p>'
            f'<ul class="ledger__rows">{rows}</ul></aside>')


def founder(size=80):
    f = SITE["founder"]
    return (f'<div class="founder"><picture class="avatar">'
            f'<source srcset="{f["photo"]}-avatar.webp" type="image/webp">'
            f'<img src="{f["photo"]}-avatar.jpg" alt="{escape(f["name"])}" width="{size}" height="{size}"></picture>'
            f'<div><strong>{escape(f["name"])}</strong><span>Founder. {escape(f["credentials"])}</span></div></div>')


def section_head(letter, title, lead="", sheet_key="home", level=2, heading_id=""):
    """Section header with a drawing callout bubble: the detail letter over the sheet number."""
    from .config import sheet_number
    no = sheet_number(sheet_key)[0] if sheet_number(sheet_key) else ""
    lead_html = f'<p class="section-head__lead">{escape(lead)}</p>' if lead else ""
    id_attr = f' id="{heading_id}"' if heading_id else ""
    return (f'<header class="section-head"><span class="callout" aria-hidden="true"><b>{letter}</b><i>{no}</i></span>'
            f'<div><h{level} class="section-head__title"{id_attr}>{escape(title)}</h{level}>{lead_html}</div></header>')


def journey(letter="D"):
    """Home: where we work. One panel per area: the facts first (name, what we offer, towns, a way to ask),
    the area's bridge drawn beside them. A list of areas at the top doubles as navigation."""
    import json
    from . import drawing
    from .config import DATA, wa_url
    data = json.loads((DATA / "areas.json").read_text(encoding="utf-8"))
    intro, areas = data["intro"], data["areas"]
    panels = []
    for i, a in enumerate(areas, 1):
        towns = "".join(f"<li>{escape(t)}</li>" for t in a["towns"])
        ask = f"Hello SASA Properties, I would like to ask about property in {a['ask']}."
        panels.append(
            f'<article class="journey__panel" id="area-{a["key"]}" aria-labelledby="area-{a["key"]}-title">'
            f'<div class="journey__layout"><div class="journey__info">'
            f'<span class="callout callout--sm" aria-hidden="true"><b>{i}</b><i>{letter}</i></span>'
            f'<h3 class="journey__name" id="area-{a["key"]}-title">{escape(a["name"])}</h3>'
            f'<p class="journey__line">{escape(a["line"])}</p>'
            f'<ul class="journey__towns" aria-label="Areas covered in {escape(a["name"])}">{towns}</ul>'
            f'<a class="journey__ask" href="{wa_url("ng" if a["key"] == "lekki" else "uk", ask)}" '
            f'data-wa="{"ng" if a["key"] == "lekki" else "uk"}">Ask about {escape(a["ask"])}</a></div>'
            f'<figure class="journey__drawing">{drawing.build("bridges:" + a["key"])}'
            f'<figcaption>{escape(a["bridge"])}, {escape(a["distance"])} from {escape(a["from"])}</figcaption>'
            f'</figure></div></article>')
    stops = "".join(f'<li><button type="button" data-stop="{i}" aria-controls="area-{a["key"]}">{escape(a["name"])}</button></li>'
                    for i, a in enumerate(areas))
    return (f'<section class="journey" aria-labelledby="journey-title" data-journey>'
            f'<div class="journey__sticky"><div class="journey__head">'
            f'{section_head(letter, intro["title"], intro["lead"], heading_id="journey-title")}'
            f'<ol class="journey__stops" aria-label="Go to an area">{stops}</ol></div>'
            f'<div class="journey__viewport" tabindex="0" role="region" aria-label="Areas we cover, scroll sideways">'
            f'<div class="journey__track">{"".join(panels)}</div></div></div></section>')


def audiences(letter="B"):
    """Home: one door per visitor. The whole card is the link; hovering or focusing it opens the door."""
    import json
    from . import drawing
    from .config import DATA
    data = json.loads((DATA / "audiences.json").read_text(encoding="utf-8"))
    cards = "".join(
        f'<li><a class="door-card" href="{a["link"]}">'
        f'<span class="door-card__door">{drawing.build("doors:" + a["key"])}</span>'
        f'<span class="door-card__body"><span class="door-card__title">{escape(a["title"])}</span>'
        f'<span class="door-card__fact">{escape(a["fact"])}</span>'
        f'<span class="door-card__detail">{escape(a["detail"])}</span>'
        f'<span class="door-card__cta">{escape(a["cta"])}</span></span></a></li>'
        for a in data["audiences"])
    return (f'<section class="doors" aria-labelledby="doors-title">'
            f'{section_head(letter, data["title"], data["lead"], heading_id="doors-title")}'
            f'<ul class="doors__grid">{cards}</ul></section>')


def story(letter="C"):
    """Home: a year on guaranteed rent. A sticky drawing on one side, five steps scrolling past on the other.
    src/js/16-story.js sets data-step on the section and marks months paid in the ledger."""
    import json
    from . import drawing
    from .config import DATA, wa_url
    data = json.loads((DATA / "story.json").read_text(encoding="utf-8"))
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    cells = "".join(f'<li><span>{m}</span><span class="ledger12__tick">{TICK}<span class="visually-hidden">paid</span></span></li>'
                    for m in months)
    steps = "".join(
        f'<li class="story__step" data-step="{i}" data-month="{s["month"]}">'
        f'<p class="story__month">Month {s["month"]}</p><h3 class="story__title">{escape(s["title"])}</h3>'
        f'<p class="story__text">{escape(s["text"])}</p></li>'
        for i, s in enumerate(data["steps"], 1))
    cta = data["cta"]
    return (f'<section class="story" aria-labelledby="story-title" data-story>'
            f'{section_head(letter, data["title"], data["lead"], heading_id="story-title")}'
            f'<div class="story__body"><div class="story__stage plays drafting-grid">{drawing.build("story")}'
            f'<aside class="glass ledger12" aria-label="Example rent ledger, months paid">'
            f'<h3 class="glass__title">Rent ledger</h3><p class="glass__note">Example landlord, guaranteed rent</p>'
            f'<ol class="ledger12__grid">{cells}</ol></aside></div>'
            f'<div class="story__steps"><ol>{steps}</ol>'
            f'<div class="actions story__actions"><a class="btn btn--solid" href="{wa_url("uk", cta["wa"])}" data-wa="uk">{escape(cta["text"])}</a>'
            f'<a class="btn btn--line" href="/uk-services/">How guaranteed rent works</a></div></div></div></section>')


def founder_section(letter="E"):
    """Home: the founder and what clients say. People first: a real portrait, plain words, real names."""
    import json
    from .config import DATA
    data = json.loads((DATA / "people.json").read_text(encoding="utf-8"))
    f = SITE["founder"]
    creds = "".join(f"<li>{escape(c)}</li>" for c in data["credentials"])
    bio = "".join(f"<p>{escape(p)}</p>" for p in data["bio"])
    links = "".join(f'<a class="btn btn--line" href="{SITE["social"][l["site"]]}" target="_blank" rel="noopener">{escape(l["text"])}</a>'
                    for l in data["links"])
    quotes = "".join(
        f'<figure class="quote"><blockquote><p>{escape(t["quote"])}</p></blockquote>'
        f'<figcaption><strong>{escape(t["name"])}</strong><span>{escape(t["role"])}</span></figcaption></figure>'
        for t in data["testimonials"])
    return (f'<section class="people" aria-labelledby="people-title">'
            f'{section_head(letter, data["title"], heading_id="people-title")}'
            f'<div class="people__founder">'
            f'<figure class="people__portrait"><picture>'
            f'<source srcset="{f["photo"]}.webp" type="image/webp">'
            f'<img src="{f["photo"]}.jpg" alt="Babatunde Agbosasa, founder of SASA Properties" width="960" height="1200" loading="lazy" decoding="async">'
            f'</picture><figcaption>Founder of SASA Properties</figcaption></figure>'
            f'<div class="people__about"><h3 class="people__name">{escape(f["name"])}</h3>'
            f'<ul class="people__creds" aria-label="Qualifications">{creds}</ul>'
            f'<div class="people__bio">{bio}</div><div class="actions">{links}</div></div></div>'
            f'<h3 class="people__subtitle">{escape(data["testimonials_title"])}</h3>'
            f'<div class="people__quotes">{quotes}</div></section>')
