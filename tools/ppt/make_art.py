"""Background artwork for the VCCI PowerPoint template (16:9, 13.333 x 7.5 in at 192 dpi).

"Vầng trống": the drum of the VCCI logo, in fine outline, rises from a corner of the slide, tone on tone; one gold arc around
it is the only gold, and never crosses the drum.
On section slides the background carries the thin track, and the gold arc is a PowerPoint shape on the slide
(make_pptx.js and the skill's render_deck.py), because its place depends on the number of parts."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'))
import build_assets as BA
from PIL import Image

OUT = os.path.join(os.getcwd(), 'build', 'ppt', 'art'); os.makedirs(OUT, exist_ok=True)
W, H = 2560, 1440
SKY, MIST = '#8FA6D6', '#C9D6F2'

def render(name, body):
    html = os.path.join(OUT, f'_{name}.html')   # one page per image; drawing units: 1/120 in (1600 x 900)
    open(html, 'w', encoding='utf-8').write(f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}</style></head>'
                                            f'<body><svg style="display:block" width="{W}" height="{H}" viewBox="0 0 1600 900">{body}</svg></body></html>')
    BA.env.run_edge(['--force-device-scale-factor=1', f'--window-size={W},{H}', '--virtual-time-budget=3000',
                     f'--screenshot={os.path.join(OUT, name)}.png', 'file:///' + html.replace(os.sep, '/')])
    Image.open(os.path.join(OUT, name + '.png')).convert('RGB').save(os.path.join(OUT, name + '.jpg'), quality=94, subsampling=0, optimize=True)   # a third of the PNG

def drum(cx, cy, r, colour, opacity):
    return f'<g transform="translate({cx} {cy})">{BA.drum(colour, 1.25 if r > 500 else .8, opacity, r)}</g>'

def arc(cx, cy, r, a0, a1, colour, width):      # degrees, clockwise from three o'clock, as in PowerPoint; r: height, as upright as the drum
    rx = r * BA.DRUM_ASPECT
    def p(a):
        t = math.atan2(rx * math.sin(math.radians(a)), r * math.cos(math.radians(a)))
        return '%.1f %.1f' % (cx + rx * math.cos(t), cy + r * math.sin(t))
    return f'<path d="M{p(a0)}A{rx:.1f} {r} 0 0 1 {p(a1)}" fill="none" stroke="{colour}" stroke-width="{width}"/>'

def blue(cx, cy):     # VCCI Blue, a little lighter where the drum rises
    return (f'<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="1500"><stop offset="0" stop-color="#3358AE"/>'
            f'<stop offset=".55" stop-color="{BA.BLUE}"/><stop offset="1" stop-color="#1E3B80"/></radialGradient></defs><rect width="1600" height="900" fill="url(#g)"/>')

C, R, ARC = (1500, 1010), 740, 772      # centre of the drum, below the bottom-right corner; half height of the drum and of the arc
render('cover_light', f'<rect width="1600" height="900" fill="{BA.PAPER}"/>' + drum(*C, R, BA.BLUE, .42) + arc(*C, ARC, 188, 268, BA.GOLD, 6))
render('blue_event', blue(*C) + drum(*C, R, MIST, .42) + arc(*C, ARC, 188, 268, BA.GOLD, 6))
render('blue_section', blue(*C) + drum(*C, R, MIST, .42) + arc(*C, ARC, 188, 271, SKY, 2))
render('blue_plain', blue(1560, 1010) + drum(1560, 1010, 410, MIST, .3))          # key figures, statement, quote, photo band
render('blue_closing', blue(-50, 1010) + drum(-50, 1010, 690, MIST, .42) + arc(-50, 1010, 722, 266, 352, BA.GOLD, 6)
       + f'<rect x="828" y="438" width="675.6" height="366" rx="7" fill="{BA.PAPER}"/>')
print('art ok')
