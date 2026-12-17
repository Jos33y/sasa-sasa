"""Guide pages for Learn (/learn/<key>/), written in src/guides/<key>.md and built by tools/build.py.

The guide files use a small, plain format, so the studio or Baba can edit the words without touching code:

  ---                                   header: key: value lines
  key: rent-to-rent                     must match data/guides.json
  title: Rent to rent
  seo_title: Rent to rent guide          optional: the search title when "<title>: a guide for <applies>" runs past 60 characters
  lead: One or two sentences under the title.
  for: Landlords and investors
  applies: Wales and England
  checked: 15 December 2026             the date every legal point was last checked
  drawing: siteplan                     optional, a module from sasa/drawing
  next: consult                         consult, lagos or landlords: the closing step
  look: new                             optional: the new house style (no drawing, sheet edge or title block)
  ---
  :::key                                the "in short" box: one line per point
  - A point.
  :::
  ## A section title {#an-id}           sections, listed in "On this page"
  A paragraph. Links as [text](/path/) and **bold**.
  - A list item.
  :::compare                            Wales and England side by side
  Wales: what applies in Wales.
  England: what applies in England.
  :::
  :::note                               a quiet aside inside a section
  Text.
  :::
  :::sources                            official sources, listed at the end
  - [Name](https://...)
  :::

Styles: src/css/45-learn.css (new look: rules under body[data-look="new"] and the gd- header).
The "On this page" highlight: src/js/21-toc.js.
"""
import json
import re
from html import escape

from . import drawing
from .config import DATA, SITE, SRC
from .icons import icon
from .sheet_parts import plain_hero

GUIDES_DIR = SRC / "guides"
WORDS_PER_MINUTE = 220
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_BOLD = re.compile(r"\*\*(.+?)\*\*")


def _inline(text):
    """Escape, then allow [links](url) and **bold**. External links open in a new tab and say so."""
    out = escape(text)

    def link(m):
        label, href = m.group(1), m.group(2)
        if href.startswith("http"):
            return (f'<a href="{href}" target="_blank" rel="noopener">{label}'
                    f'<span class="visually-hidden"> (opens in a new tab)</span></a>')
        return f'<a href="{href}">{label}</a>'
    return _BOLD.sub(r"<strong>\1</strong>", _LINK.sub(link, out))


def parse(text):
    """Returns (meta, blocks). Blocks: ('h2', title, id), ('p', html), ('ul', [html]), ('key', [html]),
    ('compare', [(label, html)]), ('note', html), ('sources', [html])."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit("guide: missing the --- header block")
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines() if line.strip())
    blocks, lines, i = [], text[m.end():].splitlines(), 0

    def gather_list(start):
        items, j = [], start
        while j < len(lines) and lines[j].startswith("- "):
            items.append(_inline(lines[j][2:].strip()))
            j += 1
        return items, j

    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            i += 1
        elif line.startswith(":::"):
            kind = line[3:].strip()
            j = i + 1
            body = []
            while j < len(lines) and lines[j].strip() != ":::":
                body.append(lines[j].rstrip())
                j += 1
            if j == len(lines):
                raise SystemExit(f"guide: block :::{kind} is not closed")
            if kind in ("key", "sources"):
                blocks.append((kind, [_inline(b[2:].strip()) for b in body if b.startswith("- ")]))
            elif kind == "compare":
                blocks.append(("compare", [(b.split(":", 1)[0].strip(), _inline(b.split(":", 1)[1].strip()))
                                           for b in body if ":" in b]))
            elif kind == "note":
                blocks.append(("note", _inline(" ".join(b for b in body if b))))
            else:
                raise SystemExit(f"guide: unknown block :::{kind}")
            i = j + 1
        elif line.startswith("## "):
            h = re.match(r"## (.+?)\s*\{#([a-z0-9-]+)\}$", line)
            if not h:
                raise SystemExit(f"guide: section needs an id, as in '## Title {{#id}}': {line}")
            blocks.append(("h2", h.group(1), h.group(2)))
            i += 1
        elif line.startswith("- "):
            items, i = gather_list(i)
            blocks.append(("ul", items))
        else:
            para = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("- ", "## ", ":::")):
                para.append(lines[i].rstrip())
                i += 1
            blocks.append(("p", _inline(" ".join(para))))
    return meta, blocks


def _words(text):
    body = re.sub(r"---\n.*?\n---\n", "", text, flags=re.S)
    return len(re.findall(r"[A-Za-z0-9£₦%']+", re.sub(r"\(http[^)]*\)|\{#[^}]*\}|:::\w*", "", body)))


def _next_step(kind):
    """The closing step for each kind of guide."""
    s, ph = SITE["social"], SITE["phones"]
    from .config import wa_url
    if kind == "lagos":
        return ("Talk to the Lagos team", "Questions about your property in Lagos? Message the Lagos team, or the UK team if you live in the UK.",
                f'<a class="btn btn--solid" href="{wa_url("ng")}" data-wa="ng">{icon("whatsapp")}Message the Lagos team</a>'
                f'<a class="btn btn--line" href="{wa_url("uk")}" data-wa="uk">Talk to the UK team</a>')
    if kind == "landlords":
        return ("Own the property?", "See how guaranteed rent and management work for landlords.",
                f'<a class="btn btn--solid" href="/uk-services/">Landlord services</a>'
                f'<a class="btn btn--line" href="tel:{ph["uk"]["tel"]}">{icon("phone")}Call the UK team</a>')
    return ("Talk it through", "Bring your deal or your questions to a 30 minute consultation with Baba.",
            f'<a class="btn btn--solid" href="{s["calendly"]}" target="_blank" rel="noopener">{icon("calendar")}Book a consultation'
            f'<span class="visually-hidden"> (opens Calendly in a new tab)</span></a>'
            f'<a class="btn btn--line" href="{wa_url("uk")}" data-wa="uk">{icon("whatsapp")}WhatsApp the UK team</a>')


def sections(blocks):
    """Renders parsed blocks. Returns (key points, sources, toc [(id, title)], body html): the key points and
    sources come out of the flow into their own places. Shared with the legal pages (sasa/legal.py)."""
    key_points, sources, toc, html, open_section = [], [], [], [], False
    for b in blocks:
        kind = b[0]
        if kind == "key":
            key_points = b[1]
        elif kind == "sources":
            sources = b[1]
        elif kind == "h2":
            if open_section:
                html.append("</section>")
            toc.append((b[2], b[1]))
            html.append(f'<section class="guide__section" id="{b[2]}" aria-labelledby="{b[2]}-h"><h2 id="{b[2]}-h">{escape(b[1])}</h2>')
            open_section = True
        elif kind == "p":
            html.append(f"<p>{b[1]}</p>")
        elif kind == "ul":
            html.append("<ul>" + "".join(f"<li>{x}</li>" for x in b[1]) + "</ul>")
        elif kind == "note":
            html.append(f'<p class="guide__note">{b[1]}</p>')
        elif kind == "compare":
            cols = "".join(f'<div class="compare__col"><h3 class="compare__label">{escape(lbl)}</h3><p>{txt}</p></div>'
                           for lbl, txt in b[1])
            html.append(f'<div class="compare" role="group" aria-label="{escape(" and ".join(l for l, _ in b[1]))} compared">{cols}</div>')
    if open_section:
        html.append("</section>")
    return key_points, sources, toc, "".join(html)


def toc_nav(toc):
    return ('<nav class="toc" aria-labelledby="toc-title" data-toc><h2 class="toc__title" id="toc-title">On this page</h2><ul>'
            + "".join(f'<li><a href="#{i}">{escape(t)}</a></li>' for i, t in toc) + "</ul></nav>")


def in_short_box(key_points):
    if not key_points:
        return ""
    return ('<aside class="in-short" aria-labelledby="in-short-title"><h2 class="in-short__title" id="in-short-title">In short</h2>'
            "<ul>" + "".join(f"<li>{icon('check')}<span>{k}</span></li>" for k in key_points) + "</ul></aside>")


def summary(key):
    """(minutes to read, checked date as "15 Dec 2026") for one guide, or None if the guide is not written yet.
    Shared by the guide page and the guide cards, so both always agree."""
    path = GUIDES_DIR / f"{key}.md"
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    meta, _ = parse(text)
    checked = meta.get("checked", "").split()
    short = " ".join(checked[:1] + [w[:3] for w in checked[1:2]] + checked[2:]) if len(checked) == 3 else " ".join(checked)
    return max(1, round(_words(text) / WORDS_PER_MINUTE)), short


def build(key):
    """Returns (page meta, page body) for one guide."""
    text = (GUIDES_DIR / f"{key}.md").read_text(encoding="utf-8")
    meta, blocks = parse(text)
    if meta.get("key") != key:
        raise SystemExit(f"guide {key}.md: its key line says {meta.get('key')!r}")
    listing = {g["key"]: g for g in json.loads((DATA / "guides.json").read_text(encoding="utf-8"))["guides"]}[key]
    minutes = summary(key)[0]

    key_points, sources, toc, html = sections(blocks)
    new = meta.get("look") == "new"

    art = (f'<div class="guide-hero__art drafting-grid">{drawing.build(meta["drawing"])}</div>'
           if meta.get("drawing") and not new else "")
    facts = [("For", meta["for"]), ("Applies to", meta["applies"]), ("Reading time", f"About {minutes} minutes"),
             ("Checked", meta["checked"])]
    facts_html = "".join(f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>" for k, v in facts)
    if new:
        # New look: no drawing. Title and lead on the soft green, the facts in a white card beside them.
        hero = plain_hero("guide-title", meta["title"], _inline(meta["lead"]), [("/learn/", "Learn"), ("", meta["title"])],
                          ("About this guide", facts))
    else:
        hero = (f'<section class="guide-hero{" guide-hero--art" if art else ""}" aria-labelledby="guide-title">'
                f'<div class="guide-hero__copy"><nav class="crumbs" aria-label="Breadcrumb"><ol>'
                f'<li><a href="/learn/">Learn</a></li><li aria-current="page">{escape(meta["title"])}</li></ol></nav>'
                f'<h1 class="guide-hero__title" id="guide-title">{escape(meta["title"])}</h1>'
                f'<p class="guide-hero__lead">{_inline(meta["lead"])}</p>'
                f'<dl class="guide-hero__facts">{facts_html}</dl></div>{art}</section>')

    in_short = in_short_box(key_points)
    toc_html = toc_nav(toc)
    src_html = ('<section class="guide__sources" aria-labelledby="sources-title"><h2 id="sources-title">Official sources</h2><ul>'
                + "".join(f"<li>{s}</li>" for s in sources) + f'</ul><p class="guide__checked">Checked {escape(meta["checked"])}. '
                f'General information, not legal or financial advice. Rules change: check with the official source or the council '
                f'for the property before you act.</p></section>' if sources else "")
    n_title, n_text, n_actions = _next_step(meta.get("next", "consult"))
    next_html = (f'<section class="guide-next" aria-labelledby="next-title"><h2 class="guide-next__title" id="next-title">{escape(n_title)}</h2>'
                 f'<p>{escape(n_text)}</p><div class="actions">{n_actions}</div></section>')

    url = SITE["url"] + listing["path"]
    schema = {"@context": "https://schema.org", "@type": "Article", "headline": meta["title"], "description": listing["line"],
              "url": url, "inLanguage": "en-GB", "dateModified": meta.get("checked_iso", ""),
              "author": {"@type": "Organization", "name": SITE["name"], "url": SITE["url"]},
              "publisher": {"@type": "Organization", "name": SITE.get("legal_name", SITE["name"]), "url": SITE["url"]}}
    if not schema["dateModified"]:
        schema.pop("dateModified")
    # Breadcrumbs (Home > Learn > guide) come from layout.py, like every other page.
    ld = f'<script type="application/ld+json">{json.dumps(schema, separators=(",", ":"))}</script>'

    drafting = "" if new else '<div class="title-block-row">{{title_block:learn:status=Guide}}</div>{{sheet_edge}}'
    body = (f'{hero}{drafting}'
            f'<div class="guide">{in_short}{toc_html}<article class="guide__body">{html}</article>{src_html}</div>'
            f'{next_html}{ld}')
    # seo_title (optional in the guide header) keeps the search title near 60 characters.
    search_title = meta.get("seo_title") or f'{meta["title"]}: a guide for {meta["applies"]}'
    page_meta = {"path": listing["path"], "sheet": "learn", "description": listing["line"],
                 "title": f'{search_title} | {SITE["name"]}', "og_type": "article", "modified": meta.get("checked_iso", ""),
                 "look": meta.get("look", "")}
    return page_meta, body


def available():
    """Guide keys that have a written guide file."""
    return [p.stem for p in sorted(GUIDES_DIR.glob("*.md"))]
