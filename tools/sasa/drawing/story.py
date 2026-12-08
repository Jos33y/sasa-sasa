"""Home, detail C: one house through a year on guaranteed rent.

The drawing has five states, set by data-step on the .story section (src/js/16-story.js):
windows (.s-win--N) go dark or light, and one annotation (.s-note--N) shows per step.
Without JavaScript the final state shows. Styles: src/css/33-home-story.css.
"""
from . import Drawing

W, H = 900, 600
GROUND, EAVES, STRING = 520, 170, 340
X1, X2 = 170, 730
UP = [(214, 1), (394, 2), (574, 3)]          # upstairs rooms: x, window number


def _window(d, x, y, w, h, n, delay):
    d.raw(f'<path class="d-wash s-win s-win--{n}" style="--d:{delay + 1:.2f}s" d="M{x} {y}h{w}v{h}h{-w}Z"/>', "glass")
    d.rect(x, y, w, h, delay)
    d.line(f"M{x} {y + h / 2}h{w}M{x + w / 2} {y}v{h}", delay + 0.1, 1)
    d.line(f"M{x - 6} {y + h + 2}h{w + 12}", delay + 0.15, 2.2)


def _neighbour(d, x1, x2, delay):
    """Faint neighbouring houses, so the house reads as part of a terrace."""
    d.line(f"M{x1} {EAVES}H{x2}M{x1} {STRING}H{x2}M{x1} {GROUND}H{x2}", delay, 0.8)
    mid = (x1 + x2) / 2
    d.line(f"M{mid - 40} 214h80v100h-80ZM{mid - 40} 384h80v100h-80Z", delay + 0.2, 0.8)


def draw():
    d = Drawing(W, H, "A line drawing of a terraced house let on guaranteed rent. Through the year one room "
                      "falls empty, a repair is made and the house is inspected.", "story")
    d.wash_rect(X1, EAVES, X2 - X1, GROUND - EAVES, "var(--wash-3)", 1.2)
    d.wash(f"M{X1} {EAVES}L{X1 + 34} 96H{X2 - 34}L{X2} {EAVES}Z", "var(--drawing-slate)", 1.2, 0.55)
    d.rect(X1, EAVES, X2 - X1, GROUND - EAVES, 0.1, 1.8)
    d.line(f"M{X1} {EAVES}L{X1 + 34} 96H{X2 - 34}L{X2} {EAVES}", 0.15, 1.8)
    d.line(f"M{X1 + 30} 122H{X2 - 30}M{X1 + 18} 146H{X2 - 18}", 0.35, 0.8)
    d.line(f"M{X1 - 4} {EAVES}h{X2 - X1 + 8}M{X1} {STRING}h{X2 - X1}", 0.3, 1.2)
    for cx in (X1, X2):
        d.wash_rect(cx - 20, 60, 40, EAVES - 60, "var(--drawing-brick)", 1.3)
        d.line(f"M{cx - 20} {EAVES}V60h40V{EAVES}M{cx - 24} 60h48", 0.2, 1.6)
    for x, n in UP:
        _window(d, x, 210, 112, 108, n, 0.4 + n * 0.1)
    # ground floor: bay and front door
    d.wash("M196 510V386H418V510Z", "#fff", 1.4, 0.45)
    d.line("M196 510V386H418V510M188 386l10 -18H416l10 18", 0.6)
    _window(d, 210, 398, 194, 100, 4, 0.7)
    d.raw('<path class="d-wash s-win s-win--5" style="--d:1.8s" d="M553 410a31 31 0 0 1 62 0Z"/>', "glass")
    d.wash("M550 520V410a34 34 0 0 1 68 0V520Z", "var(--ink)", 1.5)
    d.line("M550 520V410a34 34 0 0 1 68 0V520M550 410h68M540 516h88M532 520h104", 0.8, 1.8)
    # street and neighbours
    d.line(f"M0 {GROUND}H{W}M0 {GROUND + 28}H{W}", 0.05, 2)
    _neighbour(d, 0, X1, 0.9)
    _neighbour(d, X2, W, 1.0)
    # one annotation per step
    d.note(584, 470, 120, 576, "Lease signed for 2 to 5 years", 0, cls="s-note s-note--1")
    d.note(450, 264, 560, 30, "Room empty. Your rent is still paid", 0, cls="s-note s-note--2")
    d.note(630, 264, 880, 30, "Leak fixed by us, at no cost to you", 0, "end", cls="s-note s-note--3")
    d.note(584, 470, 690, 576, "Inspected and recorded", 0, cls="s-note s-note--4")
    d.note(450, 110, 470, 30, "Twelve of twelve months paid", 0, cls="s-note s-note--5")
    return d.svg()
