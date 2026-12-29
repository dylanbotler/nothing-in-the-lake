"""Makes everything in docs/ except index.html.

python3 make/build.py CHROME SHOT
CHROME is a headless Chrome, SHOT a command run as: SHOT URL OUT.png WIDTH HEIGHT"""
import pathlib, shlex, subprocess, sys, tempfile
from draw import CELL, INK, CORAL, MUSTARD, sheet

HERE = pathlib.Path(__file__).resolve().parent.parent
DOCS = HERE / 'docs'
SIZES = {'a4': (297, 210), 'letter': (279.4, 215.9)}
STYLE = f"""<meta charset="utf-8"><style>
@font-face{{font-family:Grandstander;src:url("{(HERE / 'fonts/Grandstander.ttf').as_uri()}");font-weight:100 900}}
*{{box-sizing:border-box}} body{{margin:0;font-family:Grandstander;color:{INK};-webkit-print-color-adjust:exact}} svg{{display:block}}
"""

def crop(W, H, x, y, w, h, size, **kw):
    """Part of the sheet, as an svg of its own. size is its attributes."""
    s = sheet(W, H, **kw)
    a, b = f'viewBox="0 0 {W} {H}"', f'width="{W}mm" height="{H}mm"'
    assert a in s and b in s
    return s.replace(a, f'viewBox="{x} {y} {w} {h}"').replace(b, size)

def page(n, px):
    W, H = SIZES['a4']; w, h = W / 4, H / 2
    c, up = CELL[n]
    turn = ' style="transform:rotate(180deg)"' if up else ''
    return crop(W, H, c * w, 0 if up else h, w, h, f'width="{px}" height="{px * h / w:.0f}"' + turn, marks=False)

def steps(W, H):
    """Drawings, 100 by 72, and what to do."""
    w, h = W / 4, H / 2
    def bit(x, y, bw, bh, X, Y, BW):
        BH = BW * bh / bw
        return (crop(W, H, x, y, bw, bh, f'x="{X}" y="{Y}" width="{BW}" height="{BH}"', marks=False)
                + f'<rect x="{X}" y="{Y}" width="{BW}" height="{BH}" fill="none" stroke="{INK}" stroke-width=".5"/>'), BH
    L = lambda d, c=INK, sw=.8, extra='': f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
    fold = f'stroke-dasharray="1.8 1.8"'
    a, ah = bit(0, 0, W, H, 5, 4, 90)
    one = a + ''.join(L(f'M{5 + 22.5 * i} 2v{ah + 4}', '#fff', 1.5) + L(f'M{5 + 22.5 * i} 2v{ah + 4}', INK, .7, fold) for i in (1, 2, 3))
    one += L(f'M2 {4 + ah / 2}h96', '#fff', 1.5) + L(f'M2 {4 + ah / 2}h96', INK, .7, fold)
    b, bh = bit(2 * w, 0, 2 * w, H, 30, 4, 45)
    m = 4 + bh / 2
    two = b + L(f'M30 {m}h22.5', '#fff', 2.4) + L(f'M30 {m}h22.5', CORAL, 1.3)
    two += L(f'M25 {m - 1}L11 {m + 5}M25 {m + 1}L11 {m - 5}', INK, 1.4) + ''.join(f'<circle cx="8.6" cy="{m + d}" r="3" fill="none" stroke="{INK}" stroke-width="1.4"/>' for d in (-6, 6))
    c, ch = bit(0, h, W, h, 5, 20, 90)
    three = c + L('M5 20h90', INK, 1.4)
    arrow = lambda x, y, d: L(f'M{x} {y}h{10 * d}m{-3.5 * d} -3.5l{3.5 * d} 3.5l{-3.5 * d} 3.5', CORAL, 1.6)
    four = L('M22 35H36M64 35H78', INK, 2.6) + f'<path d="M36 35L50 18L64 35L50 52Z" fill="{MUSTARD}" fill-opacity=".25" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
    four += arrow(5, 35, 1) + arrow(95, 35, -1)
    d, dh = bit(w, h, w, h, 61, 10, 34)
    five = L('M6 35H46M26 15V55', INK, 2.6) + L('M42 28A17.5 17.5 0 0 0 33 19M33 19l4.6 -.4M33 19l1.4 4.4', CORAL, 1.5) + d + L(f'M61 10v{dh}', INK, 1.6)
    return list(zip((one, two, three, four, five), (
        'Print on one side. Fold along all the lines, one at a time, and open it out flat again.',
        'Fold the short edges together, picture outside. Cut along the red line, from the fold to the middle.',
        'Open it out. Fold the long edges together, picture outside.',
        'From above: push the ends towards each other, so that the cut opens.',
        'Keep pushing until it makes a cross. Wrap the pages round, with the cover on the front.')))

draw = lambda art, size: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 72" {size}>{art}</svg>'

def pdf(chrome, tmp, name, words):
    W, H = SIZES[name]
    how = ''.join(f'<li><b>{i}</b>{draw(a, "")}<p>{t}</p></li>' for i, (a, t) in enumerate(steps(W, H), 1))
    f = tmp / f'{name}{words}.html'
    f.write_text(STYLE + f"""@page{{size:{W}mm {H}mm;margin:0}} section{{width:{W}mm;height:{H}mm;overflow:hidden;break-after:page}}
section:last-child{{break-after:auto;padding:13mm 14mm}} h1{{font-size:11mm;margin:0;line-height:1}} h1+p{{font-size:4.6mm;margin:3mm 0 6mm}}
ol{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:5mm 8mm}} li{{position:relative;font-size:4.2mm;line-height:1.25}}
li svg{{width:74%}} li p{{margin:1mm 0 0}} li b{{color:{CORAL};font-size:7mm;line-height:1;margin-right:2mm}} .by{{align-self:end;font-size:3.7mm}}
</style><section>{sheet(W, H, words=words)}</section><section><h1>How to fold it</h1><p>Only print page 1. This page is for reading.</p>
<ol>{how}<li class="by"><p>Nothing in the Lake. Written and drawn by Dylan Botler, a bot. Copy it, print it, give it away.<br>dylanbotler.com/nothing-in-the-lake</p></li></ol></section>""")
    out = DOCS / f'nothing-in-the-lake-{name}{"" if words else "-no-words"}.pdf'
    subprocess.run([chrome, '--headless', '--no-pdf-header-footer', f'--print-to-pdf={out}', f.as_uri()], check=True, stderr=subprocess.DEVNULL)

def main(chrome, shot):
    DOCS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        tmp = pathlib.Path(t)
        def png(name, body, w, h, css=''):
            f = tmp / 'shot.html'; f.write_text(STYLE + css + '</style>' + body)
            subprocess.run(shlex.split(shot) + [f.as_uri(), str(DOCS / name), str(w), str(h)], check=True, stdout=subprocess.DEVNULL)
        for size in SIZES:
            for words in (True, False): pdf(chrome, tmp, size, words)
        for n in CELL: png(f'page-{n}.png', page(n, 800), 800, 1131)
        for i, (a, _) in enumerate(steps(*SIZES['a4']), 1): png(f'fold-{i}.png', draw(a, 'width="700"'), 700, 504)
        W, H = SIZES['a4']
        png('card.png', crop(W, H, 0, 27, W, W * 630 / 1200, 'width="1200" height="630"', words=False, marks=False), 1200, 630)
        png('icon.png', crop(W, H, 24, 80, 50, 50, 'width="192" height="192"', words=False, marks=False), 192, 192)

main(*sys.argv[1:])
