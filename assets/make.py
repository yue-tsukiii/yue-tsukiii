"""Draws the banner: a moon hops along the letters of "tsukiii", the shadows on the ground turn with it,
and it leaves a crescent, a half and a full moon on the three i's.

    python3 assets/make.py <Inter Black .ttf>    ->  assets/day.svg, assets/night.svg   (needs fontTools)
"""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

W, H, BASE, LEFT, WIDTH = 1200, 460, 338, 175, 850                        # card, ground line, where the word sits
LOOP, HOP, FIRST = 9.6, .62, .55                                          # seconds: one round, one hop, the first landing
LOOK = {'day':   dict(bg='#E7DFFF', ground='#D9CDFF', ink='#1A1033', shade='#7B5CFF', dark='#1A1033', glow=.32),
        'night': dict(bg='#1A1033', ground='#241746', ink='#E7DFFF', shade='#0C0620', dark='#35286A', glow=.34)}
MOON = '#D6FF4F'

# the letters
font = TTFont(sys.argv[1]); glyphs, cmap, em = font.getGlyphSet(), font.getBestCmap(), font['head'].unitsPerEm
names = [cmap[ord(c)] for c in 'tsuk'] + [cmap[0x131]] * 3                # dotless i: the moons are the dots
def box(n): pen = BoundsPen(glyphs); glyphs[n].draw(pen); return pen.bounds
pos = [-box(names[0])[0]]
for a, b, gap in zip(names, names[1:], (.030, .042, .068, .036, .068, .068)): pos.append(pos[-1] + box(a)[2] + gap * em - box(b)[0])
k = WIDTH / (pos[-1] + box(names[-1])[2]); letters = []
for n, p in zip(names, pos):
    pen = SVGPathPen(glyphs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')); glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, LEFT + p * k, BASE)))
    x0, _, x1, top = box(n); letters.append(dict(d=pen.getCommands(), x0=LEFT + (p + x0) * k, x1=LEFT + (p + x1) * k, top=BASE - top * k))
stem = letters[-1]['x1'] - letters[-1]['x0']; R = stem * .60
for i, l in enumerate(letters):
    l['cx'] = (l['x0'] + l['x1']) / 2
    l['land'] = (l['x0'] + stem / 2 if i == 3 else l['cx'] - 6 * (i == 0), l['top'] - R - (R * .5 if i > 3 else 2))      # on the k it lands on the stem

# where the moon is, and when: in from the left, seven landings, a rest on the last i, out to the right
leave = LOOP - 1.3
path = [(0, (-90, 170))] + [(FIRST + HOP * i, l['land']) for i, l in enumerate(letters)] + [(leave, letters[-1]['land']), (LOOP - .45, (1300, 150)), (LOOP, (1300, 150))]
at = lambda s: f'{s / LOOP * 100:.2f}%'
css = [f'.a{{animation:0s linear -5.6s infinite;animation-duration:{LOOP}s}}@media(prefers-reduced-motion:reduce){{.a{{animation-play-state:paused}}}}',
       '.mx{animation-name:mx}@keyframes mx{' + ''.join(f'{at(t)}{{transform:translateX({x:.1f}px)}}' for t, (x, _) in path) + '}']
up = ''
for (t, p), (u, q) in zip(path, path[1:]):
    up += f'{at(t)}{{transform:translateY({p[1]:.1f}px);animation-timing-function:cubic-bezier(.2,.6,.4,1)}}'
    if p != q:
        turn = .5 if abs(p[1] - q[1]) < 20 else .42 if p[1] < q[1] else .6
        up += f'{at(t + (u - t) * turn)}{{transform:translateY({max(R + 8, min(p[1], q[1]) - 44):.1f}px);animation-timing-function:cubic-bezier(.6,0,.8,.4)}}'
css.append(f'.my{{animation-name:my}}@keyframes my{{{up}100%{{transform:translateY({path[-1][1][1]:.1f}px)}}}}')

word = shadows = dots = ''
for i, l in enumerate(letters):
    lean = ''.join(f'{at(t)}{{transform:skewX({max(-62, min(62, (l["cx"] - p[0]) / 330 * 45)):.1f}deg)}}' for t, p in path)
    css.append(f'.s{i},.l{i}{{transform-origin:{l["cx"]:.1f}px {BASE}px}}.s{i}{{animation-name:s{i}}}@keyframes s{i}{{{lean}}}')
    shadows += f'<g class="a s{i}"><path transform="matrix(1 0 0 -.62 0 {BASE * 1.62:.2f})" d="{l["d"]}"/></g>'
    t = path[i + 1][0]                                                    # the letter gives a little when the moon lands on it
    css.append(f'.l{i}{{animation-name:l{i}}}@keyframes l{i}{{0%,{at(t - .02)}{{transform:none;animation-timing-function:ease-out}}{at(t + .09)}{{transform:scale(1.05,.90)}}{at(t + .27)}{{transform:scale(.985,1.03)}}{at(t + .42)},100%{{transform:none}}}}')
    word += f'<path class="a l{i}" d="{l["d"]}"/>'
for n, i in enumerate((4, 5)):                                            # what it leaves behind: a crescent, then a half moon
    (x, y), t, e, c = letters[i]['land'], path[i + 1][0] + .10, .5523 * R, .38
    edge = 'Z' if n else f'C{c*e:.1f} {R:.1f} {c*R:.1f} {e:.1f} {c*R:.1f} 0C{c*R:.1f} {-e:.1f} {c*e:.1f} {-R:.1f} 0 {-R:.1f}Z'
    css.append(f'.g{i}{{transform-origin:{x:.1f}px {y:.1f}px;animation-name:g{i}}}@keyframes g{i}{{0%,{at(t)}{{transform:scale(0)}}{at(t + .25)}{{transform:scale(1.12)}}{at(t + .4)},{at(leave + .25 * n)}{{transform:none}}{at(leave + .3 + .25 * n)},100%{{transform:scale(0)}}}}')
    dots += f'<g class="a g{i}"><g transform="translate({x:.1f} {y:.1f})"><circle r="{R:.1f}" fill="DARK"/><path d="M0 {-R:.1f}A{R:.1f} {R:.1f} 0 0 1 0 {R:.1f}{edge}" fill="{MOON}"/></g></g>'

for name, c in LOOK.items():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="tsukiii"><style>{''.join(css)}</style>
<defs><clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
<linearGradient id="fade" x1="0" y1="{BASE}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse"><stop stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="ground" maskUnits="userSpaceOnUse" x="-300" y="0" width="1800" height="{H}"><rect x="-300" y="{BASE}" width="1800" height="{H - BASE}" fill="url(#fade)"/></mask>
<radialGradient id="glow"><stop stop-color="{MOON}" stop-opacity="{c['glow']}"/><stop offset="1" stop-color="{MOON}" stop-opacity="0"/></radialGradient></defs>
<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="{c['bg']}"/><rect y="{BASE}" width="{W}" height="{H - BASE}" fill="{c['ground']}"/>
<g class="a mx"><g class="a my"><circle r="{R * 3.6:.0f}" fill="url(#glow)"/></g></g>
<g mask="url(#ground)" fill="{c['shade']}">{shadows}</g>
<g fill="{c['ink']}">{word}</g>
{dots.replace('DARK', c['dark'])}
<g class="a mx"><g class="a my"><circle r="{R:.1f}" fill="{MOON}"/></g></g></g></svg>'''
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name + '.svg'), 'w').write(svg); print(name, len(svg))
