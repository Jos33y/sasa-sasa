# Builds the static site into dist/.
# Pages live in src/pages/*.html. Each starts with a header block:
#   <!--
#   path: /uk-services/
#   title: ...
#   description: ...
#   nav: uk
#   -->
# Placeholders: {{icon:name}}, {{hero_terrace}}, {{wa:uk|text}}, {{year}}
# Run: python3 tools/build.py
import os, re, shutil, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, PUB, DIST = f"{ROOT}/src", f"{ROOT}/public", f"{ROOT}/dist"
SITE = "https://bosasaglobal.com"

I = lambda d, extra="": f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{extra}>{d}</svg>'
ICONS = {
    "arrow": I('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    "check": I('<path d="M20 6 9 17l-5-5"/>'),
    "check-circle": I('<circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.5 2.5L16 9.5"/>'),
    "home": I('<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/>'),
    "key": I('<circle cx="8" cy="15" r="4"/><path d="m10.8 12.2 8.2-8.2M16 7l3 3M14 9l2 2"/>'),
    "bed": I('<path d="M3 18V7M3 13h18v5M21 18v-3a4 4 0 0 0-4-4h-7v2"/><circle cx="7" cy="10.5" r="1.8"/>'),
    "chart": I('<path d="M4 20V4M4 20h16"/><path d="m7 15 4-4 3 3 5-6"/><path d="M15 8h4v4"/>'),
    "globe": I('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/>'),
    "shield": I('<path d="M12 3 4.5 6v5.5c0 4.6 3.1 8.2 7.5 9.5 4.4-1.3 7.5-4.9 7.5-9.5V6L12 3z"/><path d="m9 12 2 2 4-4"/>'),
    "wrench": I('<path d="M14.7 6.3a4 4 0 0 0-5.4 5.2L3.5 17.3a1.8 1.8 0 0 0 2.5 2.5l5.8-5.8a4 4 0 0 0 5.2-5.4l-2.5 2.5-2.3-.6-.6-2.3 2.5-2.5z"/>'),
    "clipboard": I('<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4.5V3h6v1.5M9 10h6M9 14h6M9 18h3"/>'),
    "sofa": I('<path d="M4 11V8a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v3"/><path d="M2 13a2 2 0 0 1 4 0v2h12v-2a2 2 0 0 1 4 0v5H2z"/><path d="M5 18v2M19 18v2"/>'),
    "search": I('<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>'),
    "camera": I('<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>'),
    "hammer": I('<path d="m14 7 3-3 3 3-3 3"/><path d="M15.5 8.5 5 19a1.4 1.4 0 0 1-2-2L13.5 6.5"/><path d="M11 4h5"/>'),
    "tag": I('<path d="M3 12V4h8l9 9-8 8z"/><circle cx="7.5" cy="8.5" r="1.3"/>'),
    "message": I('<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-5.1A8 8 0 1 1 21 12z"/>'),
    "phone": I('<path d="M5 4h3.5l1.5 4.5-2.2 1.4a11 11 0 0 0 6.3 6.3l1.4-2.2L20 15.5V19a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>'),
    "mail": I('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>'),
    "calendar": I('<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>'),
    "users": I('<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 4.6a3.2 3.2 0 0 1 0 6.2M18 14.5a6 6 0 0 1 3 5.5"/>'),
    "pin": I('<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>'),
    "heart": I('<path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.2a4.3 4.3 0 0 1 7.5 2.6C19.5 15.4 12 20 12 20z"/>'),
    "eye": I('<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>'),
    "instagram": I('<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="0.6" fill="currentColor"/>'),
    "telegram": I('<path d="m21 4-18 7 6 2.2L19 7l-8 7.3.3 5.7 3.2-3.8 4 3z"/>'),
    "tiktok": I('<path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/><path d="M14 3c.4 2.6 2.2 4.3 5 4.5"/>'),
    "whatsapp": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2C6.58 2 2.14 6.42 2.14 11.87c0 1.74.46 3.45 1.33 4.95L2 22l5.3-1.39a9.9 9.9 0 0 0 4.74 1.2h.01c5.46 0 9.9-4.42 9.9-9.87C21.95 6.42 17.5 2 12.04 2zm0 18.08a8.2 8.2 0 0 1-4.19-1.15l-.3-.18-3.14.82.84-3.06-.2-.31a8.15 8.15 0 0 1-1.26-4.33c0-4.53 3.7-8.21 8.25-8.21 4.55 0 8.25 3.68 8.25 8.21 0 4.53-3.7 8.21-8.25 8.21zm4.52-6.15c-.25-.12-1.47-.72-1.7-.8-.23-.09-.39-.13-.56.12-.16.25-.64.8-.79.97-.14.16-.29.18-.54.06a6.76 6.76 0 0 1-3.38-2.94c-.26-.44.26-.41.73-1.36.08-.16.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.83-.2-.48-.4-.41-.56-.42h-.48c-.16 0-.43.06-.66.31-.23.25-.86.84-.86 2.06 0 1.21.88 2.38 1 2.55.13.16 1.73 2.64 4.2 3.7 1.56.67 2.17.73 2.95.61.47-.07 1.47-.6 1.68-1.18.21-.58.21-1.08.14-1.18-.06-.11-.22-.17-.47-.29z"/></svg>',
}

NAV = [("home", "/", "Home"), ("uk", "/uk-services/", "Landlords"), ("rent", "/find-a-home/", "Find a home"), ("ng", "/nigeria-services/", "Nigeria"), ("about", "/about/", "About and Contact")]

def head(meta):
    url = SITE + meta["path"]
    title = meta["title"]
    desc = meta["description"]
    schema = ""
    if meta["path"] == "/":
        schema = """<script type="application/ld+json">{"@context":"https://schema.org","@type":"RealEstateAgent","name":"SASA Properties","legalName":"B&O Sasa Global Limited","url":"https://bosasaglobal.com/","logo":"https://bosasaglobal.com/assets/img/sasa-horizontal-colour.svg","image":"https://bosasaglobal.com/assets/img/og-image.png","telephone":"+447523624880","email":"admin@bosasaglobal.com","foundingDate":"2020-07-28","address":{"@type":"PostalAddress","streetAddress":"169 City Road","addressLocality":"Cardiff","postalCode":"CF24 3JB","addressCountry":"GB"},"areaServed":["Cardiff","Newport","Bristol","South Wales","London","Lagos"],"founder":{"@type":"Person","name":"Babatunde Agbosasa"},"sameAs":["https://www.instagram.com/sasapropertiesuk/"]}</script>"""
    robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else ""
    return f"""<!doctype html>
<html lang="en-GB" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{robots}
<meta name="theme-color" content="#14432E">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SASA Properties">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og-image.png">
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
<link rel="stylesheet" href="/assets/css/site.css?v={VERSION}">
{schema}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>"""

def header(active):
    cur = ' aria-current="page"'
    links = "\n".join(
        f'<a href="{href}"{cur if key == active else ""}>{label}</a>' for key, href, label in NAV
    )
    return f"""<header class="site-header">
<div class="wrap header-inner">
<a class="brand" href="/" aria-label="SASA Properties home"><img src="/assets/img/sasa-horizontal-colour.svg" alt="SASA Properties" width="236" height="66"></a>
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu"><span></span></button>
<nav class="nav" id="site-nav" aria-label="Main">
{links}
<a class="btn btn--primary" href="#" data-open-wa>{ICONS['whatsapp']}WhatsApp us</a>
</nav>
</div>
</header>
<main id="main">"""

FOOTER = """</main>
<footer class="site-footer">
<div class="wrap">
<div class="footer-grid">
<div class="footer-brand">
<img src="/assets/img/sasa-horizontal-reversed.svg" alt="SASA Properties" width="236" height="66">
<p>Letting, property management and guaranteed rent in Cardiff, Newport, Bristol, South Wales and London, with property services in Lagos, Nigeria.</p>
<ul class="footer-members" aria-label="Memberships">
<li>Property Redress Scheme</li><li>NRLA</li><li>ICO registered</li><li>Rent Smart Wales</li><li>LASRERA</li>
</ul>
</div>
<div>
<h3>Services</h3>
<ul>
<li><a href="/uk-services/#guaranteed-rent">Guaranteed rent</a></li>
<li><a href="/uk-services/#options">Lettings and management</a></li>
<li><a href="/find-a-home/">Rooms and homes to rent</a></li>
<li><a href="/find-a-home/#students">Student accommodation</a></li>
<li><a href="/uk-services/#investors">Rent to rent and HMOs</a></li>
<li><a href="/nigeria-services/">Lagos property services</a></li>
</ul>
</div>
<div>
<h3>Company</h3>
<ul>
<li><a href="/about/">About us</a></li>
<li><a href="/about/#contact">Contact</a></li>
<li><a href="/privacy/">Privacy notice</a></li>
<li><a href="https://www.instagram.com/sasapropertiesuk/" target="_blank" rel="noopener">Instagram</a></li>
</ul>
</div>
<div>
<h3>Get in touch</h3>
<ul>
<li><a href="#" data-wa="uk">WhatsApp: +44 7523 624880</a></li>
<li><a href="tel:+447523624880">Call: +44 7523 624880</a></li>
<li><a href="mailto:admin@bosasaglobal.com">admin@bosasaglobal.com</a></li>
<li><a href="#" data-wa="ng">Nigeria: +234 806 058 7514</a></li>
<li>169 City Road, Cardiff CF24 3JB</li>
</ul>
</div>
</div>
<div class="footer-base">
<p>&copy; <span data-year>2026</span> B&amp;O Sasa Global Limited, trading as SASA Properties. Registered in England and Wales, company number 12775401. Registered in Nigeria, RC 1678908. Guaranteed rent and all services are subject to a property assessment and a written agreement. Nothing on this website is legal, tax or financial advice.</p>
<p><a href="/privacy/">Privacy notice</a></p>
</div>
</div>
</footer>
<div class="wa">
<div class="wa-panel" id="wa-panel" role="dialog" aria-label="Chat with us on WhatsApp">
<div class="wa-head"><strong>Chat with us on WhatsApp</strong><span>Choose a team and send us a message.</span></div>
<div class="wa-list">
<a href="#" data-wa="uk"><span class="flag">UK</span><span><strong>UK team</strong><span>Landlords, tenants and students</span></span></a>
<a href="#" data-wa="ng" data-wa-text="Hello SASA Properties, I found you on your website and I would like to ask about property services in Lagos."><span class="flag">NG</span><span><strong>Nigeria team</strong><span>Lagos and surrounding areas</span></span></a>
</div>
</div>
<button class="wa-toggle" type="button" aria-expanded="false" aria-controls="wa-panel" aria-label="Chat with us on WhatsApp">""" + ICONS["whatsapp"] + """</button>
</div>
<script src="/assets/js/site.js?v={VERSION}" defer></script>
{EXTRA_JS}
</body>
</html>
"""

def render(body):
    body = re.sub(r"\{\{icon:([a-z-]+)\}\}", lambda m: ICONS[m.group(1)], body)
    body = body.replace("{{hero_terrace}}", open(f"{SRC}/partials/hero-terrace.svg").read())
    return body

VERSION = datetime.date.today().strftime("%Y%m%d")

def build():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    shutil.copytree(PUB, DIST)
    urls = []
    for name in sorted(os.listdir(f"{SRC}/pages")):
        raw = open(f"{SRC}/pages/{name}").read()
        m = re.match(r"<!--\n(.*?)\n-->\n", raw, re.S)
        meta = dict(line.split(": ", 1) for line in m.group(1).splitlines())
        body = render(raw[m.end():])
        extra = "".join(f'<script src="{js}?v={VERSION}" defer></script>' for js in meta.get("js", "").split() if js)
        html = (head(meta) + "\n" + header(meta.get("nav", "")) + "\n" + body + "\n" + FOOTER).replace("{EXTRA_JS}", extra).replace("{VERSION}", VERSION)
        out = meta["out"] if "out" in meta else meta["path"].strip("/") + "/index.html" if meta["path"] != "/" else "index.html"
        os.makedirs(os.path.dirname(f"{DIST}/{out}") or DIST, exist_ok=True)
        open(f"{DIST}/{out}", "w").write(html)
        if not meta.get("noindex"):
            urls.append(meta["path"])
    today = datetime.date.today().isoformat()
    sm = "\n".join(f"<url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>" for u in urls)
    open(f"{DIST}/sitemap.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}\n</urlset>\n')
    print("built", len(urls), "pages ->", DIST)

if __name__ == "__main__":
    build()
