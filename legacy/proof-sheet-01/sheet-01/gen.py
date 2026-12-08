"""Generates the Sheet 01 hero proof as one self-contained HTML file."""
import base64, io, sys
from pathlib import Path
from PIL import Image

SITE = Path(__file__).resolve().parents[2] / 'public'
FONTS = SITE / 'assets/fonts'
BARLOW = FONTS
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'Sheet 01 hero proof.html'

b64 = lambda p: base64.b64encode(Path(p).read_bytes()).decode()

def portrait():
    im = Image.open(SITE / 'assets/img/photos/founder.jpg').convert('RGB')
    # square centred on the face, with head and shoulders
    im = im.crop((240, 40, 900, 700)).resize((360, 360), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=84)
    return base64.b64encode(buf.getvalue()).decode()

# ---------------------------------------------------------------- drawing
INK = '#14432E'
WASH = ['#F1CFC6', '#D7E7CF', '#F4E4AE', '#CFE2EC', '#E9D6E8']
DOOR = ['#14432E', '#B5473A', '#1F4E79', '#14432E', '#6B3E75']
GROUND, EAVES, STRING = 500, 172, 332
X0, W = 112, 296

ink, wash, glass = [], [], []
d = 0.0  # running delay for the draw sequence

def line(path, delay, w=1.6, extra=''):
    ink.append(f'<path class="ink" pathLength="1" d="{path}" style="--d:{delay:.2f}s" stroke-width="{w}" {extra}/>')

def rect(x, y, w, h, delay, sw=1.6):
    line(f'M{x} {y}h{w}v{h}h{-w}Z', delay, sw)

def sash(x, y, w, h, delay, light_delay, glow=True):
    glass.append(f'<rect class="glass{" glow" if glow else ""}" x="{x}" y="{y}" width="{w}" height="{h}" style="--l:{light_delay:.2f}s"/>')
    rect(x, y, w, h, delay)
    line(f'M{x} {y + h / 2}h{w}M{x + w / 2} {y}v{h}', delay + 0.1, 1)
    line(f'M{x - 6} {y + h + 2}h{w + 12}', delay + 0.15, 2.2)  # sill

N = 4
for i in range(N):
    x = X0 + i * W
    t = 0.25 + i * 0.22
    # wall wash and facade
    wash.append(f'<rect class="wash" x="{x}" y="{EAVES}" width="{W}" height="{GROUND - EAVES}" fill="{WASH[i]}" style="--d:{t + 1.3:.2f}s"/>')
    rect(x, EAVES, W, GROUND - EAVES, t, 1.8)
    # roof slope and slate courses
    wash.append(f'<path class="wash" d="M{x} {EAVES}L{x + 30} 104H{x + W - 30}L{x + W} {EAVES}Z" fill="#8FA3A0" opacity=".55" style="--d:{t + 1.3:.2f}s"/>')
    line(f'M{x} {EAVES}L{x + 30} 104H{x + W - 30}L{x + W} {EAVES}', t + 0.05, 1.8)
    for k, yy in enumerate((126, 148)):
        inset = 30 - (yy - 104) * 30 / 68
        line(f'M{x + inset + 4} {yy}H{x + W - inset - 4}', t + 0.2 + k * 0.05, 0.8)
    # cornice and string course
    line(f'M{x - 4} {EAVES}h{W + 8}M{x - 4} {EAVES + 8}h{W + 8}', t + 0.15, 1.2)
    line(f'M{x} {STRING}h{W}', t + 0.2, 1.1)
    # first floor sashes
    sash(x + 46, 214, 70, 92, t + 0.3, 3.1 + i * 0.18, glow=i != 2)
    sash(x + 180, 214, 70, 92, t + 0.35, 3.2 + i * 0.18, glow=i in (0, 3))
    # ground floor bay
    bx = x + 26
    wash.append(f'<path class="wash" d="M{bx - 6} {GROUND - 10}V372H{bx + 146}V{GROUND - 10}Z" fill="#fff" opacity=".45" style="--d:{t + 1.4:.2f}s"/>')
    line(f'M{bx - 6} {GROUND - 10}V372H{bx + 146}V{GROUND - 10}', t + 0.4, 1.6)
    line(f'M{bx - 12} 372l8 -16H{bx + 144}l8 16', t + 0.45, 1.6)
    for k, (ox, ww) in enumerate(((0, 34), (40, 60), (106, 34))):
        sash(bx + ox, 386, ww, 84, t + 0.5 + k * 0.05, 3.0 + i * 0.18, glow=(i + k) % 2 == 0)
    # door with fanlight
    dx = x + 206
    wash.append(f'<path class="wash" d="M{dx} {GROUND}V394a24 24 0 0 1 48 0V{GROUND}Z" fill="{DOOR[i]}" style="--d:{t + 1.5:.2f}s"/>')
    line(f'M{dx} {GROUND}V394a24 24 0 0 1 48 0V{GROUND}', t + 0.55, 1.8)
    line(f'M{dx} 394h48', t + 0.6, 1)
    glass.append(f'<path class="glass glow" d="M{dx + 3} 391a21 21 0 0 1 42 0Z" style="--l:{3.4 + i * 0.18:.2f}s"/>')
    line(f'M{dx + 38} 446v8', t + 0.65, 2.4)  # handle
    line(f'M{dx - 8} {GROUND - 4}h64M{dx - 14} {GROUND}h76', t + 0.6, 1.4)  # step

# party wall chimneys
for i in range(N + 1):
    cx = X0 + i * W
    t = 0.3 + min(i, N - 1) * 0.22
    wash.append(f'<rect class="wash" x="{cx - 20}" y="70" width="40" height="{EAVES - 70}" fill="#C9A38A" style="--d:{t + 1.3:.2f}s"/>')
    line(f'M{cx - 20} {EAVES}V70h40V{EAVES}', t + 0.1, 1.6)
    line(f'M{cx - 24} 70h48M{cx - 24} 78h48', t + 0.15, 1.2)
    for p in (-10, 6):
        line(f'M{cx + p} 70v-16h8v16', t + 0.2, 1.2)

# front garden walls and railings, pavement
line(f'M{X0 - 20} {GROUND}H{X0 + N * W + 20}', 0.1, 2.4)
line(f'M{X0 - 40} {GROUND + 26}H{1560}', 0.15, 1.2)
for i in range(N):
    x = X0 + i * W
    t = 0.7 + i * 0.22
    line(f'M{x} {GROUND + 26}V{GROUND + 4}h{180}v22', t, 1.4)
    rails = ''.join(f'M{x + 8 + r * 14} {GROUND + 4}v-22' for r in range(12))
    line(rails, t + 0.1, 1)
    line(f'M{x} {GROUND - 18}h188', t + 0.1, 1)

# street lamp
lx = 58
line(f'M{lx} {GROUND + 26}V250M{lx - 14} 250h28l-6 -26h-16Z', 1.6, 1.6)
glass.append(f'<path class="glass glow lamp" d="M{lx - 9} 248h18l-4 -20h-10Z" style="--l:2.7s"/>')

ELEVATION = ''.join(wash) + ''.join(glass) + ''.join(ink)

# To Let board in front of house 3
BX = X0 + 2 * W + 120
BOARD = f'''
<g class="board" fill="none" stroke="#14432E" stroke-linecap="round">
  <path class="ink" pathLength="1" d="M{BX} {GROUND + 2}V300" stroke-width="3" style="--d:1.9s"/>
  <g class="face face-a">
    <rect x="{BX - 66}" y="236" width="132" height="70" rx="3" fill="#fff" stroke="{INK}" stroke-width="1.6"/>
    <text stroke="none" x="{BX}" y="283" text-anchor="middle" class="board-text">TO LET</text>
  </g>
  <g class="face face-b">
    <rect x="{BX - 66}" y="236" width="132" height="70" rx="3" fill="{INK}"/>
    <text stroke="none" x="{BX}" y="263" text-anchor="middle" class="board-small">LET BY</text>
    <text stroke="none" x="{BX}" y="292" text-anchor="middle" class="board-text light">SASA</text>
  </g>
</g>'''

# Annotations: leader line from a point on the drawing to a label
def note(px, py, lx, ly, text, delay, anchor='start'):
    tx = lx + (8 if anchor == 'start' else -8)
    return (f'<g class="note" style="--d:{delay}s">'
            f'<circle cx="{px}" cy="{py}" r="4.5" class="dot"/>'
            f'<path class="leader" pathLength="1" d="M{px} {py}L{lx} {ly}" />'
            f'<text x="{tx}" y="{ly + 6}" text-anchor="{anchor}">{text}</text></g>')

NOTES = ''.join([
    note(X0 + 2 * W + 230, 440, X0 + 2 * W + 290, 586, 'Rent paid every month, occupied or not', 4.4),
    note(X0 + 3 * W + 215, 260, X0 + 3 * W - 60, 46, 'Repairs and maintenance handled by us', 4.7, 'end'),
    note(X0 + 70, 420, X0 + 10, 586, 'Inspected on a regular schedule', 5.0),
])

# Dimension line under the street
DY = 640
DIM = f'''
<g class="dim" fill="none" stroke="#14432E" stroke-linecap="round">
  <path class="ink" pathLength="1" d="M{X0} {DY - 14}v28M{X0 + N * W} {DY - 14}v28M{X0} {DY}H{X0 + N * W}" stroke-width="1.2" style="--d:5.3s"/>
  <path class="ink" pathLength="1" d="M{X0 + 14} {DY - 7}L{X0} {DY}L{X0 + 14} {DY + 7}M{X0 + N * W - 14} {DY - 7}L{X0 + N * W} {DY}L{X0 + N * W - 14} {DY + 7}" stroke-width="1.2" style="--d:5.5s"/>
  <rect x="{X0 + N * W / 2 - 250}" y="{DY - 16}" width="500" height="32" fill="var(--paper)" class="dim-bg" stroke="none"/>
  <text x="{X0 + N * W / 2}" y="{DY + 7}" text-anchor="middle" class="dim-label" stroke="none">Letting and looking after homes since 2020</text>
  <text x="{X0}" y="{DY + 40}" class="dim-end" stroke="none">2020</text>
  <text x="{X0 + N * W}" y="{DY + 40}" text-anchor="end" class="dim-end" stroke="none">Today</text>
</g>'''

# North arrow
NORTH = f'''<g class="north" transform="translate(1530 40)">
  <circle r="22" fill="none" stroke="{INK}" stroke-width="1"/>
  <path d="M0 -18L7 8L0 3L-7 8Z" fill="{INK}"/><text y="-28" text-anchor="middle">N</text></g>'''

NOTES = NOTES.replace('<g class="note"', '<g class="note keep"', 1)
SVG = f'''<svg class="elevation" viewBox="0 0 1600 700" role="img" aria-labelledby="elev-t">
<title id="elev-t">A line drawing of a row of five Cardiff terraced houses. A To Let board in front of the middle house turns over to read Let by SASA, and the windows light up.</title>
<g fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round">{ELEVATION}</g>
{BOARD}{NOTES}{DIM}{NORTH}
</svg>'''

MONTHS = ['January', 'February', 'March', 'April', 'May', 'June']
LEDGER_ROWS = ''.join(
    f'<li style="--r:{6.0 + k * 0.35:.2f}s"><span>{m}</span><span class="paid"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3 3 7-7"/></svg>Paid</span></li>'
    for k, m in enumerate(MONTHS))

html = Path(__file__).with_name('template.html').read_text()
for k, v in {
    '{{SVG}}': SVG, '{{LEDGER}}': LEDGER_ROWS, '{{PORTRAIT}}': portrait(),
    '{{LOGO}}': b64(SITE / 'assets/img/sasa-horizontal-colour.svg'),
    '{{F_JAK8}}': b64(FONTS / 'plus-jakarta-sans-latin-800-normal.woff2'),
    '{{F_JAK6}}': b64(FONTS / 'plus-jakarta-sans-latin-600-normal.woff2'),
    '{{F_INT4}}': b64(FONTS / 'inter-latin-400-normal.woff2'),
    '{{F_INT5}}': b64(FONTS / 'inter-latin-500-normal.woff2'),
    '{{F_BAR4}}': b64(BARLOW / 'barlow-semi-condensed-latin-400-normal.woff2'),
    '{{F_BAR5}}': b64(BARLOW / 'barlow-semi-condensed-latin-500-normal.woff2'),
}.items():
    html = html.replace(k, v)
OUT.write_text(html)
print(OUT, len(html) // 1024, 'KB')
