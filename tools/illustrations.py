# Generates the site's SVG illustrations. Run: python3 tools/illustrations.py
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F="#14432E"; L="#3FA34D"
FACADES=["#E6F2E8","#F4E9D8","#DCEBF0","#F6F5F0","#EADFEA"]
def terrace(animate=True):
    W,H=760,360; G=322; out=[]
    cls=' class="draw"' if animate else ''
    fcls=' class="fill"' if animate else ''
    out.append(f'<circle{fcls} cx="612" cy="78" r="46" fill="#CFE8D3"/>')
    # roof band
    out.append(f'<path{fcls} d="M24 122 L48 94 L712 94 L736 122 Z" fill="#2B5A43"/>')
    for i in range(5):
        x=30+i*140
        out.append(f'<rect{fcls} x="{x}" y="122" width="140" height="{G-122}" fill="{FACADES[i]}"/>')
    for i in range(6):
        cx=30+i*140-9 if i>0 else 40
        if i in (0,5): continue
        out.append(f'<rect{fcls} x="{cx}" y="62" width="18" height="32" fill="#8C5A3C"/>')
        out.append(f'<path{cls} pathLength="1" d="M{cx} 94 V62 H{cx+18} V94 M{cx+3} 62 V54 H{cx+8} V62 M{cx+10} 62 V54 H{cx+15} V62" fill="none" stroke="{F}" stroke-width="2.5"/>')
    out.append(f'<path{cls} pathLength="1" d="M24 122 L48 94 L712 94 L736 122 Z" fill="none" stroke="{F}" stroke-width="3" stroke-linejoin="round"/>')
    for i in range(5):
        x=30+i*140
        d=[f"M{x} 122 V{G}"]
        # upper windows
        for wx in (x+20,x+80):
            d.append(f"M{wx} 146 h40 v50 h-40 Z M{wx+20} 146 v50 M{wx} 168 h40")
        # bay window
        d.append(f"M{x+14} {G-4} V232 L{x+22} 220 H{x+70} L{x+78} 232 V{G-4} Z M{x+14} 232 H{x+78} M{x+36} 226 V{G-4} M{x+56} 226 V{G-4} M{x+14} 266 H{x+78}")
        # door with arch
        d.append(f"M{x+94} {G} V256 a15 15 0 0 1 30 0 V{G} M{x+94} 256 H{x+124}")
        out.append(f'<path{cls} pathLength="1" d="{" ".join(d)}" fill="none" stroke="{F}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<rect{fcls} x="{x+97}" y="259" width="24" height="{G-261}" fill="{L}"/>')
    out.append(f'<path{cls} pathLength="1" d="M730 122 V{G}" fill="none" stroke="{F}" stroke-width="2.5"/>')
    # ground, path and shrubs
    out.append(f'<path{cls} pathLength="1" d="M0 {G} H760" fill="none" stroke="{F}" stroke-width="3"/>')
    out.append(f'<path{cls} pathLength="1" d="M0 {G+14} H760" fill="none" stroke="{F}" stroke-width="1.5" stroke-dasharray="none" opacity=".35"/>')
    for sx in (8,742):
        out.append(f'<circle{fcls} cx="{sx}" cy="{G-12}" r="16" fill="{L}"/>')
    # To Let board
    out.append(f'<g{fcls}><rect x="660" y="226" width="60" height="38" rx="3" fill="#fff" stroke="{F}" stroke-width="2"/><rect x="660" y="226" width="60" height="14" rx="3" fill="{L}"/><rect x="688" y="264" width="4" height="58" fill="{F}"/></g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="A row of colourful terraced houses with a To Let board">{"".join(out)}</svg>'
def lagos():
    W,H=760,360; G=270; o=[f'<circle cx="150" cy="92" r="48" fill="#F4E9D8"/>']
    towers=[(60,150,70,"#E6F2E8"),(140,96,64,"#DCEBF0"),(214,180,54,"#F6F5F0"),(278,60,78,"#E6F2E8"),(366,130,60,"#F4E9D8"),(436,84,70,"#DCEBF0"),(516,160,58,"#E6F2E8"),(584,110,66,"#F6F5F0")]
    for x,top,w,c in towers:
        o.append(f'<rect x="{x}" y="{top}" width="{w}" height="{G-top}" fill="{c}" stroke="{F}" stroke-width="2.5"/>')
        for yy in range(top+16,G-14,22):
            for xx in range(x+10,x+w-12,16):
                o.append(f'<rect x="{xx}" y="{yy}" width="8" height="10" fill="{F}" opacity=".55"/>')
    o.append(f'<path d="M278 60 L317 34 L356 60" fill="none" stroke="{F}" stroke-width="2.5"/><path d="M317 34 V14" stroke="{F}" stroke-width="2.5"/>')
    # palm
    o.append(f'<path d="M688 {G} C684 220 690 190 700 160" fill="none" stroke="#8C5A3C" stroke-width="7" stroke-linecap="round"/>')
    for d in ("M700 160 C680 150 660 156 646 170","M700 160 C716 146 738 148 752 160","M700 160 C694 140 680 128 664 126","M700 160 C708 138 724 128 740 128","M700 160 C690 170 676 184 672 200"):
        o.append(f'<path d="{d}" fill="none" stroke="{L}" stroke-width="6" stroke-linecap="round"/>')
    o.append(f'<path d="M0 {G} H760" stroke="{F}" stroke-width="3"/>')
    for k,y in enumerate((292,314,336)):
        o.append(f'<path d="M{10+k*18} {y} q20 -10 40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0" fill="none" stroke="{L}" stroke-width="2.5" opacity="{0.9-k*0.25:.2f}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{"".join(o)}</svg>'
os.makedirs(f"{ROOT}/src/partials",exist_ok=True)
open(f"{ROOT}/src/partials/hero-terrace.svg","w").write(terrace(True))
open(f"{ROOT}/public/assets/img/terrace.svg","w").write(terrace(False))
open(f"{ROOT}/public/assets/img/lagos.svg","w").write(lagos())
print("ok")
