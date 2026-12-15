"""Learn, the Serviced accommodation guide: a front door with a key safe beside a month of bookings.

The door is drawn as an elevation, with a key safe for self check-in. The calendar is a month of 35 nights with
the booked nights washed in mint, so the point of the guide reads at a glance: income comes night by night, and
only on the nights that are booked. Decorative: the guide says it in words.

Use as {{drawing:stay}}.
"""
from . import Drawing

W, H = 900, 520
G = 460                                   # ground line
DOOR_X, DOOR_W, DOOR_TOP = 90, 170, 110
CAL_X, CAL_Y, CELL, GAP = 380, 96, 64, 8  # calendar origin and cell size
BOOKED = {1, 2, 3, 5, 6, 9, 10, 11, 12, 13, 15, 16, 19, 20, 22, 23, 24, 25, 26, 27, 29, 30, 33, 34}


def draw():
    d = Drawing(W, H, "A front door with a key safe, beside a month of nights with the booked ones shaded", "stay")

    # Calendar wash first, so the ink sits on top.
    for n in range(35):
        r, c = divmod(n, 7)
        x, y = CAL_X + c * (CELL + GAP), CAL_Y + r * (CELL + GAP)
        if n in BOOKED:
            d.wash_rect(x, y, CELL, CELL, "var(--wash-2)", 1.2 + n * 0.02)
    d.wash_rect(DOOR_X + 12, DOOR_TOP + 12, DOOR_W - 24, G - DOOR_TOP - 12, "var(--wash-3)", 0.8, 0.7)

    # Ground and the wall around the door.
    d.line(f"M40 {G}H{W - 40}", 0.0, 1.6)
    d.line(f"M{DOOR_X - 30} {G}V{DOOR_TOP - 40}H{DOOR_X + DOOR_W + 30}V{G}", 0.15, 1.4)
    # Door frame, leaf, panels, fanlight, handle, step.
    d.rect(DOOR_X, DOOR_TOP, DOOR_W, G - DOOR_TOP, 0.3, 1.8)
    d.rect(DOOR_X + 12, DOOR_TOP + 12, DOOR_W - 24, G - DOOR_TOP - 12, 0.45, 1.2)
    d.line(f"M{DOOR_X + 12} {DOOR_TOP + 70}H{DOOR_X + DOOR_W - 12}", 0.55, 1.0)
    d.line("".join(f"M{DOOR_X + 12 + k * (DOOR_W - 24) / 4:.0f} {DOOR_TOP + 12}v58" for k in range(1, 4)), 0.6, 0.8)
    d.rect(DOOR_X + 32, DOOR_TOP + 96, DOOR_W - 64, 110, 0.7, 0.9)
    d.rect(DOOR_X + 32, DOOR_TOP + 230, DOOR_W - 64, 96, 0.75, 0.9)
    d.line(f"M{DOOR_X + DOOR_W - 34} {DOOR_TOP + 214}h-14", 0.8, 2.2)
    d.line(f"M{DOOR_X - 16} {G}v-10h{DOOR_W + 32}v10", 0.85, 1.2)
    # Key safe on the wall: a box with a keypad.
    kx, ky = DOOR_X + DOOR_W + 44, DOOR_TOP + 150
    d.rect(kx, ky, 46, 64, 0.95, 1.4)
    d.line("".join(f"M{kx + 10 + c * 13} {ky + 14 + r * 13}h6" for r in range(3) for c in range(3)), 1.05, 1.2)

    # Calendar grid, then the day headings.
    for n in range(35):
        r, c = divmod(n, 7)
        d.rect(CAL_X + c * (CELL + GAP), CAL_Y + r * (CELL + GAP), CELL, CELL, 1.0 + n * 0.015, 1.0)
    heads = "".join(f'<text x="{CAL_X + c * (CELL + GAP) + CELL / 2}" y="{CAL_Y - 14}" text-anchor="middle">{t}</text>'
                    for c, t in enumerate("MTWTFSS"))
    keys = (f'<rect x="{CAL_X}" y="{H - 40}" width="16" height="16" fill="var(--wash-2)" stroke="var(--ink)" stroke-width="1.2"/>'
            f'<text x="{CAL_X + 26}" y="{H - 27}">Booked night</text>'
            f'<rect x="{CAL_X + 170}" y="{H - 40}" width="16" height="16" fill="none" stroke="var(--ink)" stroke-width="1.2"/>'
            f'<text x="{CAL_X + 196}" y="{H - 27}">Empty night</text>')
    d.raw(f'<g class="d-fade sx-label" style="--d:1.7s">{heads}{keys}'
          f'<text x="{kx + 23}" y="{ky + 88}" text-anchor="middle">Key safe</text></g>')
    return d.svg("stay__drawing", decorative=True)
