"""El tablero de jefes y el mapa del nivel oculto: convierte assets/art/board.txt y map.txt en los datos de src/board.asm."""
import art
import scenes
from tiles import EXTRA, BgTable, SpriteTable, add_font, byte_lines, crop, fail, palette

STAGE_NAMES = ["I  KYRIE", "II  DIES IRAE", "III  LACRIMOSA", "IV  LUX AETERNA"]
STEPS = 24                    # pasos de Aria entre dos etapas
MARK_STATES = ("hecha", "toca", "cerrada")


def tiles_of(table, rows, w, h):
    return [table.add(crop(rows, x * 8, y * 8, 8, 8)) for y in range(h) for x in range(w)]


def beaten(rows):
    """La cara vencida: apagada (contorno y cielo en negro) y con un aspa roja."""
    out = [[(0, 0, 1, 2)[v] for v in row] for row in rows]
    for i in range(2, 30):
        for dx in (0, 1):
            out[i][min(i + dx, 31)] = out[i][max(31 - i - dx, 0)] = 3
    return out


def centered(text, width=22):
    if len(text) > width:
        fail(f"tablero: '{text}' mide {len(text)} letras (máximo {width})")
    return text.center(width)


def board_texts(level_names, tr):
    """Los textos del tablero: nombres, el de las nueve calladas, la cuenta y el título."""
    names = [tr(n[4:] if i < 9 and n.startswith("THE ") else n) for i, n in enumerate(level_names[:10])]
    return names, tr("ALL NINE ARE SILENT"), tr("TANKS 0  SUITS 1"), tr("SELECT A VOICE")


def board_font(glyphs, texts):
    """El tablero no tiene ni un dibujo libre: cada letra especial ocupa el sitio de una que aquí no se usa.
    Devuelve su fuente y la tabla de str.translate con la que se escriben sus textos."""
    base = {c: g for c, g in glyphs.items() if c not in EXTRA}
    used = set("".join(texts)) | set("0123456789")
    extras = [c for c in glyphs if c in EXTRA and c in used]
    spare = [c for c in base if c not in used]
    if len(extras) > len(spare):
        fail(f"tablero: no caben las letras {extras}")
    return base | {slot: glyphs[c] for c, slot in zip(extras, spare)}, str.maketrans(dict(zip(extras, spare)))


def board_data(root, rom, glyphs, level_names, tr):
    pals, _, blocks = art.parse(root / "assets" / "art" / "board.txt")
    img = {b.name: b for b in blocks}
    names, silent, counts, title = board_texts(level_names, tr)
    font, swap = board_font(glyphs, [*names, silent, counts, title])
    table = BgTable()
    add_font(table, font)
    faces = [img[f"face{n}"].rows for n in range(1, 10)]
    mark = img["marco"].rows
    cold = [[2 if v else 0 for v in row] for row in mark]
    data = byte_lines("board_sillar", tiles_of(table, img["sillar"].rows, 4, 4))
    ring = tiles_of(table, mark, 6, 6)
    grey = tiles_of(table, cold, 6, 6)
    data += byte_lines("board_ring_red", ring) + byte_lines("board_ring_grey", grey)
    # el marco grande del décimo: 10 x 10 dibujos, con las esquinas y los lados del marco gris
    big = [grey[(0 if r == 0 else 5 if r == 9 else 1) * 6 + (0 if c == 0 else 5 if c == 9 else 1)] if r in (0, 9) or c in (0, 9) else 0
           for r in range(10) for c in range(10)]
    data += byte_lines("board_veil", tiles_of(table, img["velo"].rows, 4, 4))
    data += byte_lines("board_done", [t for f in faces for t in tiles_of(table, beaten(f), 4, 4)])
    for r, row in enumerate(crop(img["decimo"].rows, 0, 0, 64, 64)[y:y + 8] for y in range(0, 64, 8)):
        big[(r + 1) * 10 + 1:(r + 1) * 10 + 9] = tiles_of(table, row, 8, 1)
    data += byte_lines("board_big", big)
    # Los 256 dibujos no dan para las nueve caras encendidas. Solo se ve una: la primera mitad es común y hay una segunda por cara
    lit, halves = [], []
    for face in faces:
        own = BgTable()
        own.tiles, own.index = table.tiles[:], dict(table.index)
        lit += tiles_of(own, face, 4, 4)
        halves.append(own.chr("del tablero"))
    if len({h[:2048] for h in halves}) != 1:
        fail("la primera mitad del tablero cambia con la cara")
    page = rom.add(halves[0][:2048] + b"".join(h[2048:] for h in halves))
    data += byte_lines("board_faces", lit)
    face_pals = [pals[img[f"face{n}"].args[0]] for n in range(1, 10)]
    data += byte_lines("board_face_pals", [c for p in face_pals for c in p])
    sprite_pals = {k: v for k, v in pals.items() if k.startswith("sp")}
    data += byte_lines("pal_board", palette(0x0F, pals, sprite_pals))

    data += "board_names:\n" + "".join(f'    .text "{centered(n).translate(swap)}"\n' for n in names)
    data += f'board_silent:\n    .text "{centered(silent).translate(swap)}"\n'
    counts = centered(counts)
    data += f'board_counts:\n    .text "{counts}"\n'
    data += scenes.strings("board_title", [(None, 1, title.translate(swap))])

    sprites = SpriteTable(64, 64)
    cursor = {n: sprites.add(crop(img[n].rows, 0, 0, 8, 16))[0] for n in ("esquina", "esquina_baja")}
    spr = rom.add(sprites.chr("board.txt, cursor"))
    consts = [f"COUNT_TANKS = {counts.index('0')}", f"COUNT_SUITS = {counts.index('1')}", f"CHR_BOARD = {page}", f"CHR_BOARD_SPR = {spr}", f"CURSOR_TOP = {cursor['esquina']}", f"CURSOR_LOW = {cursor['esquina_baja']}"]
    return consts, data, f"tablero: fondo {len(table.tiles)}/256 más la cara encendida"


def staff(a, b):
    """Los puntos del pentagrama entre dos centros: {(x, y): t de 1 a STEPS}. Las cinco líneas, apartadas 2 px."""
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0))
    out = {}
    for i in range(n + 1):
        x, y = x0 + round((x1 - x0) * i / n), y0 + round((y1 - y0) * i / n)
        for d in range(-4, 5, 2):
            point = (x, y + d) if abs(x1 - x0) >= abs(y1 - y0) else (x + d, y)
            out[point] = max(1, -(-i * STEPS // n))
    return out


def map_data(root, rom, glyphs, tr):
    pals, _, blocks = art.parse(root / "assets" / "art" / "map.txt")
    images = {b.name: b for b in blocks if b.kind == "image"}
    places = [b for b in blocks if b.kind == "place"]
    marks = [tuple(p.args[:2]) for p in places if p.name.startswith("cerrada")]
    if len(marks) != 4 or any(v % 16 for m in marks for v in m):
        fail("map.txt: hacen falta cuatro place cerradaN en múltiplos de 16")
    marked = {(x // 16, y // 16) for x, y in marks}
    centres = [(x + 8, y + 8) for x, y in marks]
    # las estrellas solo caben donde no hay otra cosa
    solid = [p for p in places if p.name not in ("estrella", "lucero") and not p.name.startswith("cerrada")]
    canvas, block_pals = scenes.paint("map", images, solid)
    taken = {(x // 16, y // 16) for y in range(240) for x in range(256) if canvas[y][x]}
    paths = [staff(a, b) for a, b in zip(centres, centres[1:])]
    on_path = {(x // 16, y // 16) for p in paths for x, y in p} - marked
    for p in places:
        x, y = p.args[:2]
        if p.name in ("estrella", "lucero") and (x // 16, y // 16) not in taken | on_path | marked and y >= 32 and y < 208:
            for j, row in enumerate(images[p.name].rows):
                for i, v in enumerate(row):
                    if v:
                        canvas[y + j][x + i], block_pals[y // 16][x // 16] = v, 3
    for bx, by in on_path:                 # bajo el pentagrama, el castillo se queda en silueta
        for y in range(by * 16, by * 16 + 16):
            for x in range(bx * 16, bx * 16 + 16):
                canvas[y][x] = 1 if canvas[y][x] and block_pals[by][bx] == 1 else 0
        block_pals[by][bx] = 0
    for bx, by in marked:
        for y in range(by * 16, by * 16 + 16):
            canvas[y][bx * 16:bx * 16 + 16] = [0] * 16
        block_pals[by][bx] = 3
    for k, path in enumerate(paths):
        for (x, y) in path:
            if (x // 16, y // 16) not in marked:
                canvas[y][x] = 2

    table = BgTable()
    add_font(table, {ch: [[3 if v == 3 else 0 for v in row] for row in px] for ch, px in glyphs.items()})
    charmap = {ch: i for i, ch in enumerate(glyphs, 1)}
    nt = scenes.nametable(table, canvas, block_pals)

    def write(text, row):
        col = (32 - len(text)) // 2
        for i, ch in enumerate(text):
            nt[row * 32 + col + i] = charmap.get(ch, 0)
    write(tr("THE UNFINISHED SCORE"), 1)
    # los dibujos del pentagrama encendido, en el orden en que se encienden
    lit, done = [], [row[:] for row in canvas]
    for k, path in enumerate(paths):
        cells = {}
        for (x, y), t in path.items():
            if (x // 16, y // 16) not in marked:
                done[y][x] = 3
                cells[x // 8, y // 8] = min(t, cells.get((x // 8, y // 8), STEPS))
        for (cx, cy), t in sorted(cells.items(), key=lambda c: (c[1], c[0])):
            at = 0x2000 + cy * 32 + cx
            lit.append((k * STEPS + t, at >> 8, at & 255, table.add(crop(done, cx * 8, cy * 8, 8, 8))))
    lit.sort(key=lambda e: e[0])
    data = byte_lines("map_nametable", nt)
    data += "".join(byte_lines(name, [e[i] for e in lit]) for i, name in enumerate(("map_lit_t", "map_lit_hi", "map_lit_lo", "map_lit_tile")))
    # las etapas: por estado (hecha, la que toca, cerrada) y número, sus cuatro dibujos
    data += byte_lines("map_marks", [t for s in MARK_STATES for n in range(1, 5) for t in [table.add(crop(images[f"{s}{n}"].rows, x, y, 8, 8)) for y in (0, 8) for x in (0, 8)]])
    spots = [0x2000 + y // 8 * 32 + x // 8 for x, y in marks]
    data += byte_lines("map_mark_hi", [a >> 8 for a in spots]) + byte_lines("map_mark_lo", [a & 255 for a in spots])
    data += byte_lines("map_mark_attr", [(y // 32) * 8 + x // 32 for x, y in marks])
    data += byte_lines("map_mark_mask", [1 << (((y // 16) % 2 * 2 + (x // 16) % 2) * 2) for x, y in marks])      # el bit bajo de su paleta
    # Aria (24 x 32) de pie sobre cada aro, y los pasos de uno a otro
    stand = [(x - 12, y - 40) for x, y in centres]
    way = [(a[0] + (b[0] - a[0]) * i // STEPS, a[1] + (b[1] - a[1]) * i // STEPS) for a, b in zip(stand, stand[1:]) for i in range(STEPS)] + [stand[-1]]
    data += byte_lines("map_way_x", [x for x, _ in way]) + byte_lines("map_way_y", [y for _, y in way])
    data += "map_names:\n" + "".join(f'    .text "{centered(tr(n))}"\n' for n in STAGE_NAMES)
    data += byte_lines("pal_map", palette(0x0F, pals, {"sp0": [0x0F, 0x16, 0x37]}))
    page = rom.add(table.chr("del mapa"))
    consts = [f"CHR_MAP = {page}", f"MAP_STEPS = {STEPS}", f"MAP_LIT = {len(lit)}"]
    return consts, data, f"mapa: fondo {len(table.tiles)}/256, {len(lit)} dibujos de pentagrama"


def generate(root, rom, glyphs, level_names, tr):
    """Devuelve (constantes, datos del banco del tablero, resumen)."""
    c1, d1, s1 = board_data(root, rom, glyphs, level_names, tr)
    c2, d2, s2 = map_data(root, rom, glyphs, tr)
    return c1 + c2, d1 + d2, [s1, s2]
