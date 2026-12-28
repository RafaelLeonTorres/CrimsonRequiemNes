#!/usr/bin/env python3
"""Convierte assets/ en CHR-ROM y en los .asm de build/gen/."""
import art
import audio

COMMON = ["aria_idle0", "aria_idle1", "aria_walk0", "aria_walk1", "aria_walk2", "aria_walk3",
          "aria_run0", "aria_run1", "aria_run2", "aria_run3", "aria_jump", "aria_fall",
          "aria_shoot", "aria_shoot_air", "aria_charge", "aria_hurt", "aria_dead0", "aria_dead1", "aria_crouch", "aria_slide",
          "aria_walk_shoot0", "aria_walk_shoot1", "aria_walk_shoot2", "aria_walk_shoot3", "aria_run_shoot0", "aria_run_shoot1", "aria_run_shoot2", "aria_run_shoot3",
          "shot", "charged0", "charged1", "orb", "wave0", "wave1", "spark0", "spark1", "boom0", "boom1", "dust0", "dust1",
          "crystal0", "crystal1", "health", "surge", "oneup"]
LEVEL_ONLY = ["walker0", "walker1", "drone0", "drone1", "turret0", "turret1", "beacon_off", "beacon_on"]
# metasprites armados con varios dibujos: nombre -> (ancho, [(dibujo, dx)])
COMPOSED = {
    "guard0": (24, [("guard_shield", 0), ("guard_body0", 8)]),
    "guard1": (24, [("guard_shield", 0), ("guard_body1", 8)]),
    "guard_bare0": (24, [("guard_body0", 8)]),
    "guard_bare1": (24, [("guard_body1", 8)]),
}
BOSS_ONLY = ["boss_idle", "boss_shoot", "boss_slam", "boss_charge"]
HUD_TILES = ["hud_black", "hud_line", "hud_hp_full", "hud_hp_half", "hud_hp_empty",
             "hud_boss_full", "hud_boss_half", "hud_surge", "hud_head", "hud_crystal"]
# carácter del nivel -> (OBJ_*, parámetro: vida del enemigo)
OBJECTS = {"W": (1, 2), "D": (2, 2), "T": (3, 4), "E": (4, 3), "C": (5, 0), "H": (6, 0), "U": (7, 0),
           "L": (8, 0), "K": (9, 0)}
ROWS, PLAYER_H = 13, 28
WORLDS = (("tiles.txt", "level1.txt"), ("tiles2.txt", "level2.txt"))
# la arena del jefe se dibuja con el banco 2 en los dos mundos: sus tiles van primero para que coincidan
SHARED = ("sky", "lamp", "core_floor", "core_wall")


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
            fail(f"la tabla de fondo {name} necesita {len(self.tiles)} tiles (máximo 256)")
        return b"".join(self.tiles).ljust(4096, b"\0")


class SpriteTable:
    """Celdas de 8x16. La celda k ocupa los tiles 2k y 2k+1 de $1000; en OAM es 2k+1."""

    def __init__(self, other=None):
        self.cells = list(other.cells) if other else [((0,) * 8,) * 16]
        self.index = dict(other.index) if other else {self.cells[0]: 0}

    def add(self, cell):
        """Devuelve (tile OAM, bit de espejo horizontal)."""
        if cell in self.index:
            return 2 * self.index[cell] + 1, 0
        mirrored = tuple(tuple(reversed(row)) for row in cell)
        if mirrored in self.index:
            return 2 * self.index[mirrored] + 1, 0x40
        self.index[cell] = len(self.cells)
        self.cells.append(cell)
        return 2 * self.index[cell] + 1, 0

    def chr(self, name):
        if len(self.cells) > 128:
            fail(f"la tabla de sprites {name} necesita {len(self.cells)} celdas de 8x16 (máximo 128)")
        return b"".join(chr_tile(c[:8]) + chr_tile(c[8:]) for c in self.cells).ljust(4096, b"\0")


def read_font(path):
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


def title_screen(images, charmap, table):
    """Nametable de 960 tiles + 64 atributos."""
    nt = [[0] * 32 for _ in range(30)]
    pals = [[None] * 32 for _ in range(30)]

    def place(block, col, row):
        pal = int(block.args[0][-1])
        for ty in range(block.height // 8):
            for tx in range(block.width // 8):
                tile = table.add(crop(block.rows, tx * 8, ty * 8, 8, 8))
                nt[row + ty][col + tx] = tile
                if tile:
                    pals[row + ty][col + tx] = pal

    def text(string, row):
        col = (32 - len(string)) // 2
        for i, ch in enumerate(string):
            nt[row][col + i] = charmap[ch]
            if ch != " ":
                pals[row][col + i] = 3

    for name in ("logo", "title_scene"):
        if name not in images:
            fail(f"falta image {name} en title.txt")
    place(images["logo"], (32 - images["logo"].width // 8) // 2, 3)
    place(images["title_scene"], 0, 14)
    text("THE AUTOMATON FOREST", 12)
    text("PRESS START", 24)        # la fila 24, columna 10, parpadea desde el código
    text("AN ORIGINAL ADVENTURE", 27)
    attrs = [0] * 64
    for cy in range(15):
        for cx in range(16):
            used = {pals[y][x] for y in (2 * cy, 2 * cy + 1) for x in (2 * cx, 2 * cx + 1)} - {None}
            if len(used) > 1:
                fail(f"título: el bloque de 16x16 en ({cx},{cy}) mezcla las paletas {used}")
            if used:
                attrs[(cy // 2) * 8 + cx // 2] |= used.pop() << ((cy % 2) * 4 + (cx % 2) * 2)
    return [t for row in nt for t in row] + attrs


def read_level(path, metatiles):
    chunks, cur = [], None
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith(";"):
            continue
        if line == "chunk":
            cur = []
        elif line == "end":
            if len(cur) != ROWS:
                fail(f"{path.name}:{n}: el tramo tiene {len(cur)} filas, no {ROWS}")
            chunks.append(cur)
        else:
            if len(line) != 16:
                fail(f"{path.name}:{n}: la fila mide {len(line)}, no 16: {line}")
            cur.append(line)
    rows = ["".join(c[r] for c in chunks) for r in range(ROWS)]
    width = len(rows[0])
    if not 32 <= width <= 240:
        fail(f"el nivel mide {width} columnas (32..240)")
    by_char = {m.args[2]: i for i, m in enumerate(metatiles)}
    grid = [[0] * 256 for _ in range(ROWS)]
    objects = []
    for c in range(width):
        for r in range(ROWS):
            ch = rows[r][c]
            if ch in OBJECTS or ch == "P":
                left = grid[r][c - 1] if c else 0
                grid[r][c] = left if metatiles[left].args[1] == "air" else 0
                objects.append((c, r, ch))
            elif ch in by_char:
                grid[r][c] = by_char[ch]
            else:
                fail(f"nivel: carácter desconocido '{ch}' en columna {c}, fila {r}")
    starts, spawns = [], []
    for c, r, ch in objects:
        if ch in "PKWTE":
            below = metatiles[grid[r + 1][c]].args[1]
            if below not in ("solid", "platform"):
                fail(f"nivel: '{ch}' en columna {c}, fila {r} no tiene suelo debajo")
        if ch == "P":
            starts.insert(0, (c, r))
            continue
        kind, param = OBJECTS[ch]
        if ch == "K":
            param = len([1 for s in spawns if s[2] == kind]) + 1
            starts.append((c, r))
        spawns.append((c, r, kind, param))
    if [o[2] for o in objects].count("P") != 1:
        fail(f"{path.name}: necesita exactamente una P")
    if len(starts) != 4:
        fail(f"{path.name}: necesita 3 checkpoints, tiene {len(starts) - 1}")
    return width, grid, spawns, starts


def generate(root, out):
    """Escribe build/gen/*.asm y devuelve (charmap, CHR-ROM de 32 KB, resumen)."""
    out.mkdir(parents=True, exist_ok=True)
    art_dir = root / "assets" / "art"
    spr_pals, _, spr_blocks = art.parse(art_dir / "sprites.txt")
    terrain = [art.parse(art_dir / tiles) for tiles, _ in WORLDS]
    title_pals, title_backdrop, title_blocks = art.parse(art_dir / "title.txt")
    hud_pals, _, hud_blocks = art.parse(art_dir / "hud.txt")
    glyphs = read_font(art_dir / "font.txt")

    # --- fondo: título (banco 0), primer mundo y arena (bancos 1 y 2), segundo mundo (banco 3)
    title_bg = BgTable()
    charmap = add_font(title_bg, glyphs)
    hud = {b.name: b for b in hud_blocks}
    first = {b.name: b for b in terrain[0][2] if b.kind == "metatile"}
    shared = [first[name] for name in SHARED]
    mt = {k: [] for k in ("tl", "tr", "bl", "br", "pal", "coll")}
    corners = (("tl", 0, 0), ("tr", 8, 0), ("bl", 0, 8), ("br", 8, 8))
    level_bgs, metatiles, bases = [], [], []
    for _, _, blocks in terrain:
        table = BgTable()
        assert add_font(table, glyphs) == charmap
        hud_font_ofs = add_font(table, glyphs, background=1)["A"] - charmap["A"]
        hud_ids = {name: table.add(hud[name].rows) for name in HUD_TILES}
        world = shared + [b for b in blocks if b.kind == "metatile" and b.name not in SHARED]
        bases.append(len(mt["tl"]))
        for m in world:
            for key, x, y in corners:
                mt[key].append(table.add(crop(m.rows, x, y, 8, 8)))
            mt["pal"].append(int(m.args[0][-1]))
            mt["coll"].append(art.COLLISIONS.index(m.args[1]))
        level_bgs.append(table)
        metatiles.append(world)
    if len(mt["tl"]) > 256:
        fail(f"demasiados metatiles: {len(mt['tl'])} (máximo 256)")

    # --- sprites
    sprites = {b.name: b for b in spr_blocks if b.kind == "sprite"}
    pieces = [piece for _, parts in COMPOSED.values() for piece, _ in parts]
    missing = [n for n in COMMON + LEVEL_ONLY + BOSS_ONLY + pieces if n not in sprites]
    if missing:
        fail("faltan sprites: " + ", ".join(missing))
    common = SpriteTable()
    split_cell = tuple((1,) * 8 if y == 7 else (0,) * 8 for y in range(16))
    split_tile, _ = common.add(split_cell)
    metasprites = {}

    def cut(table, name):
        width, parts = COMPOSED.get(name) or (sprites[name].width, [(name, 0)])
        data = [width]
        for piece, dx in parts:
            b = sprites[piece]
            pal = int(b.args[0][-1])
            for y in range(0, b.height, 16):
                for x in range(0, b.width, 8):
                    cell = crop(b.rows, x, y, 8, 16)
                    if any(any(row) for row in cell):
                        tile, flip = table.add(cell)
                        data += [dx + x, y, tile, pal | flip]
        metasprites[name] = data + [0x80]

    for name in COMMON:
        cut(common, name)
    level_spr, boss_spr = SpriteTable(common), SpriteTable(common)
    for name in LEVEL_ONLY + list(COMPOSED):
        cut(level_spr, name)
    for name in BOSS_ONLY:
        cut(boss_spr, name)

    # --- pantallas, paletas y niveles
    images = {b.name: b for b in title_blocks if b.kind == "image"}
    nametable = title_screen(images, charmap, title_bg)
    levels = [read_level(root / "assets" / name, m) for (_, name), m in zip(WORLDS, metatiles)]
    width = levels[0][0]
    if any(lv[0] != width for lv in levels):
        fail("los niveles deben medir lo mismo")
    spawns = [s for lv in levels for s in lv[2]]
    if len(spawns) > 128:
        fail(f"demasiados objetos: {len(spawns)} entre todos los niveles (máximo 128)")

    bank0 = title_bg.chr("de título") + common.chr("común")
    bgs = [t.chr(f"del mundo {i}") for i, t in enumerate(level_bgs, 1)]
    chr_rom = bank0 + bgs[0] + level_spr.chr("de nivel") + bgs[0] + boss_spr.chr("del jefe") \
        + bgs[1] + level_spr.chr("de nivel")

    music_consts, music_data = audio.generate()
    consts = [f"LEVEL_WIDTH = {width}", f"LEVEL_PX = {width * 16}", f"MAX_CAM = {(width - 16) * 16}",
              f"SPAWN_COUNT = {len(spawns)}", f"SPR_SPLIT = {split_tile}", f"HUD_FONT_OFS = {hud_font_ofs}",
              f"CHAR_0 = {charmap['0']}", f"CHAR_X = {charmap['x']}"]
    consts += [f"{n.upper()} = {i}" for n, i in hud_ids.items()]
    (out / "constants.asm").write_text("\n".join(consts) + "\n" + music_consts, encoding="utf-8")

    data = byte_lines("pal_title", palette(title_backdrop, title_pals, spr_pals))
    data += byte_lines("pal_text", palette(0x0F, title_pals, spr_pals))
    for i, (pals, backdrop, _) in enumerate(terrain, 1):
        data += byte_lines(f"pal_level{i}", palette(backdrop, pals, spr_pals))
    data += byte_lines("title_nametable", nametable)
    for name, values in metasprites.items():
        data += byte_lines(f"ms_{name}", values)
    for key, values in mt.items():
        data += byte_lines(f"mt_{key}", values)
    starts = [s for lv in levels for s in lv[3]]      # 4 por mundo: la P y sus 3 balizas
    cp_x = [c * 16 + 3 for c, _ in starts]
    data += byte_lines("cp_x_lo", [x & 255 for x in cp_x]) + byte_lines("cp_x_hi", [x >> 8 for x in cp_x])
    data += byte_lines("cp_y", [(r + 1) * 16 - PLAYER_H for _, r in starts])
    (out / "data.asm").write_text(data, encoding="utf-8")
    (out / "audio_data.asm").write_text(music_data, encoding="utf-8")

    level = "".join(byte_lines(label, [s[i] for s in spawns])
                    for i, label in enumerate(("spawn_col", "spawn_row", "spawn_type", "spawn_param")))
    counts = [len(lv[2]) for lv in levels]
    level += byte_lines("world_spawn", [sum(counts[:i]) for i in range(len(counts) + 1)])
    # cada columna distinta se guarda una vez; el mapa de cada nivel son punteros a ellas
    pool, maps = {}, ""
    for i, (lv, base) in enumerate(zip(levels, bases), 1):
        cols = [tuple(base + lv[1][r][c] for r in range(ROWS)) for c in range(width)]
        ids = [pool.setdefault(col, len(pool)) for col in cols]
        for half, op in (("lo", "<"), ("hi", ">")):
            maps += f"map{i}_{half}:\n" + "".join(
                "    .byte " + ",".join(f"{op}(col_pool+{n * ROWS})" for n in ids[k:k + 8]) + "\n"
                for k in range(0, width, 8))
    level += byte_lines("col_pool", [t for col in pool for t in col]) + maps + "data_end:\n"
    (out / "level_data.asm").write_text(level, encoding="utf-8")

    summary = (f"fondo título {len(title_bg.tiles)}/256, mundos {'/256, '.join(str(len(t.tiles)) for t in level_bgs)}/256, "
               f"sprites común {len(common.cells)}/128, nivel {len(level_spr.cells)}/128, jefe {len(boss_spr.cells)}/128\n"
               f"{len(levels)} niveles de {width} columnas ({len(pool)} distintas), {len(spawns)}/128 objetos")
    return charmap, chr_rom, summary
