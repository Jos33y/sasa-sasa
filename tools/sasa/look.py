"""Which design the page being built uses.

A page opts into the new house style with "look: new" in its header block (see tools/build.py). The build sets
LOOK before rendering each page, and the shared code asks is_new() to decide what markup to write:

  new look   no drawing frame, sheet edges, title blocks, section letters, drawings or scale bar are written
             at all, so nothing of the drafting theme is left to hide. Styles: src/css/50-look.css.
  old look   the drafting sheet, unchanged, until the page is redesigned.

When every page is on the new look, the old branches and their CSS can be deleted.
"""
LOOK = {"current": ""}


def set_look(value):
    LOOK["current"] = (value or "").strip()


def is_new():
    return LOOK["current"] == "new"
