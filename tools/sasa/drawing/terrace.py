"""Sheet 01, street elevation: a row of Cardiff terraced houses.

The To Let board in front of the third house turns over to Let by SASA, the
windows light up, and annotations point at what SASA looks after.
"""
from ..config import FACTS
from . import Drawing

GROUND, EAVES, STRING = 500, 172, 332
X0, W, HOUSES = 112, 296, 4
WALLS = ["var(--wash-1)", "var(--wash-2)", "var(--wash-3)", "var(--wash-4)"]
DOORS = ["var(--ink)", "var(--door-red)", "var(--door-blue)", "var(--ink)"]


def _sash(d, x, y, w, h, delay, light, glow=True):
    d.glass(f"M{x} {y}h{w}v{h}h{-w}Z", light, glow)
    d.rect(x, y, w, h, delay)
    d.line(f"M{x} {y + h / 2}h{w}M{x + w / 2} {y}v{h}", delay + 0.1, 1)
    d.line(f"M{x - 6} {y + h + 2}h{w + 12}", delay + 0.15, 2.2)


def _house(d, i):
    x, t = X0 + i * W, 0.25 + i * 0.22
    d.wash_rect(x, EAVES, W, GROUND - EAVES, WALLS[i], t + 1.3)
    d.rect(x, EAVES, W, GROUND - EAVES, t, 1.8)
    # roof and slate courses
    d.wash(f"M{x} {EAVES}L{x + 30} 104H{x + W - 30}L{x + W} {EAVES}Z", "var(--drawing-slate)", t + 1.3, 0.55)
    d.line(f"M{x} {EAVES}L{x + 30} 104H{x + W - 30}L{x + W} {EAVES}", t + 0.05, 1.8)
    for k, yy in enumerate((126, 148)):
        inset = 30 - (yy - 104) * 30 / 68
        d.line(f"M{x + inset + 4:.1f} {yy}H{x + W - inset - 4:.1f}", t + 0.2 + k * 0.05, 0.8)
    d.line(f"M{x - 4} {EAVES}h{W + 8}M{x - 4} {EAVES + 8}h{W + 8}", t + 0.15, 1.2)
    d.line(f"M{x} {STRING}h{W}", t + 0.2, 1.1)
    # first floor
    _sash(d, x + 46, 214, 70, 92, t + 0.3, 3.1 + i * 0.18, glow=i != 2)
    _sash(d, x + 180, 214, 70, 92, t + 0.35, 3.2 + i * 0.18, glow=i in (0, 3))
    # bay window
    bx = x + 26
    d.wash(f"M{bx - 6} {GROUND - 10}V372H{bx + 146}V{GROUND - 10}Z", "#fff", t + 1.4, 0.45)
    d.line(f"M{bx - 6} {GROUND - 10}V372H{bx + 146}V{GROUND - 10}", t + 0.4)
    d.line(f"M{bx - 12} 372l8 -16H{bx + 144}l8 16", t + 0.45)
    for k, (ox, ww) in enumerate(((0, 34), (40, 60), (106, 34))):
        _sash(d, bx + ox, 386, ww, 84, t + 0.5 + k * 0.05, 3.0 + i * 0.18, glow=(i + k) % 2 == 0)
    # front door with fanlight and step
    dx = x + 206
    d.wash(f"M{dx} {GROUND}V394a24 24 0 0 1 48 0V{GROUND}Z", DOORS[i], t + 1.5)
    d.line(f"M{dx} {GROUND}V394a24 24 0 0 1 48 0V{GROUND}", t + 0.55, 1.8)
    d.line(f"M{dx} 394h48", t + 0.6, 1)
    d.glass(f"M{dx + 3} 391a21 21 0 0 1 42 0Z", 3.4 + i * 0.18)
    d.line(f"M{dx + 38} 446v8", t + 0.65, 2.4)
    d.line(f"M{dx - 8} {GROUND - 4}h64M{dx - 14} {GROUND}h76", t + 0.6, 1.4)


def _chimney(d, i):
    cx, t = X0 + i * W, 0.3 + min(i, HOUSES - 1) * 0.22
    d.wash_rect(cx - 20, 70, 40, EAVES - 70, "var(--drawing-brick)", t + 1.3)
    d.line(f"M{cx - 20} {EAVES}V70h40V{EAVES}", t + 0.1)
    d.line(f"M{cx - 24} 70h48M{cx - 24} 78h48", t + 0.15, 1.2)
    for p in (-10, 6):
        d.line(f"M{cx + p} 70v-16h8v16", t + 0.2, 1.2)


def _street(d):
    end = X0 + HOUSES * W
    d.line(f"M{X0 - 20} {GROUND}H{end + 20}", 0.1, 2.4)
    d.line(f"M{X0 - 70} {GROUND + 26}H1560", 0.15, 1.2)
    for i in range(HOUSES):
        x, t = X0 + i * W, 0.7 + i * 0.22
        d.line(f"M{x} {GROUND + 26}V{GROUND + 4}h180v22", t, 1.4)
        d.line("".join(f"M{x + 8 + r * 14} {GROUND + 4}v-22" for r in range(12)), t + 0.1, 1)
        d.line(f"M{x} {GROUND - 18}h188", t + 0.1, 1)
    lx = 58
    d.line(f"M{lx} {GROUND + 26}V250M{lx - 14} 250h28l-6 -26h-16Z", 1.6)
    d.raw(f'<path class="d-glass glow d-lamp" d="M{lx - 9} 248h18l-4 -20h-10Z" style="--l:2.7s"/>', "glass")


def _board(d):
    bx = X0 + 2 * W + 120
    d.line(f"M{bx} {GROUND + 2}V300", 1.9, 3)
    d.raw(
        f'<g class="d-board">'
        f'<g class="d-board__face d-board__face--a"><rect x="{bx - 66}" y="236" width="132" height="70" rx="3"/>'
        f'<text x="{bx}" y="283" text-anchor="middle">TO LET</text></g>'
        f'<g class="d-board__face d-board__face--b"><rect x="{bx - 66}" y="236" width="132" height="70" rx="3"/>'
        f'<text x="{bx}" y="263" text-anchor="middle" class="d-board__small">LET BY</text>'
        f'<text x="{bx}" y="292" text-anchor="middle">SASA</text></g></g>')


def draw():
    d = Drawing(1600, 700, "A line drawing of a row of four Cardiff terraced houses. A To Let board in front of "
                           "the third house turns over to read Let by SASA, and the windows light up.", "terrace")
    for i in range(HOUSES):
        _house(d, i)
    for i in range(HOUSES + 1):
        _chimney(d, i)
    _street(d)
    _board(d)
    d.note(X0 + 2 * W + 230, 440, X0 + 2 * W + 290, 586, "Rent paid every month, occupied or not", 4.4)
    d.note(X0 + 3 * W + 215, 260, X0 + 3 * W - 60, 46, "Repairs and maintenance handled by us", 4.7, "end")
    d.note(X0 + 70, 420, X0 + 10, 586, "Inspected on a regular schedule", 5.0)
    d.dimension(X0, X0 + HOUSES * W, 640, f"Letting and looking after homes since {FACTS['founded']}", FACTS["founded"], "Today", 5.3)
    d.north(1530, 40, 5.9)
    return d.svg()
