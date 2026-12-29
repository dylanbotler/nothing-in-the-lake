"""Draws the whole sheet as one SVG. Units are mm.

The sheet, printed on one side:      7 6 5 4   (upside down)
                                     8 1 2 3
The top of every page points at the middle, so the middle can be a lake.
Lake things are placed on an A4 sheet and stretched to fit Letter.
People and trees are placed on a page and only ever scaled evenly.
"""
import math, random

INK, LAKE, RIPPLE, SAND = '#22333b', '#1f7a87', '#58a9b0', '#ecd9ae'
GRASS, TUFT, PATH = '#dce8bf', '#93ad63', '#f3e4bf'
GREEN, DARK, LIGHT = '#8fbf5a', '#5d9144', '#b9da85'
CORAL, MUSTARD, SKIN, BUN = '#e5563f', '#e8a92c', '#b97a4d', '#d08a3c'
CELL = {8: (0, 0), 1: (1, 0), 2: (2, 0), 3: (3, 0), 7: (0, 1), 6: (1, 1), 5: (2, 1), 4: (3, 1)}

WORDS = {
    1: [],
    2: ['“There’s nothing in the lake,”', 'said Aunt Bea.', '“What’s that?”  “An island.”'],
    3: ['“And that?” asked Ida.', '“That’s a log.”'],
    4: ['“And that?”', '“A lily pad.”'],
    5: ['“And that?”', '“Another island. It’s a very', 'good lake for islands.”'],
    6: ['“And that?”', '“Somebody’s boat,', 'upside down.”'],
    7: ['“And that?”', '“That’s the moon,', 'in the water.”'],
    8: ['“And that one?”', '“Also the moon.”'],
}

def smooth(pts, closed=False):
    """A curve through the points (Catmull-Rom)."""
    n = len(pts)
    at = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    d = f'M{pts[0][0]:.2f} {pts[0][1]:.2f}'
    for i in range(n if closed else n - 1):
        a, b, c, e = at(i - 1), at(i), at(i + 1), at(i + 2)
        d += (f'C{b[0]+(c[0]-a[0])/6:.2f} {b[1]+(c[1]-a[1])/6:.2f} '
              f'{c[0]-(e[0]-b[0])/6:.2f} {c[1]-(e[1]-b[1])/6:.2f} {c[0]:.2f} {c[1]:.2f}')
    return d + ('Z' if closed else '')

def el(tag, **k):
    return f'<{tag} ' + ' '.join(f'{a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'
def path(d, fill='none', **k): return el('path', d=d, fill=fill, **k)
def circ(x, y, r, fill, **k): return el('circle', cx=x, cy=y, r=r, fill=fill, **k)
def oval(x, y, rx, ry, fill, **k): return el('ellipse', cx=x, cy=y, rx=rx, ry=ry, fill=fill, **k)
def line(d, col, w): return path(d, stroke=col, stroke_width=w, stroke_linecap='round', stroke_linejoin='round')
def g(inner, t): return f'<g transform="{t}">{inner}</g>'

def bun(x, y, r=1.7):
    return (path(f'M{x-r} {y+r*.55}Q{x-r} {y-r} {x} {y-r}Q{x+r} {y-r} {x+r} {y+r*.55}Q{x} {y+r*.95} {x-r} {y+r*.55}Z', BUN, stroke=INK, stroke_width=.25)
            + line(f'M{x-r*.4} {y-r*.35}L{x+r*.35} {y-r*.1}', '#fff3d6', .4))

def bea(step, buns, throwing):
    a = 2.6 * step
    s = line(f'M-1.5 -8L{-1.5-a} -1M1.8 -8L{1.8+a} -1', INK, 2.2)
    s += line(f'M{-1.7-a} -.7h2.2M{1.6+a} -.7h2.2', INK, 1.7)
    if throwing: s += line('M-2.6 -19.5Q-6.5 -20 -8.6 -25.5', '#c98a17', 2.7) + circ(-9, -26.6, 1.35, SKIN)
    else: s += line('M-2.6 -19.5Q-6 -16 -5.6 -11.5', '#c98a17', 2.7) + circ(-5.5, -10.3, 1.35, SKIN)
    s += path('M-3.4 -21.5Q0 -23.4 3.2 -21.5Q5.4 -14 7 -6.2Q0 -4.4 -7 -6.2Q-5.2 -14 -3.4 -21.5Z', MUSTARD)
    s += line('M.9 -20V-6', '#c98a17', .5) + ''.join(circ(2.2, y, .5, INK) for y in (-17.5, -14, -10.5))
    s += circ(-3.1, -26.4, 1.9, '#d9d9d2') + circ(.4, -25.6, 3.5, SKIN)
    s += path('M-3.2 -25.4Q-3.4 -29.6 .6 -29.2Q-1 -27.6 -1.2 -24.2Z', '#d9d9d2')
    s += circ(3.9, -25.1, .75, SKIN) + circ(2, -26, .45, INK) + line('M1.4 -23.9Q2.3 -23.2 3 -23.9', INK, .4)
    s += path('M-4.2 -28.2Q-3.4 -33 .6 -32.6Q4.4 -32.4 4.6 -28.4Z', INK) + line('M-6 -28.1Q.4 -29 6.6 -28.2', INK, 1.1)
    s += line('M-2.6 -21.6Q.4 -20.4 3 -21.7', CORAL, 1.9)
    pile = [(-2.4, 0), (0, .1), (2.4, 0), (-1.2, -1.8), (1.2, -1.8), (0, -3.5), (3.1, -1.6)][:buns]
    s += line('M4.6 -13.5Q8.4 -22 12.2 -13.5', '#7a5230', .7)
    s += ''.join(bun(8.4 + x, -14 + y, 1.45) for x, y in reversed(pile))
    s += path('M4 -13.6H12.8L11.7 -8.6H5.1Z', '#a87443') + line('M4.5 -11.9H12.3M5 -10.2H11.9', '#7a5230', .4)
    return s + line('M2.4 -19.6Q3.6 -16 7.6 -16.6', '#c98a17', 2.5) + circ(8.4, -17, 1.25, SKIN)

def ida(step, arm, hop=0):
    a = 1.9 * step
    s = line(f'M-1 -5L{-1-a} -1.2M1.2 -5L{1.2+a} -1.2', SKIN, 1.5)
    s += line(f'M{-1-a} -2.4V-.8h1.3M{1.2+a} -2.4V-.8h1.3', '#2f6fb0', 1.7)
    s += line('M-1.8 -10.4Q-4.4 -8.6 -4.6 -6.6', '#b93c29', 2)
    s += path('M-2.3 -11.6Q0 -12.6 2.3 -11.6Q3.7 -7.6 4.6 -3.6Q0 -2.2 -4.6 -3.6Q-3.7 -7.6 -2.3 -11.6Z', CORAL)
    s += path('M-3.8 -12.4Q-5 -17 -1.6 -20.8Q3.6 -19.4 3.9 -14.6Q3.7 -11.4 0 -11.2Q-3 -11.2 -3.8 -12.4Z', CORAL)
    s += circ(.9, -14.6, 2.75, SKIN) + path('M-.9 -16.6Q1 -18 3.2 -16Q1.6 -15.6 -.9 -16.6Z', '#3a2418')
    s += circ(2.2, -14.9, .42, INK) + circ(3.7, -14.2, .5, SKIN) + line('M1.8 -13.2Q2.5 -12.8 2.9 -13.4', INK, .35)
    x, y = 1.6 + 6.6 * math.cos(math.radians(arm)), -9.9 - 6.6 * math.sin(math.radians(arm))
    s += line(f'M1.6 -9.9L{x:.2f} {y:.2f}', '#b93c29', 2) + circ(round(x, 2), round(y, 2), 1.05, SKIN)
    s += line(f'M{x:.2f} {y:.2f}l{1.7*math.cos(math.radians(arm)):.2f} {-1.7*math.sin(math.radians(arm)):.2f}', SKIN, .8)
    return (line('M-4 -.1h1.4M3 -.1h1.6', TUFT, .5) if hop else '') + g(s, f'translate(0 {-hop})')

def tree(kind):
    if kind == 'pine':
        return (line('M0 0V-6', '#7a5230', 1.6)
                + ''.join(path(f'M{-w} {y}Q0 {y+1.6} {w} {y}L0 {y-h}Z', c) for w, y, h, c in
                          ((6, -4, 9, '#2f6b52'), (4.9, -9, 8, '#38795c'), (3.6, -13.6, 7.4, '#438a68'))))
    return (line('M0 0V-9M0 -6L3 -9.5', '#7a5230', 1.5) + circ(0, -14, 6, '#6f9e4b') + circ(-4, -11, 3.8, '#6f9e4b')
            + circ(4.2, -11.6, 4, '#7fae57') + line('M-2 -16h1.2M1.6 -13h1.2M-4.6 -11h1.2M4 -12.4h1.2', '#4d7a33', .5))

def reeds(n=4):
    r = random.Random(n)
    s = ''
    for i in range(n):
        x, h, b = i * 1.7, r.uniform(7, 11), r.uniform(-1.2, 1.2)
        s += line(f'M{x} 0Q{x} {-h/2:.1f} {x+b:.1f} {-h:.1f}', '#3f6e3a', .55) + line(f'M{x+b:.1f} {-h:.1f}l0 2.4', '#7a5230', 1.3)
    return s

def duck():
    return (path('M-3 -.6Q-2.6 1.4 .4 1.3Q3 1.2 3 -1Q1.6 -.6 .9 -1.4Q-1 -2 -3 -.6Z', '#fffaf0', stroke=INK, stroke_width=.25)
            + circ(2.3, -2.3, 1.25, '#fffaf0', stroke=INK, stroke_width=.25) + path('M3.4 -2.6l1.7 .5l-1.7 .5Z', MUSTARD) + circ(2.6, -2.6, .28, INK))

def sign():
    t = ''.join(f'<text x="-1.2" y="{y}" font-size="2.7" font-weight="700" text-anchor="middle" fill="{INK}">{w}</text>'
                for y, w in ((-13.6, 'PLEASE DO'), (-10.5, 'NOT FEED'), (-7.4, 'THE')))
    board = 'M-9.4 -17.4H8.6V-11.6A2 2 0 0 0 5.6 -10.4A2 2 0 0 0 3.6 -8A2 2 0 0 0 1.8 -5.6H-9.4Z'
    return line('M-1 0V-6', '#7a5230', 1.6) + path(board, '#fffaf0', stroke=INK, stroke_width=.5) + t

def flower(x, y, c): return line(f'M{x} {y}v-2', '#5d9144', .4) + circ(x, y - 2.4, .9, c) + circ(x, y - 2.4, .35, '#fffaf0')

# page: where Bea and Ida stand, step, Ida's pointing angle, hop, where the bun is
CAST = {1: (24, 45, 1, 20, 0, None), 2: (22, 45, -1, 52, 0, (9, 36)), 3: (18, 40, 1, 60, 0, (7, 33)),
        4: (30, 53, -1, 78, 0, (25, 35)), 5: (22, 46, 1, 48, 0, (8, 37)), 6: (17, 57, -1, 66, 0, (6, 34)),
        7: (15, 37, 1, 62, 3, (5, 40)), 8: (33, 57, -1, 80, 0, (31, 30))}
FEET = 74

def scene(n, w, h, k, words):
    """One page, in its own coordinates: 0,0 is its top left."""
    A = lambda art, u, v, s=1, m=1: g(art, f'translate({u*w/74.25:.2f} {v*h/105:.2f}) scale({k*s*m:.3f} {k*s:.3f})')
    s = ''
    extra = {
        1: [(tree('pine'), 8, 63, 1), (tree('pine'), 66, 62, .85), (reeds(5), 50, 51, .9)],
        2: [(tree('round'), 66, 64, 1), (reeds(4), 31, 51, 1), (duck(), 56, 36, .9), (duck(), 48, 39, .6), (duck(), 43, 40, .6)],
        3: [(reeds(6), 22, 51, 1), (tree('pine'), 7, 62, .9)],
        4: [(tree('round'), 67, 63, .95), (reeds(3), 40, 50, 1), (duck(), 57, 38, .8)],
        5: [(tree('pine'), 66, 63, 1), (tree('pine'), 59, 61, .75), (reeds(5), 31, 51, 1)],
        6: [(sign(), 37, 70, 1), (reeds(4), 64, 51, 1)],
        7: [(reeds(5), 24, 51, 1), (tree('pine'), 54, 62, .8)],
        8: [(tree('pine'), 67, 62, 1), (reeds(4), 41, 50, 1)]}[n]
    for art, u, v, z in extra:
        s += A(art, u, v, z)
    r = random.Random(n * 7)
    b, i, step, arm, hop, air = CAST[n]
    land = {3: (6, 60), 7: (6, 60), 4: (14, 70), 8: (14, 70)}.get(n, (6, 70))
    def spot(lo, hi):
        "Somewhere nobody is standing."
        while True:
            u = r.uniform(lo, hi)
            if not (b - 9 < u < b + 14 or i - 6 < u < i + 10 or n == 6 and 26 < u < 48): return u
    for _ in range(6):
        u = spot(*land)
        s += A(line('M0 0l-.9 -1.7M.2 0v-2.2M.4 0l1 -1.6', TUFT, .45), u, r.choice((57, 59, 62, 78.3)))
    for _ in range(3): s += A(flower(0, 0, r.choice((CORAL, MUSTARD, '#fffaf0'))), spot(*land), r.choice((58, 61, 64)))
    s += A(bea(step, 8 - n, air is not None), b, FEET)
    s += A(ida(-step, arm, hop), i, FEET + 1)
    if air:
        s += A(bun(0, 0, 1.9) + line('M-2.6 2.8l-.8 1.5M0 3v1.8M2.4 2.8l.8 1.5', '#fffaf0', .45), *air)
    T = lambda t, v, size, wt=500: (f'<text x="{w/2:.2f}" y="{v*h/105:.2f}" font-size="{size*k:.2f}" font-weight="{wt}" '
                                    f'text-anchor="middle" fill="{INK}" xml:space="preserve">{t}</text>')
    if n == 1 and words: s += T('Nothing', 87.6, 9.6, 800) + T('in the Lake', 96.6, 9.6, 800)
    elif words:
        for j, t in enumerate(WORDS[n]): s += T(t, 86 + 5 * j, 4.15)
        if n == 8: s += T('Now unfold the book.', 97.6, 3, 700)
    return s

def monster(P, k):
    axis = [(42, 105, 17), (62, 105, 16), (80, 106, 9), (96, 107, 9), (118, 106, 17), (146, 104, 22), (170, 104, 22.5),
            (196, 106, 17), (220, 108, 10), (240, 106, 7), (253, 97, 4.6), (259, 88, 3)]
    top, bot = [], []
    for i, (x, y, r) in enumerate(axis):
        a, b = axis[max(0, i - 1)], axis[min(len(axis) - 1, i + 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        top.append(P(x + nx * r, y + ny * r)); bot.append(P(x - nx * r, y - ny * r))
    body = smooth([P(23, 105), P(29, 93.5)] + top + bot[::-1] + [P(29, 116.5)], True)
    Q = lambda *pts: smooth([P(*p) for p in pts], True)
    fins = [Q((112, 94), (118, 80), (130, 69), (143, 64), (139, 77), (131, 88), (124, 95)),      # the boat, page 6
            Q((114, 118), (122, 128), (136, 136), (150, 138), (145, 128), (134, 120), (126, 116)),
            Q((192, 118), (202, 128), (214, 132), (222, 130), (215, 121), (206, 114)),
            Q((194, 92), (204, 82), (216, 78), (223, 81), (216, 90), (206, 97)),
            Q((259, 90), (249, 84), (244, 74), (250, 68), (258, 72), (261, 78), (266, 72), (274, 70), (277, 78), (270, 87))]  # lily pad
    k = f'{1.0*k:.2f}'
    s = ''.join(path(d, RIPPLE, stroke=RIPPLE, stroke_width=4.4, stroke_linejoin='round') for d in fins + [body])
    s += ''.join(path(d, GREEN, stroke=DARK, stroke_width=.7) for d in fins)
    lines = [((118, 88), (128, 77), (137, 70)), ((122, 121), (132, 128), (143, 133)), ((200, 120), (208, 125), (216, 127)),
             ((202, 91), (210, 85), (218, 83)), ((259, 86), (254, 80), (251, 74)), ((260, 86), (266, 80), (271, 76))]
    s += ''.join(line(smooth([P(*p) for p in l]), DARK, .8) for l in lines)
    s += path(body, GREEN, stroke=DARK, stroke_width=.7)
    at = lambda art, x, y, a=0: g(art, 'translate({:.2f} {:.2f}) rotate({}) scale({})'.format(*P(x, y), a, k))
    spots = [(128, 92, 3), (139, 88, 2.1), (152, 89, 3.6), (166, 86, 2), (177, 91, 3.2), (190, 95, 2.2), (120, 97, 1.7),
             (127, 118, 2.6), (138, 120, 2), (152, 119, 3.4), (164, 122, 1.9), (174, 117, 3.1), (188, 117, 2.3), (201, 98, 1.6), (203, 115, 1.8),
             (87, 101, 1.4), (95, 112, 1.6), (72, 94, 1.8), (71, 116, 1.8), (78, 111, 1.1)]
    s += ''.join(at(oval(0, 0, r * 1.15, r, DARK, opacity=.75), x, y) for x, y, r in spots)
    s += ''.join(line(smooth([P(x, y - r), P(x + 2, y), P(x, y + r)]), DARK, .8) for x, y, r in ((214, 107.6, 8.5), (223, 108, 6.5), (231, 107.4, 5.6), (239, 105.6, 4.4)))
    for x, y, r in ((76, 105.6, 3), (86, 106.4, 3.4), (97, 106.9, 4), (109, 106.4, 5), (122, 105.6, 6), (137, 104.5, 7), (153, 104, 7.4), (169, 104.2, 7.2), (184, 105, 6.2), (197, 106.2, 5), (208, 107.2, 3.8)):
        s += at(path(f'M{-r} 0Q0 {-r*.2} {-r*.1} {-r}Q{r*.9} {-r*.6} {r} 0Q{r*.9} {r*.6} {-r*.1} {r}Q0 {r*.2} {-r} 0Z', LIGHT, stroke=DARK, stroke_width=.6), x, y)
    # the face: an eye on page 7 and an eye on page 8, and a smile that runs across the fold
    for side in (-1, 1):
        s += at(circ(0, 0, 7.4, GREEN, stroke=DARK, stroke_width=.7) + circ(-.3, 0, 5.6, '#fff6c9', stroke=DARK, stroke_width=.5)
                + circ(-1.6, side * 1.5, 2.6, INK) + circ(-2.4, side * 1.5 - .9, .8, '#fff'), 50, 105 + side * 13.5)
        s += at(oval(0, 0, .8, 1.2, DARK), 29.5, 105 + side * 3.6) + at(circ(0, 0, 2, '#eda07f', opacity=.8), 42, 105 + side * 13.2)
    s += line(smooth([P(39, 94.5), P(34.6, 97), P(33, 105), P(34.6, 113), P(39, 115.5)]), DARK, 1.1)
    return s

def sheet(W, H, words=True, marks=True):
    sx, sy, k = W / 297, H / 210, min(W / 297, H / 210)
    P = lambda x, y: (x * sx, y * sy)
    loop = lambda pts: smooth([P(*p) for p in pts], True)
    r = random.Random(4)
    ring = lambda x0, x1, y0, y1, j, n=9: (
        [(x0 + 24 + (x1 - x0 - 48) * i / n, y0 + r.uniform(-j, j)) for i in range(n + 1)] + [(x1 - 5, y0 + 17), (x1, 105), (x1 - 5, y1 - 17)]
        + [(x1 - 24 - (x1 - x0 - 48) * i / n, y1 + r.uniform(-j, j)) for i in range(n + 1)] + [(x0 + 5, y1 - 17), (x0, 105), (x0 + 5, y0 + 17)])
    s = f'<rect width="{W}" height="{H}" fill="#fff"/>'
    s += path(loop(ring(6.5, 290.5, 25.5, 184.5, .5, 14)), GRASS)
    s += path(loop(ring(11.6, 285.4, 31, 179, .8)), stroke=PATH, stroke_width=5.6 * k)
    lake = loop(ring(18.5, 278.5, 56, 154, 2.2))
    s += path(lake, LAKE, stroke=SAND, stroke_width=3.4 * k)
    # ripples
    for i in range(46):
        x, y = r.uniform(34, 262), 105 + r.choice((-1, 1)) * r.uniform(27, 43)
        s += line('M{:.2f} {:.2f}q1.6 -1.1 3.2 0t3.2 0'.format(*P(x, y)), RIPPLE, .55)
    s += monster(P, k)
    w, h = W / 4, H / 2
    for n, (c, up) in CELL.items():
        t = f'translate({(c+1)*w:.3f} {h}) rotate(180)' if up else f'translate({c*w:.3f} {h})'
        s += g(scene(n, w, h, k, words), t)
    if marks:
        s += path(f'M{w} {h}H{3*w}', stroke='#fff', stroke_width=.35, stroke_dasharray='2 1.6')
        s += line(f'M{w} 5v4M{2*w} 5v4M{3*w} 5v4M{w} {H-5}v-4M{2*w} {H-5}v-4M{3*w} {H-5}v-4', '#b8bdb9', .25)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}mm" height="{H}mm" '
            f'font-family="Grandstander">{s}</svg>')
