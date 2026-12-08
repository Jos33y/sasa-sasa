"""Home, detail B: four front doors, one per visitor. Each door opens when its card is hovered or focused.

Use as {{drawing:doors:<key>}} with a key from data/audiences.json. The doors are decorative:
the card text beside them carries the meaning.
"""
import json

from . import Drawing
from ..config import DATA
from ..icons import ICONS

W, H = 260, 360
X, Y, DW, DH = 62, 104, 136, 226          # door opening
WALLS = ["var(--wash-1)", "var(--wash-2)", "var(--wash-3)", "var(--wash-4)"]
AUDIENCES = json.loads((DATA / "audiences.json").read_text(encoding="utf-8"))["audiences"]


def _leaf(colour, t):
    """The door leaf as one group, so CSS can swing it open on its hinge."""
    px, pw = X + 14, (DW - 40) / 2
    panels = "".join(
        f'<path class="d-ink" pathLength="1" style="--d:{t + 0.4 + k * 0.05:.2f}s" stroke-width="1.1" '
        f'd="M{px + c * (pw + 12):.1f} {y}h{pw:.1f}v{h}h{-pw:.1f}Z"/>'
        for k, (c, y, h) in enumerate(((0, Y + 16, 92), (1, Y + 16, 92), (0, Y + 128, 70), (1, Y + 128, 70))))
    return (f'<g class="d-door__leaf">'
            f'<path class="d-wash" style="--d:{t + 1.1:.2f}s" fill="{colour}" d="M{X} {Y}h{DW}v{DH}h{-DW}Z"/>'
            f'<path class="d-ink" pathLength="1" style="--d:{t + 0.2:.2f}s" stroke-width="1.8" d="M{X} {Y}h{DW}v{DH}h{-DW}Z"/>'
            f'{panels}'
            f'<path class="d-ink d-door__metal" pathLength="1" style="--d:{t + 0.7:.2f}s" stroke-width="1.6" '
            f'd="M{X + 48} {Y + 116}h40v8h-40ZM{X + 116} {Y + 112}a5 5 0 1 0 0.1 0M{X + 68} {Y + 52}a9 9 0 1 0 0.1 0"/>'
            f'</g>')


def draw(key):
    i = next(n for n, a in enumerate(AUDIENCES) if a["key"] == key)
    a = AUDIENCES[i]
    d = Drawing(W, H, f"A front door for {a['title']}", f"door-{key}")
    t = 0.1 + i * 0.12
    # wall, inside light (seen when the door opens), surround and step
    d.wash_rect(18, 30, W - 36, H - 30 - 18, WALLS[i], t + 1.0)
    d.raw(f'<path class="d-door__inside" d="M{X} {Y}h{DW}v{DH}h{-DW}Z"/>', "wash")
    d.line(f"M18 {H - 18}V30H{W - 18}V{H - 18}", t, 1.4)
    d.line(f"M{X - 10} {Y + DH}V{Y}a{DW / 2 + 10} {DW / 2 + 10} 0 0 1 {DW + 20} 0V{Y + DH}", t + 0.1, 1.6)
    d.glass(f"M{X} {Y}a{DW / 2} {DW / 2} 0 0 1 {DW} 0Z", 1.6 + i * 0.15)
    cx = X + DW / 2
    d.line(f"M{X} {Y}a{DW / 2} {DW / 2} 0 0 1 {DW} 0Z"
           + "".join(f"M{cx} {Y}l{dx} {dy}" for dx, dy in ((-60, -30), (-36, -58), (0, -68), (36, -58), (60, -30))),
           t + 0.3, 1.1)
    d.raw(_leaf(a["door"], t), "ink")
    d.line(f"M{X - 22} {Y + DH}h{DW + 44}v14h{-DW - 44}ZM{X - 32} {Y + DH + 14}h{DW + 64}", t + 0.5, 1.4)
    # house plaque with the visitor's icon
    icon = ICONS[a["icon"]].replace('<svg viewBox="0 0 24 24"', '<svg x="214" y="196" width="24" height="24" viewBox="0 0 24 24" class="d-door__icon"', 1)
    d.raw(f'<g class="d-fade" style="--d:{t + 1.2:.2f}s"><rect x="208" y="190" width="36" height="36" rx="5" class="d-door__plaque"/>{icon}</g>')
    return d.svg(decorative=True)
