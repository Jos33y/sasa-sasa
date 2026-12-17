"""Reusable page components. Pages call them through placeholders (see render.py)."""
from html import escape

from .config import SITE
from .look import is_new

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


PORTRAIT_WIDTHS = (480, 720, 960)  # founder-480, founder-720 and founder (960) in public/assets/img/photos/


def portrait(alt, sizes):
    """The founder's portrait (4:5) at three widths, WebP with a JPEG fallback. sizes says how wide it shows,
    so a phone downloads the 480px file and a laptop the 720px one instead of the full 960px original."""
    base = SITE["founder"]["photo"]

    def srcset(ext):
        return ", ".join(f'{base}{"" if w == 960 else f"-{w}"}.{ext} {w}w' for w in PORTRAIT_WIDTHS)
    return (f'<picture><source type="image/webp" srcset="{srcset("webp")}" sizes="{sizes}">'
            f'<img src="{base}-720.jpg" srcset="{srcset("jpg")}" sizes="{sizes}" alt="{escape(alt)}" '
            f'width="960" height="1200" loading="lazy" decoding="async"></picture>')


def section_head(letter, title, lead="", level=2, heading_id=""):
    """Section header with a drawing callout bubble carrying the detail letter.
    (The sheet number was dropped from the bubble: repeated as 01 on every section, it read as a mistake.)
    New look: no bubble at all."""
    lead_html = f'<p class="section-head__lead">{escape(lead)}</p>' if lead else ""
    id_attr = f' id="{heading_id}"' if heading_id else ""
    bubble = "" if is_new() else f'<span class="callout" aria-hidden="true">{letter}</span>'
    return (f'<header class="section-head">{bubble}'
            f'<div><h{level} class="section-head__title"{id_attr}>{escape(title.rstrip(" ."))}</h{level}>{lead_html}</div></header>')


def areas(letter="D"):
    """Home: where we work. Plain text: each area with who it is for, the towns, and a way to ask."""
    import json
    from .config import DATA, wa_url
    data = json.loads((DATA / "areas.json").read_text(encoding="utf-8"))
    intro = data["intro"]
    items = []
    for a in data["areas"]:
        towns = "".join(f"<li>{escape(t)}</li>" for t in a["towns"])
        ask = f"Hello SASA Properties, I would like to ask about property in {a['ask']}."
        items.append(
            f'<li class="area" id="area-{a["key"]}"><h3 class="area__name">{escape(a["name"])}</h3>'
            f'<p class="area__line">{escape(a["line"])}</p>'
            f'<ul class="area__towns" aria-label="Places we cover in {escape(a["name"])}">{towns}</ul>'
            f'<a class="area__ask" href="{wa_url(a["team"], ask)}" data-wa="{a["team"]}">Ask about {escape(a["ask"])}</a></li>')
    return (f'<section class="areas" aria-labelledby="areas-title">'
            f'{section_head(letter, intro["title"], intro["lead"], heading_id="areas-title")}'
            f'<ul class="areas__list">{"".join(items)}</ul></section>')


def guides(letter="F", page=""):
    """The free guides. One row per guide; the whole row is the link. page ("investors") uses that page's
    title, lead and guide list from data/guides.json "pages"."""
    import json
    from .config import DATA
    from .icons import icon
    data = json.loads((DATA / "guides.json").read_text(encoding="utf-8"))
    if page:
        p = data["pages"][page]
        data = {**data, "title": p["title"], "lead": p["lead"], "guides": [g for g in data["guides"] if g["key"] in p["keys"]],
                "all": None if p.get("hide_all") else data["all"]}
    if is_new():
        return _guide_cards(data)
    rows = "".join(
        f'<li><a class="guide-row" href="{g["path"]}"><span class="guide-row__title">{escape(g["title"])}</span>'
        f'<span class="guide-row__line">{escape(g["line"])}</span>'
        f'<span class="guide-row__where">{escape(g["where"])}</span>'
        f'<span class="guide-row__go">Read the guide{icon("arrow")}</span></a></li>'
        for g in data["guides"])
    return (f'<section class="guides" id="guides" aria-labelledby="guides-title">'
            f'{section_head(letter, data["title"], data["lead"], heading_id="guides-title")}'
            f'<ul class="guides__list">{rows}</ul>'
            + (f'<p class="guides__all"><a href="{data["all"]["path"]}">{escape(data["all"]["text"])}</a></p>' if data["all"] else "")
            + '</section>')


def _guide_cards(data):
    """New look: the guides as publication cards. Icon tile, where it applies, title, one line, then the
    reading time and the date the facts were checked (from the guide file itself, see guide.summary)."""
    from .guide import summary
    from .icons import icon

    def card(g):
        facts = summary(g["key"])
        foot = (f'<span class="nh-guide__meta">{facts[0]} min read' + (f' · Checked {escape(facts[1])}' if facts[1] else "") + '</span>'
                if facts else "")
        return (f'<li><a class="nh-guide" href="{g["path"]}"><span class="nh-guide__top"><span class="nh-guide__icon">{icon(g["icon"])}</span>'
                f'<span class="nh-guide__where">{escape(g["where"])}</span></span>'
                f'<span class="nh-guide__title">{escape(g["title"])}</span><span class="nh-guide__line">{escape(g["line"])}</span>'
                f'<span class="nh-guide__foot">{foot}<span class="nh-guide__go" aria-hidden="true">{icon("arrow")}</span></span></a></li>')
    return (f'<section class="nh-guides" id="guides" aria-labelledby="guides-title">'
            f'{section_head("", data["title"], data["lead"], heading_id="guides-title")}'
            f'<ul class="nh-guides__list">{"".join(card(g) for g in data["guides"])}</ul>'
            + (f'<p class="nh-guides__all"><a href="{data["all"]["path"]}">{escape(data["all"]["text"])}{icon("arrow")}</a></p>' if data["all"] else "")
            + '</section>')


def listings(letter="G", team=""):
    """Listings: a schedule of current listings from data/listings.json, each linking to its Instagram post,
    then the Instagram accounts where new listings go up first. With no listings, the accounts lead.
    "request" adds a second button (Home: Request a home, the form on Find a home); pages set it to null.
    team ("uk" or "ng") limits the listings and accounts to one country and uses that page's copy
    (data/listings.json "pages"), as on Find a home and Nigeria."""
    import json
    from .config import DATA, wa_url
    from .icons import icon
    data = json.loads((DATA / "listings.json").read_text(encoding="utf-8"))
    if team:
        page = data["pages"][team]
        data = {**data, **page, "listings": [l for l in data["listings"] if l.get("team") == team],
                "feeds": [{**f, "where": page.get("feed_where", f["where"])} for f in data["feeds"] if f.get("team") == team]}
    ask = data["ask"]
    wa_team = team or "uk"
    ask_href, ask_attr = (ask["href"], "") if ask.get("href") else (wa_url(wa_team, ask["wa"]), f' data-wa="{wa_team}"')
    rows = "".join(
        f'<tr><th scope="row" data-label="Area">{escape(l["area"])}</th><td data-label="Type">{escape(l["type"])}</td>'
        f'<td data-label="Rent">{escape(l["rent"])}</td><td data-label="Included">{escape(l["included"])}</td>'
        f'<td><a href="{escape(l["post"])}" target="_blank" rel="noopener">Photos and video'
        f'<span class="visually-hidden">, {escape(l["type"])} in {escape(l["area"])} (opens Instagram)</span></a></td></tr>'
        for l in data["listings"])
    table = (f'<table class="schedule"><caption class="visually-hidden">Current listings</caption><thead><tr>'
             f'<th scope="col">Area</th><th scope="col">Type</th><th scope="col">Rent</th><th scope="col">Included</th>'
             f'<th scope="col"><span class="visually-hidden">Post</span></th></tr></thead><tbody>{rows}</tbody></table>'
             if rows else f'<p class="listings__empty">{escape(data["empty"])}</p>')
    feeds = "".join(
        f'<li><a class="feed" href="{SITE["social"][f["site"]]}" target="_blank" rel="noopener">'
        f'<span class="feed__icon">{icon("instagram")}</span>'
        f'<span class="feed__text"><span class="feed__label">{escape(f["label"])}</span>'
        f'<span class="feed__where">{escape(f["where"])}</span></span>'
        f'<span class="feed__handle">{escape(f["handle"])}</span></a></li>'
        for f in data["feeds"])
    ask_icon = "" if ask.get("href") else icon("whatsapp")
    req = data.get("request")
    request = f'<a class="btn btn--line" href="{req["href"]}">{escape(req["text"])}</a>' if req else ""
    return (f'<section class="listings" id="listings" aria-labelledby="listings-title">'
            f'{section_head(letter, data["title"], data["lead"], heading_id="listings-title")}'
            f'<div class="listings__body">{table}<ul class="listings__feeds">{feeds}</ul>'
            f'<p class="listings__ask"><a class="btn btn--line" href="{ask_href}"{ask_attr}>'
            f'{ask_icon}{escape(ask["text"])}</a>{request}</p></div></section>')


def talk(letter="H", teams_only="", lead="", faq=False):
    """Talk to us: the closing call to action. One panel per team with the number, WhatsApp and call, then
    the consultation link, email and office address. teams_only ("uk", or "ng,uk" for Lagos first) limits and orders the teams; lead overrides
    the lead from data/contact.json. faq adds a link to the FAQ page (pages without their own questions, such as Home)."""
    import json
    from .config import DATA, wa_url
    from .icons import icon
    data = json.loads((DATA / "contact.json").read_text(encoding="utf-8"))
    ph, a = SITE["phones"], SITE["address"]
    chosen = [t for key in teams_only.split(",") for t in data["teams"] if t["key"] == key] if teams_only else data["teams"]
    if is_new():
        return _talk_new(data, chosen, lead or data["lead"], faq)
    teams = "".join(
        f'<li class="team"><h3 class="team__label">{escape(t["label"])}</h3>'
        f'<p class="team__where">{escape(t["where"])}</p>'
        f'<a class="team__number" href="tel:{ph[t["key"]]["tel"]}">{escape(ph[t["key"]]["display"])}</a>'
        f'<div class="actions"><a class="btn btn--paper" href="{wa_url(t["key"])}" data-wa="{t["key"]}">{icon("whatsapp")}WhatsApp</a>'
        f'<a class="btn btn--outline-light" href="tel:{ph[t["key"]]["tel"]}">{icon("phone")}Call</a></div></li>'
        for t in chosen)
    return (f'<section class="talk" aria-labelledby="talk-title" data-hide-wa><div class="talk__panel">'
            f'{section_head(letter, data["title"], lead or data["lead"], heading_id="talk-title")}'
            f'<ul class="talk__teams">{teams}</ul>'
            f'<ul class="talk__more">'
            f'<li><a href="{SITE["social"]["calendly"]}" target="_blank" rel="noopener">{icon("calendar")}{escape(data["consult"])}</a></li>'
            + (f'<li><a href="/faq/">{icon("message")}{escape(data["faq"])}</a></li>' if faq else "")
            + f'<li><a href="mailto:{SITE["email"]}">{icon("mail")}{escape(SITE["email"])}</a></li>'
            f'<li>{icon("pin")}<span><span class="visually-hidden">{escape(data["office"])}: </span>'
            f'{escape(a["street"])}, {escape(a["locality"])} {escape(a["postcode"])}</span></li></ul>'
            f'</div></section>')


def _talk_new(data, teams, lead, faq):
    """New look: the page closes on the hero's soft green. Left: the heading, the lead, the founder's name and
    face, and the other ways in (consultation, questions, email, office) as plain rows. Right: a white card per
    team with the number, WhatsApp and Call. No hours or reply times: none are confirmed."""
    from .config import wa_url
    from .icons import icon
    ph, a, f = SITE["phones"], SITE["address"], SITE["founder"]
    cards = "".join(
        f'<li class="nh-team"><h3 class="nh-team__label">{escape(t["label"])}</h3>'
        f'<p class="nh-team__where">{escape(t["where"])}</p>'
        f'<a class="nh-team__number" href="tel:{ph[t["key"]]["tel"]}">{escape(ph[t["key"]]["display"])}</a>'
        f'<div class="nh-team__actions"><a class="btn btn--solid" href="{wa_url(t["key"])}" data-wa="{t["key"]}">{icon("whatsapp")}WhatsApp</a>'
        f'<a class="btn btn--line" href="tel:{ph[t["key"]]["tel"]}">{icon("phone")}Call</a></div></li>'
        for t in teams)

    def row(ic, label, value):
        return f'<li><span class="nh-talk__icon">{icon(ic)}</span><span><small>{escape(label)}</small>{value}</span></li>'
    rows = (row("calendar", "Consultation", f'<a href="{SITE["social"]["calendly"]}" target="_blank" rel="noopener">{escape(data["consult_new"])}</a>')
            + (row("message", "Questions", f'<a href="/faq/">{escape(data["faq"])}</a>') if faq else "")
            + row("mail", "Email", f'<a href="mailto:{SITE["email"]}">{escape(SITE["email"])}</a>')
            + row("pin", data["office"], f'{escape(a["street"])}, {escape(a["locality"])} {escape(a["postcode"])}'))
    person = (f'<div class="nh-talk__person"><picture><source srcset="{f["photo"]}-avatar.webp" type="image/webp">'
              f'<img src="{f["photo"]}-avatar.jpg" alt="" width="56" height="56" loading="lazy"></picture>'
              f'<p><strong>{escape(f["name"])}</strong><span>Founder, {escape(SITE["name"])}</span></p></div>')
    return (f'<section class="nh-talk" aria-labelledby="talk-title" data-hide-wa><div class="nh-talk__inner">'
            f'<div class="nh-talk__intro"><h2 id="talk-title" class="nh-talk__title">{escape(data["title"].rstrip(" ."))}</h2>'
            f'<p class="nh-talk__lead">{escape(lead)}</p>{person}<ul class="nh-talk__rows">{rows}</ul></div>'
            f'<ul class="nh-talk__teams nh-talk__teams--{len(teams)}">{cards}</ul></div></section>')


def _and(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def faq_questions():
    """Every question in data/faq.json, with {uk_phone}, {email}, {trust_uk} and the like filled from data/site.json."""
    import json
    from .config import DATA
    trust = {g["label"]: g["items"] for g in SITE["trust"]["groups"]}
    uk = [("the " + i if i in ("Property Redress Scheme", "Deposit Protection Service") else i) for i in trust["UK"]]
    values = {"uk_phone": SITE["phones"]["uk"]["display"], "ng_phone": SITE["phones"]["ng"]["display"], "email": SITE["email"],
              "trust_uk": _and(uk), "trust_lagos": _and(trust["Lagos"]), "insurers": _and(trust["Insured with"])}
    qs = json.loads((DATA / "faq.json").read_text(encoding="utf-8"))["questions"]
    return [{**q, "a": q["a"].format(**values)} for q in qs]


def faq_schema(qs):
    import json
    schema = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in qs]}
    return f'<script type="application/ld+json">{json.dumps(schema, separators=(",", ":"))}</script>'


def faq(letter, audience, title):
    """Questions for one audience from data/faq.json, as native disclosure widgets, plus FAQPage schema."""
    qs = [q for q in faq_questions() if audience in q["audience"]]
    items = "".join(f'<details class="faq__item"><summary>{escape(q["q"])}</summary><p>{escape(q["a"])}</p></details>' for q in qs)
    return (f'<section class="faq" aria-labelledby="faq-{audience}-title">'
            f'{section_head(letter, title, heading_id=f"faq-{audience}-title")}'
            f'<div class="faq__list">{items}</div>{faq_schema(qs)}</section>')


def audiences(letter="B"):
    """Home: one door per visitor. The whole card is the link; hovering or focusing it opens the door.
    New look: an index of four rows: an icon tile from the shared set (icon in audiences.json), who, what we do
    for you, where to go. No pictures."""
    import json
    from . import drawing
    from .config import DATA
    from .icons import icon
    data = json.loads((DATA / "audiences.json").read_text(encoding="utf-8"))
    new = is_new()  # new look: one plain row per visitor, no drawing, no photo, no hover detail
    cards = "".join(
        f'<li><a class="door-card" href="{a["link"]}">'
        + (f'<span class="door-card__icon">{icon(a["icon"])}</span>' if new else "")
        + ("" if new else f'<span class="door-card__door">{drawing.build("doors:" + a["key"])}</span>')
        + f'<span class="door-card__body"><span class="door-card__title">{escape(a["title"])}</span>'
        f'<span class="door-card__fact">{escape(a["fact"])}</span>'
        + ("" if new else f'<span class="door-card__detail">{escape(a["detail"])}</span>')
        + f'<span class="door-card__cta">{escape(a["cta"])}{icon("arrow") if new else ""}</span></span></a></li>'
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
            f'<a class="btn btn--line" href="/uk-services/#options">How guaranteed rent works</a></div></div></div></section>')


def founder_section(letter="E"):
    """Home: the founder and what clients say. People first: a real portrait, plain words, real names."""
    import json
    from .config import DATA
    data = json.loads((DATA / "people.json").read_text(encoding="utf-8"))
    f = SITE["founder"]
    creds = "".join(f"<li>{escape(c)}</li>" for c in data["credentials"])
    bio = "".join(f"<p>{escape(p)}</p>" for p in data["bio"])
    more = f'<p class="people__more"><a href="{data["more"]["href"]}">{escape(data["more"]["text"])}</a></p>' if data.get("more") else ""
    links = "".join(f'<a class="btn btn--line" href="{SITE["social"][l["site"]]}" target="_blank" rel="noopener">{escape(l["text"])}</a>'
                    for l in data["links"])
    quotes = "".join(
        f'<figure class="quote"><blockquote><p>{escape(t["quote"])}</p></blockquote>'
        f'<figcaption><strong>{escape(t["name"])}</strong><span>{escape(t["role"])}</span></figcaption></figure>'
        for t in data["testimonials"])
    return (f'<section class="people" aria-labelledby="people-title">'
            f'{section_head(letter, data["title"], heading_id="people-title")}'
            f'<div class="people__founder">'
            f'<figure class="people__portrait">'
            f'{portrait("Babatunde Agbosasa, founder of SASA Properties", "(min-width:1900px) 460px, (max-width:860px) 240px, 380px")}'
            f'<figcaption>Founder of SASA Properties</figcaption></figure>'
            f'<div class="people__about"><h3 class="people__name">{escape(f["name"])}</h3>'
            f'<ul class="people__creds" aria-label="Qualifications">{creds}</ul>'
            f'<div class="people__bio">{bio}</div>{more}<div class="actions">{links}</div></div></div>'
            f'<h3 class="people__subtitle">{escape(data["testimonials_title"].rstrip(" ."))}</h3>'
            f'<div class="people__quotes">{quotes}</div></section>')
