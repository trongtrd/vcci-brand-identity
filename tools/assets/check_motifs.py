"""Check that every bronze drum in the kit is the drum of the VCCI logo: not redrawn, completed, thinned out or mirrored.

Run from the repository root:  python tools/assets/check_motifs.py
  1 graphics   04_Graphics/VCCI_Drum_* holds every contour one sees on the logo's drum and nothing else, VCCI_Sun-14_* a part of them,
               as the original path data, upright and at the logo's proportions
  2 copies     the drums inside the Quarto extensions (Typst constant, slide CSS) are those files
  3 sources    no script draws its own drum or star, and the withdrawn motifs of version 1.0 are gone
  4 self-test  a drum with an added ring, a missing figure, a moved curve, a mirrored or a stretched drum must all fail
Images made from these files (Word, PowerPoint, guide) are looked at by a person.
"""
import base64, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_assets as BA

LOGO = open(os.path.join(BA.OUT, '01_Logo', 'SVG', 'VCCI_Logo_Primary.svg'), encoding='utf-8').read()
WHOLE, SUN = BA.drum_outlines(), BA.drum_outlines(sun=True)
WITHDRAWN = re.compile(r'Drum-Ring|Drum-ring|Drum-Engraving|Radiance|Drum-dot|star_pts|starPts|engraving\(|radiance\(')


def faults(svg, expected):
    """What is wrong with the drum in this SVG; an empty list when it is the logo's."""
    out = []
    drawn = [m for d in re.findall(r'<path[^>]*? d="([^"]+)"', svg) for m in re.findall(r'M[^M]+', d)]
    if extra := [x for x in drawn if x not in expected]: out.append(f'{len(extra)} contours not in the logo')
    if missing := [x for x in expected if x not in drawn]: out.append(f'{len(missing)} contours of the logo missing')
    if n := len(re.findall(r'<(?:circle|ellipse|line|polyline|polygon|rect|use|image)\b', svg)): out.append(f'{n} added shapes')
    moves = re.findall(r'\btransform="([^"]*)"', svg)
    if not all(re.fullmatch(r'(?:scale\(\d*\.?\d+\) ?|translate\([-\d. ]+\) ?)+', t) for t in moves):
        out.append(f'mirrored, turned or stretched: {moves}')      # one positive factor keeps the direction and the proportions
    return out


def main():
    bad = []
    def report(what, found):
        print('ok  ' if not found else 'FAIL', what, '; '.join(found))
        if found: bad.append(what)

    report('contours come from the logo file', [f'{n} not in VCCI_Logo_Primary.svg' for n in [sum(x not in LOGO for x in WHOLE)] if n])
    files = {}
    for name, expected in (('VCCI_Drum_Line_Blue', WHOLE), ('VCCI_Drum_Line_White', WHOLE), ('VCCI_Sun-14_Line_Blue', SUN)):
        files[name] = open(os.path.join(BA.OUT, '04_Graphics', name + '.svg'), encoding='utf-8').read()
        report(name, faults(files[name], expected))
    others = [os.path.basename(f) for f in glob.glob(os.path.join(BA.OUT, '04_Graphics', '*.svg')) if re.search('drum|sun|star', os.path.basename(f), re.I)]
    report('no other drum in 04_Graphics', sorted(set(others) - {n + '.svg' for n in files}))

    ext = os.path.join(BA.ROOT, 'quarto-vcci', '_extensions', 'vcci')
    css = open(os.path.join(ext, 'vcci-slides', 'assets.css'), encoding='utf-8').read()
    for var, name in (('--vcci-drum', 'VCCI_Drum_Line_Blue'), ('--vcci-drum-white', 'VCCI_Drum_Line_White')):
        m = re.search(re.escape(var) + r':url\("data:image/svg\+xml;base64,([^"]+)"', css)
        report(f'slides {var}', [] if m and base64.b64decode(m.group(1)).decode('utf-8') == files[name] else ['is not the file in 04_Graphics'])
    for typ in glob.glob(os.path.join(ext, '*', '*.typ')):
        for m in re.finditer(r'#let VCCI-RING = "((?:[^"\\]|\\.)*)"', open(typ, encoding='utf-8').read()):
            report('Typst drum in ' + os.path.relpath(typ, ext).replace(os.sep, '/'), faults(m.group(1).replace('\\"', '"'), WHOLE))

    here = os.path.abspath(__file__)
    src = [f for pat in ('tools/**/*.py', 'tools/**/*.js', 'board/*.html', 'skills/**/*.py', 'quarto-vcci/*.py', 'quarto-vcci/src/**/*.*')
           for f in glob.glob(os.path.join(BA.ROOT, *pat.split('/')), recursive=True) if os.path.abspath(f) != here and f.endswith(('.py', '.js', '.html', '.lua', '.scss', '.typ', '.md'))]
    report('no withdrawn or self-drawn motif in the sources', [os.path.relpath(f, BA.ROOT) for f in src if WITHDRAWN.search(open(f, encoding='utf-8', errors='replace').read())])

    good = files['VCCI_Drum_Line_White']
    broken = {'added ring': good.replace('</g>', '<circle cx="1641.78" cy="499.99" r="40"/></g>'),
              'missing figure': good.replace(WHOLE[40], ''),
              'moved curve': good.replace(WHOLE[40], re.sub(r'\d+\.\d+', lambda m: f'{float(m.group()) + 1:.2f}', WHOLE[40], count=1)),
              'mirrored drum': re.sub(r'scale\(([\d.]+)\)', r'scale(-\1 \1)', good),
              'stretched drum': re.sub(r'scale\(([\d.]+)\)', r'scale(\1 3.6)', good)}
    for what, svg in broken.items():
        report(f'self-test: {what} is caught', [] if svg != good and faults(svg, WHOLE) else ['not caught'])
    print(f'\n{len(bad)} failed' if bad else '\nall drums are the drum of the logo'); return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
