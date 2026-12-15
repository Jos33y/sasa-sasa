"""Investors, detail B: the site plan of a rent to rent house, the way an architect draws a site plan.

A street of five terraced plots seen from above. The middle plot is the subject: the plot and the building are the
owner's (sand), the house as a whole is run by the operator (mint), and the rooms are let to the tenants (sky).
The neighbours are drawn in ink only. Each washed part carries data-for with a key from data/investors.json
(how.groups), so pointing at or tapping an item in the list lights its part (src/js/15-link-hover.js).
The list carries the meaning, so the drawing is decorative for assistive tech.

Use as {{drawing:siteplan}}.
"""
from . import Drawing

W, H = 900, 600
LEFT, PLOT_W, PLOTS = 60, 156, 5
BACK, FRONT = 56, 430          # back and front boundaries of the plots
PAVE_B = 466                   # back of the kerb
ROAD_T, ROAD_B = 466, 560      # carriageway
HOUSE_T, HOUSE_B = 236, 410    # house footprint, back and front walls
INSET = 10                     # house set in from the party walls of its plot
SUBJECT = 2                    # the middle plot


def _box(x, y, w, h):
    return f"M{x} {y}h{w}v{h}h{-w}Z"


def draw():
    d = Drawing(W, H, "Site plan of a rent to rent house: the owner's plot, the operator's house, the tenants' rooms",
                "siteplan")
    x0 = LEFT + SUBJECT * PLOT_W
    hx0, hx1 = x0 + INSET, x0 + PLOT_W - INSET

    # Rooms let to tenants: four bedrooms around a shared core (kitchen and hall stay with the house).
    rw = (hx1 - hx0 - 12) / 2
    rooms = (_box(hx0 + 4, HOUSE_T + 4, rw, 58) + _box(hx0 + 8 + rw, HOUSE_T + 4, rw, 58)
             + _box(hx0 + 4, HOUSE_B - 62, rw, 58) + _box(hx0 + 8 + rw, HOUSE_B - 62, rw, 58))
    d.raw(f'<path class="sx-zone sx-zone--sand" data-for="owner" d="{_box(x0, BACK, PLOT_W, FRONT - BACK)}"/>'
          f'<path class="sx-zone sx-zone--mint" data-for="operator" d="{_box(hx0, HOUSE_T, hx1 - hx0, HOUSE_B - HOUSE_T)}"/>'
          f'<path class="sx-zone sx-zone--sky" data-for="tenants" d="{rooms}"/>', "wash")

    # Street: kerb, pavement edge, carriageway and its centre line.
    d.line(f"M30 {FRONT}H{W - 30}M30 {PAVE_B}H{W - 30}M30 {ROAD_B}H{W - 30}", 0.0, 1.4)
    d.line("".join(f"M{x} {(ROAD_T + ROAD_B) / 2}h28" for x in range(44, W - 50, 56)), 0.2, 1.0)

    # Plot boundaries for the whole terrace, then every house footprint.
    bounds = f"M{LEFT} {BACK}H{LEFT + PLOTS * PLOT_W}" + "".join(
        f"M{LEFT + i * PLOT_W} {BACK}V{FRONT}" for i in range(PLOTS + 1))
    d.line(bounds, 0.3, 1.2)
    houses = "".join(_box(LEFT + i * PLOT_W + INSET, HOUSE_T, PLOT_W - 2 * INSET, HOUSE_B - HOUSE_T) for i in range(PLOTS))
    d.line(houses, 0.5, 1.8)
    # Rear extensions on the neighbours, and the hatch that marks them as not part of the deal.
    ext = "".join(_box(LEFT + i * PLOT_W + INSET, HOUSE_T - 56, 64, 56) for i in range(PLOTS) if i != SUBJECT)
    d.line(ext, 0.6, 1.2)
    hatch = ""
    for i in range(PLOTS):
        if i == SUBJECT:
            continue
        a = LEFT + i * PLOT_W + INSET
        b = a + PLOT_W - 2 * INSET
        hatch += "".join(f"M{x} {HOUSE_B}l{-(HOUSE_B - HOUSE_T)} {-(HOUSE_B - HOUSE_T)}"
                         for x in range(a + 20, b + (HOUSE_B - HOUSE_T), 20))
    others = "".join(_box(LEFT + i * PLOT_W + INSET, HOUSE_T, PLOT_W - 2 * INSET, HOUSE_B - HOUSE_T)
                     for i in range(PLOTS) if i != SUBJECT)
    d.raw(f'<clipPath id="sp-clip"><path d="{others}"/></clipPath>', "ink")
    d.raw(f'<path class="sp-hatch" clip-path="url(#sp-clip)" d="{hatch}"/>', "ink")

    # The subject house: the inside walls, front door and path.
    walls = (f"M{hx0 + 4 + rw + 2} {HOUSE_T}v62M{hx0 + 4 + rw + 2} {HOUSE_B}v-62"
             f"M{hx0} {HOUSE_T + 66}H{hx1}M{hx0} {HOUSE_B - 66}H{hx1}")
    d.line(walls, 0.8, 1.0)
    door = (x0 + PLOT_W / 2)
    d.line(f"M{door - 10} {HOUSE_B}v20h20v-20M{door} {HOUSE_B + 20}V{FRONT}", 0.9, 1.0)

    # Gardens: a bin store in the subject plot, trees across the terrace.
    d.line(f"M{x0 + PLOT_W - 50} {BACK + 14}h36v26h-36Z", 1.0, 0.9)
    trees = "".join(f"M{cx} {cy}m-18 0a18 18 0 1 0 36 0a18 18 0 1 0 -36 0"
                    for cx, cy in ((LEFT + 100, 120), (LEFT + PLOT_W + 60, 100), (LEFT + 3 * PLOT_W + 110, 130),
                                   (LEFT + 4 * PLOT_W + 50, 96), (x0 + 36, 104)))
    d.line(trees, 1.1, 0.9)

    # North point.
    d.line(f"M{W - 28} 64l-11 28h22ZM{W - 28} 64v-18", 1.2, 1.0)

    labels = [("The owner's plot", x0 + PLOT_W / 2, HOUSE_T - 18, "sx-label--strong"),
              ("Bin store", x0 + PLOT_W - 32, BACK + 56, ""),
              ("Rooms", x0 + PLOT_W / 2, HOUSE_T + 40, ""),
              ("Kitchen and hall", x0 + PLOT_W / 2, (HOUSE_T + HOUSE_B) / 2 + 5, ""),
              ("Pavement", 120, (FRONT + PAVE_B) / 2 + 6, ""),
              ("Street", 120, ROAD_B - 14, ""),
              ("N", W - 28, 114, "")]
    text = "".join(f'<text x="{x}" y="{y}" text-anchor="middle" class="{c}">{t}</text>' for t, x, y, c in labels)
    d.raw(f'<g class="d-fade sx-label" style="--d:1.6s">{text}'
          f'<text x="{W - 30}" y="{H - 14}" text-anchor="end">Site plan, a rent to rent house</text></g>')
    return d.svg("split__drawing", decorative=True)
