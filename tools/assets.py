#!/usr/bin/env python3
"""Convierte assets/ en CHR-ROM y en los .asm de build/gen/."""
import re

import art
import audio
import hub
import scenes
from tiles import CHR_SIZE, EXTRA, BgTable, ChrRom, SpriteTable, add_font, byte_lines, cells, crop, fail, mirror, palette, read_font

ARIA = ["idle0", "idle1", "walk0", "walk1", "walk2", "walk3", "run0", "run1", "run2", "run3", "jump", "fall",
        "shoot", "shoot_air", "charge", "hurt", "dead0", "dead1", "crouch", "slide",
        "walk_shoot0", "walk_shoot1", "walk_shoot2", "walk_shoot3", "run_shoot0", "run_shoot1", "run_shoot2", "run_shoot3", "glide", "swim0", "swim1"]
COMMON = ["orb", "wave0", "wave1", "spark0", "spark1", "boom0", "boom1", "dust0", "dust1",
          "crystal0", "crystal1", "health", "surge", "oneup", "beacon_off", "beacon_on", "page", "tank", "hound"]
# los disparos de cada voz van en su propia página, con los dibujos comunes en el mismo sitio que en las demás
VOICES = {"CRIMSON": ["shot", "charged0", "charged1", "gale", "wing0", "wing1", "bubble"], "FIRE": ["flame0", "flame1", "dash0", "dash1"],
          "ICE": ["shard0", "shard1", "frost0", "frost1"], "WIND": ["blade0", "blade1", "whirl0", "whirl1"],
          "THUNDER": ["zap0", "zap1", "bolt0", "bolt1"], "WATER": ["drop0", "drop1", "surf0", "surf1"]}
HUD_TILES = ["hud_black", "hud_line", "hud_hp_full", "hud_hp_half", "hud_hp_empty",
             "hud_boss_full", "hud_boss_half", "hud_surge", "hud_head", "hud_crystal",
             "hud_arrow", "hud_boss", "hud_voice_full", "hud_voice_half", "hud_voice_empty", "hud_tank"]
FOES = "WDTENOQXYZM"            # tipos 1 a 11: su código está en el banco del nivel. La M son las plataformas que se mueven
ITEMS = "CHULKJ$@"              # del 12 en adelante: los lleva el motor
ITEM_BOX = {"C": (0, 0, 8, 16), "K": (0, 0, 16, 32)}      # dx, dy, ancho y alto; el resto, como la cápsula
GROUNDED = "PKWTE"              # estas letras exigen suelo debajo
ROWS, WIDTH, PLAYER_H = 13, 192, 28
MAX_TILES, MAX_SPAWNS = 128, 64
HARD = 0x80                     # en el tipo de un objeto: solo sale en HARD

# nivel -> jefe que lo cierra y su música; jefe -> su música
LEVELS = [(1, "LEVEL"), (2, "CATHEDRAL"), (3, "CRYPT"), (4, "PASS"), (5, "SPIRES"), (6, "AQUEDUCT"), (7, "FOUNDRY"), (8, "CLOCK"), (9, "KEEP"), (10, "ENGINE"), (11, "KYRIE"), (12, "DIES"), (13, "LACRIMOSA"), (14, "LUX")]
BOSSES = {1: "BOSS", 2: "BOSS", 3: "BOSS", 4: "BOSS", 5: "BOSS", 6: "BOSS", 7: "COURT", 8: "METRONOME", 9: "COURT", 10: "MAESTRO", 11: "COURT", 12: "BOSS", 13: "COURT", 14: "HEART"}

# El cartucho: PRG_BANKS bancos de 8 KB. 0-13 los niveles 1 a 10 y las cuatro etapas, 16-29 sus jefes, los dos últimos el motor.
PRG_BANKS = 64
BANK_LEVEL, BANK_BOSS, BANK_MUSIC, BANK_PLAY, BANK_STORY, BANK_BOARD, BANK_ROOM, BANK_ENDING, BANK_SCENE = 0, 16, 32, 35, 36, 37, 38, 39, 40
BANK_TEXT = 44      # la portada y los avisos del marcador, en $8000
BANK_ENGINE = PRG_BANKS - 2
SCENE_BANKS = {"intro": BANK_SCENE, "voice": BANK_SCENE + 1, "song": BANK_SCENE + 1, "end": BANK_SCENE + 2, "page": BANK_SCENE + 3, "bridge": BANK_SCENE + 3}
# Los bancos de nivel y de jefe empiezan igual: 6 saltos y estas tablas, seguidas. El motor las lee con el mismo nombre.
FIELDS = {"box_ox": 19, "box_oy": 19, "box_w": 19, "box_h": 19, "foe_hp": 11, "foe_dmg": 11, "foe_elem": 11,
          "bullet_ptr": 2, "ms_ptr": 4, "bank_info": 10, "start_x": 8, "start_y": 4}
HEAD = {name: 0xA012 + sum(list(FIELDS.values())[:i]) for i, name in enumerate(FIELDS)} | {
    "level_palette": 0xA0E0, "level_tables": 0xA100, "level_kinds": 0xA500, "level_map": 0xA580}


# lo que declara el banco de cada jefe: cajas que recibe y que hace daño (dx, dy, ancho y alto), cuánto, y su y en el suelo
BOSS_INFO = ["HIT_X", "HIT_Y", "HIT_W", "HIT_H", "TOUCH_X", "TOUCH_Y", "TOUCH_W", "TOUCH_H", "TOUCH_DMG", "STAND"]


TITLE_MENU = 23                    # fila de NEW GAME; CONTINUE va dos más abajo


def title_screen(images, charmap, table, tr):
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
        string = tr(string)
        if len(string) > 30:
            fail(f"título: '{string}' no cabe")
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
    text("NEW GAME", TITLE_MENU)
    text("CONTINUE", TITLE_MENU + 2)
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
    """Devuelve (columnas de 13 bloques, objetos [(col, fila, tipo, parámetro)], salida y balizas)."""
    chunks, cur, hard = [], None, []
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
        elif line.startswith("hard "):
            ch, c, r = line.split()[1:]
            hard.append((len(chunks) * 16 - 16 + int(c), int(r), ch))
        else:
            if len(line) != 16:
                fail(f"{path.name}:{n}: la fila mide {len(line)}, no 16: {line}")
            cur.append(line)
    letters = FOES + ITEMS
    by_char = {m.args[2]: i for i, m in enumerate(metatiles)}
    if "M" in by_char:                  # el bosque ya usa la M para un bloque
        letters = letters.replace("M", "")
    rows = ["".join(c[r] for c in chunks) for r in range(ROWS)]
    if len(rows[0]) != WIDTH:
        fail(f"{path.name}: mide {len(rows[0])} columnas, no {WIDTH}")
    grid = [[0] * WIDTH for _ in range(ROWS)]
    objects = []
    for c in range(WIDTH):
        for r in range(ROWS):
            ch = rows[r][c]
            if ch in letters + "P":
                left = grid[r][c - 1] if c else 0
                grid[r][c] = left if art.collision(metatiles[left]) == "air" else 0
                objects.append((c, r, ch))
            elif ch in by_char:
                grid[r][c] = by_char[ch]
            else:
                fail(f"{path.name}: carácter desconocido '{ch}' en columna {c}, fila {r}")
    starts, spawns = [], []
    for c, r, ch in hard:
        if ch not in FOES:
            fail(f"{path.name}: 'hard {ch}' no es un enemigo")
        if art.collision(metatiles[grid[r][c]]) != "air":
            fail(f"{path.name}: 'hard {ch}' cae dentro de un bloque, en columna {c}, fila {r}")
    for c, r, ch in objects + hard:
        if ch in GROUNDED:
            below = art.collision(metatiles[grid[r + 1][c]])
            if below not in ("solid", "platform"):
                fail(f"{path.name}: '{ch}' en columna {c}, fila {r} no tiene suelo debajo")
        if ch == "P":
            starts.insert(0, (c, r))
            continue
        param = sum(s[2] == ch for s in spawns) + 1 if ch in "KM" else 0
        if ch == "K":
            starts.append((c, r))
        spawns.append((c, r, ch, param))
    if [o[2] for o in objects].count("P") != 1:
        fail(f"{path.name}: necesita exactamente una P")
    if len(starts) != 4:
        fail(f"{path.name}: necesita 3 balizas, tiene {len(starts) - 1}")
    if len(spawns) > MAX_SPAWNS:
        fail(f"{path.name}: {len(spawns)} objetos (máximo {MAX_SPAWNS})")
    spawns = [(c, r, type_of(ch) | (HARD if (c, r, ch) in hard else 0), param) for c, r, ch, param in spawns]
    return [[grid[r][c] for r in range(ROWS)] for c in range(WIDTH)], spawns, starts


def type_of(ch):
    return (FOES + ITEMS).index(ch) + 1


def natural(name):
    return [int(s) if s.isdigit() else s for s in re.split(r"(\d+)", name)]


def metasprites(data):
    """Los dibujos de un banco: constantes MS_x, punteros y rutina para dibujar el número A."""
    names = sorted(data, key=natural)
    out = "".join(f"MS_{n} = {i}\n" for i, n in enumerate(names))
    out += "ms_lo:\n" + "".join(f"    .byte <ms_{n}\n" for n in names)
    out += "ms_hi:\n" + "".join(f"    .byte >ms_{n}\n" for n in names)
    return out + "".join(byte_lines(f"ms_{n}", data[n]) for n in names)


def field(name, values):
    return f".org ${HEAD[name]:04X}      ; {name}\n    .byte {', '.join(map(str, values))}\n"


def bank_head(letters):
    """Saltos y tablas por tipo. Cada enemigo X define X_HP, X_DMG, X_ELEM, X_DX, X_DY, X_W, X_H, upd_X, drw_X y hit_X."""
    out = "".join(f"    jmp {name}\n" for name in ("foe_update", "foe_draw", "foe_hit", "bank_start", "bank_tick", "bank_draw"))
    boxes = [ITEM_BOX.get(ch, (2, 2, 12, 12)) for ch in ITEMS]
    for i, (name, key) in enumerate((("box_ox", "DX"), ("box_oy", "DY"), ("box_w", "W"), ("box_h", "H"))):
        out += field(name, [f"{ch}_{key}" if ch in letters else 0 for ch in FOES] + [b[i] for b in boxes])
    for name, key in (("foe_hp", "HP"), ("foe_dmg", "DMG"), ("foe_elem", "ELEM")):
        out += field(name, [f"{ch}_{key}" if ch in letters else 0 for ch in FOES])
    return out + field("bullet_ptr", ["<bullets", ">bullets"]) + field("ms_ptr", ["<ms_lo", ">ms_lo", "<ms_hi", ">ms_hi"])


def own_letters(root, name):
    """Las letras de los enemigos que hay en el código de un banco, salgan o no en su mapa."""
    path = root / "src" / f"{name}.asm"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    letters = set(re.findall(r"^upd_([A-Z])\b", text, re.M))
    return letters.union(*(own_letters(root, inc) for inc in re.findall(r'^\.include "(\w+)\.asm"', text, re.M)))


def foe_code(letters):
    out = ""
    for kind in ("upd", "drw", "hit"):
        out += f"{kind}_table: .word " + ", ".join(f"{kind}_{ch}-1" if ch in letters else "foe_none-1" for ch in FOES) + "\n"
    return out


def generate(root, out, tr):
    """Escribe build/gen/*.asm y devuelve (charmap, CHR-ROM, resumen)."""
    out.mkdir(parents=True, exist_ok=True)
    art_dir = root / "assets" / "art"
    spr_pals, _, spr_blocks = art.parse(art_dir / "sprites.txt")
    title_pals, title_backdrop, title_blocks = art.parse(art_dir / "title.txt")
    hud = {b.name: b for b in art.parse(art_dir / "hud.txt")[2]}
    font = read_font(art_dir / "font.txt")
    base = {c: g for c, g in font.items() if c not in EXTRA}                  # las tablas de la partida
    glyphs = {c: g for c, g in font.items() if c not in EXTRA or c in tr.letters}    # las de las pantallas con texto
    rom, summary, consts = ChrRom(), [], []

    def write(name, text):
        (out / f"{name}.asm").write_text(text, encoding="utf-8")

    # --- Aria: las poses se reparten en dos páginas que se turnan; después, la página de objetos y disparos
    sprites = {b.name: b for b in spr_blocks}
    missing = [n for n in ["aria_" + p for p in ARIA] + COMMON + sum(VOICES.values(), []) if n not in sprites]
    if missing:
        fail("faltan sprites: " + ", ".join(missing))
    poses = {n: {min(c, mirror(c)) for _, _, c in cells(sprites["aria_" + n])} for n in ARIA}
    groups = [set(), set()]
    page_of = {}
    for name in sorted(poses, key=lambda n: (-len(poses[n]), ARIA.index(n))):
        fits = [i for i in (0, 1) if len(groups[i] | poses[name]) <= 32]
        if not fits:
            fail(f"las poses de Aria no caben en dos páginas de 32 celdas: sobra {name}")
        page_of[name] = min(fits, key=lambda i: len(groups[i] | poses[name]) - len(groups[i]))
        groups[page_of[name]] |= poses[name]
    tables = [SpriteTable(0, 32), SpriteTable(0, 32)]
    common = "".join(byte_lines(f"ms_aria_{n}", tables[page_of[n]].cut(sprites, "aria_" + n)) for n in ARIA)
    aria_pages = [rom.add(t.chr("Aria")) for t in tables]
    common += byte_lines("aria_page", [aria_pages[page_of[n]] for n in ARIA])
    used, voice_pages = [], []
    for voice, names in VOICES.items():
        page = SpriteTable(32, 32)
        cut = {n: page.cut(sprites, n) for n in COMMON + names}
        common += "".join(byte_lines(f"ms_{n}", cut[n]) for n in (names if voice_pages else COMMON + names))
        voice_pages.append(rom.add(page.chr("voz " + voice)))
        used.append(len(page.cells))
    consts.append(f"CHR_VOICE = {voice_pages[0]}")
    summary.append(f"Aria {len(tables[0].cells)}+{len(tables[1].cells)}/32 celdas, objetos y voces {'/'.join(map(str, used))} de 32")

    # --- título y textos
    title_bg = BgTable()
    charmap = add_font(title_bg, glyphs)
    nametable = title_screen({b.name: b for b in title_blocks if b.kind == "image"}, charmap, title_bg, tr)
    consts.append(f"CHR_TITLE = {rom.add(title_bg.chr('del título'))}")
    summary.append(f"título {len(title_bg.tiles)}/256")
    portada = byte_lines("title_nametable", nametable)
    write("title", portada)                                    # en BANK_TEXT
    write("screens", byte_lines("pal_title", palette(title_backdrop, title_pals, spr_pals))
          + byte_lines("pal_text", palette(0x0F, title_pals, spr_pals)))

    scene_consts, scene_data, scene_tables, lines = scenes.generate(root, rom, glyphs, spr_pals, SCENE_BANKS, tr)
    consts += scene_consts + [f"P_{pose} = {i}" for i, pose in enumerate(ARIA)]
    summary += lines
    write("scenes", scene_data)
    write("story", scene_tables)

    # --- el tablero y el mapa
    levels = [" ".join(args[1:]) for word, args, _ in scenes.read_story(root / "assets" / "story.txt") if word == "level"]
    board_consts, board_data, board_lines = hub.generate(root, rom, glyphs, levels, tr)
    consts += board_consts + [f"LEVEL_TEXTS = {len(levels)}"]
    summary += board_lines
    write("board", board_data)

    # --- niveles
    classic = {b.name: b for b in art.parse(art_dir / "foes.txt")[2]}
    boss_pages = {}
    for n in BOSSES:
        table = SpriteTable(64, 64)
        blocks = {b.name: b for b in art.parse(art_dir / f"boss{n}.txt")[2]}
        data = {name: table.cut(blocks, name) for name in blocks}
        boss_pages[n] = rom.add(table.chr(f"boss{n}.txt"))
        letters = own_letters(root, f"boss{n}")
        write(f"boss{n}", bank_head(letters) + field("bank_info", BOSS_INFO) + ".org $A100\n" + foe_code(letters) + metasprites(data))
        summary.append(f"jefe {n}: {len(table.cells)}/64 celdas")

    for n, (boss, song) in [*enumerate(LEVELS, 1), ("_room", (1, "LEVEL"))]:      # el último, la sala de pruebas
        pals, backdrop, blocks = art.parse(art_dir / f"tiles{n}.txt")
        world = [b for b in blocks if b.kind == "metatile"]
        for block, after in zip(world, world[1:] + [None]):
            if block.args[1] in ("conductor", "lava", "fan") and (not after or art.collision(after) != "solid"):
                fail(f"tiles{n}.txt: detrás de {block.name} va el bloque sólido en el que se convierte")
        if len(world) > MAX_TILES:
            fail(f"tiles{n}.txt: {len(world)} bloques (máximo {MAX_TILES})")
        table = BgTable()
        if any(charmap[c] != i for c, i in add_font(table, base).items()):
            fail("la fuente no queda igual en todos los fondos")
        hud_font_ofs = add_font(table, base, background=1)["A"] - charmap["A"]
        hud_ids = {name: table.add(hud[name].rows) for name in HUD_TILES}
        corners = [[table.add(crop(m.rows, x, y, 8, 8)) for m in world] for x, y in ((0, 0), (8, 0), (0, 8), (8, 8))]
        columns, spawns, starts = read_level(root / "assets" / f"level{n}.txt", world)
        letters = {ch for ch in FOES if any(s[2] & ~HARD == type_of(ch) for s in spawns)} | own_letters(root, f"world{n}".replace("world_", ""))

        own = art_dir / f"sprites{n}.txt"
        own_pals, _, own_blocks = art.parse(own) if own.exists() else ({}, 0, [])
        blocks = {k: b for k, b in classic.items() if k[0] in letters} | {b.name: b for b in own_blocks}
        foes = SpriteTable(64, 64)
        data = {name: foes.cut(blocks, name) for name in blocks}

        def table_of(values, size):
            return list(values) + [0] * (size - len(values))

        text = bank_head(letters)
        text += field("bank_info", [rom.add(table.chr(f"de tiles{n}.txt")), rom.add(foes.chr(f"nivel {n}, enemigos")), f"MUS_{song}",
                                    len(spawns), BANK_BOSS + boss - 1, boss_pages[boss], f"MUS_{BOSSES[boss]}"])
        x = [c * 16 + 3 for c, _ in starts]      # la P y sus 3 balizas
        text += field("start_x", [v & 255 for v in x] + [v >> 8 for v in x])
        text += field("start_y", [(r + 1) * 16 - PLAYER_H for _, r in starts])
        text += field("level_palette", palette(backdrop, pals, spr_pals | own_pals))
        text += f".org ${HEAD['level_tables']:04X}\n"
        for values in corners + [[int(m.args[0][-1]) for m in world], [art.COLLISIONS.index(art.collision(m)) for m in world]]:
            text += byte_lines("", table_of(values, MAX_TILES))
        for i in range(4):
            text += byte_lines("", table_of([s[i] for s in spawns], MAX_SPAWNS))
        kinds = ["", *art.KINDS]
        text += byte_lines("", table_of([kinds.index(m.args[1]) if m.args[1] in kinds else 0 for m in world], MAX_TILES))
        text += f'.assert * == ${HEAD["level_map"]:04X}, "el mapa no está en su sitio"\n'
        text += byte_lines("map", [t for col in columns for t in col])
        text += "".join(f"BLOCK_{m.name} = {i}\n" for i, m in enumerate(world))
        write(f"level{n}", text + foe_code(letters) + metasprites(data))
        summary.append(f"nivel {str(n).strip('_')}: fondo {len(table.tiles)}/256, {len(world)}/{MAX_TILES} bloques, "
                       f"enemigos {len(foes.cells)}/64 celdas, {len(spawns)}/{MAX_SPAWNS} objetos")

    music_consts, fixed_audio, music_data = audio.generate(BANK_MUSIC)
    write("common", common + fixed_audio)
    write("music", music_data)
    consts += [f"HUD_FONT_OFS = {hud_font_ofs}", f"CHAR_0 = {charmap['0']}", f"CHAR_X = {charmap['x']}", f"CHAR_DASH = {charmap['-']}", f"TITLE_MENU = {TITLE_MENU}",
               f"TITLE_CURSOR = {(32 - len(tr('NEW GAME'))) // 2 * 8 - 16}"]      # el cristal, dos columnas antes
    consts += [f"{name.upper()} = {i}" for name, i in hud_ids.items()]
    consts += [f"OBJ_{ch} = {i}" for i, ch in enumerate(FOES, 1)]
    consts += [f"OBJ_TANK = {type_of('$')}", f"OBJ_SUIT = {type_of('@')}"]
    consts += [f"K_{kind.upper()} = {i}" for i, kind in enumerate(art.KINDS, 1)]
    consts += [f"V_{voice} = {i}" for i, voice in enumerate(VOICES)]
    consts += [f"{name} = ${at:04X}" for name, at in HEAD.items()]
    consts += [f"{k} = {v}" for k, v in (("BANK_LEVEL", BANK_LEVEL), ("BANK_MUSIC", BANK_MUSIC), ("BANK_BOSS", BANK_BOSS), ("BANK_PLAY", BANK_PLAY), ("BANK_STORY", BANK_STORY), ("BANK_BOARD", BANK_BOARD), ("BANK_ENDING", BANK_ENDING), ("BANK_ROOM", BANK_ROOM), ("BANK_ENGINE", BANK_ENGINE), ("BANK_TEXT", BANK_TEXT),
                                         ("MAX_TILES", MAX_TILES), ("MAX_SPAWNS", MAX_SPAWNS), ("LEVEL_COUNT", len(LEVELS)))]
    write("constants", "\n".join(consts) + "\n" + music_consts)
    summary.append(f"gráficos: {len(rom.data) // 1024} de {CHR_SIZE // 1024} KB")
    return charmap, bytes(rom.data).ljust(CHR_SIZE, b"\0"), "\n".join(summary)
