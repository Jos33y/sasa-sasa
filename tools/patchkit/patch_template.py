"""SASA site patch {ID}: {TITLE}

Run by payload/install-{ID}.ps1 from the sasa-site folder. Standard library only, Python 3.10+.

  python payload/patch-{ID}.py --check   checks every file, writes nothing
  python payload/patch-{ID}.py           applies (after the install script asks you)

Every file is checked before anything is written. If one check fails, nothing changes.
  NEW      the file must not exist yet
  REPLACE  the file must match the version this patch was built from (so we stay in sync)
  RETIRE   the file must match too; it is moved aside, not deleted
  SYNC     (sync patches only) the file is replaced if it differs, whatever it holds now
Every file that is changed or retired keeps a copy as <file>.backup-{ID} until you run cleanup-{ID}.ps1.
"""
import datetime
import hashlib
import json
import os
import shutil
import sys

SPEC = json.loads(r'''{SPEC}''')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.getcwd()
TEXT = (".py", ".html", ".css", ".js", ".json", ".md", ".txt", ".ps1", ".svg", ".xml",
        ".webmanifest", ".htaccess", ".gitignore", ".mjs", ".csv")
HISTORY = os.path.join(ROOT, ".patch-history")
BACKUP = ".backup-" + SPEC["id"]


def is_text(rel):
    return rel.lower().endswith(TEXT) or os.path.basename(rel).startswith(".")


def target(rel):
    return os.path.join(ROOT, *rel.split("/"))


def source(rel):
    return os.path.join(HERE, "files", *rel.split("/"))


def digest(path, rel):
    with open(path, "rb") as f:
        data = f.read()
    if is_text(rel):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def history():
    if not os.path.exists(HISTORY):
        return []
    with open(HISTORY, encoding="utf-8") as f:
        return [line.split()[0] for line in f if line.strip()]


def main():
    check = "--check" in sys.argv
    problems, plan = [], []

    site = os.path.join(ROOT, "data", "site.json")
    try:
        with open(site, encoding="utf-8") as f:
            if json.load(f).get("name") != "SASA Properties":
                raise ValueError
    except (OSError, ValueError):
        print("  [ABORT] Run this from the sasa-site folder (data/site.json not found).")
        return 1

    done = history()
    if SPEC["id"] in done:
        print(f"  [ABORT] Patch {SPEC['id']} is already applied (see .patch-history).")
        return 1
    if SPEC.get("requires") and SPEC["requires"] not in done:
        print(f"  [ABORT] Patch {SPEC['requires']} must be applied first.")
        return 1

    for rel in SPEC["new"]:
        if os.path.exists(target(rel)):
            problems.append(f"{rel} already exists")
        elif not os.path.exists(source(rel)):
            problems.append(f"payload is missing {rel}")
        else:
            plan.append(("NEW", rel))
    for item in SPEC["replace"]:
        rel = item["file"]
        if not os.path.exists(target(rel)):
            problems.append(f"{rel} is missing")
        elif digest(target(rel), rel) != item["sha"]:
            problems.append(f"{rel} is not the version this patch expects (edited locally, or a patch was missed)")
        else:
            plan.append(("REPLACE", rel))
    for item in SPEC["retire"]:
        rel = item["file"]
        if not os.path.exists(target(rel)):
            problems.append(f"{rel} is missing")
        elif digest(target(rel), rel) != item["sha"]:
            problems.append(f"{rel} is not the version this patch expects")
        else:
            plan.append(("RETIRE", rel))
    for item in SPEC.get("sync", []):
        rel = item["file"]
        if not os.path.exists(target(rel)):
            plan.append(("NEW", rel))
        elif digest(target(rel), rel) != item["sha"]:
            plan.append(("SYNC", rel))
    extras = []
    if SPEC.get("manifest"):
        known = set(SPEC["manifest"])
        skip_dirs = set(SPEC.get("skip_dirs", []))
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in dirnames if d not in skip_dirs]
            for name in filenames:
                rel = os.path.relpath(os.path.join(dirpath, name), ROOT).replace(os.sep, "/")
                if rel not in known and not any(rel.endswith(x) or name.startswith(x) for x in SPEC.get("skip_names", [])):
                    extras.append(rel)

    if problems:
        print("  [ABORT] Nothing was written:")
        for p in problems:
            print("    " + p)
        return 1

    if check:
        if not plan:
            print("  Everything already matches. Nothing to change.")
        for kind, rel in plan:
            print(f"  [{kind}] {rel}")
        for rel in extras:
            print(f"  [EXTRA, left alone] {rel}")
        print("  Checks passed.")
        return 0

    for kind, rel in plan:
        dest = target(rel)
        if kind in ("REPLACE", "SYNC", "RETIRE"):
            shutil.copy2(dest, dest + BACKUP)
        if kind == "RETIRE":
            os.remove(dest)
        else:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(source(rel), "rb") as f:
                data = f.read()
            if is_text(rel):
                data = data.replace(b"\r\n", b"\n")
                if kind != "NEW":
                    with open(dest + BACKUP, "rb") as f:
                        if b"\r\n" in f.read():
                            data = data.replace(b"\n", b"\r\n")
            with open(dest, "wb") as f:
                f.write(data)
        print(f"  [{kind}] {rel}")

    with open(HISTORY, "a", encoding="utf-8") as f:
        f.write(f"{SPEC['id']}  {datetime.date.today().isoformat()}  {SPEC['title']}\n")
    print("  Patch applied and recorded in .patch-history.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
