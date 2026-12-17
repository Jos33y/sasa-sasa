"""Builds the SASA Properties site into dist/.

Run from the sasa-site folder:   python tools/build.py

Sources
  data/site.json     contact details, sheets (pages), trust (registrations and insurance): one source for every page
  src/pages/*.html   page bodies, each starting with a header block:
                       <!--
                       path: /uk-services/
                       title: ...
                       description: ...
                       sheet: landlords          (key from data/site.json, omit for pages outside the set)
                       look: new                 (optional: the new house style, see tools/sasa/look.py)
                       js: /assets/js/apply.js   (optional extra scripts)
                       noindex: yes              (optional)
                       out: 404.html             (optional output file)
                       -->
  src/css/*.css      concatenated in name order into assets/css/site.css
  src/js/*.js        concatenated in name order into assets/js/site.js
  src/guides/*.md    the Learn guides (format in tools/sasa/guide.py); a guide without a file stays in preparation
  public/            copied as is (fonts, images, favicons, .htaccess, send.php)
  data/forms.json    copied to send-forms.json for send.php (the form definitions; not reachable from the web)
  status/pages.json  page names for /status/ (public/status/index.php), from the sheets, guides and extra pages
  tools/sasa/        the builder: layout (shared exterior), components, drawing library, checks

Sheets in data/site.json without a page yet get a "sheet in preparation" page, so every link works.
The build fails if a quality check fails (see tools/sasa/checks.py).
"""
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sasa import checks, guide, layout                 # noqa: E402
from sasa.look import set_look                         # noqa: E402
from sasa.config import DATA, DIST, PUBLIC, SHEETS, SITE, SRC, fill_facts  # noqa: E402
from sasa.render import render                         # noqa: E402

HEADER = re.compile(r"<!--\n(.*?)\n-->\n", re.S)
# Pages outside the sheet list that links already point to: the privacy notice and each guide (data/guides.json).
GUIDES = json.loads((DATA / "guides.json").read_text(encoding="utf-8"))["guides"]
EXTRA_PAGES = ([{"key": "", "path": "/privacy/", "label": "Privacy notice"}]
               + [{"key": "learn", "path": g["path"], "label": g["title"]} for g in GUIDES])


def _strip(text, kind):
    """Comments are for the source, not the download. CSS: every /* */ comment. JS: only whole-line comments
    (a line that starts with // or a /* */ block), never inside code, where // may be part of a string or URL."""
    if kind == "css":
        text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    else:
        text = re.sub(r"^[ \t]*/\*.*?\*/[ \t]*\n", "", text, flags=re.S | re.M)
        text = re.sub(r"^[ \t]*//[^\n]*\n", "", text, flags=re.M)
    return re.sub(r"\n\s*\n+", "\n", text).strip() + "\n"


def concat(folder, out):
    parts = [_strip(p.read_text(encoding="utf-8"), folder) for p in sorted((SRC / folder).glob(f"*.{folder}"))]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(parts), encoding="utf-8")


def output_path(meta):
    if "out" in meta:
        return DIST / meta["out"]
    return DIST / meta["path"].strip("/") / "index.html" if meta["path"] != "/" else DIST / "index.html"


def write(meta, body):
    out = output_path(meta)
    out.parent.mkdir(parents=True, exist_ok=True)
    set_look(meta.get("look"))
    out.write_text(fill_facts(layout.page(meta, render(body))), encoding="utf-8")


def placeholder(entry):
    key = entry["key"]
    block = f"{{{{title_block:{key}:status=In preparation}}}}" if key else ""
    body = f"""<section class="prep">
  <h1 class="prep__title">{entry['label']}</h1>
  <p class="prep__lead">This sheet is being drawn. Message us on WhatsApp and we will help you straight away.</p>
  <p><a class="btn btn--solid" href="{{{{wa:uk}}}}" data-wa="uk">{{{{icon:whatsapp}}}}Message us on WhatsApp</a></p>
  {block}
</section>
{{{{sheet_edge}}}}"""
    meta = {"path": entry["path"], "title": f"{entry['label']} | {SITE['name']}", "noindex": "yes",
            "description": f"{entry['label']} at {SITE['name']}.", "sheet": key}
    write(meta, body)


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    # Patch backups (file.backup-sNN, kept until cleanup) must never reach the upload.
    shutil.copytree(PUBLIC, DIST, ignore=shutil.ignore_patterns("*.backup-s*"))
    # send.php checks every answer against the same form definitions the pages are built from.
    shutil.copyfile(DATA / "forms.json", DIST / "send-forms.json")
    concat("css", DIST / "assets/css/site.css")
    concat("js", DIST / "assets/js/site.js")

    built, indexable, outputs, modified = set(), set(), {}, {}
    sheet_paths = {s["path"]: s["key"] for s in SHEETS}
    for f in sorted((SRC / "pages").glob("*.html")):
        raw = f.read_text(encoding="utf-8")
        m = HEADER.match(raw)
        if not m:
            raise SystemExit(f"{f.name}: missing header block")
        meta = dict(line.split(": ", 1) for line in m.group(1).splitlines())
        # Guards: two pages writing the same file, or an old page at a sheet's address without its sheet key.
        out = output_path(meta)
        if out in outputs:
            raise SystemExit(f"{f.name} and {outputs[out]} both write {out.relative_to(DIST).as_posix()}. Remove one.")
        outputs[out] = f.name
        if meta["path"] in sheet_paths and meta.get("sheet") != sheet_paths[meta["path"]]:
            raise SystemExit(f"{f.name} is at {meta['path']} but has no 'sheet: {sheet_paths[meta['path']]}' line. "
                             f"If it is a page from the first build, delete it (a copy is in legacy/pages/).")
        write(meta, raw[m.end():])
        built.add(meta["path"])
        if not meta.get("noindex"):
            indexable.add(meta["path"])

    # Written guides (src/guides/<key>.md) become real pages; the rest stay "in preparation".
    for key in guide.available():
        meta, body = guide.build(key)
        out = output_path(meta)
        if out in outputs:
            raise SystemExit(f"src/guides/{key}.md and {outputs[out]} both write {out.relative_to(DIST).as_posix()}. Remove one.")
        outputs[out] = f"src/guides/{key}.md"
        write(meta, body)
        built.add(meta["path"])
        indexable.add(meta["path"])
        if meta.get("modified"):
            modified[meta["path"]] = meta["modified"]

    for entry in SHEETS + EXTRA_PAGES:
        if entry["path"] not in built:
            placeholder(entry)

    # /status/ shows page names, not just addresses.
    labels = {e["path"]: e["label"] for e in SHEETS + EXTRA_PAGES}
    (DIST / "status" / "pages.json").write_text(json.dumps(labels, ensure_ascii=False), encoding="utf-8")

    # Only pages with a real "last changed" date carry one (guides: the day they were checked). A build date on
    # every page tells search engines everything changed on every build, and they learn to ignore it.
    urls = "\n".join(f"<url><loc>{SITE['url']}{u}</loc>" + (f"<lastmod>{modified[u]}</lastmod>" if u in modified else "")
                     + "</url>" for u in sorted(indexable))
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8")

    errors = checks.run(DIST, indexable)
    if errors:
        print("Quality checks failed:")
        for e in errors:
            print("  -", e)
        raise SystemExit(1)
    print(f"Built {len(built)} pages, {len(SHEETS) + len(EXTRA_PAGES) - len(built & {s['path'] for s in SHEETS + EXTRA_PAGES})} in preparation, checks passed -> {DIST}")


if __name__ == "__main__":
    build()
