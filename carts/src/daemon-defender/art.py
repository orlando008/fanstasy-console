# Daemon Defender's art: carts/src/daemon-defender/tiles.txt, palette.txt, map.txt and art.json, and the ART block in code.js.
#   python3 carts/src/daemon-defender/art.py carts/src/daemon-defender
# Written with the art toolkit (tools/devkit/art/kit.py: its header explains the pieces; docs/dev/art-recipes.md shows what
# each part of it draws, with the lines that drew it: start a new picture from the nearest recipe). This cart owns those files:
# change the pictures here, not in them. Then look at the result with
#   node tools/devkit/art/sprites.mjs carts/daemon-defender.nova out.png      the sprites, at their real sizes and palettes
#   node tools/devkit/art/scene.mjs carts/daemon-defender.nova out.png --scene arena --holes     the background, with gaps marked
#   node tools/devkit/tiles.mjs carts/daemon-defender.nova out.png --from 0 --count 64 --pal 1   the tiles, with their numbers
# (pack first: node tools/pack.js carts/src/daemon-defender carts/daemon-defender.nova). Pixel values are palette indices; 0 is transparent.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/devkit/art'))
from kit import *

art = Art()
art.region('bg', 1, 575)       # background tiles (the arena, the shop and the title's lettering)
art.region('spr', 576, 1023)   # sprites (a 16 px sprite takes four tiles)
art.backdrop('020307')

# --- Overlay colours (text, lines, panels by CGRAM index). BG palette 0 (1-15) is theirs, and 113-117 sit in BG palette 7,
# so no scene uses BG palettes 0 or 7. 200-202 are in the translucent range (192+): see-through panel fills. ---
for index, name, hexcolor in [
        (1, 'INK', '020307'), (2, 'PANEL', '0d1117'), (3, 'LOW', '1a2332'), (4, 'DIM', '4a5a70'), (5, 'GREY', 'a0a0a0'),
        (6, 'WHITE', 'ffffff'), (7, 'CYAN', '00d4ff'), (8, 'DCYAN', '006a88'), (9, 'GREEN', '00ff41'), (10, 'DGREEN', '00802a'),
        (11, 'MAGENTA', 'ff00aa'), (12, 'RED', 'ff3300'), (13, 'AMBER', 'ffb700'), (14, 'PURPLE', 'a335ee'), (15, 'BLUE', '0070dd'),
        (113, 'LIME', '1eff00'), (114, 'ORANGE', 'ff8000'), (115, 'DRED', '5a1000'), (116, 'DPURPLE', '3a1060'), (117, 'DAMBER', '5a4000'),
        (200, 'GLASS', '0a1428'), (201, 'GLASSR', '3a0800'), (202, 'GLASSC', '00303f')]:
    art.color(index, hexcolor, name)

# Backdrops, a colour per line: the arena's deep-blue haze brightens towards the core; the shop is a green terminal.
art.gradient('void', ['000006', '010414', '020a22', '061430'], y0=0, y1=223)
art.gradient('bios', ['000402', '021008', '04180e', '010804'], y0=0, y1=223)

# ================================================ BACKGROUNDS ================================================
# The arena uses four BG palettes with one layout, so the same tiles change colour by zone (the map's palette bits):
# trace/via tint the circuit board per band, pad is the zone's socket ramp; the arc colours, amber and hot are shared.
CX, CY = 128, 204                                   # the Kernel core
R_GATE, R_REG, R_KERN = 176, 112, 56
GATE, REG, KERN, VOID = 1, 2, 3, 4

def zone_palette(sub, trace, via, pad):
    return art.palette(sub, {'trace': trace, 'via': via, 'pad': pad,
                             'cy': ['005a78', '00d4ff'], 'mg': ['5a0a5c', 'f020c0'], 'rd': ['641200', 'ff3300'],
                             'amber': ramp('ffb700', 3), 'hot': 'fff8e8'})

zpal = {GATE: zone_palette(GATE, '061a24', '0c3040', ['04121a', '0b4a60', '1a8cb0']),
        REG: zone_palette(REG, '140a24', '261440', ['0e0618', '4a1a6c', '8c3cbc']),
        KERN: zone_palette(KERN, '1c0806', '34120a', ['160404', '5c1608', 'b43212']),
        VOID: zone_palette(VOID, '060b12', '0c141e', ['060a10', '141c28', '1e2a3a'])}
Z = zpal[GATE]                                       # every zone palette has these same indices

def circuit_patch():
    """32 x 32 of circuit board, seamless: traces at 0/45/90 degrees ending in vias."""
    im = Img(32, 32)
    def seg(pts):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0))
            for k in range(n + 1):
                im.px[(y0 + (y1 - y0) * k // n) % 32][(x0 + (x1 - x0) * k // n) % 32] = Z.trace
    def via(x, y):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): im.px[(y + dy) % 32][(x + dx) % 32] = Z.via
        im.px[y % 32][x % 32] = 0
    paths = [[(3, 3), (11, 3), (15, 7), (15, 13)], [(20, 1), (20, 5), (25, 10), (30, 10)], [(5, 17), (5, 23), (10, 28), (18, 28)],
             [(22, 17), (27, 17), (27, 24)], [(9, 11), (9, 14), (12, 17)], [(17, 20), (17, 24), (20, 27)], [(29, 14), (29, 30), (31, 32)]]
    for p in paths:
        seg(p)
        via(*p[0]); via(*p[-1])
    for x, y in ((24, 3), (2, 10), (13, 22), (30, 20)): im.px[y][x] = Z.via   # lone test points
    return im

def zone_of(r, ang):
    if abs(ang) > 46 or r > R_GATE + 2: return VOID
    return KERN if r < R_KERN else REG if r < R_REG else GATE

def polar(x, y):
    dx, dy = x + 0.5 - CX, CY - (y + 0.5)
    return math.hypot(dx, dy), math.degrees(math.atan2(dx, dy))

PADS = {GATE: [(70, 95), (128, 80), (186, 95), (60, 77), (128, 60), (196, 77), (51, 59), (128, 40), (205, 59)],
        REG: [(101, 137), (155, 137), (93, 117), (163, 117)], KERN: [(128, 170)]}

def arena():
    im = Img(256, 224)
    want = {}                                        # (x, y) -> (palette, weight): which zone palette a pixel needs

    def put(x, y, c, zone=None, w=1):
        if 0 <= x < 256 and 0 <= y < 224:
            im.px[y][x] = c
            if zone: want[(x, y)] = (zone, w)

    patch = circuit_patch()
    for y in range(16, 224):                         # the top two rows stay bare and dark for the HUD
        for x in range(256):
            c = patch.px[y % 32][x % 32]
            if c: put(x, y, c, zone_of(*polar(x, y)), 1)

    # the side spokes: from the core out to the Gateway edge, coloured by the band they cross
    for side in (-1, 1):
        ux, uy = side * math.sqrt(0.5), -math.sqrt(0.5)
        for y in range(224):
            for x in range(256):
                px_, py_ = x + 0.5 - CX, y + 0.5 - CY
                t, perp = px_ * ux + py_ * uy, abs(px_ * uy - py_ * ux)
                if not 28 <= t <= R_GATE or perp > 1.6: continue
                zone = KERN if t < R_KERN else REG if t < R_REG else GATE
                put(x, y, Z.pad[2] if perp < 0.75 else Z.pad[1], zone, 5)

    # the three zone boundaries, neon lines with a glow either side
    for r, (glow, line) in ((R_GATE, Z.cy), (R_REG, Z.mg), (R_KERN, Z.rd)):
        for y in range(224):
            for x in range(256):
                d, ang = polar(x, y)
                if abs(ang) > 45.5: continue
                e = abs(d - r)
                if e < 0.75: put(x, y, line)
                elif e < 1.8: put(x, y, glow)
        for side in (-1, 1):                         # a node where each arc meets a spoke
            nx, ny = round(CX + side * r * math.sqrt(0.5)), round(CY - r * math.sqrt(0.5))
            for dy in range(-2, 2):
                for dx in range(-2, 2):
                    put(nx + dx, ny + dy, Z.hot if dx in (-1, 0) and dy in (-1, 0) else line)

    # empty sockets: a dark rounded square, a faint lit rim and four contact points; a tower sprite covers it
    for zone, pts in PADS.items():
        for cx, cy in pts:
            for j in range(16):
                for i in range(16):
                    corner = min(i, 15 - i) + min(j, 15 - j)
                    if corner < 1: continue
                    edge = i in (0, 15) or j in (0, 15) or corner == 1
                    c = (Z.pad[2] if (i == 0 or j == 0 or (corner == 1 and i + j < 16)) else Z.pad[1]) if edge else Z.pad[0]
                    if not edge and (i, j) in ((5, 5), (10, 5), (5, 10), (10, 10)): c = Z.pad[1]
                    put(cx - 8 + i, cy - 8 + j, c, zone, 10)

    # the Kernel: a CPU package with cyan pins round a glowing red and amber die
    for y in range(184, 224):
        for x in range(104, 152):
            px_, py_ = x + 0.5 - CX, y + 0.5 - CY
            ax, ay = abs(px_), abs(py_)
            c = 0
            if ax < 16 and ay < 12 and ax + ay < 26:                                   # the package
                c = Z.pad[1] if (ax > 14.5 or ay > 10.5 or ax + ay > 24.5) else Z.pad[0]
                if (ax > 14.5 or ay > 10.5) and (px_ < 0 or py_ < 0): c = Z.pad[2]
                if ax < 10 and ay < 8:                                                 # the die
                    c = Z.rd[0] if (ax > 8.5 or ay > 6.5) else Z.pad[0]
                    rr = math.hypot(px_, py_)
                    for lim, col in ((2.2, Z.hot), (3.6, Z.amber[2]), (4.8, Z.amber[1]), (5.8, Z.amber[0]), (6.6, Z.rd[1])):
                        if rr < lim: c = col; break
                    if ax > 8.5 and ay > 6.5: c = Z.amber[1]
            elif 16 <= ax < 20 and ay < 10 and round(py_ + 0.5) % 4 == 0: c = Z.cy[1] if ax < 18 else Z.cy[0]   # side pins
            elif 12 <= ay < 16 and ax < 14 and round(px_ + 0.5) % 4 == 0: c = Z.cy[1] if ay < 14 else Z.cy[0]   # top and bottom pins
            if c: put(x, y, c, KERN, 20)
    # two dotted orbits round the core
    for k in range(72):
        a = math.radians(k * 5)
        for rx, ry, every in ((25, 18, 2), (29, 22, 3)):
            x, y = round(CX - 0.5 + rx * math.cos(a)), round(CY - 0.5 + ry * math.sin(a))
            if k % every == 0 and 0 <= y < 224 and not im.px[y][x]: put(x, y, Z.rd[0] if every == 3 else Z.rd[1] if k % 6 == 0 else Z.rd[0], KERN, 3)
    return im, want

def scene_by_zones(name, img, want, at):
    """A scene whose cells each take the zone palette most of their pixels ask for."""
    grid = art.scene(name, img, pal=zpal[GATE], at=at, region='bg')
    for ty, row in enumerate(grid):
        for tx, e in enumerate(row):
            if not e: continue
            votes = {}
            for j in range(8):
                for i in range(8):
                    zw = want.get((tx * 8 + i, ty * 8 + j))
                    if zw: votes[zw[0]] = votes.get(zw[0], 0) + zw[1]
            sub = max(votes, key=votes.get) if votes else zone_of(*polar(tx * 8 + 3, ty * 8 + 3))
            art.map[at[1] + ty][at[0] + tx] = (e & ~(7 << 10)) | (sub << 10)

arena_img, arena_want = arena()
scene_by_zones('arena', arena_img, arena_want, (0, 0))

# --- The BIOS shop backdrop: scanlines, a dotted grid and a dim frame over the green gradient (a 16 x 48 repeat) ---
bp = art.palette(6, {'scan': '010403', 'grid': '06281c', 'dot': '0e4a32', 'frame': ramp('0f5c3e', 3)})
bios = Img(256, 224)
for y in range(224):
    for x in range(256):
        c = 0
        if y % 3 == 0: c = bp.scan
        if x % 16 == 8 and y % 2 == 0 or y % 48 == 24 and x % 2 == 0: c = bp.grid
        if x % 16 == 8 and y % 48 == 24: c = bp.dot
        if x % 16 == 8 and y % 16 == 8 and y % 48 != 24: c = bp.grid
        bios.px[y][x] = c
patch = circuit_patch()                             # circuit traces in the corners
for y in range(224):
    for x in range(256):
        if (x < 40 or x >= 216) and (y < 40 or y >= 184) and patch.px[y % 32][x % 32]:
            bios.px[y][x] = bp.grid if patch.px[y % 32][x % 32] == Z.trace else bp.dot
for i in range(3):                                   # a frame inset from the edge, lit on the top and left
    bios.rect(3 + i, 3 + i, 250 - 2 * i, 218 - 2 * i, bp.frame[2 - i] if i else bp.frame[1], fill=False)
for cx, cy, sx, sy in ((3, 3, 1, 1), (252, 3, -1, 1), (3, 220, 1, -1), (252, 220, -1, -1)):   # corner brackets
    for k in range(12):
        bios.pset(cx + sx * k, cy, bp.frame[2]); bios.pset(cx, cy + sy * k, bp.frame[2])
art.scene('bios', bios, pal=bp, at=(32, 0), region='bg', solid=True)

# --- The title: DAEMON over DEFENDER, neon lettering kerned to fit 256 px ---
lp = art.palette(5, {'neon': ['0060a0', '0098d0', '00d4ff', '70ecff', 'd0faff', 'ffffff'], 'edge': 'ff00aa', 'shadow': '30082e', 'halo': '4a0640'})

def neon_word(word, gap):
    letters, x, out = [], 0, []
    for ch in word:
        m = Img(8, 8); m.text(ch, 0, 0, 1)
        cols = [i for i in range(8) if any(m.px[j][i] for j in range(8))]
        letters.append((big_text(ch, lp.neon, scale=4, outline=lp.edge, shadow=lp.shadow), cols[0], cols[-1]))
    w = sum((c1 - c0 + 1) * 4 for _, c0, c1 in letters) + gap * (len(letters) - 1) + 5
    line = Img(w, 33)
    for im, c0, c1 in letters:
        line.blit(im, x - c0 * 4, 0)
        x += (c1 - c0 + 1) * 4 + gap
    return line

logo = Img(256, 72)
for k, (word, gap) in enumerate((('DAEMON', 4), ('DEFENDER', 3))):
    line = neon_word(word, gap)
    logo.blit(line, (256 - line.w) // 2, 2 + k * 35)
logo.outline(lp.halo)
art.scene('logo', logo, pal=lp, at=(0, 32), region='bg')

# ================================================== SPRITES ==================================================
def disc_img(S, f):
    """A picture from f(dx, dy, r, a) about the middle of an S x S sprite (a in degrees, 0 = right, y down)."""
    h = S / 2
    def g(x, y):
        dx, dy = x + 0.5 - h, y + 0.5 - h
        return f(dx, dy, math.hypot(dx, dy), math.degrees(math.atan2(dy, dx)) % 360)
    return Img.make(S, S, g)

def lit(dx, dy, r):
    """How much a point faces the light from the upper left: -1 to 1."""
    return -(dx + dy) / (r * math.sqrt(2)) if r else 1

# --- Palette 0: the Daemon and the pickups ---
p0 = art.sprite_palette(0, {'ink': '04101c', 'cy': ramp('00d4ff', 5), 'white': 'ffffff', 'gr': ramp('00ff41', 4), 'am': ramp('ffb700', 3)})

def daemon(frame):
    def f(dx, dy, r, a):
        if r < 4.3:
            hr = math.hypot(dx + 0.9, dy + 0.9)
            if hr < (2.0 if frame % 2 else 1.5): return p0.white
            if hr < 3.0: return p0.cy[4]
            return p0.cy[3] if lit(dx, dy, r) > -0.4 else p0.cy[2]
        if r < 5.2: return p0.ink
        if 5.2 <= r < 7.4:
            seg = (a + frame * 22.5) % 90
            if seg < 56:
                if seg > 48: return p0.white if r < 6.4 else p0.cy[4]
                l = lit(dx, dy, r)
                return p0.cy[3] if l > 0.4 else p0.cy[2] if l > -0.4 else p0.cy[1]
            if r < 6.4 and 26 < (a + frame * 22.5 + 45) % 90 < 34: return p0.cy[1]   # a faint tick in each gap
        return 0
    return disc_img(16, f)

for k in range(4): art.sprite('daemon%d' % k, daemon(k), pal=p0, region='spr')

K0 = {'o': p0.ink, 'w': p0.white, 'g': p0.gr[0], 'G': p0.gr[1], 'h': p0.gr[2], 'H': p0.gr[3],
      'c': p0.cy[0], 'C': p0.cy[1], 'd': p0.cy[2], 'D': p0.cy[3], 'E': p0.cy[4], 'a': p0.am[0], 'A': p0.am[1], 'Y': p0.am[2]}
art.sprite('data', Img.from_rows([
    '...oo...',
    '..oHho..',
    '.oHwhGo.',
    'oHhhGGgo',
    'ohGGGggo',
    '.oGGggo.',
    '..oggo..',
    '...oo...'], key=K0), pal=p0, region='spr')
art.sprite('cycle', Img.from_rows([
    '..EEEE..',
    '.EDDDDd.',
    'EDoEEodC',
    'EoEwwDoC',
    'DoDwwdoc',
    'dCodCoCc',
    '.dCCCCc.',
    '..cccc..'], key=K0), pal=p0, region='spr')
art.sprite('nvram', Img.from_rows([
    '.A.A.A..',
    'oooooooo',
    'oYYAAAao',
    'oYwAAaao',
    'oAAAaaao',
    'oooooooo',
    '.a.a.a..',
    '........'], key=K0), pal=p0, region='spr')

# --- Palette 4 (translucent): the Daemon's halo; roles stay at entries 193-199 so 200-202 are free for GLASS ---
p4 = art.sprite_palette(4, {'glow': ['00202c', '003a50', '006480', '0094b8', '30c8ec']})
def glow(dx, dy, r, a):
    x, y = int(dx + 16), int(dy + 16)
    for k, lim in enumerate((4.5, 7.5, 10.5, 13.5, 15.5)):
        if r < lim - 0.8 or (r < lim + 0.8 and dither(x, y, int((lim + 0.8 - r) / 1.6 * 16))):
            return p4.glow[4 - k]
    return 0
art.sprite('glow', disc_img(32, glow), pal=p4, region='spr')

# --- Palette 1: raw threats, corruption red and orange ---
p1 = art.sprite_palette(1, {'ink': '1c0402', 'rd': ramp('ff3300', 5), 'fire': ramp('ffb700', 3), 'st': ramp('6a5a60', 3), 'eye': 'fff4c8'})
K1 = {'o': p1.ink, 'r': p1.rd[0], 'R': p1.rd[1], 's': p1.rd[2], 'S': p1.rd[3], 'T': p1.rd[4], 'a': p1.fire[0],
      'A': p1.fire[1], 'Y': p1.fire[2], 'm': p1.st[0], 'M': p1.st[1], 'L': p1.st[2], 'w': p1.eye}

art.sprite('packet0', Img.from_rows([
    'oooooooo',
    'oYAAAYAo',
    'oSSsSSRo',
    'osRsrRro',
    'oSsRSsro',
    'oRrRrRro',
    'oooooooo',
    '........'], key=K1), pal=p1, region='spr')
art.sprite('packet1', Img.from_rows([
    '.oooooo.',
    'oYAAAYAo',
    'oSSsSSRo',
    'osRsrRro',
    'oooSsRSo',
    'oRrRrRro',
    'oooooooo',
    '.R....s.'], key=K1), pal=p1, region='spr')
art.sprite('worm_head', Img.from_rows([
    '..oooo..',
    '.oSTTSo.',
    'oSTwwSso',
    'osSwwsro',
    'oRsssrRo',
    '.oRrrRo.',
    'oAo..oAo',
    '.o....o.'], key=K1), pal=p1, region='spr')
art.sprite('worm_seg', Img.from_rows([
    '..oooo..',
    '.oSSsRo.',
    'oSTSssRo',
    'oSSsRRro',
    'oaAAAAao',
    'osRRrrro',
    '.oRrrro.',
    '..oooo..'], key=K1), pal=p1, region='spr')

def trojan(frame):
    """A chess knight in plate armour, facing left, its eye and seams lit."""
    m = Img(16, 16)
    m.poly([(5, 1), (8, 0), (11, 2), (14, 6), (14, 15), (3, 15), (4, 11), (7, 9), (6, 8), (2, 9), (1, 7), (4, 3)], 1)
    body = shaded(m, p1.rd[0:4], kind='dome')
    for y in range(16):                                     # steel plate on the neck and base
        for x in range(16):
            if body.px[y][x] and (y >= 12 or (x >= 10 and y >= 5)):
                body.px[y][x] = p1.st[2] if (x + y) % 5 == 0 or y == 12 else p1.st[1] if x < 13 else p1.st[0]
    for x in range(4, 14): body.px[13][x] = p1.fire[1] if frame else p1.rd[2]   # a glowing seam
    body.pset(6, 4, p1.eye if frame else p1.fire[2]); body.pset(7, 4, p1.fire[1])
    for k in range(4): body.pset(9 + k, 1 + k + (frame and k % 2), p1.fire[2] if k % 2 == frame else p1.rd[3])   # the mane
    return outline_sel(body, p1, colour=p1.ink)
for k in range(2): art.sprite('trojan%d' % k, trojan(k), pal=p1, region='spr')

def spyware(frame):
    """A bug seen from above: a lens for an eye, legs, and wings that beat."""
    im = Img(16, 16)
    wing = p1.st[1]
    if frame == 0:
        for pts in ([(7, 6), (1, 2), (0, 5), (5, 9)], [(8, 6), (14, 2), (15, 5), (10, 9)]): im.poly(pts, wing)
    else:
        for pts in ([(7, 7), (3, 10), (4, 13), (7, 11)], [(8, 7), (12, 10), (11, 13), (8, 11)]): im.poly(pts, wing)
    for x0, y0, x1, y1 in ((6, 9, 3, 11), (9, 9, 12, 11), (6, 11, 3, 14), (9, 11, 12, 14), (6, 7, 4, 7), (9, 7, 11, 7)):
        im.line(x0, y0, x1, y1, p1.rd[1])
    m = Img(16, 16); m.disc(7.5, 9.5, 2.6, 1); m.disc(7.5, 5.0, 3.0, 1)
    body = shaded(m, p1.rd[1:5], kind='dome')
    im.blit(body, 0, 0)
    for x, y, c in ((6, 4, p1.eye), (7, 4, p1.fire[2]), (8, 4, p1.fire[2]), (6, 5, p1.fire[2]), (7, 5, p1.fire[1]), (8, 5, p1.fire[0])):
        im.pset(x, y, c)                                    # the lens
    im.pset(6, 1, p1.rd[2]); im.pset(9, 1, p1.rd[2]); im.pset(5, 0, p1.fire[1]); im.pset(10, 0, p1.fire[1])   # antennae
    return outline_sel(im, p1, colour=p1.ink)
for k in range(2): art.sprite('spy%d' % k, spyware(k), pal=p1, region='spr')

def boss(frame):
    """The MEGA TROJAN: a great armoured knight's head, visor lit, plates riveted, its mane of spikes flickering."""
    m = Img(32, 32)
    m.poly([(10, 3), (16, 1), (22, 4), (28, 11), (29, 31), (5, 31), (7, 23), (13, 19), (11, 17), (3, 19), (1, 15), (7, 7)], 1)
    body = shaded(m, p1.rd[0:4], kind='dome', dither=0.3)
    plate = Img(32, 32); plate.poly([(18, 8), (24, 9), (28, 14), (28, 31), (8, 31), (9, 25), (18, 20)], 1)
    steel = shaded(plate, p1.st, kind='dome')
    for y in range(32):
        for x in range(32):
            if steel.px[y][x] and body.px[y][x]: body.px[y][x] = steel.px[y][x]
    for y in (14, 19, 23):                                                                      # plate bands
        for x in range(32):
            if steel.px[y][x] and body.px[y][x]:
                body.px[y][x] = p1.st[0]
                if steel.px[y - 1][x]: body.px[y - 1][x] = p1.st[2]
    for x, y in ((21, 11), (25, 16), (25, 21), (12, 28), (18, 28), (24, 28), (14, 25)): body.pset(x, y, p1.st[2]); body.pset(x + 1, y + 1, p1.st[0])
    for x in range(9, 28): body.pset(x, 26, p1.fire[1] if (x + frame) % 3 else p1.fire[2])   # the furnace seam
    for x in range(5, 14):                                                                     # the visor slit
        y = 10 + (x - 5) // 3
        body.pset(x, y, p1.fire[2] if frame else p1.fire[1]); body.pset(x, y + 1, p1.rd[0])
    body.pset(9, 11, p1.eye); body.pset(10, 11, p1.eye if frame else p1.fire[2])
    for k in range(6):                                                                         # the mane
        x, y = 18 + k * 2, 3 + k * 2 + (1 if (k + frame) % 2 else 0)
        body.pset(x, y - 1, p1.fire[2] if (k + frame) % 2 else p1.rd[4]); body.pset(x, y, p1.rd[3]); body.pset(x + 1, y, p1.rd[2])
    return outline_sel(body, p1, colour=p1.ink)
for k in range(2): art.sprite('boss%d' % k, boss(k), pal=p1, region='spr')

# --- Palette 2: threats mutated in the Registry and the Kernel, magenta and purple ---
p2 = art.sprite_palette(2, {'ink': '14021c', 'mg': ramp('ff00aa', 5), 'pu': ramp('a335ee', 4), 'white': 'fff0ff', 'rd': ['8a1020', 'ff3060']})

def rogue(frame):
    """An unstable process: a lumpy shell round a bright core, torn by a scanline glitch."""
    ph = frame * 40
    def f(dx, dy, r, a):
        edge = 5.6 + 1.1 * math.sin(math.radians(3 * a + ph)) + 0.6 * math.sin(math.radians(5 * a - 2 * ph))
        if r < 2.0: return p2.white
        if r < 3.2: return p2.mg[4]
        if r < edge:
            l = lit(dx, dy, r)
            return p2.mg[3] if l > 0.4 else p2.mg[2] if l > -0.3 else p2.pu[1]
        return 0
    im = disc_img(16, f)
    for y in ((5, 11) if frame == 0 else (4, 9)):          # tear two rows sideways
        s = 1 if y % 2 else -1
        im.px[y] = (im.px[y][-s:] + im.px[y][:-s]) if s > 0 else (im.px[y][1:] + [0])
    im = outline_sel(im, p2, colour=p2.ink)
    for x, y in (((2, 3), (13, 12)) if frame == 0 else ((13, 2), (2, 13))): im.pset(x, y, p2.mg[3])   # flecks breaking off
    return im
for k in range(2): art.sprite('rogue%d' % k, rogue(k), pal=p2, region='spr')

K2 = {'o': p2.ink, 'w': p2.white, 'm': p2.mg[1], 'M': p2.mg[2], 'n': p2.mg[3], 'N': p2.mg[4], 'p': p2.pu[1], 'P': p2.pu[2]}
art.sprite('thread', Img.from_rows([
    '.oo..oo.',
    'oNo..oNo',
    'oMo..oMo',
    '.oMooMo.',
    '.oMNNmo.',
    'oMNwwNmo',
    'omNNNmpo',
    '.oommoo.'], key=K2), pal=p2, region='spr')

def rootkit(frame):
    """A privileged parasite: a CPU package with a skull for a die, a crown, and pins for legs."""
    im = Img(32, 32)
    for k in range(5):                                       # pins on both sides, bent like legs
        y = 13 + k * 3
        bend = 1 if (k + frame) % 2 else 0
        im.line(4, y + bend, 7, y, p2.pu[1]); im.line(24, y, 27, y + bend, p2.pu[1])
        im.pset(3, y + bend, p2.pu[2]); im.pset(28, y + bend, p2.pu[2])
    for k in range(4):                                       # pins along the bottom
        x = 10 + k * 4
        im.line(x, 28, x, 29 + (k + frame) % 2, p2.pu[1])
    pkg = Img(32, 32); pkg.rect(7, 11, 18, 18, 1)
    for x, y in ((7, 11), (24, 11), (7, 28), (24, 28)): pkg.px[y][x] = 0
    im.blit(shaded(pkg, (p2.pu[0], p2.pu[1], p2.mg[0], p2.mg[1]), kind='pillow'), 0, 0)
    sk = Img(32, 32); sk.disc(15.5, 18.0, 6.2, 1); sk.rect(11, 21, 10, 5, 1)
    im.blit(shaded(sk, p2.mg[1:5], kind='dome'), 0, 0)
    eye = p2.white if frame else p2.rd[1]
    for cx in (12, 18):                                      # sockets with a lit eye in each
        im.rect(cx, 16, 3, 3, p2.ink); im.pset(cx + 1, 17, eye)
    im.pset(15, 21, p2.ink); im.pset(16, 21, p2.ink)        # the nose
    for x in range(12, 21): im.pset(x, 24, p2.ink if x % 2 else p2.mg[4])   # teeth
    crown = Img(32, 32)
    crown.poly([(8, 11), (8, 4), (12, 8), (16, 2), (20, 8), (24, 4), (24, 11)], 1)
    im.blit(shaded(crown, p2.mg[2:5] + (p2.white,), kind='cone'), 0, 0)
    for x in (8, 16, 24): im.pset(x if x < 24 else 23, 4 if x != 16 else 2, p2.rd[1] if frame else p2.white)   # jewels
    for x in range(8, 24): im.pset(x, 10, p2.pu[0])
    return outline_sel(im, p2, colour=p2.ink)
for k in range(2): art.sprite('rootkit%d' % k, rootkit(k), pal=p2, region='spr')

# --- Palette 3: the towers. All share a steel socket base; the device on top and its accent colour tell them apart ---
TOWER_ROLES = ['st', 'cy', 'gr', 'mg', 'am', 'fire']
p3 = art.sprite_palette(3, {'st': ramp('6a7c96', 4, dark='121820'), 'cy': ramp('7ce8ff', 3), 'gr': ['00802a', '00ff41'],
                            'mg': ['a0006a', 'ff3cc0'], 'am': ['a06a00', 'ffc030'], 'fire': ['b02000', 'ff7020']})

def base_plate():
    im = Img(16, 16)
    for j in range(16):
        for i in range(16):
            corner = min(i, 15 - i) + min(j, 15 - j)
            if corner < 2 and min(i, 15 - i) == 0 and min(j, 15 - j) == 0: continue
            edge = i in (0, 15) or j in (0, 15)
            im.px[j][i] = p3.st[0] if edge or i == 14 or j == 14 else p3.st[2] if (i == 1 or j == 1) else p3.st[1]
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)): im.px[y][x] = p3.st[0]
    return im

def turret(im, cx, cy, r, rp):
    """An octagonal turret body, shaded and outlined."""
    m = Img(16, 16)
    m.poly([(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(22, 382, 45)], 1)
    im.blit(outline_sel(shaded(m, rp, kind='pillow'), p3, colour=p3.st[0]), 0, 0)

def tower(kind):
    im = base_plate()
    S, C = p3.st, p3.cy
    if kind == 'sentry':
        im.rect(6, 1, 4, 7, S[0]); im.rect(7, 1, 2, 7, S[3]); im.rect(8, 2, 1, 6, S[2])
        turret(im, 8.0, 9.5, 5.2, S[1:])
        im.rect(7, 0, 2, 2, C[2]); im.pset(8, 1, C[1])
        im.rect(6, 10, 4, 1, C[0]); im.rect(7, 10, 2, 1, C[2])
    elif kind == 'firewall':
        im.ring(7.5, 7.5, 4.6, 6.4, S[2]); im.ring(7.5, 7.5, 4.6, 5.2, S[0])
        for a in range(0, 360, 45): im.pset(7.5 + 5.6 * math.cos(math.radians(a)), 7.5 + 5.6 * math.sin(math.radians(a)), p3.fire[1])
        flame = Img(16, 16); flame.poly([(8, 2.5), (11, 7), (11, 10), (8, 12), (5, 10), (5, 7)], 1)
        im.blit(shaded(flame, (p3.fire[0], p3.fire[1], p3.am[1]), kind='cone'), 0, 0)
        im.pset(7, 8, p3.am[1]); im.pset(8, 9, C[2])
    elif kind == 'ice':
        crys = Img(16, 16); crys.poly([(8, 1), (12.5, 6), (12.5, 10), (8, 15), (3.5, 10), (3.5, 6)], 1)
        im.blit(outline_sel(shaded(crys, (S[2],) + tuple(C), kind='cone'), p3, colour=S[0]), 0, 0)
        im.line(8, 3, 8, 12, C[2]); im.line(5, 7, 10, 7, C[1]); im.pset(6, 5, C[2])
    elif kind == 'scanner':
        im.ring(7.5, 7.5, 4.5, 6.6, p3.gr[0]); im.ring(7.5, 7.5, 5.6, 6.6, p3.gr[1])
        im.disc(7.5, 7.5, 4.5, S[0])
        im.line(8, 8, 11, 4, p3.gr[1]); im.line(8, 8, 12, 6, p3.gr[0])
        im.rect(7, 7, 2, 2, p3.gr[1]); im.pset(7, 7, C[2])
    elif kind == 'rail':
        for x in (4, 9):
            im.rect(x, 0, 3, 13, S[0]); im.rect(x + 1, 0, 1, 12, S[3]); im.pset(x + 2, 1, S[2])
            for y in (3, 6, 9): im.rect(x, y, 3, 1, p3.am[1])
        im.rect(4, 11, 8, 4, S[1]); im.rect(4, 11, 8, 1, S[3]); im.rect(6, 12, 4, 2, p3.am[1]); im.pset(7, 12, p3.am[0])
        im.rect(5, 0, 1, 1, p3.am[1]); im.rect(10, 0, 1, 1, p3.am[1])
    elif kind == 'shield':
        hexagon = [(7.5 + 6.5 * math.cos(math.radians(a)), 7.5 + 6.5 * math.sin(math.radians(a))) for a in range(30, 390, 60)]
        im.poly(hexagon, C[2])
        inner = [(7.5 + 5.0 * math.cos(math.radians(a)), 7.5 + 5.0 * math.sin(math.radians(a))) for a in range(30, 390, 60)]
        im.poly(inner, C[0])
        core = [(7.5 + 2.6 * math.cos(math.radians(a)), 7.5 + 2.6 * math.sin(math.radians(a))) for a in range(30, 390, 60)]
        im.poly(core, C[1]); im.pset(7, 7, C[2])
    elif kind == 'tracker':
        im.rect(4, 1, 4, 7, S[0]); im.rect(5, 1, 2, 7, S[3]); im.rect(6, 2, 1, 6, S[2])
        turret(im, 6.0, 10.0, 4.6, S[1:])
        im.rect(5, 0, 2, 2, p3.mg[1])
        im.disc(11.5, 5.0, 3.3, S[0]); im.ring(11.5, 5.0, 2.2, 3.3, p3.mg[1]); im.ring(11.5, 5.0, 2.2, 2.8, p3.mg[0])
        im.line(11, 5, 13, 3, p3.mg[1]); im.pset(11, 5, C[2])
        im.rect(4, 11, 4, 1, p3.mg[0]); im.rect(5, 11, 2, 1, p3.mg[1])
    return im

for kind in ('sentry', 'firewall', 'ice', 'scanner', 'rail', 'shield', 'tracker'):
    art.sprite('twr_' + kind, tower(kind), pal=p3, region='spr')

# Palette 5: the same roles at the same indices in dim blue-grey, for a tower that is offline (drawn translucent).
def powered_down(hexes):
    return [console(from_lch(0.20 + 0.40 * lch(h)[0], 0.03, 255)) for h in hexes]
p5 = art.sprite_palette(5, {r: powered_down([p3.hexes['%s%d' % (r, k)] for k in range(len(p3[r]))]) for r in TOWER_ROLES})
assert p5.names() == p3.names(), 'palette 5 must have palette 3\'s indices'

# --- Palette 6 (translucent): hotfix chips; cyan frame for hotfixes, magenta and gold for a fused one ---
p6 = art.sprite_palette(6, {'ink': '02060c', 'st': ['141c28', '24303e', '3c4a5c'], 'cy': ramp('00d4ff', 3), 'mg': ramp('ff00aa', 3),
                            'am': ramp('ffb700', 3), 'white': 'ffffff'})

def chip(frame_rp):
    im = Img(16, 16)
    for k in range(3, 13, 3):                                  # pins on every side
        for a, b in ((k, 0), (k, 15), (0, k), (15, k)): im.pset(a, b, p6.st[2])
    im.rect(1, 1, 14, 14, frame_rp[1]); im.rect(2, 2, 12, 12, p6.st[0])
    im.rect(1, 1, 14, 1, frame_rp[2]); im.rect(1, 1, 1, 14, frame_rp[2])
    im.rect(14, 2, 1, 13, frame_rp[0]); im.rect(2, 14, 13, 1, frame_rp[0])
    im.pset(1, 1, p6.st[2]); im.rect(2, 2, 2, 1, p6.st[1])     # a notched corner: pin 1
    return im

def hotfix(kind):
    rp = p6.mg if kind == 'prism' else p6.cy
    im = chip(rp)
    C, W, A, M = p6.cy, p6.white, p6.am, p6.mg
    if kind == 'pulse':
        im.rect(3, 6, 3, 4, p6.st[2]); im.rect(3, 6, 3, 1, W)
        im.rect(6, 7, 7, 2, C[2]); im.rect(6, 8, 7, 1, C[1]); im.pset(12, 7, W); im.pset(12, 8, W)
    elif kind == 'scatter':
        im.rect(3, 7, 2, 2, W)
        for dy in (-4, 0, 4):
            im.line(5, 7 + (dy > 0), 12, 7 + dy + (dy > 0), C[2])
        im.pset(12, 3, W); im.pset(12, 7, W); im.pset(12, 12, W)
    elif kind == 'gc':
        im.rect(5, 5, 6, 1, p6.st[2]); im.rect(7, 4, 2, 1, p6.st[2])
        im.rect(5, 6, 6, 7, C[1]); im.rect(5, 6, 1, 7, C[2])
        for x in (6, 8, 10): im.rect(x, 7, 1, 5, C[0])
    elif kind == 'prism':
        im.line(3, 8, 6, 8, W)
        tri = Img(16, 16); tri.poly([(8, 3.5), (12, 11.5), (4.5, 11.5)], 1)
        im.blit(shaded(tri, (A[0], A[1], A[2]), kind='cone'), 0, 0)
        im.line(10, 7, 13, 5, M[2]); im.line(11, 8, 13, 8, C[2]); im.line(10, 9, 13, 11, A[2])
    elif kind == 'overclk':
        im.ring(7.5, 7.5, 3.8, 5.0, C[2]); im.disc(7.5, 7.5, 3.6, p6.st[1])
        im.poly([(9, 2.5), (5.5, 8.5), (8, 8.5), (6.5, 13), (11, 6.5), (8.5, 6.5), (10, 2.5)], A[2])
        im.pset(7, 7, W)
    elif kind == 'magnet':
        im.ring(7.5, 7.0, 2.0, 4.6, M[1])
        im.rect(2, 7, 12, 7, p6.st[0])                         # keep the top half of the ring: the arch
        for x in (3, 10):
            im.rect(x, 7, 3, 4, M[1]); im.rect(x, 11, 3, 2, p6.st[2]); im.rect(x, 11, 3, 1, W)
        im.rect(3, 5, 1, 2, M[2])
    elif kind == 'thrust':
        for k, c in enumerate((C[0], C[1], C[2])):
            y = 10 - k * 3
            im.line(4, y + 3, 7, y, c); im.line(8, y, 11, y + 3, c)
            im.line(4, y + 4, 7, y + 1, c); im.line(8, y + 1, 11, y + 4, c)
        im.rect(7, 3, 2, 1, W)
    return im

for kind in ('pulse', 'scatter', 'gc', 'prism', 'overclk', 'magnet', 'thrust'):
    art.sprite('ico_' + kind, hotfix(kind), pal=p6, region='spr')

# --- Palette 7 (translucent): effects. A shatter of pixels, and a thin reticle for tagged threats ---
p7 = art.sprite_palette(7, {'rd': ramp('ff3300', 3), 'gold': ramp('ffb700', 3), 'grey': ['2a3444', '4a5a70', '8a9ab0'], 'cy': ramp('00d4ff', 3), 'white': 'ffffff'})

def shatter(frame):
    im = Img(16, 16)
    core = (3.2, 5.6, 0, 0)[frame]
    if core:
        def f(dx, dy, r, a):
            if r < core * 0.45: return p7.white
            if r < core * 0.75: return p7.gold[2]
            if r < core: return p7.gold[1] if frame == 0 else p7.rd[2]
            if frame == 1 and r < core + 1.2 and dither(int(dx + 8), int(dy + 8), 8): return p7.rd[1]
            return 0
        im = disc_img(16, f)
    shards = ((6.0, (p7.gold[2], p7.rd[2])), (6.6, (p7.rd[2], p7.gold[1])), (7.2, (p7.rd[1], p7.grey[2])), (7.6, (p7.grey[1], p7.rd[0])))
    dist, cols = shards[frame]
    if frame >= 1:
        for k in range(8):
            a = math.radians(k * 45 + 22.5 * (frame % 2) + hsh(k + frame * 9) % 15)
            rr = dist * (0.75 + (hsh(k * 3 + frame) % 5) / 16)
            x, y = int(7.5 + rr * math.cos(a)), int(7.5 + rr * math.sin(a))
            big = frame < 3 and k % 2 == 0
            for dx in range(2 if big else 1):
                for dy in range(2 if big else 1): im.pset(x + dx, y + dy, cols[(k + dx + dy) % 2])
    if frame == 0:
        for k in range(8):
            a = math.radians(k * 45)
            im.pset(7.5 + 5.6 * math.cos(a), 7.5 + 5.6 * math.sin(a), p7.rd[2] if k % 2 else p7.gold[2])
    if frame == 3:
        for k in range(5):
            im.pset(4 + hsh(k * 7) % 8, 4 + hsh(k * 11 + 3) % 8, p7.grey[0])
    return im

for k in range(4): art.sprite('boom%d' % k, shatter(k), pal=p7, region='spr')

def reticle(dx, dy, r, a):
    if 6.0 <= r < 7.1 and not 30 < a % 90 < 60: return p7.cy[2]
    if (abs(dx) < 0.6 or abs(dy) < 0.6) and 3.5 < r < 5.6: return p7.cy[1]
    return 0
art.sprite('ring', disc_img(16, reticle), pal=p7, region='spr')

art.write(sys.argv[1])
