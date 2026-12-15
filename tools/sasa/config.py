"""Paths, version and the site data every module shares."""
import datetime
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
PUBLIC = ROOT / "public"
DATA = ROOT / "data"
DIST = ROOT / "dist"

SITE = json.loads((DATA / "site.json").read_text(encoding="utf-8"))
VERSION = datetime.date.today().strftime("%Y%m%d")
SHEETS = SITE["sheets"]
SHEET_BY_KEY = {s["key"]: s for s in SHEETS}


def sheet_number(key):
    """Returns ('03', '08') for a sheet key, or None for pages outside the set."""
    for i, s in enumerate(SHEETS, 1):
        if s["key"] == key:
            return f"{i:02d}", f"{len(SHEETS):02d}"
    return None


# Facts that copy may name in any data file, page or drawing as {name}. Filled once, on the finished page
# (build.py write), so a change in site.json reaches every page. "founded" is the year the business started (point 36).
FACTS = {"founded": SITE["founded"][:4]}


def fill_facts(html):
    for name, value in FACTS.items():
        html = html.replace("{" + name + "}", value)
    return html


def wa_url(team, text=None):
    from urllib.parse import quote
    return f"https://wa.me/{SITE['phones'][team]['wa']}?text={quote(text or SITE['wa_default_text'])}"
