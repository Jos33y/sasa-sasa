"""Static quality gates. The build stops if any of these fail.

  house style   no em or en dashes and no banned vocabulary in visible copy
  links         every internal href resolves to a built file or folder
  images        every <img> has an alt attribute
  ids           no duplicate id on a page
  titles        every indexable page has a unique <title>
"""
import re
from html.parser import HTMLParser
from pathlib import Path

from .config import FACTS

BANNED = ["delve", "leverage", "robust", "seamless", "elevate", "unlock", "game-changer", "game changer",
          "cutting-edge", "cutting edge", "state-of-the-art", "synergy", "empower", "holistic", "revolutionise",
          "revolutionize", "in today's", "look no further", "navigate the", "tapestry", "embark"]
DASHES = {"—": "em dash", "–": "en dash"}


class _Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.hrefs, self.ids, self.imgs_no_alt, self.title = [], [], [], 0, ""
        self._skip, self._in_title = 0, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self._skip += 1
        if tag == "title":
            self._in_title = True
        if tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])
        if tag == "img" and "alt" not in a:
            self.imgs_no_alt += 1
        if "id" in a:
            self.ids.append(a["id"])

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip -= 1
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if not self._skip:
            self.text.append(data)


def _resolves(dist, href):
    path = href.split("#")[0].split("?")[0]
    if not path:
        return True
    target = dist / path.lstrip("/")
    return target.is_file() or (target / "index.html").is_file() or (target / "index.php").is_file()


def run(dist: Path, indexable):
    errors, titles = [], {}
    for f in sorted(dist.rglob("*.html")):
        rel = "/" + f.relative_to(dist).as_posix().replace("index.html", "")
        p = _Page()
        p.feed(f.read_text(encoding="utf-8"))
        text = " ".join(p.text)
        low = text.lower()
        if "{{" in text or "[[" in text or re.search(r"\{(" + "|".join(FACTS) + r")\}", text):
            errors.append(f"{rel}: a placeholder was not filled ({{{{...}}}}, [[...]] or a {{fact}} in the visible text)")
        for ch, name in DASHES.items():
            if ch in text:
                errors.append(f"{rel}: contains an {name}")
        for w in BANNED:
            if re.search(r"\b" + re.escape(w) + r"\b", low):
                errors.append(f"{rel}: banned word '{w}'")
        for h in p.hrefs:
            if h.startswith("/") and not h.startswith("//") and not _resolves(dist, h):
                errors.append(f"{rel}: broken internal link {h}")
        if p.imgs_no_alt:
            errors.append(f"{rel}: {p.imgs_no_alt} image(s) without alt")
        dup = {i for i in p.ids if p.ids.count(i) > 1}
        if dup:
            errors.append(f"{rel}: duplicate id(s) {', '.join(sorted(dup))}")
        if rel in indexable:
            if p.title in titles:
                errors.append(f"{rel}: same title as {titles[p.title]}")
            titles[p.title] = rel
    return errors
