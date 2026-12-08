"""Area pages: one drawing per area, of the bridge it is known for (moved from Home, detail D).

Every drawing shares the same frame: 1200 x 560, ground or water at y = 440, and a dimension
along the bottom measuring the distance from Cardiff. The area facts sit beside the drawing
(the area pages); the drawing supports them and carries no annotations of its own.

Use as {{drawing:bridges:<key>}} with a key from data/areas.json.
"""
import json
import math

from . import Drawing
from ..config import DATA

WIDTH, HEIGHT, GROUND, DIM_Y = 1200, 560, 440, 512
AREAS = {a["key"]: a for a in json.loads((DATA / "areas.json").read_text(encoding="utf-8"))["areas"]}


def _q(p0, p1, p2, t):
    """Point on a quadratic curve."""
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
            u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1])


def _f(*pts):
    return " ".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def _frame(d, area, water=(0, WIDTH)):
    """Shared ground, water and the chain dimension from Cardiff."""
    x1, x2 = water
    d.wash(f"M{x1} {GROUND}H{x2}V{GROUND + 34}H{x1}Z", "var(--water)", 1.2)
    d.line(f"M0 {GROUND}H{WIDTH}", 0.05, 2)
    for k, y in enumerate((GROUND + 12, GROUND + 22)):
        d.line(f"M{x1 + 30 + k * 40} {y}h{(x2 - x1) * 0.35:.0f}M{x1 + (x2 - x1) * 0.55:.0f} {y}h{(x2 - x1) * 0.3:.0f}",
               0.8 + k * 0.1, 0.8)
    d.dimension(0, WIDTH, DIM_Y, f"{area['from']} to {area['name']}, {area['distance']}", "", "", 1.6)


def pontypridd():
    a = AREAS["pontypridd"]
    d = Drawing(WIDTH, HEIGHT, f"A line drawing of {a['bridge']}, a single high stone arch over the river.", "bridge-pontypridd")
    _frame(d, a, (230, 970))
    # banks
    d.wash("M0 440H260L250 400H0Z", "var(--wash-2)", 1.3)
    d.wash("M1200 440H940L950 400H1200Z", "var(--wash-2)", 1.3)
    d.line("M0 400H250L262 440M1200 400H950L938 440", 0.1, 1.6)
    # parapet (extrados) and arch ring (intrados)
    top = ((120, 404), (600, 40), (1080, 404))
    ring = ((262, 440), (600, 110), (938, 440))
    d.wash(f"M{_f(top[0])}Q{_f(top[1])} {_f(top[2])}L938 440Q600 110 262 440Z", "var(--stone)", 1.4)
    d.line(f"M{_f(top[0])}Q{_f(top[1])} {_f(top[2])}", 0.2, 2)
    d.line(f"M{_f(ring[0])}Q{_f(ring[1])} {_f(ring[2])}", 0.35, 2)
    d.line(f"M{_f(top[0])}L120 400M{_f(top[2])}L1080 400", 0.3, 1.6)
    # voussoirs: short stones radiating along the ring
    stones = []
    for i in range(1, 24):
        t = i / 24
        x, y = _q(*ring, t)
        nx, ny = 600 - x, 300 - y
        n = math.hypot(nx, ny) or 1
        stones.append(f"M{x:.1f} {y:.1f}l{-nx / n * 26:.1f} {-ny / n * 26:.1f}")
    d.line("".join(stones), 0.6, 0.9)
    # the three holes in each haunch, largest near the bank
    for side in (1, -1):
        for k, (t, r) in enumerate(((0.13, 30), (0.22, 22), (0.29, 15))):
            tt = t if side == 1 else 1 - t
            xo, yo = _q(*top, tt)
            xi, yi = _q(*ring, tt)
            cx, cy = (xo + xi) / 2, (yo + yi) / 2 + 4
            d.glass(f"M{cx - r:.1f} {cy:.1f}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0Z", 2.4 + k * 0.15, glow=False)
            d.line(f"M{cx - r:.1f} {cy:.1f}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0Z", 0.7 + k * 0.1, 1.4)
    return d.svg()


def newport():
    a = AREAS["newport"]
    d = Drawing(WIDTH, HEIGHT, f"A line drawing of {a['bridge']}: two lattice towers, a high beam and a hanging gondola.", "bridge-newport")
    _frame(d, a, (300, 900))
    for i, cx in enumerate((240, 960)):
        t = 0.15 + i * 0.25
        d.wash(f"M{cx - 64} 440L{cx - 18} 118H{cx + 18}L{cx + 64} 440Z", "var(--wash-4)", 1.4, 0.7)
        d.line(f"M{cx - 64} 440L{cx - 18} 118M{cx + 64} 440L{cx + 18} 118", t, 1.8)
        braces = []
        for k in range(8):
            y1, y2 = 440 - k * 40, 400 - k * 40
            w1, w2 = 64 - (440 - y1) * 46 / 322, 64 - (440 - y2) * 46 / 322
            braces.append(f"M{cx - w1:.1f} {y1}L{cx + w2:.1f} {y2}M{cx + w1:.1f} {y1}L{cx - w2:.1f} {y2}M{cx - w2:.1f} {y2}H{cx + w2:.1f}")
        d.line("".join(braces), t + 0.3, 0.9)
        back = 70 if cx < 600 else 1130
        d.line(f"M{cx} 104L{back} 440", t + 0.5, 1.1)
    # top boom, a truss between the towers
    d.wash("M190 96H1010V128H190Z", "var(--wash-4)", 1.5, 0.7)
    d.line("M190 96H1010M190 128H1010M190 96V128M1010 96V128", 0.5, 1.8)
    d.line("".join(f"M{x} 128L{x + 20} 96L{x + 40} 128" for x in range(190, 1010, 40)), 0.8, 0.9)
    # trolley, cables and gondola over the river
    gx = 640
    d.line(f"M{gx - 30} 128h60v12h-60Z", 1.0, 1.4)
    d.line("".join(f"M{gx + o} 140L{gx + o * 2.2:.0f} 392" for o in (-24, -8, 8, 24)), 1.2, 0.9)
    d.wash(f"M{gx - 80} 392h160v18h-160Z", "var(--wash-3)", 1.8)
    d.line(f"M{gx - 80} 392h160v18h-160ZM{gx - 30} 392v-28h60v28", 1.4, 1.6)
    d.glass(f"M{gx - 24} 370h48v16h-48Z", 2.6)
    return d.svg()


def clifton():
    a = AREAS["clifton"]
    d = Drawing(WIDTH, HEIGHT, f"A line drawing of {a['bridge']}: two stone towers on the cliffs with chains carrying the deck.", "bridge-clifton")
    _frame(d, a, (300, 900))
    # gorge cliffs
    left, right = "M0 200H232L262 300L300 440H0Z", "M1200 200H968L938 300L900 440H1200Z"
    d.wash(left, "var(--wash-2)", 1.3)
    d.wash(right, "var(--wash-2)", 1.3)
    d.line("M0 200H232L262 300L300 440M1200 200H968L938 300L900 440", 0.1, 1.8)
    d.line("M40 250h150M70 300h170M30 350h200M100 400h170M1010 250h150M960 300h170M970 350h200M930 400h170", 0.5, 0.8)
    # towers with tall arched openings
    for i, cx in enumerate((250, 950)):
        t = 0.25 + i * 0.25
        d.wash(f"M{cx - 34} 200L{cx - 26} 52H{cx + 26}L{cx + 34} 200Z", "var(--stone)", 1.4)
        d.line(f"M{cx - 34} 200L{cx - 26} 52H{cx + 26}L{cx + 34} 200M{cx - 30} 64h60", t, 1.8)
        d.line(f"M{cx - 14} 200V100a14 14 0 0 1 28 0V200", t + 0.2, 1.4)
        back = 40 if cx < 600 else 1160
        d.line(f"M{cx} 60L{back} 200", t + 0.4, 1.2)
    # chains, deck and hangers
    chain = ((250, 62), (600, 300), (950, 62))
    d.line(f"M{_f(chain[0])}Q{_f(chain[1])} {_f(chain[2])}", 0.7, 2)
    d.line("M232 214H968M232 226H968", 0.6, 1.6)
    hangers = []
    for i in range(1, 20):
        x, y = _q(*chain, i / 20)
        hangers.append(f"M{x:.1f} {y:.1f}V214")
    d.line("".join(hangers), 1.0, 0.8)
    for k, x in enumerate(range(300, 950, 108)):
        d.glass(f"M{x} 206h6v-6h-6Z", 2.4 + k * 0.08)
    return d.svg()


def lekki():
    a = AREAS["lekki"]
    d = Drawing(WIDTH, HEIGHT, f"A line drawing of {a['bridge']}: a single tall pylon with fanned cables over the lagoon, a palm on the shore.", "bridge-lekki")
    _frame(d, a, (60, 1200))
    # skyline beyond the lagoon
    blocks = [(820, 260, 40), (870, 220, 34), (912, 300, 48), (968, 240, 30), (1006, 280, 52), (1068, 210, 38), (1114, 290, 44)]
    for k, (x, y, w) in enumerate(blocks):
        d.wash(f"M{x} 440V{y}h{w}V440Z", "var(--wash-4)", 1.6, 0.6)
        d.line(f"M{x} 440V{y}h{w}V440", 0.9 + k * 0.05, 1)
        d.glass(f"M{x + 8} {y + 20}h{w - 16}v8h{16 - w}Z", 2.6 + k * 0.1)
    # deck
    d.wash("M0 318Q520 296 1200 322V336Q520 310 0 332Z", "var(--white)", 1.5)
    d.line("M0 318Q520 296 1200 322M0 332Q520 310 1200 336", 0.3, 1.8)
    d.line("".join(f"M{x} {336 - (1 - abs(x - 520) / 680) * 14:.0f}V440" for x in (120, 920)), 0.5, 1.6)
    # pylon and fanned stays
    px = 520
    d.wash(f"M{px - 14} 440L{px - 8} 40H{px + 8}L{px + 14} 440Z", "var(--white)", 1.5)
    d.line(f"M{px - 14} 440L{px - 8} 40H{px + 8}L{px + 14} 440M{px - 12} 330h24", 0.2, 2)
    stays = []
    for k in range(7):
        y = 60 + k * 16
        stays.append(f"M{px} {y}L{140 + k * 50} {316 - k * 1.5:.1f}M{px} {y}L{900 - k * 50} {318 - k * 1.5:.1f}")
    d.line("".join(stays), 0.8, 0.9)
    d.raw(f'<path class="d-glass glow d-lamp" d="M{px - 5} 34h10v8h-10Z" style="--l:2.4s"/>', "glass")
    # palm on the near shore
    d.line("M60 440Q74 360 58 290", 1.0, 2)
    d.line("M58 290q-40 -10 -62 18M58 290q-30 -30 -58 -24M58 290q10 -36 44 -40M58 290q36 -14 64 8M58 290q24 10 34 40", 1.2, 1.4)
    return d.svg()


PANELS = {"pontypridd": pontypridd, "newport": newport, "clifton": clifton, "lekki": lekki}


def draw(key="pontypridd"):
    return PANELS[key]()
