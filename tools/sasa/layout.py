"""The shared exterior: head, sheet frame, navigation, title block, footer and
WhatsApp panel. Every page is wrapped in exactly this markup.
Pages on the new look (look.py) get no frame, sheet edges, title block or scale bar, a plain menu and a plain
company line in the footer."""
import json
from html import escape

from .config import FACTS, SITE, SHEETS, SHEET_BY_KEY, asset_url, sheet_number, wa_url
from .icons import icon
from .look import is_new

NAV_KEYS = ["landlords", "rent", "investors", "nigeria", "learn", "about"]
GRID_COLS = "ABCDEF"


def _ld(data):
    return f'<script type="application/ld+json">{json.dumps(data, separators=(",", ":"))}</script>'


def _labels():
    """Address -> name for breadcrumbs: every sheet, every guide and the privacy notice."""
    from .config import DATA
    labels = {s["path"]: s["label"] for s in SHEETS}
    labels.update({g["path"]: g["title"] for g in json.loads((DATA / "guides.json").read_text(encoding="utf-8"))["guides"]})
    labels["/privacy/"] = "Privacy notice"
    return labels


def _breadcrumbs(meta):
    """Home, then each folder above the page, then the page: Home > Learn > HMOs."""
    labels, trail, path = _labels(), [("Home", "/")], "/"
    for part in meta["path"].strip("/").split("/"):
        path += part + "/"
        trail.append((labels.get(path, meta["title"].split(" | ")[0]), path))
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": name, "item": SITE["url"] + p} for i, (name, p) in enumerate(trail, 1)]}


def _schema(meta):
    if meta.get("noindex"):
        return ""
    if meta["path"] != "/":
        return _ld(_breadcrumbs(meta))
    a = SITE["address"]
    data = {
        "@context": "https://schema.org", "@type": "RealEstateAgent",
        "name": SITE["name"], "legalName": SITE["legal_name"], "slogan": SITE["tagline"],
        # Google asks for a square logo of at least 112px; the app icon is the mark on a solid square.
        "url": SITE["url"] + "/", "logo": SITE["url"] + "/icon-512.png",
        "image": SITE["url"] + "/assets/img/og-image.png",
        "identifier": {"@type": "PropertyValue", "propertyID": "Companies House company number", "value": SITE["company_number"]},
        "telephone": SITE["phones"]["uk"]["tel"], "email": SITE["email"], "foundingDate": FACTS["founded"],
        "address": {"@type": "PostalAddress", "streetAddress": a["street"], "addressLocality": a["locality"],
                    "postalCode": a["postcode"], "addressCountry": a["country"]},
        "areaServed": SITE["areas_served"],
        "founder": {"@type": "Person", "name": SITE["founder"]["name"]},
        "sameAs": [SITE["social"]["instagram"], SITE["social"]["instagram_founder"], SITE["social"]["instagram_nigeria"]],
    }
    return _ld(data)


def head(meta):
    url = SITE["url"] + meta["path"]
    title, desc = escape(meta["title"]), escape(meta["description"])
    robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else ""
    canonical = "" if meta.get("noindex") else f'<link rel="canonical" href="{url}">'
    og_type = meta.get("og_type", "website")
    modified = f'<meta property="article:modified_time" content="{meta["modified"]}">' if meta.get("modified") else ""
    return f"""<!doctype html>
<html lang="en-GB" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{canonical}
{robots}
<meta name="theme-color" content="{'#EAF1EB' if is_new() else '#F6F5F0'}">
<meta property="og:type" content="{og_type}">
{modified}
<meta property="og:site_name" content="{SITE['name']}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE['url']}/assets/img/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{asset_url("/assets/css/site.css")}">
<script>document.documentElement.className='js';</script>
{_schema(meta)}
</head>
<body data-sheet="{meta.get('sheet', '')}"{' data-look="new"' if is_new() else ''}>"""


def frame():
    """Thin rails fixed down both margins of every page, plus the cover sheet's top edge.
    The rails never cross content. The top edge, and the bottom edge each page places after its opening
    section with {{sheet_edge}}, join them into a closed drawing border on the first view only."""
    if is_new():
        return ""
    return '<div class="frame" aria-hidden="true"></div>' + sheet_edge("top")


def sheet_edge(side="bottom"):
    """A horizontal edge of the cover sheet, with the grid references along it."""
    if is_new():
        raise SystemExit("{{sheet_edge}} is part of the drafting sheet: remove it from pages on the new look.")
    cols = "".join(f"<span>{c}</span>" for c in GRID_COLS)
    return f'<div class="sheet-edge sheet-edge--{side}" aria-hidden="true">{cols}</div>'


def _register(active):
    """Mobile menu: the drawing register, every sheet listed by number. New look: just the page names."""
    items = []
    for i, s in enumerate(SHEETS, 1):
        cur = ' aria-current="page"' if s["key"] == active else ""
        if is_new():
            items.append(f'<li><a href="{s["path"]}"{cur}><span class="register__label">{s["label"]}</span></a></li>')
            continue
        items.append(f'<li><a href="{s["path"]}"{cur}><span class="register__no">{i:02d}</span>'
                     f'<span class="register__label">{s["label"]}</span>'
                     f'<span class="register__type">{s["type"]}</span></a></li>')
    return "".join(items)


def header(active):
    cur = ' aria-current="page"'
    links = "".join(
        f'<li><a href="{SHEET_BY_KEY[k]["path"]}"{cur if k == active else ""}>{SHEET_BY_KEY[k]["label"]}</a></li>'
        for k in NAV_KEYS)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="masthead">
  <a class="masthead__brand" href="/" aria-label="{SITE['name']} home"><img class="logo-edge" src="/assets/img/sasa-horizontal-colour.svg" alt="{SITE['name']}" width="152" height="38"></a>
  <nav class="masthead__nav" aria-label="Main"><ul>{links}</ul></nav>
  <a class="btn btn--solid masthead__cta" href="{wa_url('uk')}" data-wa="uk">{icon('whatsapp')}WhatsApp us</a>
  <button class="masthead__menu" type="button" aria-expanded="false" aria-controls="register">Menu</button>
</header>
<div class="register" id="register" hidden>
  <p class="register__title">{'Menu' if is_new() else 'Drawing register'}</p>
  <ol class="register__list">{_register(active)}</ol>
  <a class="btn btn--solid" href="{wa_url('uk')}" data-wa="uk">{icon('whatsapp')}Message us on WhatsApp</a>
</div>"""


def title_block(key, status="", issued="December 2026", replay=False):
    """The drawing title block. Shared by every sheet; morphs between pages."""
    if is_new():
        raise SystemExit("{{title_block}} is part of the drafting sheet: remove it from pages on the new look.")
    s = SHEET_BY_KEY[key]
    no, total = sheet_number(key)
    last = ('<td><button class="title-block__replay" type="button" data-replay>Replay drawing</button></td>'
            if replay else f'<td><small>Type</small><b>{s["type"]}</b></td>')
    return f"""<table class="title-block" aria-label="Drawing details">
<tr><td colspan="2"><small>Project</small><b>{SITE['name']}</b></td><td><small>Sheet</small><b><span data-sheet-no="{no}">{no}</span> of {total}</b></td></tr>
<tr><td><small>Drawing</small><b>{s['drawing']}</b></td><td class="title-block__opt"><small>Scale</small><b>{s['scale']}</b></td><td><small>Status</small><b>{status or 'Issued'}</b></td></tr>
<tr><td colspan="2"><small>Issued</small><b>{issued}</b></td>{last}</tr>
</table>"""


def _scale_bar():
    ticks = "".join(f'<span style="--i:{i}"></span>' for i in range(5))
    return f'<div class="scale-bar" aria-hidden="true"><div class="scale-bar__bar">{ticks}</div><div class="scale-bar__labels"><span>0</span><span>5m</span><span>10m</span></div></div>'


def _company():
    """The company details UK law asks for. Old look: a title block with a scale bar. New look: one plain line."""
    if is_new():
        return (f'<p class="colophon__company">{SITE["legal_name"]}, trading as {SITE["name"]}. '
                f'Registered in England and Wales, company {SITE["company_number"]}. '
                f'Registered office: {SITE["registered_office"]}. Registered in Nigeria, RC {SITE["nigeria_rc"]}.</p>')
    return f"""<div class="colophon__base">
    <table class="colophon__block">
      <tr><td><small>Company</small><b>{SITE['legal_name']}, trading as {SITE['name']}</b></td>
      <td><small>Registered in England and Wales</small><b>Company {SITE['company_number']}</b></td>
      <td><small>Registered office</small><b>{SITE['registered_office']}</b></td>
      <td><small>Registered in Nigeria</small><b>RC {SITE['nigeria_rc']}</b></td></tr>
    </table>
    {_scale_bar()}
  </div>"""


def _footer_new():
    """New look: a compact dark footer. Brand and four short link columns on one row, the registrations as one
    plain line, then the company details, copyright and status link in small type."""
    a, ph = SITE["address"], SITE["phones"]
    sheets = "".join(f'<li><a href="{s["path"]}">{s["label"]}</a></li>' for s in SHEETS[1:])
    members = ", ".join(m for g in SITE["trust"]["groups"] for m in g["items"])
    return f"""<footer class="nh-foot">
  <div class="nh-foot__inner">
    <div class="nh-foot__top">
      <div class="nh-foot__brand">
        <img src="/assets/img/sasa-horizontal-white.svg" alt="{SITE['name']}" width="160" height="40" loading="lazy">
        <p>Letting, management and guaranteed rent across South Wales and Bristol, with property services in Lagos.</p>
      </div>
      <nav class="nh-foot__col nh-foot__col--wide" aria-label="Explore"><h2>Explore</h2><ul>{sheets}<li><a href="/privacy/">Privacy notice</a></li></ul></nav>
      <div class="nh-foot__col"><h2>Contact</h2><ul>
        <li><a href="{wa_url('uk')}" data-wa="uk">UK WhatsApp</a> <span>or</span> <a href="tel:{ph['uk']['tel']}">call {ph['uk']['display']}</a></li>
        <li><a href="{wa_url('ng')}" data-wa="ng">Nigeria {ph['ng']['display']}</a></li>
        <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
        <li>{a['street']}, {a['locality']} {a['postcode']}</li>
      </ul></div>
      <div class="nh-foot__col"><h2>Follow</h2><ul>
        <li><a href="{SITE['social']['instagram_founder']}" rel="noopener" target="_blank">Baba on Instagram</a></li>
        <li><a href="{SITE['social']['instagram']}" rel="noopener" target="_blank">SASA UK on Instagram</a></li>
        <li><a href="{SITE['social']['instagram_nigeria']}" rel="noopener" target="_blank">SASA Nigeria on Instagram</a></li>
        <li><a href="{SITE['social']['telegram']}" rel="noopener" target="_blank">Investors Hub on Telegram</a></li>
      </ul></div>
    </div>
    <p class="nh-foot__members"><span>Accredited and insured</span> {members}</p>
    <div class="nh-foot__base">
      {_company()}
      <p class="colophon__note">&copy; <span data-year>2026</span> {SITE['legal_name']}. Services are subject to a property assessment and a written agreement. Nothing on this website is legal, tax or financial advice.</p>
      <a class="colophon__status" href="/status/" rel="nofollow">Website status</a>
    </div>
  </div>
</footer>"""


def footer():
    if is_new():
        return _footer_new()
    a, ph = SITE["address"], SITE["phones"]
    members = "".join(f"<li>{escape(m)}</li>" for g in SITE["trust"]["groups"] for m in g["items"])
    sheets = "".join(f'<li><a href="{s["path"]}">{s["label"]}</a></li>' for s in SHEETS[1:])
    return f"""<footer class="colophon">
  <div class="colophon__grid">
    <div class="colophon__brand">
      <img class="logo-edge" src="/assets/img/sasa-horizontal-colour.svg" alt="{SITE['name']}" width="240" height="60" loading="lazy">
      <p>{SITE['tagline']} Letting, management and guaranteed rent across South Wales and Bristol, with property services in Lagos.</p>
      <ul class="colophon__members" aria-label="Registrations, memberships and insurance">{members}</ul>
    </div>
    <nav aria-label="Explore"><h2>Explore</h2><ul>{sheets}<li><a href="/privacy/">Privacy notice</a></li></ul></nav>
    <div><h2>Contact</h2><ul>
      <li><a href="{wa_url('uk')}" data-wa="uk">UK WhatsApp {ph['uk']['display']}</a></li>
      <li><a href="tel:{ph['uk']['tel']}">Call {ph['uk']['display']}</a></li>
      <li><a href="{wa_url('ng')}" data-wa="ng">Nigeria {ph['ng']['display']}</a></li>
      <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
      <li>{a['street']}, {a['locality']} {a['postcode']}</li>
    </ul></div>
    <div><h2>Follow</h2><ul>
      <li><a href="{SITE['social']['instagram_founder']}" rel="noopener" target="_blank">Baba on Instagram</a></li>
      <li><a href="{SITE['social']['instagram']}" rel="noopener" target="_blank">SASA UK on Instagram</a></li>
      <li><a href="{SITE['social']['instagram_nigeria']}" rel="noopener" target="_blank">SASA Nigeria on Instagram</a></li>
      <li><a href="{SITE['social']['telegram']}" rel="noopener" target="_blank">Investors Hub on Telegram</a></li>
    </ul></div>
  </div>
  {_company()}
  <div class="colophon__foot">
    <p class="colophon__note">&copy; <span data-year>2026</span> {SITE['legal_name']}. Services are subject to a property assessment and a written agreement. Nothing on this website is legal, tax or financial advice.</p>
    <a class="colophon__status" href="/status/" rel="nofollow">Website status</a>
  </div>
</footer>"""


def whatsapp_panel():
    return f"""<div class="wa">
  <div class="wa__panel" id="wa-panel" role="dialog" aria-label="Chat with us on WhatsApp" hidden>
    <p class="wa__title">Chat with us on WhatsApp</p>
    <a href="{wa_url('uk')}" data-wa="uk"><b>UK team</b><span>Landlords, tenants, students and investors</span></a>
    <a href="{wa_url('ng')}" data-wa="ng"><b>Nigeria team</b><span>Lagos and surrounding areas</span></a>
  </div>
  <button class="wa__toggle" type="button" aria-expanded="false" aria-controls="wa-panel" aria-label="Chat with us on WhatsApp">{icon('whatsapp')}</button>
</div>"""


def page(meta, body):
    js = "".join(f'<script src="{asset_url(src)}" defer></script>' for src in meta.get("js", "").split())
    return "\n".join([
        head(meta), frame(), header(meta.get("sheet", "")),
        f'<main id="main" class="sheet sheet--{meta.get("sheet") or "plain"}">', body, "</main>",
        footer(), whatsapp_panel(),
        f'<script src="{asset_url("/assets/js/site.js")}" defer></script>{js}',
        "</body>\n</html>\n"])
