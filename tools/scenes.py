"""Convierte las escenas (assets/art/scene_*.txt) y los textos (assets/story.txt) en los datos que usa src/scene.asm.

Una escena es una pantalla de 256x240, o dos apiladas si algo baja de la línea 240, hecha de imágenes puestas con `place`.
Sus `sprite` y `compose` son las figuras que mueve su rutina tick_: en el código se piden por su número, <escena>.MS_<figura>.
"""
import re

import art
from tiles import BgTable, SpriteTable, add_font, byte_lines, crop, fail, palette

TEXT_ROWS = (23, 25, 27)                    # donde va el texto de una escena si no dice otra cosa
# escenas que comparten página de gráficos (fondo, figuras): los finales, para no gastar 4 KB en cada una
SHARED = ({n: ("organ", "maestro") for n in ("page2", "page3", "page5", "page6")} | {n: ("choir", "choir") for n in ("end2", "end3")}
          | {"bridge1": ("organ", "maestro"), "end1": ("organ", "dead"), "end4": ("night", "dead"), "page1": ("night", "maestro"), "page4": ("choir", "maestro"),
             "end5": ("end5", "title"), "page7": ("page7", "title")})


def paint(path, images, places):
    """Pinta la escena punto a punto. Devuelve (filas de puntos, paleta de cada bloque de 16x16)."""
    spots = []
    for p in places:
        if p.name not in images:
            fail(f"{p.where}: no hay ninguna image {p.name}")
        x, y, times, dx, dy = (p.args + [1, 0, 0])[:5]
        spots += [(images[p.name], x + i * dx, y + i * dy, p.where) for i in range(times)]
    height = 480 if any(y + b.height > 240 for b, _, y, _ in spots) else 240
    canvas, pals = [[0] * 256 for _ in range(height)], [[None] * 16 for _ in range(height // 16)]
    for block, x, y, where in spots:
        pal = int(block.args[0][-1])
        for j, row in enumerate(block.rows):
            for i, v in enumerate(row):
                if v and 0 <= x + i < 256 and 0 <= y + j < height:
                    canvas[y + j][x + i] = v
                    cell = pals[(y + j) // 16]
                    if cell[(x + i) // 16] not in (None, pal):
                        fail(f"{where}: {block.name} mezcla las paletas bg{cell[(x + i) // 16]} y bg{pal} "
                             f"en el bloque de 16x16 de x={(x + i) // 16 * 16}, y={(y + j) // 16 * 16}")
                    cell[(x + i) // 16] = pal
    return canvas, pals


def pack(data):
    """Repeticiones: $80+n y un byte, n veces; o n y esos n bytes tal cual. Un 0 acaba."""
    out, plain, i = [], [], 0

    def flush():
        while plain:
            part = plain[:127]
            del plain[:127]
            out.extend([len(part), *part])
    while i < len(data):
        n = 1
        while n < 127 and i + n < len(data) and data[i + n] == data[i]:
            n += 1
        if n > 2:
            flush()
            out.extend([0x80 + n, data[i]])
        else:
            plain.extend(data[i:i + n])
        i += n
    flush()
    return out + [0]


def nametable(table, canvas, pals):
    """960 dibujos y 64 atributos de una pantalla de 240 líneas; lo que no lleva dibujo queda con la paleta del texto."""
    tiles = [table.add(crop(canvas, x, y, 8, 8)) for y in range(0, 240, 8) for x in range(0, 256, 8)]
    attrs = [0] * 64
    for cy in range(16):
        for cx in range(16):
            pal = pals[cy][cx] if cy < 15 else None
            attrs[cy // 2 * 8 + cx // 2] |= (3 if pal is None else pal) << (cy % 2 * 4 + cx % 2 * 2)
    return tiles + attrs


def read_story(path):
    """[(clase, argumentos, líneas)] de assets/story.txt."""
    blocks = []
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(";"):
            continue
        word, *rest = line.split()
        if word in ("scene", "level", "voice"):
            blocks.append((word, rest, []))
        elif blocks:
            if len(line) > 30:
                fail(f"{path.name}:{n}: la línea mide {len(line)} letras (máximo 30)")
            blocks[-1][2].append(line)
        else:
            fail(f"{path.name}:{n}: texto antes del primer scene, level o voice")
    return blocks


def strings(label, lines):
    """Textos como los lee draw_strings: dirección, letras, $FF... y un 0. lines = [(columna o None, fila, texto)]."""
    out = f"{label}:\n"
    for col, row, text in lines:
        at = 0x2000 + row * 32 + ((32 - len(text)) // 2 if col is None else col)
        out += f"    .byte ${at >> 8:02X}, ${at & 255:02X}\n    .text \"{text}\", $FF\n"
    return out + "    .byte 0\n"


def generate(root, rom, glyphs, sprite_palettes, banks, tr):
    """Devuelve (constantes, datos por bancos, tablas para el banco de la historia, resumen)."""
    art_dir = root / "assets" / "art"
    code = "\n".join(p.read_text(encoding="utf-8") for p in sorted((root / "src").glob("*.asm")))
    story = read_story(root / "assets" / "story.txt")
    order = [args[0] for word, args, _ in story if word == "scene"]
    drawn = {p.stem[6:] for p in art_dir.glob("scene_*.txt")}
    if set(order) != drawn or len(set(order)) != len(order):
        fail(f"las escenas de story.txt y los archivos scene_*.txt no son los mismos: {sorted(drawn ^ set(order))}")
    data, summary, bank, bg_page, figure_page = "", [], {}, {}, {}
    tables, keys = {}, {}
    for name in sorted(order, key=lambda n: banks.get(n.rstrip("0123456789"), 0)):
        bank[name] = banks.get(name.rstrip("0123456789"))
        if bank[name] is None:
            fail(f"la escena {name} no tiene banco en tools/scenes.py")
        pals, backdrop, found = art.parse(art_dir / f"scene_{name}.txt")
        spanish = {b.name[3:]: b for b in found if b.name.startswith("es_")}      # los dibujos con letras: es_x sustituye a x
        found = [spanish.get(b.name, b) if tr.path and b.kind != "place" else b for b in found if not b.name.startswith("es_")]
        for key, b in spanish.items():
            b.name = key
        images, places = {b.name: b for b in found if b.kind == "image"}, [b for b in found if b.kind == "place"]
        figures = {b.name: b for b in found if b.kind in ("sprite", "compose")}
        back, front = keys[name] = SHARED.get(name, (name, name))
        if ("bg", back) not in tables:
            tables["bg", back] = BgTable()
            add_font(tables["bg", back], glyphs)
        table, sprites = tables["bg", back], tables.setdefault(("figures", front), SpriteTable(64, 64))
        cut = {n: sprites.cut(figures, n) for n in figures}
        canvas, block_pals = paint(name, images, places)
        packed = [b for top in range(0, len(canvas), 240)
                  for b in pack(nametable(table, canvas[top:top + 240], block_pals[top // 16:top // 16 + 15]))]
        header = [len(canvas) // 480] + palette(backdrop, {"bg3": [0x0F, 0x16, 0x30]} | pals, sprite_palettes | pals)
        if f".bank {bank[name]}," not in data:
            data += f".bank {bank[name]}, $8000\n"
        data += f".scope {name}\n" + "".join(f"MS_{n} = {i}\n" for i, n in enumerate(cut)) + byte_lines("picture", header + packed)
        data += "figures:\n" + "".join(f"    .word ms_{n}\n" for n in cut) + "".join(byte_lines(f"ms_{n}", d) for n, d in cut.items()) + ".endscope\n"
        summary.append(f"escena {name}: fondo {len(table.tiles)}/256, figuras {len(sprites.cells)}/64 celdas")

    pages = {}
    for (kind, key), table in tables.items():
        if kind == "bg":
            chr_data = table.chr(f"las escenas de {key}")   # con 128 dibujos o menos, la segunda mitad no se usa y no se guarda
            pages[kind, key] = rom.add(chr_data[:2048] if len(table.tiles) <= 128 else chr_data, even=True)
        else:
            pages[kind, key] = rom.add(table.chr(f"las figuras de {key}"))
    bg_page = {n: pages["bg", back] for n, (back, _) in keys.items()}
    figure_page = {n: pages["figures", front] for n, (_, front) in keys.items()}

    text, consts = "", [f"SC_{name} = {i}" for i, name in enumerate(order)]
    rows = {"scene_bank": [bank[n] for n in order], "scene_bg": [bg_page[n] for n in order],
            "scene_foes": [figure_page[n] for n in order]}
    timing, names = [], {"scene": [], "level": [], "voice": []}
    for word, args, lines in story:
        lines = tr.lines(lines)
        if word == "scene":
            if len(lines) > len(TEXT_ROWS):
                fail(f"escena {args[0]}: {len(lines)} líneas (máximo {len(TEXT_ROWS)}): {lines}")
            col, row = (int(args[2]), int(args[3])) if len(args) > 2 else (None, None)
            places = [(col, row + 2 * i if row is not None else TEXT_ROWS[i], line) for i, line in enumerate(lines)]
            timing.append(int(args[1]) * 15)              # de 4 en 4 cuadros
            label = f"text_{args[0]}"
        elif word == "level":
            places = [(None, 8, f"{tr('LEVEL')} {int(args[0]):02}" if int(args[0]) <= 10 else f"{tr('STAGE')} {int(args[0]) - 10:02}"), (None, 10, tr(" ".join(args[1:]))), *((None, 20 + 2 * i, line) for i, line in enumerate(lines))]
            label = f"text_level{args[0]}"
        else:
            places = [(None, 3, tr(f"THE VOICE OF {args[0]} IS FREE")), (None, 5, lines[0]), *((None, 19 + 2 * i, line) for i, line in enumerate(lines[1:]))]
            label = f"text_voice{len(names[word]) + 1}"
        for col, _, line in places:
            if len(line) > 30 or col is not None and col + len(line) > 31:
                fail(f"story.txt: '{line}' no cabe en la pantalla")
        if word == "scene" and args[0] == "intro2":      # el vapor: 13 cuadros después de la tercera línea (3 por letra, 0 por espacio)
            consts.append(f"STEAM_AT = {(3 * len(''.join(lines[:2]).replace(' ', '')) + 16) // 2}")
        names[word].append(label)
        # las letras van con los dibujos de su escena, que están puestos mientras se escriben
        if word == "level":
            text += strings(label, places)
        else:
            data += f".bank {bank[args[0] if word == 'scene' else word]}, $8000\n" + strings(label, places)
    text += "".join(byte_lines(label, values) for label, values in (rows | {"scene_time": timing}).items())
    text += "scene_ptr: .word " + ", ".join(f"{n}.picture" for n in order) + "\n"
    text += "scene_ms: .word " + ", ".join(f"{n}.figures" for n in order) + "\n"
    text += "scene_tick: .word " + ", ".join(f"tick_{n}-1" if re.search(rf"^tick_{n}:", code, re.M) else "scene_still-1" for n in order) + "\n"
    for word, labels in names.items():
        text += f"{word}_text: .word " + ", ".join(labels) + "\n"
    return consts, data, text, summary
