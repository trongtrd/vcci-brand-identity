"""Render the brand board (board/vcci-brand-board.html) to board/export/ and measure its cards for the guide.

Outputs:  board/export/VCCI-Brand-Identity-Board@2x.png   (4800 px wide)
          board/export/VCCI-Brand-Identity-Board_preview.jpg (1600 px wide)
          board/export/VCCI-Brand-Identity-Board.pdf      (single page, vector text)
          build/board/rects.json                          (card positions, used by tools/guide/prepare_images.py)
Run from the repository root:  python tools/board/render.py [--quick]   (--quick: 1x PNG to build/board/ only)
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image
from env import ROOT, build, run_edge

Image.MAX_IMAGE_PIXELS = None
HTML = os.path.join(ROOT, 'board', 'vcci-brand-board.html')
EXPORT = os.path.join(ROOT, 'board', 'export'); os.makedirs(EXPORT, exist_ok=True)
URL = lambda p: 'file:///' + p.replace(os.sep, '/').replace(' ', '%20')
BG = np.array([0xEE, 0xEA, 0xE0])          # board background colour


def edge(*args):
    return run_edge(list(args))


STRIP = 2450      # CSS px per screenshot: in one 9,800 px picture at 2x Edge left the lower cards unpainted (December 2026)


def screenshot(scale, out):
    """The board as one picture, photographed in strips and joined."""
    s = open(HTML, encoding='utf-8').read(); strips = []
    tmp = os.path.join(ROOT, 'board', '_strip.html'); shot = build('board', '_strip.png')
    try:
        for top in range(0, 9800, STRIP):
            css = f'<style>html{{height:{STRIP}px;overflow:hidden}}body{{position:absolute;left:0;top:-{top}px;width:100%}}</style>'
            open(tmp, 'w', encoding='utf-8').write(s.replace('</head>', css + '</head>', 1))
            edge(f'--force-device-scale-factor={scale}', f'--window-size=2400,{STRIP}', '--virtual-time-budget=6000', f'--screenshot={shot}', URL(tmp))
            strips.append(Image.open(shot).convert('RGB').copy()); os.remove(shot)
    finally:
        os.remove(tmp)
    im = Image.new('RGB', (2400 * scale, 9800 * scale), tuple(int(v) for v in BG))
    for k, strip in enumerate(strips): im.paste(strip, (0, k * STRIP * scale))
    a = np.asarray(im).astype(np.int16)
    rows = np.where((np.abs(a - BG).sum(2) > 12).any(1))[0]
    end = min(im.size[1], rows.max() + 1 + int(80 * scale))   # keep the 80 px bottom margin
    im = im.crop((0, 0, im.size[0], end)); im.save(out)
    return im, end / scale


def check_painted(im, scale, rects):
    """Every card must have been painted: it holds something other than the board background, and the last card ends 80 px above the edge."""
    a = np.asarray(im).astype(np.int16); bad = []
    for i, name, x, y, w, h in rects:
        card = a[int(y * scale):int((y + h) * scale):4, int(x * scale):int((x + w) * scale):4]
        if (y + h) * scale > len(a) or not (np.abs(card - BG).sum(2) > 60).any(): bad.append(name)
    last = max(y + h for _, _, _, y, _, h in rects)
    if abs(len(a) / scale - last - 80) > 3: bad.append(f'height {len(a) / scale:.0f} instead of {last + 80}')
    return bad


def measure():
    """Card rectangles (CSS px) via a temporary copy of the board with a measuring script."""
    s = open(HTML, encoding='utf-8').read()
    js = ("<script>window.addEventListener('load',()=>{const r=[...document.querySelectorAll('section.card')].map((e,i)=>{"
          "const b=e.getBoundingClientRect();const t=(e.querySelector('.cl .t')||{}).textContent||e.className;"
          "return [i,t,Math.round(b.left),Math.round(b.top+scrollY),Math.round(b.width),Math.round(b.height)]});"
          "const p=document.createElement('pre');p.id='rects';p.textContent=JSON.stringify(r);document.body.appendChild(p)})</script>")
    tmp = os.path.join(ROOT, 'board', '_measure.html')
    open(tmp, 'w', encoding='utf-8').write(s.replace('</body>', js + '</body>'))
    try:
        dom = edge('--window-size=2400,9800', '--virtual-time-budget=5000', '--dump-dom', URL(tmp)).stdout
    finally:
        os.remove(tmp)
    m = re.search(r'<pre id="rects">(.*?)</pre>', dom, re.S)
    if not m:   # Edge's launcher can return before the browser prints the DOM (seen with Edge open, October 2026)
        raise RuntimeError('Edge --dump-dom returned no DOM; the card positions for the guide could not be measured. '
                           'Try again with all Edge windows closed.')
    rects = json.loads(m.group(1))
    json.dump(rects, open(build('board', 'rects.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return rects


if __name__ == '__main__':
    if '--quick' in sys.argv:
        im, h = screenshot(1, build('board', 'board@1x.png')); print('quick render', im.size); sys.exit()
    im, h = screenshot(2, os.path.join(EXPORT, 'VCCI-Brand-Identity-Board@2x.png'))
    im.resize((1600, round(im.size[1] * 1600 / im.size[0])), Image.LANCZOS).save(os.path.join(EXPORT, 'VCCI-Brand-Identity-Board_preview.jpg'), quality=90)
    # PDF: one page sized to the board
    s = open(HTML, encoding='utf-8').read()
    s = re.sub(r'@page\{size:[^}]*\}', f'@page{{size:2400px {round(h)}px;margin:0}}', s)
    tmp = os.path.join(ROOT, 'board', '_print.html'); open(tmp, 'w', encoding='utf-8').write(s)
    try:
        edge('--no-pdf-header-footer', '--virtual-time-budget=6000', f'--print-to-pdf={os.path.join(EXPORT, "VCCI-Brand-Identity-Board.pdf")}', URL(tmp))
    finally:
        os.remove(tmp)
    rects = measure()
    bad = check_painted(im, 2, rects)
    if bad: raise SystemExit('board picture incomplete: ' + ', '.join(bad))
    if not check_painted(im.crop((0, 0, im.size[0], im.size[1] // 2)), 2, rects): raise SystemExit('self-test: a half-painted board was not caught')
    print('board', im.size, f'{round(h)} css px;', len(rects), 'cards measured')
