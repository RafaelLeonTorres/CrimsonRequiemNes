"""Piezas comunes de los conversores: dibujos de 8x8 y de 8x16, páginas de gráficos, letras y paletas."""

CHR_SIZE = 0x40000


def fail(msg):
    raise SystemExit("assets: " + msg)


def chr_tile(pixels):
    """pixels: 8 filas de 8 índices -> 16 bytes en el formato 2bpp de la PPU."""
    planes = bytearray(16)
    for y, row in enumerate(pixels):
        for x, p in enumerate(row):
            planes[y] |= (p & 1) << (7 - x)
            planes[y + 8] |= (p >> 1) << (7 - x)
    return bytes(planes)


def crop(rows, x, y, w, h):
    return tuple(tuple(rows[y + j][x:x + w]) for j in range(h))


class BgTable:
    def __init__(self):
        self.tiles, self.index = [bytes(16)], {bytes(16): 0}

    def add(self, pixels, unique=False):
        data = chr_tile(pixels)
        if unique or data not in self.index:
            self.tiles.append(data)
            self.index.setdefault(data, len(self.tiles) - 1)
            return len(self.tiles) - 1
        return self.index[data]

    def chr(self, name):
        if len(self.tiles) > 256:
            fail(f"el fondo {name} necesita {len(self.tiles)} dibujos de 8x8 (máximo 256)")
        return b"".join(self.tiles).ljust(4096, b"\0")


def mirror(cell):
    return tuple(tuple(reversed(row)) for row in cell)


def cells(block):
    """(x, y, celda) de cada trozo de 8x16 que tenga algo dibujado."""
    for y in range(0, block.height, 16):
        for x in range(0, block.width, 8):
            cell = crop(block.rows, x, y, 8, 16)
            if any(any(row) for row in cell):
                yield x, y, cell


class SpriteTable:
    """Celdas de 8x16 que ocupan un hueco fijo de $1000-$1FFF. La celda k es el tile 2k+1 de la OAM."""

    def __init__(self, first, size):
        self.first, self.size, self.cells, self.index = first, size, [], {}

    def add(self, cell):
        """Devuelve (tile OAM, bit de espejo horizontal)."""
        flip = 0
        if cell not in self.index and mirror(cell) in self.index:
            cell, flip = mirror(cell), 0x40
        if cell not in self.index:
            self.index[cell] = len(self.cells)
            self.cells.append(cell)
        return 2 * (self.first + self.index[cell]) + 1, flip

    def cut(self, sprites, name):
        """Metasprite: ancho, luego (dx, dy, tile, atributo)... y $80."""
        b = sprites[name]
        if b.kind == "compose":
            width = int(b.args[0])
            parts = [(sprites[b.args[i]], int(b.args[i + 1]), int(b.args[i + 2])) for i in range(1, len(b.args), 3)]
        else:
            width, parts = b.width, [(b, 0, 0)]
        data = [width]
        for piece, dx, dy in parts:
            pal = int(piece.args[0][-1])
            for x, y, cell in cells(piece):
                tile, flip = self.add(cell)
                data += [dx + x, dy + y, tile, pal | flip]
        return data + [0x80]

    def chr(self, name):
        if len(self.cells) > self.size:
            fail(f"{name}: {len(self.cells)} dibujos de 8x16 (máximo {self.size})")
        return b"".join(chr_tile(c[:8]) + chr_tile(c[8:]) for c in self.cells).ljust(self.size * 32, b"\0")


class ChrRom:
    """Páginas de 1 KB, que es lo que cambia el MMC3."""

    def __init__(self):
        self.data = bytearray()

    def add(self, data, even=False):
        """Devuelve el número de la primera página. Los fondos (4 KB, o 2 si even) empiezan en página par."""
        if (even or len(data) >= 4096) and len(self.data) % 2048:
            self.data += bytes(1024)
        page = len(self.data) // 1024
        self.data += data
        if len(self.data) > CHR_SIZE:
            fail("no quedan gráficos libres en el cartucho")
        return page


EXTRA = "ÁÉÍÓÚÑ¿¡,"            # las letras que solo usa la versión en español


def read_font(path):
    """Las letras, con su sombra: {carácter: 8 filas de 8 índices}."""
    glyphs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith(";"):
            continue
        ch, *rows = line.split()
        px = [[0] * 8 for _ in range(8)]
        for y, value in enumerate(int(r, 16) for r in rows):
            for x in range(5):
                if value & (16 >> x):
                    px[y][x + 1] = 3
        for y in range(7, 0, -1):          # sombra
            for x in range(7, 0, -1):
                if px[y][x] == 0 and px[y - 1][x - 1] == 3:
                    px[y][x] = 1
        glyphs[ch] = px
    return glyphs


def add_font(table, glyphs, background=0):
    charmap = {" ": 0}
    for ch, px in glyphs.items():
        charmap[ch] = table.add([[p or background for p in row] for row in px], unique=True)
    return charmap


def byte_lines(label, data):
    out = f"{label}:\n" if label else ""
    return out + "".join("    .byte " + ",".join(f"${b & 255:02X}" for b in data[i:i + 16]) + "\n"
                         for i in range(0, len(data), 16))


def palette(backdrop, bg, sprites):
    out = []
    for group, prefix in ((bg, "bg"), (sprites, "sp")):
        for i in range(4):
            out += [backdrop] + group.get(f"{prefix}{i}", [0x00, 0x10, 0x30])
    return out
