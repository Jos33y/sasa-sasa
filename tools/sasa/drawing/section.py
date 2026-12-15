"""Landlords, detail C: a section through a let home, the way an architect cuts a building open.

The building is the owner's (roof, walls and structure, windows and doors, the boiler) and is washed in sand.
Everything inside is SASA's (the tenants' rooms, the kitchen and bathroom that need day to day repairs, the
inspections) and is washed in mint. So the split reads at a glance, before any interaction.

Every part carries data-for with a key from data/landlords.json (split.yours / split.ours). Hovering an item in
the list beside the drawing lights its part and dims the rest (src/js/15-link-hover.js). The list carries the
meaning, so the drawing is decorative for assistive tech.

Use as {{drawing:section}}.
"""
from . import Drawing

W, H = 900, 640
L, R = 150, 750          # outside faces of the front and rear walls
T = 18                   # wall thickness
G = 560                  # ground line
F1 = 350                 # top of the first floor slab
EAVES, RIDGE = 160, 40
MID = 450                # internal wall


def _zone(key, d, kind, extra=""):
    """A part of the building that can be lit. kind is the swatch: 'sand' (the owner's) or 'mint' (ours)."""
    return f'<path class="sx-zone sx-zone--{kind}" data-for="{key}" d="{d}"{extra}/>'


def _box(x, y, w, h):
    return f"M{x} {y}h{w}v{h}h{-w}Z"


def draw():
    d = Drawing(W, H, "Section through a let home: the building is the owner's, everything inside is ours", "section")
    zones = []

    # Rooms (ours). Ground: living and kitchen. First floor: two bedrooms.
    rooms = {
        "living": _box(L + T, F1 + 10, MID - L - T - 6, G - F1 - 10),
        "kitchen": _box(MID + 6, F1 + 10, R - T - MID - 6, G - F1 - 10),
        "bed1": _box(L + T, EAVES, MID - L - T - 6, F1 - EAVES),
        "bed2": _box(MID + 6, EAVES, R - T - MID - 6, F1 - EAVES),
    }
    for name in ("living", "bed1", "bed2"):
        zones.append(_zone("tenants", rooms[name], "mint"))
    zones.append(_zone("repairs", rooms["kitchen"], "mint"))
    # Inspections: every room, drawn as a dashed outline that appears when lit.
    zones.append(f'<path class="sx-inspect" data-for="inspections" d="{"".join(rooms.values())}"/>')

    # The building (yours).
    roof = f"M{L - 24} {EAVES}L{MID} {RIDGE}L{R + 24} {EAVES}Z"
    walls = (_box(L, EAVES, T, G - EAVES) + _box(R - T, EAVES, T, G - EAVES)
             + _box(L + T, F1, R - L - 2 * T, 10) + _box(MID - 6, EAVES, 12, G - EAVES)
             + _box(L - 20, G, R - L + 40, 30))
    windows = (_box(L, 214, T, 86) + _box(R - T, 214, T, 86)       # first floor windows
               + _box(R - T, 420, T, 76) + _box(L, 410, T, G - 410))  # rear window, front door
    boiler = _box(R - T - 42, 384, 34, 52)
    zones += [_zone("roof", roof, "sand"), _zone("structure", walls, "sand"),
              _zone("windows", windows, "sand"), _zone("boiler", boiler, "sand")]
    d.raw("".join(zones), "wash")

    # Ink: ground, foundation hatch, walls cut in section, roof with slates, floor, openings.
    d.line(f"M40 {G}H{W - 40}", 0.0, 1.6)
    hatch = "".join(f"M{x} {G + 30}l24 -30" for x in range(L - 16, R + 20, 22))
    d.line(f"M{L - 20} {G}v30h{R - L + 40}v-30" + hatch, 0.2, 0.9)
    for x in (L, R - T):
        d.line(f"M{x} {EAVES}V{G}M{x + T} {EAVES}V{G}", 0.3, 1.8)
    d.line(f"M{MID - 6} {EAVES}V{G}M{MID + 6} {EAVES}V{G}", 0.45, 1.2)
    d.line(f"M{L + T} {F1}H{R - T}M{L + T} {F1 + 10}H{R - T}", 0.5, 1.4)
    d.line(roof, 0.6, 1.8)
    run = (MID - (L - 24)) / (EAVES - RIDGE)          # horizontal run of the roof per unit of rise
    slates = "".join(f"M{L - 24 + k * 12 * run:.1f} {EAVES - k * 12}H{R + 24 - k * 12 * run:.1f}" for k in range(1, 10))
    d.line(slates, 0.9, 0.8)
    d.line(f"M{L - 24} {EAVES}H{R + 24}", 0.7, 1.4)
    # chimney
    d.line(f"M{R - 110} {EAVES - 52}v-58h34v{58 - 14}", 0.8, 1.4)

    # Openings: glazing lines in the cut walls, and the front door.
    for x in (L, R - T):
        d.line(f"M{x} 214h{T}M{x} 300h{T}M{x + T / 2} 214V300", 1.0, 1.2)
    d.line(f"M{R - T} 420h{T}M{R - T} 496h{T}M{R - T / 2} 420V496", 1.05, 1.2)
    d.line(f"M{L} 410h{T}M{L + T / 2} 410V{G}", 1.1, 1.2)

    # Inside: stairs, furniture and fittings, drawn finer.
    stairs = "h16v-20" * 10                                                                       # ten risers, ground to landing
    d.line(f"M272 {G}v-20" + stairs[:-4], 1.3, 1.0)
    d.line(f"M182 {G}v-34h84v34M182 {G - 34}v-18h84v18", 1.45, 1.0)                           # sofa
    d.line(f"M{MID + 30} {G}v-82h150v82M{MID + 30} {G - 82}h150M{MID + 70} {G - 82}v-22h18v22", 1.5, 1.0)  # kitchen counter, tap
    d.line(f"M{R - T - 42} 384h34v52h-34ZM{R - T - 34} 436v{G - 436}M{R - T - 16} 436v{G - 436}", 1.55, 1.1)  # boiler and pipes
    d.line(f"M190 {F1}v-46h150v46M190 {F1 - 46}v-26M340 {F1 - 46}v-20", 1.6, 1.0)             # bed 1
    d.line(f"M{MID + 40} {F1}v-46h150v46M{MID + 40} {F1 - 46}v-26M{MID + 190} {F1 - 46}v-20", 1.65, 1.0)  # bed 2
    d.line(f"M{R - 120} {F1}v-56h70v56", 1.7, 1.0)                                              # wardrobe

    d.raw(f'<g class="d-fade sx-label" style="--d:1.9s"><text x="{W - 40}" y="{G + 64}" text-anchor="end">Section A, through a let home</text></g>')
    return d.svg("split__drawing", decorative=True)
