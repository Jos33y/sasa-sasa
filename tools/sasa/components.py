"""Reusable page components. Pages call them through placeholders (see render.py)."""
from html import escape

from .config import SITE

MONTHS = ["January", "February", "March", "April", "May", "June"]
TICK = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3 3 7-7"/></svg>'


def ledger(start=6.0, step=0.35):
    """Glass panel: an example guaranteed rent ledger that ticks Paid month by month."""
    rows = "".join(f'<li><span>{m}</span><span class="ledger__paid" style="--r:{start + k * step:.2f}s">{TICK}Paid</span></li>'
                   for k, m in enumerate(MONTHS))
    return (f'<aside class="glass ledger" aria-label="Example guaranteed rent ledger">'
            f'<h2 class="glass__title">Guaranteed rent</h2><p class="glass__note">Example landlord ledger</p>'
            f'<ul class="ledger__rows">{rows}</ul></aside>')


def founder(size=80):
    f = SITE["founder"]
    return (f'<div class="founder"><picture class="avatar">'
            f'<source srcset="{f["photo"]}-avatar.webp" type="image/webp">'
            f'<img src="{f["photo"]}-avatar.jpg" alt="{escape(f["name"])}" width="{size}" height="{size}"></picture>'
            f'<div><strong>{escape(f["name"])}</strong><span>Founder. {escape(f["credentials"])}</span></div></div>')
