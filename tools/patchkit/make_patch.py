"""Studio tool: builds an installable patch zip for the SASA site, and snapshots the folder.

The patch is checked file by file on the receiving machine before anything is written,
so both copies of the site always stay in sync. See tools/patchkit/README.md.

  python tools/patchkit/make_patch.py snapshot OUT.json
      Records the SHA-256 of every source file (the baseline: what the receiving copy holds).

  python tools/patchkit/make_patch.py make --id s02 --title "Home, detail F" --baseline OUT.json [--requires s01] [--out DIR]
      Compares the folder with the baseline and packs NEW, REPLACE and RETIRE entries.

  python tools/patchkit/make_patch.py sync --id s01 --title "Sync" [--out DIR]
      Packs every source file. On install, any file that differs is replaced (with a backup)
      and any extra file on the receiving side is listed, not touched.
"""
import argparse
import hashlib
import json
import os
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
KIT = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = [".git", "dist", "node_modules", "shots", "__pycache__", ".idea", ".vscode", "payload"]
SKIP_NAMES = [".patch-history", "package-lock.json", "HANDOFF.md", ".DS_Store", "Thumbs.db"]
SKIP_PATTERNS = [".backup-s", "cleanup-s", "sasa-s"]
TEXT = (".py", ".html", ".css", ".js", ".json", ".md", ".txt", ".ps1", ".svg", ".xml",
        ".webmanifest", ".htaccess", ".gitignore", ".mjs", ".csv")


def is_text(rel):
    return rel.lower().endswith(TEXT) or os.path.basename(rel).startswith(".")


def digest(path, rel):
    with open(path, "rb") as f:
        data = f.read()
    if is_text(rel):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def skipped(name):
    return name in SKIP_NAMES or any(p in name for p in SKIP_PATTERNS)


def snapshot(root=ROOT):
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if skipped(name):
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            out[rel] = digest(full, rel)
    return out


def render(template, pid, title, spec=None):
    with open(os.path.join(KIT, template), encoding="utf-8") as f:
        text = f.read()
    text = text.replace("{ID}", pid).replace("{TITLE}", title)
    if spec is not None:
        text = text.replace("{SPEC}", json.dumps(spec, indent=1))
    return text


def pack(pid, title, spec, files, out_dir):
    path = os.path.join(out_dir, f"sasa-{pid}.zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"cleanup-{pid}.ps1", render("cleanup_template.ps1", pid, title).replace("\n", "\r\n"))
        z.writestr(f"payload/install-{pid}.ps1", render("install_template.ps1", pid, title).replace("\n", "\r\n"))
        z.writestr(f"payload/patch-{pid}.py", render("patch_template.py", pid, title, spec))
        for rel in files:
            z.write(os.path.join(ROOT, *rel.split("/")), f"payload/files/{rel}")
    return path


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot"); s.add_argument("out")
    m = sub.add_parser("make"); m.add_argument("--id", required=True); m.add_argument("--title", required=True)
    m.add_argument("--baseline", required=True); m.add_argument("--requires"); m.add_argument("--out", default=ROOT)
    y = sub.add_parser("sync"); y.add_argument("--id", required=True); y.add_argument("--title", required=True)
    y.add_argument("--out", default=ROOT)
    a = ap.parse_args()

    if a.cmd == "snapshot":
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(snapshot(), f, indent=1, sort_keys=True)
        print(f"Snapshot of {len(snapshot())} files -> {a.out}")
        return 0

    now = snapshot()
    if a.cmd == "sync":
        spec = {"id": a.id, "title": a.title, "requires": None, "new": [], "replace": [], "retire": [],
                "sync": [{"file": r, "sha": h} for r, h in sorted(now.items())],
                "manifest": sorted(now), "skip_dirs": SKIP_DIRS, "skip_names": SKIP_NAMES + SKIP_PATTERNS}
        path = pack(a.id, a.title, spec, sorted(now), a.out)
        print(f"Sync patch with {len(now)} files -> {path}")
        return 0

    with open(a.baseline, encoding="utf-8") as f:
        base = json.load(f)
    new = sorted(r for r in now if r not in base)
    changed = sorted(r for r in now if r in base and now[r] != base[r])
    gone = sorted(r for r in base if r not in now)
    if not (new or changed or gone):
        print("No changes against the baseline.")
        return 1
    spec = {"id": a.id, "title": a.title, "requires": a.requires, "new": new,
            "replace": [{"file": r, "sha": base[r]} for r in changed],
            "retire": [{"file": r, "sha": base[r]} for r in gone]}
    path = pack(a.id, a.title, spec, new + changed, a.out)
    for kind, rows in (("NEW", new), ("REPLACE", changed), ("RETIRE", gone)):
        for r in rows:
            print(f"  [{kind}] {r}")
    print(f"-> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
