"""Find a home, detail B: the floor plan of a shared house, drawn the way an architect draws a plan.

Your room is washed in mint, the rooms you share (kitchen, lounge, bathroom) in sand. Another tenant's room and
the hall stay unwashed. Every washed room carries data-for with a key from data/rent.json (shared.groups), so
pointing at or tapping an item in the list lights its room and dims the rest (src/js/15-link-hover.js).
The list carries the meaning, so the drawing is decorative for assistive tech.

Use as {{drawing:plan}}.
"""
from . import Drawing

W, H = 900, 620
X0, Y0, X1, Y1 = 60, 40, 840, 560      # outer faces of the external walls
T = 14                                   # external wall thickness
I = 10                                   # internal wall thickness
TOP_B = 290                              # underside of the top row of rooms (hall starts below its wall)
HALL_B = 352                             # underside of the hall (bottom row starts below its wall)
V1, V2 = 330, 570                        # walls between the three top rooms
V3 = 470                                 # wall between the kitchen and the lounge


def _box(x, y, w, h):
    return f"M{x} {y}h{w}v{h}h{-w}Z"


def _hwall(y, a, b, gaps, t):
    """A horizontal wall from x=a to x=b, drawn as two faces, with openings (x1, x2) closed by short returns."""
    d, x = "", a
    for g1, g2 in sorted(gaps) + [(b, b)]:
        if g1 > x:
            d += f"M{x} {y}H{g1}M{x} {y + t}H{g1}"
        if g1 < b:
            d += f"M{g1} {y}v{t}M{g2} {y}v{t}"
        x = g2
    return d


def _vwall(x, a, b, gaps, t):
    d, y = "", a
    for g1, g2 in sorted(gaps) + [(b, b)]:
        if g1 > y:
            d += f"M{x} {y}V{g1}M{x + t} {y}V{g1}"
        if g1 < b:
            d += f"M{x} {g1}h{t}M{x} {g2}h{t}"
        y = g2
    return d


def _window(x1, x2, y, t):
    """Glazing in an external wall opening: three fine lines across the wall."""
    return f"M{x1} {y}H{x2}M{x1} {y + t / 2}H{x2}M{x1} {y + t}H{x2}"


def _door_down(x, y, w):
    """A door hinged at (x, y) swinging into the room below, open at 90 degrees."""
    return f"M{x} {y}v{w}A{w} {w} 0 0 0 {x + w} {y}"


def _door_up(x, y, w):
    """A door hinged at (x, y) swinging into the room above."""
    return f"M{x} {y}v{-w}A{w} {w} 0 0 1 {x + w} {y}"


def draw():
    d = Drawing(W, H, "Floor plan of a shared house: your room, and the rooms you share", "plan")
    xi0, yi0, xi1, yi1 = X0 + T, Y0 + T, X1 - T, Y1 - T     # inner faces

    # Clear room areas (inside the walls).
    rooms = {
        "room": _box(xi0, yi0, V1 - xi0, TOP_B - yi0),
        "other": _box(V1 + I, yi0, V2 - V1 - I, TOP_B - yi0),
        "bathroom": _box(V2 + I, yi0, xi1 - V2 - I, TOP_B - yi0),
        "kitchen": _box(xi0, HALL_B + I, V3 - xi0, yi1 - HALL_B - I),
        "lounge": _box(V3 + I, HALL_B + I, xi1 - V3 - I, yi1 - HALL_B - I),
    }
    zones = [f'<path class="sx-zone sx-zone--mint" data-for="room" d="{rooms["room"]}"/>']
    zones += [f'<path class="sx-zone sx-zone--sand" data-for="{k}" d="{rooms[k]}"/>' for k in ("kitchen", "lounge", "bathroom")]
    d.raw("".join(zones), "wash")

    # External walls, with the front door in the hall and windows in every room.
    top_windows = [(140, 260), (400, 500), (690, 790)]
    bottom_windows = [(170, 350), (580, 760)]
    entrance = (TOP_B + I + 2, HALL_B - 2)
    d.line(_hwall(Y0, X0, X1, top_windows, T) + _hwall(Y1 - T, X0, X1, bottom_windows, T)
           + _vwall(X0, Y0, Y1, [entrance], T) + _vwall(X1 - T, Y0, Y1, [], T), 0.0, 1.8)
    glazing = "".join(_window(a, b, Y0, T) for a, b in top_windows) + "".join(_window(a, b, Y1 - T, T) for a, b in bottom_windows)
    d.line(glazing, 0.35, 0.8)

    # Internal walls, with a door from the hall into every room.
    top_doors = [(250, 310), (490, 550), (770, 830 - T)]
    bottom_doors = [(370, 430), (490, 550)]
    d.line(_hwall(TOP_B, xi0, xi1, top_doors, I) + _hwall(HALL_B, xi0, xi1, bottom_doors, I)
           + _vwall(V1, yi0, TOP_B, [], I) + _vwall(V2, yi0, TOP_B, [], I) + _vwall(V3, HALL_B + I, yi1, [], I), 0.25, 1.4)

    # Door swings: leaf and arc, drawn fine.
    swings = "".join(_door_up(a, TOP_B, b - a) for a, b in top_doors)
    swings += "".join(_door_down(a, HALL_B + I, b - a) for a, b in bottom_doors)
    swings += f"M{xi0} {entrance[0]}h{entrance[1] - entrance[0]}A{entrance[1] - entrance[0]} {entrance[1] - entrance[0]} 0 0 1 {xi0} {entrance[1]}"
    d.line(swings, 0.6, 0.8)

    # Furniture and fittings, finest line.
    def bed(x, y):
        return f"M{x} {y}h104v150h-104ZM{x + 8} {y + 8}h88v26h-88Z"
    fit = bed(90, 112) + "M268 70h48v110h-48ZM238 110h22v34h-22Z" + "M86 70h96v30h-96Z"   # your room: bed, desk, chair, wardrobe
    fit += bed(358, 112) + "M512 70h44v96h-44Z"                                            # the other room: bed, desk
    fit += "M594 68h70v170h-70ZM602 76h54v154h-54Z"                                        # bath
    fit += "M700 68h50v36h-50ZM725 86m-12 0a12 9 0 1 0 24 0a12 9 0 1 0 -24 0"              # basin
    fit += "M790 68h28v26h-28ZM804 112m-14 0a14 18 0 1 0 28 0a14 18 0 1 0 -28 0"         # toilet
    stairs = "".join(f"M{x} {TOP_B + I}V{HALL_B}" for x in range(640, 760, 14))
    fit += f"M640 {TOP_B + I}h120v{HALL_B - TOP_B - I}h-120Z" + stairs                       # stairs up
    k = HALL_B + I
    fit += f"M{xi0} {yi1 - 44}h{300 - xi0}v44M{xi0 + 44} {k}v{yi1 - 44 - k}M{xi0} {k}h44"   # kitchen counter, L shaped
    fit += "".join(f"M{xi0 + 22} {y}m-10 0a10 10 0 1 0 20 0a10 10 0 1 0 -20 0" for y in (410, 444))  # hob
    fit += f"M190 {yi1 - 38}h52v30h-52Z"                                                     # sink
    fit += "M220 412h120v62h-120ZM238 400h26v10h-26ZM296 400h26v10h-26ZM238 476h26v10h-26ZM296 476h26v10h-26Z"  # table, chairs
    fit += "M766 384h46v140h-46ZM766 384h12v140"                                             # sofa
    fit += "M640 420h80v56h-80Z" + "M560 470h52v48h-52ZM560 470h52v10"                       # coffee table, armchair
    d.line(fit, 0.9, 0.9)

    labels = [("Your room", 168, 282, "sx-label--strong"), ("Another room", 430, 282, ""), ("Bathroom", 700, 282, ""),
              ("Hall", 160, 326, ""), ("Kitchen", 210, 392 - 8, ""), ("Lounge", 640, 392 - 8, "")]
    text = "".join(f'<text x="{x}" y="{y}" text-anchor="middle" class="{c}">{t}</text>' for t, x, y, c in labels)
    d.raw(f'<g class="d-fade sx-label" style="--d:1.6s">{text}'
          f'<text x="{W - 60}" y="{H - 24}" text-anchor="end">Plan, a shared house</text></g>')
    return d.svg("split__drawing", decorative=True)
