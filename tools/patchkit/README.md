# Patch kit

How changes move from the studio to the site folder, so both copies stay identical.

## Installing a patch (sasa-site folder, Command Prompt or PowerShell)

1. Extract `sasa-sNN.zip` into the sasa-site folder. It adds `payload\` and `cleanup-sNN.ps1`.
2. Install. It checks every file first and changes nothing if any check fails:

       powershell -ExecutionPolicy Bypass -File payload\install-sNN.ps1

   It lists the plan, asks y/n, applies, keeps a `.backup-sNN` copy of every file it changes,
   records the patch in `.patch-history`, removes `payload\` and runs the build.
3. Preview, review the diff, commit.
4. Clean up the backups and the zip:

       powershell -ExecutionPolicy Bypass -File cleanup-sNN.ps1

## What the checks mean

- **NEW**: the file must not exist yet.
- **REPLACE / RETIRE**: the file must be exactly the version the patch was built from.
  If it is not, the folder has drifted (a local edit, or a patch was skipped) and nothing is written.
- **SYNC** (sync patches only): replaces any file that differs; extra files are listed, never touched.
- **requires**: the previous patch must be in `.patch-history`.

## Making a patch (studio)

    python tools/patchkit/make_patch.py snapshot baseline.json        # what the site folder holds now
    ... work ...
    python tools/patchkit/make_patch.py make --id s02 --title "..." --baseline baseline.json --requires s01

Commit `.patch-history` with each patch so the history travels with the repo.
