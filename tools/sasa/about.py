"""The About sheet (/about/). Words in data/about.json; the founder's name, photo and links from site.json.
Used from the page as {{about:hero}}, {{about:founder:B}}, {{about:story:C}}, {{about:registered:D}}.
The story is set as a drawing's revision schedule: one revision letter per change, the latest marked current."""
import json
from html import escape

from .components import portrait, section_head
from .config import DATA, SITE
from .sheet_parts import calm_hero, protections, wa_action

AB = json.loads((DATA / "about.json").read_text(encoding="utf-8"))
NEW_TAB = ' target="_blank" rel="noopener"'


def hero():
    h = AB["hero"]
    return calm_hero("about-hero-title", h["title"], h["lead"],
                     wa_action(h["talk"], h["talk_wa"], "uk"),
                     (SITE["social"]["calendly"], h["book"], "calendar", NEW_TAB),
                     h["glance"], [(r["href"], r["name"], r["detail"]) for r in h["rows"]])


def _person():
    """Schema for Baba, from confirmed facts only: name, what clients call him, role, company, photo, Instagram, specialism."""
    person = SITE["founder"]
    data = {"@context": "https://schema.org", "@type": "Person", "name": person["name"], "alternateName": "Baba",
            "jobTitle": "Founder", "image": SITE["url"] + person["photo"] + ".jpg",
            "worksFor": {"@type": "RealEstateAgent", "name": SITE["name"], "legalName": SITE["legal_name"], "url": SITE["url"] + "/"},
            "sameAs": [SITE["social"]["instagram_founder"]], "knowsAbout": ["Rent to rent", "HMOs", "Property management"],
            "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": c} for c in person["credentials"].split(", ")]}
    return f'<script type="application/ld+json">{json.dumps(data, separators=(",", ":"))}</script>'


def founder(letter="B"):
    """The founder's story in a reading column, beside his portrait and a short record of facts."""
    f, person = AB["founder"], SITE["founder"]
    story = "".join(f"<p>{escape(p)}</p>" for p in f["story"])
    record = "".join(f'<div><dt>{escape(r["label"])}</dt><dd>{escape(r["value"])}</dd></div>' for r in f["record"])
    ways = "".join(f"<li>{escape(w)}</li>" for w in f["ways"])
    return (f'<section class="ab-founder" id="founder" aria-labelledby="founder-title">'
            f'{section_head(letter, f["title"], heading_id="founder-title")}'
            f'<div class="ab-founder__grid">'
            f'<figure class="ab-founder__portrait">'
            f'{portrait("Babatunde Agbosasa, founder of SASA Properties", "(min-width:1900px) 520px, (max-width:760px) 280px, 30vw")}'
            f'<figcaption>{escape(person["name"])}</figcaption></figure>'
            f'<div class="ab-founder__story">{story}'
            f'<div class="actions"><a class="btn btn--line" href="{SITE["social"]["instagram_founder"]}"{NEW_TAB}>{escape(f["instagram"])}</a>'
            f'<a class="btn btn--line" href="{SITE["social"]["calendly"]}"{NEW_TAB}>{escape(f["book"])}</a></div></div>'
            f'<aside class="ab-founder__notes" aria-label="About Baba">'
            f'<h3 class="ab-founder__notes-title">{escape(f["record_title"])}</h3><dl class="ab-founder__record">{record}</dl>'
            f'<h3 class="ab-founder__notes-title">{escape(f["ways_title"])}</h3><ul class="ab-founder__ways">{ways}</ul></aside>'
            f'</div></section>{_person()}')


def story(letter="C"):
    """The revision schedule: Rev, Year, What changed. The last row is the current issue."""
    s = AB["story"]
    last = len(s["items"]) - 1
    current = ' class="is-current"'
    rows = "".join(
        f'<tr{current if n == last else ""}><th scope="row">{chr(65 + n)}</th><td>{escape(i["year"])}</td>'
        f'<td>{escape(i["text"])}' + (f' <span class="revisions__current">{escape(s["current"])}</span>' if n == last else "")
        + "</td></tr>"
        for n, i in enumerate(s["items"]))
    head = "".join(f'<th scope="col">{escape(c)}</th>' for c in s["cols"])
    return (f'<section class="revisions" id="story" aria-labelledby="story-title">'
            f'{section_head(letter, s["title"], s["lead"], heading_id="story-title")}'
            f'<div class="revisions__wrap"><table class="revisions__table"><thead><tr>{head}</tr></thead>'
            f'<tbody>{rows}</tbody></table></div></section>')


def registered(letter="D"):
    return protections(letter, AB["registered"], "registered")


PARTS = {"hero": hero, "founder": founder, "story": story, "registered": registered}


def render(arg):
    part, _, letter = arg.partition(":")
    fn = PARTS[part]
    return fn(letter) if letter else fn()
