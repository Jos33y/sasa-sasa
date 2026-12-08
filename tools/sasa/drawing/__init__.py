"""Drawing library for the SASA drawing set.

Every illustration on the site is composed from these primitives, so line
weights, animation timing, annotation style and dimension lines stay identical
across sheets. Drawings are generated at build time and inlined as SVG.

Animation contract (styles live in src/css/15-drawing.css):
  .d-ink    stroke draws in, delay from --d
  .d-wash   colour fades in, delay from --d
  .d-glass  window glass; with .glow it lights up, delay from --l
  .d-note   annotation: dot, leader, then label, delay from --d
  .d-fade   any group that simply fades in, delay from --d
Drawings start paused and play when scrolled into view (src/js/12-motion.js).
"""
from html import escape


def _n(v):
    """Compact number formatting for SVG output."""
    return f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


class Drawing:
    def __init__(self, width, height, title, name):
        self.width, self.height = width, height
        self.title, self.name = title, name
        self.layers = {"wash": [], "glass": [], "ink": [], "over": []}

    # ---- ink -------------------------------------------------------------
    def line(self, d, delay, weight=1.6):
        self.layers["ink"].append(
            f'<path class="d-ink" pathLength="1" d="{d}" stroke-width="{_n(weight)}" style="--d:{delay:.2f}s"/>')

    def rect(self, x, y, w, h, delay, weight=1.6):
        self.line(f"M{_n(x)} {_n(y)}h{_n(w)}v{_n(h)}h{_n(-w)}Z", delay, weight)

    # ---- colour ----------------------------------------------------------
    def wash(self, d, fill, delay, opacity=None):
        op = f' opacity="{opacity}"' if opacity is not None else ""
        self.layers["wash"].append(f'<path class="d-wash" d="{d}" fill="{fill}"{op} style="--d:{delay:.2f}s"/>')

    def wash_rect(self, x, y, w, h, fill, delay, opacity=None):
        self.wash(f"M{_n(x)} {_n(y)}h{_n(w)}v{_n(h)}h{_n(-w)}Z", fill, delay, opacity)

    def glass(self, d, light_delay, glow=True):
        cls = "d-glass glow" if glow else "d-glass"
        self.layers["glass"].append(f'<path class="{cls}" d="{d}" style="--l:{light_delay:.2f}s"/>')

    # ---- drafting conventions -------------------------------------------
    def note(self, px, py, lx, ly, text, delay, anchor="start", cls=""):
        """Annotation: a dot on the drawing, a leader line, and a label. cls adds classes for state-driven notes."""
        tx = lx + (8 if anchor == "start" else -8)
        klass = f"d-note {cls}".strip()
        self.layers["over"].append(
            f'<g class="{klass}" style="--d:{delay:.2f}s">'
            f'<circle cx="{_n(px)}" cy="{_n(py)}" r="4.5" class="d-note__dot"/>'
            f'<path class="d-note__leader" pathLength="1" d="M{_n(px)} {_n(py)}L{_n(lx)} {_n(ly)}"/>'
            f'<text x="{_n(tx)}" y="{_n(ly + 6)}" text-anchor="{anchor}">{escape(text)}</text></g>')

    def dimension(self, x1, x2, y, label, start, end, delay):
        """Dimension line with ticks, arrowheads, a centred label and end labels."""
        mid, a = (x1 + x2) / 2, 14
        self.line(f"M{_n(x1)} {_n(y - 14)}v28M{_n(x2)} {_n(y - 14)}v28M{_n(x1)} {_n(y)}H{_n(x2)}", delay, 1.2)
        self.line(f"M{_n(x1 + a)} {_n(y - 7)}L{_n(x1)} {_n(y)}L{_n(x1 + a)} {_n(y + 7)}"
                  f"M{_n(x2 - a)} {_n(y - 7)}L{_n(x2)} {_n(y)}L{_n(x2 - a)} {_n(y + 7)}", delay + 0.2, 1.2)
        half = len(label) * 5.6 + 22
        self.layers["over"].append(
            f'<g class="d-fade d-dim" style="--d:{delay + 0.5:.2f}s">'
            f'<rect x="{_n(mid - half)}" y="{_n(y - 16)}" width="{_n(half * 2)}" height="32" class="d-dim__mask"/>'
            f'<text x="{_n(mid)}" y="{_n(y + 7)}" text-anchor="middle">{escape(label)}</text>'
            f'<text x="{_n(x1)}" y="{_n(y + 40)}" class="d-dim__end">{escape(start)}</text>'
            f'<text x="{_n(x2)}" y="{_n(y + 40)}" text-anchor="end" class="d-dim__end">{escape(end)}</text></g>')

    def north(self, x, y, delay):
        self.layers["over"].append(
            f'<g class="d-fade d-north" transform="translate({_n(x)} {_n(y)})" style="--d:{delay:.2f}s">'
            f'<circle r="22"/><path d="M0 -18L7 8L0 3L-7 8Z"/><text y="-28" text-anchor="middle">N</text></g>')

    def raw(self, svg, layer="over"):
        self.layers[layer].append(svg)

    # ---- output ----------------------------------------------------------
    def svg(self, extra_class="", decorative=False):
        """decorative=True hides the drawing from assistive tech when nearby text already says it all."""
        body = "".join(self.layers["wash"]) + "".join(self.layers["glass"]) + "".join(self.layers["ink"])
        cls = f"drawing drawing--{self.name} {extra_class}".strip()
        if decorative:
            label = 'aria-hidden="true" focusable="false"'
        else:
            tid = f"dt-{self.name}"
            label = f'role="img" aria-labelledby="{tid}"><title id="{tid}">{escape(self.title)}</title'
        return (f'<svg class="{cls}" viewBox="0 0 {self.width} {self.height}" {label}>'
                f'<g class="d-lines">{body}</g>{"".join(self.layers["over"])}</svg>')


def build(spec):
    """Returns the SVG for a drawing module: 'terrace', or 'bridges:clifton' to pass an argument to draw()."""
    from importlib import import_module
    name, _, arg = spec.partition(":")
    mod = import_module(f"sasa.drawing.{name}")
    return mod.draw(arg) if arg else mod.draw()
