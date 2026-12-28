#!/usr/bin/env python3
"""Lee el arte en texto de assets/art/*.txt y genera vistas previas PNG.

    python tools/art.py preview assets/art/sprites.txt build/preview_sprites.png

Formato (las líneas que empiezan con ';' son comentarios):

    palette <nombre> <c1> <c2> <c3>     colores NES en hex para los índices 1, 2 y 3
    backdrop <color>                     color del índice 0 en fondos
    sprite <nombre> <paleta>             ancho múltiplo de 8, alto múltiplo de 16
    metatile <nombre> <paleta> <colision> <char>    16x16; colision: air|solid|platform|hazard o una de KINDS
    image <nombre> <paleta>              ancho y alto múltiplos de 8
    glyph <char>                         8x8
    ...filas...
    end
    compose <nombre> <ancho> [<sprite> <dx> <dy>]...    junta varios sprites, cada uno con su paleta
    place <image> <x> <y> [<veces> <dx> <dy>]           en las escenas: pone una imagen en la pantalla, una o varias veces

Píxeles: '.' = 0 (transparente / fondo), '1' = 1, '2' = 2, '3' = 3.
"""
import sys
from pathlib import Path

NES_RGB = [int(h, 16) for h in (
    "545454 001E74 081090 300088 440064 5C0030 540400 3C1800 202A00 083A00 004000 003C00 00323C 000000 000000 000000 "
    "989698 084CC4 3032EC 5C1EE4 8814B0 A01464 982220 783C00 545A00 287200 087C00 007628 006678 000000 000000 000000 "
    "ECEEEC 4C9AEC 787CEC B062EC E454EC EC58B4 EC6A64 D48820 A0AA00 74C400 4CD020 38CC6C 38B4CC 3C3C3C 000000 000000 "
    "ECEEEC A8CCEC BCBCEC D4B2EC ECAEEC ECAED4 ECB4B0 E4C490 CCD278 B4DE78 A8E290 98E2B4 A0D6E4 A0A2A0 000000 000000"
).split()]

COLLISIONS = ("air", "solid", "platform", "hazard")
# Bloques que además hacen algo, y la colisión que tienen. El motor los conoce por su puesto en la lista, desde 1 (K_ICE...).
KINDS = {"ice": "solid", "belt_right": "solid", "belt_left": "solid", "hot": "solid", "melt": "solid", "grate": "solid",
         "conductor": "solid", "fan": "solid", "gust_right": "air", "gust_left": "air", "gust_level": "air", "gust_up": "air",
         "blow_right": "air", "blow_left": "air", "water": "air", "live": "air", "stream_right": "air", "stream_left": "air",
         "lava": "air", "flame": "air"}


def collision(block):
    """La colisión de un metatile: air, solid, platform o hazard."""
    return KINDS.get(block.args[1], block.args[1])


def rgb(color):
    v = NES_RGB[color]
    return (v >> 16, (v >> 8) & 255, v & 255)


class Block:
    def __init__(self, kind, name, args, where):
        self.kind, self.name, self.args, self.where = kind, name, args, where
        self.rows = []

    @property
    def width(self):
        return len(self.rows[0])

    @property
    def height(self):
        return len(self.rows)


def parse(path):
    """Devuelve (paletas, backdrop, bloques). Falla con archivo:línea si el formato está mal."""
    palettes, backdrop, blocks, cur = {}, 0x0F, [], None
    for n, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line, where = raw.strip(), f"{path}:{n}"
        if not line or line.startswith(";"):
            continue
        if cur is not None:
            if line == "end":
                _check(cur)
                blocks.append(cur)
                cur = None
                continue
            try:
                row = [".123".index(c) for c in line]
            except ValueError:
                raise SystemExit(f"{where}: carácter de píxel inválido en '{line}' (usa . 1 2 3)")
            if cur.rows and len(row) != cur.width:
                raise SystemExit(f"{where}: {cur.name}: fila de {len(row)} píxeles, se esperaban {cur.width}")
            cur.rows.append(row)
            continue
        word, *rest = line.split()
        if word == "palette":
            palettes[rest[0]] = [int(c, 16) for c in rest[1:4]]
        elif word == "backdrop":
            backdrop = int(rest[0], 16)
        elif word == "compose":
            if len(rest) < 5 or len(rest) % 3 != 2:
                raise SystemExit(f"{where}: compose lleva nombre, ancho y grupos de sprite, dx y dy")
            blocks.append(Block(word, rest[0], rest[1:], where))
        elif word == "place":
            if len(rest) not in (3, 6):
                raise SystemExit(f"{where}: place lleva imagen, x, y y, si se repite, veces, dx y dy")
            blocks.append(Block(word, rest[0], [int(v) for v in rest[1:]], where))
        elif word in ("sprite", "metatile", "image", "glyph"):
            cur = Block(word, rest[0], rest[1:], where)
        else:
            raise SystemExit(f"{where}: no entiendo '{line}'")
    if cur is not None:
        raise SystemExit(f"{cur.where}: al bloque {cur.name} le falta 'end'")
    return palettes, backdrop, blocks


def _check(b):
    if not b.rows:
        raise SystemExit(f"{b.where}: bloque vacío {b.name}")
    w, h = b.width, b.height
    ok = {"sprite": w % 8 == 0 and h % 16 == 0, "metatile": (w, h) == (16, 16),
          "image": w % 8 == 0 and h % 8 == 0, "glyph": (w, h) == (8, 8)}[b.kind]
    if not ok:
        raise SystemExit(f"{b.where}: {b.kind} {b.name} mide {w}x{h}, tamaño no permitido")
    if b.kind == "metatile" and collision(b) not in COLLISIONS:
        raise SystemExit(f"{b.where}: colisión desconocida '{b.args[1]}'")


def preview(src, out, scale=5):
    from PIL import Image, ImageDraw

    palettes, backdrop, blocks = parse(src)
    blocks = [b for b in blocks if b.rows]
    cell_w = max(max(b.width for b in blocks) * scale + 12, 90)
    sheet_w = max(1000, cell_w)
    x, y, row_h, placed = 6, 6, 0, []
    for b in blocks:
        w, h = max(b.width * scale, 90), b.height * scale + 14
        if x + w > sheet_w - 6:
            x, y, row_h = 6, y + row_h + 8, 0
        placed.append((b, x, y))
        x, row_h = x + w + 10, max(row_h, h)
    sheet = Image.new("RGB", (sheet_w, y + row_h + 6), (40, 40, 48))
    draw = ImageDraw.Draw(sheet)
    for b, bx, by in placed:
        pal_name = b.args[0] if b.args else None
        pal = palettes.get(pal_name, [0x00, 0x10, 0x30])
        # Los sprites se dibujan sobre el cielo del nivel para juzgar el contraste.
        zero = rgb(backdrop) if b.kind != "sprite" else rgb(0x21)
        colors = [zero] + [rgb(c) for c in pal]
        img = Image.new("RGB", (b.width, b.height))
        img.putdata([colors[p] for row in b.rows for p in row])
        sheet.paste(img.resize((b.width * scale, b.height * scale), Image.NEAREST), (bx, by + 12))
        draw.text((bx, by), b.name, fill=(255, 255, 255))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"{out}: {len(blocks)} bloques")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "preview":
        raise SystemExit(__doc__)
    preview(sys.argv[2], sys.argv[3])
