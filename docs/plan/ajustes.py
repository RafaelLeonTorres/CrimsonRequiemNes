#!/usr/bin/env python3
"""Bocetos de la fase 6 de PLAN.md, hechos con el arte del juego: python docs/plan/ajustes.py [nombre...]. Necesita Pillow."""
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import art  # noqa: E402
import assets  # noqa: E402

ART = ROOT / "assets" / "art"
FILES = {}
ITEM = {"C": "crystal0", "H": "health", "U": "surge", "L": "oneup", "K": "beacon_off", "J": "page"}
SUITS = {"BREEZE": 0x24, "LEAP": 0x18, "TIDE": 0x2C, "WING": 0x10}


def load(name):
    if name not in FILES:
        pals, back, blocks = art.parse(ART / f"{name}.txt")
        FILES[name] = pals, back, {b.name: b for b in blocks}
    return FILES[name]


SP = {"sp0": [0x0F, 0x16, 0x37], "sp1": [0x16, 0x2C, 0x30], "sp2": [0x0F, 0x00, 0x27], "sp3": [0x0F, 0x16, 0x30]}


def stamp(img, rows, pal, x, y, flip=False, back=None):
    for r, row in enumerate(rows):
        for c, v in enumerate(row[::-1] if flip else row):
            if 0 <= x + c < img.width and 0 <= y + r < img.height and (v or back is not None):
                img.putpixel((x + c, y + r), art.rgb(pal[v - 1]) if v else art.rgb(back))


def sprite(img, name, x, y, file="sprites", flip=False, pal=None):
    pals, _, blocks = load(file)
    b = blocks[name]
    if b.kind == "compose":
        for i in range(1, len(b.args), 3):
            sprite(img, b.args[i], x + int(b.args[i + 1]), y + int(b.args[i + 2]), file, flip, pal)
        return
    stamp(img, b.rows, pal or pals.get(b.args[0]) or SP[b.args[0]], x, y, flip)


def drawing(img, text, pal, x, y):
    stamp(img, [[".123".index(c) for c in line] for line in text.split()], pal, x, y)


def write(img, text, x, y, color=0x30):
    if "font" not in FILES:
        FILES["font"] = assets.read_font(ART / "font.txt")
    for i, ch in enumerate(text):
        if ch in FILES["font"]:
            stamp(img, FILES["font"][ch], [color] * 3, x + 8 * i, y)


# --- dibujos nuevos: el bote rosa con su corazón y el perrito de los trajes
TANK = """
......1111......
.....122221.....
......1111......
....11222211....
...1222222221...
..122222222221..
..122332233221..
..123333333321..
..123333333321..
..122333333221..
..122233332221..
..122223322221..
..122222222221..
..122222222221..
...1222222221...
....11111111....
"""
TANK_PAL = [0x0F, 0x25, 0x30]
HOUND = """
.11..........11.
1221........1221
1222111111112221
1222222222222221
.12222222222221.
.12233222233221.
.12213222213221.
.12222222222221.
..122221122221..
..122221122221..
...1222222221...
....12222221....
...1133333311...
..122233332221..
..122222222221..
...1111111111...
"""


def tank(img, x, y):
    drawing(img, TANK, TANK_PAL, x, y)


def hound(img, x, y, color=0x27):
    drawing(img, HOUND, [0x0F, color, 0x30], x, y)


# --- mapas
def chunks(level):
    text = (ROOT / "assets" / f"level{level}.txt").read_text(encoding="utf-8")
    return [c.split("\n")[:13] for c in re.findall(r"^chunk\n(.*?)^end", text, re.M | re.S)]


def terrain(level, first, count, edits=(), bare=False):
    """Los tramos pedidos, con los cambios (columna del nivel, fila, texto). Los objetos y los enemigos, en su sitio."""
    pals, back, blocks = load(f"tiles{level}")
    tiles = {b.args[2]: b for b in blocks.values() if b.kind == "metatile"}
    grid = [list("".join(chunks(level)[c][r] for c in range(first, first + count))) for r in range(13)]
    things = []
    for col, row, text in edits:
        for i, ch in enumerate(text):
            if ch != "`":
                grid[row][col - first * 16 + i] = ch
    foes = load("foes")[2] | (load(f"sprites{level}")[2] if (ART / f"sprites{level}.txt").exists() else {})
    img = Image.new("RGB", (256 * count, 208), art.rgb(back))
    for r in range(13):
        for c in range(16 * count):
            ch = grid[r][c]
            if ch in "$@" or ch not in tiles:
                things.append((c, r, ch))
                ch = grid[r][c] = grid[r][c - 1] if c else "."
                if art.collision(tiles[ch]) != "air":
                    ch = grid[r][c] = "."
            stamp(img, tiles[ch].rows, pals[tiles[ch].args[0]], c * 16, r * 16, back=back)
    for c, r, ch in things:
        if ch == "$":
            tank(img, c * 16, r * 16)
        elif ch == "@":
            hound(img, c * 16, r * 16)
        elif ch in ITEM:
            sprite(img, ITEM[ch], c * 16 + (4 if ch == "C" else 0), r * 16 - (16 if ch == "K" else 0))
        elif not bare and f"{ch}0" in foes:
            own = f"sprites{level}" if (ART / f"sprites{level}.txt").exists() and f"{ch}0" in load(f"sprites{level}")[2] else "foes"
            b = foes[f"{ch}0"]
            if b.kind != "compose":
                sprite(img, f"{ch}0", c * 16, (r + 1) * 16 - b.height, own, pal=load(own)[0].get(b.args[0]))
    return img


def route(img, points, color, first):
    """Una ruta a puntos por esos (columna, fila) del nivel."""
    pts = [((c - first * 16) * 16 + 8, r * 16 + 8) for c, r in points]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0)) // 8 or 1
        for i in range(n):
            x, y = x0 + (x1 - x0) * i // n, y0 + (y1 - y0) * i // n
            ImageDraw.Draw(img).rectangle((x - 1, y - 1, x + 2, y + 2), fill=art.rgb(0x0F))
            ImageDraw.Draw(img).rectangle((x, y, x + 1, y + 1), fill=art.rgb(color))


def aria(img, pose, x, y, color=0x16, flip=False):
    sprite(img, f"aria_{pose}", x, y, pal=[0x0F, color, 0x37], flip=flip)


def hud(img, voice="CRIMSON", bar=16, boss=None):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 255, 31), fill=art.rgb(0x0F))
    d.rectangle((0, 29, 255, 29), fill=art.rgb(0x30))
    d.rectangle((0, 30, 255, 30), fill=art.rgb(0x16))
    write(img, "ARIA", 16, 7)
    write(img, voice, 16, 16)
    for i in range(8):
        sprite(img, "hud_hp_full", 56 + 8 * i, 7, "hud", pal=[0x0F, 0x16, 0x30])
    for i in range(8):
        sprite(img, "hud_voice_full" if bar > 2 * i else "hud_voice_empty", 80 + 8 * i, 16, "hud", pal=[0x0F, 0x16, 0x30])
    sprite(img, "hud_head", 144, 7, "hud", pal=[0x0F, 0x16, 0x30])
    write(img, "x3", 152, 7)
    sprite(img, "hud_crystal", 176, 7, "hud", pal=[0x0F, 0x16, 0x30])
    write(img, "x12", 184, 7)
    if boss is not None:
        for i in range(8):
            sprite(img, "hud_boss_full" if i < boss else "hud_hp_empty", 168 + 8 * i, 16, "hud", pal=[0x0F, 0x16, 0x30])


def save(img, name, scale=2):
    img.resize((img.width * scale, img.height * scale), Image.NEAREST).quantize(64).save(HERE / f"{name}.png", optimize=True)
    print(name, img.width * scale, img.height * scale)


def row_of(images, gap=8):
    out = Image.new("RGB", (sum(i.width for i in images) + gap * (len(images) - 1), max(i.height for i in images)), (6, 48, 58))
    x = 0
    for i in images:
        out.paste(i, (x, 0))
        x += i.width + gap
    return out


# --- las rutas nuevas de cada nivel: cambios, por dónde se va y qué hay
ROUTES = {
    1: (1, 3, [(32, 1, "===="), (32, 0, "CHC"), (38, 2, "===="), (44, 1, "==="), (45, 0, "$"), (50, 2, "==")],
        [(28, 4), (30, 0), (34, 0), (40, 1), (45, 0), (51, 1), (56, 4), (61, 6)], [(18, 10), (30, 10), (33, 9), (36, 8), (41, 9), (50, 10), (58, 7)]),
    2: (4, 3, [(101, 4, "==="), (102, 3, "$"), (107, 2, "===="), (107, 1, "CHC")],
        [(66, 3), (69, 6), (77, 6), (82, 3), (92, 3), (97, 9), (100, 8), (102, 3), (109, 1)], [(72, 8), (75, 10), (96, 10), (102, 8), (108, 7)]),
    3: (7, 3, [(115, 6, "---"), (120, 5, "----"), (121, 4, "CH"), (129, 5, "---")] + [(133, r, "==") for r in (2, 3, 4)]
        + [(135, r, "....#") for r in (1, 2, 3, 4)] + [(135, 5, "#####"), (137, 4, "@")],
        [(114, 10), (116, 5), (121, 4), (130, 4), (134, 4), (137, 4)], [(114, 10), (120, 9), (125, 8), (130, 10), (138, 10), (144, 6), (152, 8), (157, 10)]),
    4: (2, 3, [(41, 4, "___"), (47, 1, "____"), (48, 0, "CHC"), (60, 1, "____"), (61, 0, "$")],
        [(38, 8), (42, 3), (49, 0), (56, 2), (59, 4), (62, 0), (68, 4)], [(33, 8), (38, 8), (44, 7), (52, 9), (57, 8), (59, 4), (72, 4)]),
    5: (3, 3, [(68, 1, "rrr"), (69, 0, "@"), (76, 2, "rr"), (76, 1, "CC")],
        [(66, 7), (72, 4), (69, 0), (76, 1), (83, 3), (89, 3)], [(49, 7), (62, 7), (80, 7), (82, 10), (92, 10), (95, 10)]),
    6: (3, 3, [(77, r, "aa#") for r in range(1, 7)] + [(77, 7, "aa"), (77, 1, "$")],
        [(66, 8), (72, 9), (77, 8), (77, 1)], [(50, 6), (64, 6), (68, 9), (78, 8), (82, 7), (95, 6)]),
    7: (8, 3, [(157, 5, "___"), (154, 6, "~"), (160, 2, "Rbbbb"), (160, 3, "Rbb@b")],
        [(156, 9), (158, 4), (161, 3), (163, 3)], [(130, 9), (150, 9), (160, 9), (174, 9)]),
}


def draw_route(level):
    first, count, edits, high, low = ROUTES[level]
    img = terrain(level, first, count, edits)
    route(img, low, 0x30, first)
    route(img, high, 0x25, first)
    return img


def routes():
    for level in ROUTES:
        save(draw_route(level), f"ruta{level}")


# --- los cuatro trajes
def panel(level, rows, w):
    """Un cuadro suelto hecho con los bloques de un nivel."""
    pals, back, blocks = load(f"tiles{level}")
    tiles = {b.args[2]: b for b in blocks.values() if b.kind == "metatile"}
    img = Image.new("RGB", (w * 16, 16 * len(rows)), art.rgb(back))
    for r, row in enumerate(rows):
        for c, ch in enumerate(row.ljust(w, ".")):
            stamp(img, tiles[ch].rows, pals[tiles[ch].args[0]], c * 16, r * 16, back=back)
    return img


def dots(img, points, color):
    for x, y in points:
        ImageDraw.Draw(img).rectangle((x, y, x + 1, y + 1), fill=art.rgb(color))


def suits():
    air, floor = ["." * 12], ["GGGGGGGGGGGG", "gggggggggggg"]
    a = panel(1, air * 6 + ["........===="] + air * 4 + floor, 12)
    c = SUITS["BREEZE"]
    aria(a, "idle0", 24, 144, c)
    aria(a, "jump", 58, 104, c)
    aria(a, "jump", 92, 52, c)
    for x, y in ((62, 138), (74, 142), (54, 144)):
        sprite(a, "blade0", x, y, pal=[c, c, 0x30])
    dots(a, [(40 + i * 5, 150 - i * 6) for i in range(5)] + [(82 + i * 3, 104 - i * 8) for i in range(4)] + [(116 + i * 5, 58 + i * i) for i in range(5)], 0x30)
    tank(a, 160, 80)
    b = panel(1, air * 2 + ["........===="] + air * 8 + floor, 12)
    c = SUITS["LEAP"]
    aria(b, "crouch", 24, 144, c)
    aria(b, "jump", 60, 72, c)
    aria(b, "fall", 104, 2, c)
    dots(b, [(44 + i * 3, 140 - i * 10) for i in range(5)] + [(82 + i * 5, 66 - i * 10) for i in range(5)], 0x30)
    sprite(b, "oneup", 160, 16)
    d = panel(6, ["############"] + ["############", "##======####"] + ["wwwwwwwwwwww"] + ["aaaaaaaaaaaa"] * 7 + ["mmmmmmmmmmmm", "############"], 12)
    c = SUITS["TIDE"]
    aria(d, "slide", 52, 78, 0x2C)
    aria(d, "jump", 118, 112, 0x2C)
    dots(d, [(30 + i * 8, 140 - i * 6) for i in range(8)] + [(92 + i * 6, 94 + (i % 3) * 3) for i in range(6)], 0x30)
    for x, y in ((48, 70), (112, 104), (104, 96), (126, 92)):
        sprite(d, "bubble0", x, y, "boss6")
    e = panel(5, air * 8 + ["mm........mm"] * 1 + ["##........##"] * 4, 12)
    c = SUITS["WING"]
    for x, y in ((38, 74), (92, 48)):
        aria(e, "slide", x, y, c)
        sprite(e, "blade1", x - 6, y - 2, pal=[0x10, 0x10, 0x30])
        sprite(e, "blade1", x - 2, y - 10, pal=[0x10, 0x10, 0x30])
    dots(e, [(20 + i * 6, 112 - i * 6) for i in range(4)] + [(66 + i * 6, 88 - i * 5) for i in range(5)] + [(124 + i * 7, 66 + i * 5) for i in range(6)], 0x30)
    aria(e, "idle0", 166, 100, c)
    out = [a, b, d, e]
    for img, name in zip(out, SUITS):
        ImageDraw.Draw(img).rectangle((4, 196, 12 + 8 * len(name), 207), fill=art.rgb(0x0F))
        write(img, name, 8, 198)
    save(row_of(out), "trajes")


# --- el menú, con trajes y botes
def menu():
    field = terrain(1, 4, 1, bare=True)
    img = Image.new("RGB", (256, 240))
    img.paste(field, (0, 32))
    hud(img, "BREEZE")
    aria(img, "idle0", 60, 32 + 116, SUITS["BREEZE"])
    d = ImageDraw.Draw(img)
    d.rectangle((152, 32, 247, 32 + 159), fill=art.rgb(0x0F))
    d.rectangle((152, 189, 247, 189), fill=art.rgb(0x30))
    d.rectangle((152, 190, 247, 190), fill=art.rgb(0x16))
    for i, name in enumerate(["CRIMSON", "FIRE", "ICE", "WIND", "-------", "-------"]):
        write(img, name, 168, 40 + 10 * i)
    for i, name in enumerate(["BREEZE", "LEAP", "-------", "-------"]):
        write(img, name, 168, 106 + 10 * i)
    sprite(img, "hud_arrow", 157, 106, "hud", pal=[0x0F, 0x16, 0x30])
    tank(img, 166, 149)
    write(img, "x3", 186, 154)
    for i in range(8):
        sprite(img, "hud_voice_full", 168 + 8 * i, 169, "hud", pal=[0x0F, 0x16, 0x30])
    write(img, "23------", 168, 179)
    # al lado, los objetos nuevos en grande
    side = Image.new("RGB", (112, 240), art.rgb(0x0F))
    tank(side, 16, 40)
    write(side, "TANK", 48, 44)
    hound(side, 16, 88)
    write(side, "SUIT", 48, 92)
    sprite(side, "health", 16, 136)
    write(side, "FULL HP", 48, 134)
    write(side, "= 1UP", 48, 144)
    save(row_of([img, side]), "menu2")


# --- el tablero y el mapa del nivel oculto
FACES = {1: ("boss1", None), 2: ("boss1", [0x0F, 0x00, 0x27]), 3: ("boss3", None), 4: ("boss4", None), 5: ("boss5", None), 6: ("boss6", None), 7: ("boss7", None)}
CELL = {1: 6, 2: 1, 3: 5, 4: 0, 5: 7, 6: 2, 7: 3, 8: 8, 9: 4}
NAMES = ["AUTOMATON FOREST", "IRON CATHEDRAL", "FROZEN CRYPT", "HOWLING PASS", "STORM SPIRES", "DROWNED AQUEDUCT", "EMBER FOUNDRY", "CLOCKWORK GALLERY", "CRIMSON KEEP"]
SKY = {1: 0x0C, 2: 0x03, 3: 0x01, 4: 0x0B, 5: 0x04, 6: 0x02, 7: 0x07, 8: 0x08, 9: 0x05}


def face(img, level, x, y, dim=False):
    pic = Image.new("RGB", (32, 32), art.rgb(SKY[level]))
    if level in FACES:
        name, pal = FACES[level]
        sprite(pic, "boss_idle", 0, 1, name, pal=pal)
    elif level == 8:                            # El Metrónomo: caja, escala y péndulo
        d = ImageDraw.Draw(pic)
        d.polygon([(12, 2), (19, 2), (27, 31), (4, 31)], fill=art.rgb(0x17), outline=art.rgb(0x0F))
        d.polygon([(14, 5), (17, 5), (22, 25), (9, 25)], fill=art.rgb(0x28))
        d.line((15, 26, 22, 5), fill=art.rgb(0x0F), width=2)
        d.rectangle((18, 10, 22, 14), fill=art.rgb(0x0F))
        d.rectangle((9, 27, 22, 29), fill=art.rgb(0x0F))
    else:                                       # Echo: el Centinela con el pelo de Aria
        sprite(pic, "boss_idle", 0, 1, "boss1", pal=[0x0F, 0x15, 0x37])
        d = ImageDraw.Draw(pic)
        d.rectangle((9, 0, 22, 4), fill=art.rgb(0x15))
        d.rectangle((6, 3, 10, 22), fill=art.rgb(0x15))
        d.rectangle((21, 3, 25, 22), fill=art.rgb(0x15))
    if dim:
        pic = Image.blend(pic, Image.new("RGB", (32, 32), art.rgb(0x0F)), .6)
        d = ImageDraw.Draw(pic)
        d.line((2, 2, 29, 29), fill=art.rgb(0x16), width=2)
        d.line((29, 2, 2, 29), fill=art.rgb(0x16), width=2)
    img.paste(pic, (x, y))


def veil(img, x, y):
    """Una cara tapada: un paño con un interrogante."""
    d = ImageDraw.Draw(img)
    d.rectangle((x, y, x + 31, y + 31), fill=art.rgb(0x0F))
    for i in range(0, 32, 8):
        d.rectangle((x + i, y, x + i + 4, y + 31), fill=art.rgb(0x05))
        d.rectangle((x + i + 1, y, x + i + 1, y + 31), fill=art.rgb(0x06))
    d.rectangle((x + 9, y + 7, x + 22, y + 24), fill=art.rgb(0x0F))
    for a in ((12, 9, 19, 10), (18, 10, 20, 14), (15, 14, 18, 17), (15, 20, 17, 22), (11, 10, 13, 12)):
        d.rectangle((x + a[0], y + a[1], x + a[2], y + a[3]), fill=art.rgb(0x30))


def frame(d, x, y, w, h, color):
    d.rectangle((x - 5, y - 5, x + w + 4, y + h + 4), outline=art.rgb(0x00), width=2)
    d.rectangle((x - 3, y - 3, x + w + 2, y + h + 2), outline=art.rgb(color), width=2)


def board(beaten, cursor=None):
    img = Image.new("RGB", (256, 240), art.rgb(0x0F))
    d = ImageDraw.Draw(img)
    for y in range(0, 240, 16):                 # fondo de sillares
        for x in range(-16 * (y // 16 % 2), 256, 32):
            d.rectangle((x, y, x + 30, y + 14), outline=art.rgb(0x0C))
    d.rectangle((64, 8, 191, 23), fill=art.rgb(0x0F))
    write(img, "SELECT A VOICE", 72, 12)
    for level, cell in CELL.items():
        x, y = 40 + 72 * (cell % 3), 40 + 56 * (cell // 3)
        on = level == cursor
        frame(d, x, y, 32, 32, 0x30 if on else 0x16 if level <= beaten + 1 else 0x00)
        if level <= beaten + 1:
            face(img, level, x, y, level <= beaten)
        else:
            veil(img, x, y)
        if on:
            for px, py in ((-9, -9), (33, -9), (-9, 33), (33, 33)):
                d.rectangle((x + px, y + py, x + px + 7, y + py + 7), fill=art.rgb(0x27))
    d.rectangle((40, 204, 216, 232), fill=art.rgb(0x0F))
    if cursor:
        text = NAMES[cursor - 1]
        write(img, text, 128 - 4 * len(text), 208)
        write(img, "TANKS 3  SUITS 1" if beaten > 1 else "TANKS 0  SUITS 1", 64, 221, 0x10)
    return img


def tenth():
    img = board(9)
    img = Image.blend(img, Image.new("RGB", img.size, art.rgb(0x0F)), .35)
    d = ImageDraw.Draw(img)
    d.rectangle((84, 64, 171, 176), fill=art.rgb(0x0F))
    frame(d, 88, 68, 80, 104, 0x27)
    for i, top in enumerate((36, 28, 20, 12, 4, 4, 12, 20, 28, 36)):      # el órgano
        x = 88 + 8 * i
        for dx, color in enumerate((0x07, 0x37, 0x27, 0x27, 0x17, 0x07)):
            d.line((x + 1 + dx, 72 + top, x + 1 + dx, 150), fill=art.rgb(color))
        d.rectangle((x + 2, 130, x + 5, 133), fill=art.rgb(0x0F))
    d.rectangle((88, 150, 167, 171), fill=art.rgb(0x07))
    sprite(img, "maestro_a", 104, 106, "scene_intro2")
    d.rectangle((40, 204, 216, 232), fill=art.rgb(0x0F))
    write(img, "THE REQUIEM ENGINE", 56, 208)
    write(img, "ALL NINE ARE SILENT", 52, 221, 0x10)
    return img


def boards():
    save(row_of([board(0, 1), board(3, 4), tenth()]), "tablero")


STAGES = [("I", "KYRIE", 44, 188), ("II", "DIES IRAE", 92, 132), ("III", "LACRIMOSA", 164, 148), ("IV", "LUX AETERNA", 200, 64)]


def castle(done):
    img = Image.new("RGB", (256, 240), art.rgb(0x0F))
    d = ImageDraw.Draw(img)
    for i in range(60):
        x, y = i * 97 % 256, 24 + i * 53 % 120
        d.point((x, y), fill=art.rgb(0x10 if i % 3 else 0x30))
    d.ellipse((24, 36, 71, 83), fill=art.rgb(0x26))
    d.ellipse((20, 32, 61, 73), fill=art.rgb(0x0F))
    dark, mid, edge = art.rgb(0x05), art.rgb(0x04), art.rgb(0x15)

    def tower(x, y, w, foot=216, roof=True):
        d.rectangle((x, y, x + w, foot), fill=dark, outline=edge)
        for a in range(x, x + w, 8):
            d.rectangle((a, y - 4, a + 4, y), fill=dark, outline=edge)
        if roof:
            d.polygon([(x - 2, y - 4), (x + w // 2, y - 30), (x + w + 2, y - 4)], fill=mid, outline=edge)
        for wy in range(y + 40, foot - 30, 34):
            d.rectangle((x + w - 12, wy, x + w - 8, wy + 8), fill=art.rgb(0x27))
    tower(172, 44, 56)
    tower(136, 122, 58, roof=False)
    tower(68, 104, 50)
    tower(112, 156, 30, roof=False)
    tower(14, 160, 62, roof=False)
    d.rectangle((0, 216, 255, 239), fill=art.rgb(0x0F))
    d.rectangle((0, 214, 255, 215), fill=edge)
    ends = [(s[2], s[3]) for s in STAGES]
    for k, ((x0, y0), (x1, y1)) in enumerate(zip(ends, ends[1:])):     # el camino es un pentagrama
        for line in range(-4, 5, 2):
            d.line((x0, y0 + line, x1, y1 + line), fill=art.rgb(0x30 if k < done else 0x00))
    for k, (num, name, x, y) in enumerate(STAGES):
        color = 0x16 if k < done else 0x27 if k == done else 0x00
        d.ellipse((x - 12, y - 10, x + 11, y + 9), fill=art.rgb(0x0F), outline=art.rgb(color), width=2)
        write(img, num, x - 4 * len(num), y - 4, 0x30 if k <= done else 0x00)
    x, y = ends[done]
    aria(img, "idle0", x - 9, y - 40)
    d.rectangle((0, 0, 255, 23), fill=art.rgb(0x0F))
    write(img, "THE UNFINISHED SCORE", 48, 10)
    text = f"{STAGES[done][0]}  {STAGES[done][1]}"
    write(img, text, 128 - 4 * len(text), 224)
    return img


def castles():
    save(row_of([castle(0), castle(2)]), "castillo")


# --- los ataques nuevos de los jefes
def scene(level, boss, color):
    img = Image.new("RGB", (256, 240))
    field = terrain(level, 11, 1, bare=True)
    pals, back, _ = load(f"tiles{level}")
    src, dst = art.rgb(back), art.rgb(color)
    for y in range(field.height):
        for x in range(field.width):
            if field.getpixel((x, y)) == src:
                field.putpixel((x, y), dst)
    img.paste(field, (0, 32))
    hud(img, boss=boss)
    return img


FIRE_PAL, SOOT = [0x16, 0x27, 0x37], [0x0F, 0x00, 0x27]


def pillar(img, x, h, pal):
    for i in range(h // 16):
        sprite(img, "flame0" if i % 2 else "flame1", x, 208 - 16 * (i + 1), pal=pal)


def bosses():
    out = []
    a = scene(2, 8, 0x0F)
    sprite(a, "boss_slam", 192, 160, "boss1", pal=SOOT)
    for i, h in enumerate((16, 32, 48, 32)):
        pillar(a, 168 - 24 * i, h, FIRE_PAL)
    aria(a, "jump", 52, 142)
    out.append(a)
    b = scene(2, 4, 0x06)
    sprite(b, "boss_idle", 132, 108, "boss1", pal=SOOT)
    for x, y in ((140, 86), (174, 124), (140, 162), (106, 124)):
        sprite(b, "flame0", x, y, pal=FIRE_PAL)
    sprite(b, "flame1", 76, 160, pal=FIRE_PAL)
    aria(b, "run0", 28, 176, flip=False)
    out.append(b)
    c = scene(3, 4, 0x0C)
    sprite(c, "boss_call", 200, 160, "boss3")
    for x in (60, 100, 140):
        stamp(c, load("boss3")[2]["boss_icicle"].rows[::-1], load("boss3")[0]["sp3"], x, 192)
    sprite(c, "boss_shadow", 28, 200, "boss3")
    aria(c, "run1", 26, 176)
    out.append(c)
    e = scene(4, 8, 0x04)
    sprite(e, "boss_gale", 110, 70, "boss4")
    for x, y in ((60, 120), (76, 104), (88, 88), (190, 118), (172, 100), (156, 86)):
        sprite(e, "wind0", x, y, "boss4")
    aria(e, "run2", 40, 176, flip=True)
    out.append(e)
    f = scene(4, 4, 0x06)
    sprite(f, "boss_dive", 116, 52, "boss4")
    for x in (24, 212):
        for k in range(3):
            sprite(f, f"gyre{k % 2}", x + (k % 2) * 4, 176 - 30 * k, "boss4")
    for x, y in ((78, 96), (166, 120)):
        sprite(f, "blade0", x, y, pal=[0x1A, 0x1A, 0x3A])
    aria(f, "jump", 122, 140)
    out.append(f)
    g = scene(5, 8, 0x01)
    ghost = Image.new("RGB", (256, 240), (1, 1, 1))
    sprite(ghost, "boss_idle", 24, 160, "boss5")
    for y in range(240):
        for x in range(0, 256):
            if ghost.getpixel((x, y)) != (1, 1, 1) and (x + y) % 2:
                g.putpixel((x, y), ghost.getpixel((x, y)))
    sprite(g, "boss_sky", 200, 160, "boss5")
    for y in range(40, 160, 16):
        sprite(g, "ray0", 208, y, "boss5")
    aria(g, "shoot", 104, 176)
    out.append(g)
    h = scene(5, 4, 0x06)
    sprite(h, "boss_aim", 196, 160, "boss5")
    for x, y in ((150, 112), (60, 176)):
        sprite(h, "shock0", x, y, "boss5")
        sprite(h, "shock1", x + 8, y - 8, "boss5")
    dots(h, [(70 + 8 * i, 170 - 6 * i) for i in range(11)], 0x38)
    aria(h, "jump", 104, 128)
    out.append(h)
    i = scene(6, 4, 0x0C)
    sprite(i, "boss_lift", 206, 152, "boss6")
    for x in (72, 136):
        for k in range(5):
            sprite(i, "foam0" if k == 4 else "flow0", x, 176 - 18 * k, "boss6")
            sprite(i, "drop0", x + 2, 168 - 18 * k)
    aria(i, "run0", 28, 172, flip=True)
    out.append(i)
    j = scene(7, 4, 0x06)
    sprite(j, "boss_slam", 200, 160, "boss7")
    for x, y in ((32, 80), (80, 112), (128, 88), (168, 60)):
        sprite(j, "slag0", x, y, "boss7")
        sprite(j, "shade0", x, 200, "boss7")
    aria(j, "run1", 98, 176)
    out.append(j)
    rows = [row_of(out[n:n + 3]) for n in (0, 3, 6)]
    page = Image.new("RGB", (rows[0].width, 240 * 3 + 16), (6, 48, 58))
    for n, r in enumerate(rows):
        page.paste(r, (0, 248 * n))
    save(page, "jefes2")


ALL = {"rutas": routes, "trajes": suits, "menu2": menu, "tablero": boards, "castillo": castles, "jefes2": bosses}
if __name__ == "__main__":
    for name in sys.argv[1:] or ALL:
        ALL[name]()
