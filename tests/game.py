#!/usr/bin/env python3
"""Lo que comparten todas las pruebas: la partida en un núcleo libretro y ayudas para colocar cosas y recorrer niveles.

Una prueba es una función test_x(g, states). states guarda partidas entre pruebas del mismo grupo; "title" siempre está.
Cada grupo de pruebas corre en su propio proceso, porque un núcleo no admite dos partidas a la vez.
"""
import argparse
import importlib
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import art  # noqa: E402
from assets import BANK_ROOM  # noqa: E402
from emu import Emu  # noqa: E402
from lang import from_env  # noqa: E402
from tiles import read_font  # noqa: E402

TR = from_env(ROOT)               # NES_IDIOMA=es prueba la ROM en español
SUFFIX = "_es" if TR.path else ""
SHORT = {k.strip(): v.strip() for k, v in TR.table.items()}


def T(text):
    """Un texto de la pantalla, en el idioma de la ROM que se prueba."""
    return SHORT[text.strip()] if TR.path else text


TITLE, INTRO, PLAY, MENU, GAMEOVER, VICTORY, MODE, STORY, SONG, SING, BOARD, MAP = range(12)
NORMAL, EASY, HARD = range(3)
CRIMSON, FIRE, ICE, WIND, THUNDER, WATER = range(6)
CRYSTAL, HEALTH, SURGE, ONEUP, BEACON, PAGE, TANK, SUIT = range(12, 20)
PLATFORM = 11                     # M: lo único de los enemigos que no lo es
B_INTRO, B_IDLE = 1, 2
B_SHOOT, B_SHOCK, B_WARN, B_CHARGE, B_LEAP, B_RAGE, B_DYING = 3, 4, 5, 6, 7, 0x80, 0x81
MAX_OBJ, EBULLETS = 10, 8
VOICES = ("CRIMSON", "FIRE", "ICE", "WIND", "THUNDER", "WATER")
BREEZE, LEAP, TIDE, WING = range(16, 20)     # los trajes, para use() y el explorador: no chocan con las voces
SUIT_NAMES = {BREEZE: "BREEZE", LEAP: "LEAP", TIDE: "TIDE", WING: "WING"}
BEATS = {FIRE: ICE, ICE: WIND, WIND: THUNDER, THUNDER: WATER, WATER: FIRE}      # la voz -> el elemento al que vence
FLOOR = 148                       # py de Aria de pie en la fila 11, la del suelo llano
MAX_CAM = 192 * 16 - 256
STAGE = 40                        # primera columna del escenario de stage()
GROUP_LIMIT = 150 * int(os.environ.get("NES_LENTO", 1))      # segundos: un grupo que tarda más está colgado. NES_LENTO=5, si la máquina va cargada


def kind(letter):
    """El tipo de objeto de una letra de enemigo del mapa."""
    return "WDTENOQXYZM".index(letter) + 1


WALKER, DRONE, TURRET, GUARD = map(kind, "WDTE")


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


class Game:
    def __init__(self, core, build, shots):
        self.core = core
        self.e = Emu(core, build / f"crimson_requiem{SUFFIX}.nes", build / f"symbols{SUFFIX}.txt")
        self.shots, self.max_line = shots, 0
        self.rom_bytes = (build / f"crimson_requiem{SUFFIX}.nes").read_bytes()[16:]

    def shot(self, name):
        if self.shots:
            self.e.screenshot(self.shots / f"{name}.png")

    def run(self, frames, *buttons):
        for _ in range(frames):
            self.e.run(1, *buttons)
            self.sample_sprites()
            while self.e["state"] == PLAY and self.e["stop_t"]:   # los cuadros de golpe congelado no cuentan (test_hit_stop los mira)
                self.e.run(1, *buttons)
                self.sample_sprites()

    def sample_sprites(self):
        if self.e["state"] != PLAY:
            return
        lines = [0] * 256
        for i in range(1, 64):
            y = self.e.ram[0x200 + i * 4]
            if y < 239:
                for line in range(y + 1, min(y + 17, 240)):
                    lines[line] += 1
        self.max_line = max(self.max_line, max(lines))

    def rom(self, label, count):
        """Los primeros bytes de la ROM a partir de una etiqueta."""
        return self.rom_bytes[self.e.offsets[label]:][:count]

    def level_data(self, name, count):
        """Lo que hay en esa dirección en el banco del nivel actual, o del que haya prestado."""
        return self.rom_bytes[(self.e["loan"] or self.e["world"] + 1) * 0x2000 - 0x2000 + self.e.symbols[name] - 0xA000:][:count]

    def objects(self, *kinds):
        base = self.e.symbols["o_type"]
        return [i for i in range(MAX_OBJ) if self.e.ram[base + i] in kinds]

    step = 0                      # tipo de enemigo que se queda, congelado, para subirse a él

    def clear_enemies(self):
        at = self.e.symbols
        pile = kind("Z") if self.e["world"] == 12 else 0      # las pilas del nivel 13 mueven el agua: se quedan
        for i in self.objects(*range(1, PLATFORM)):
            if self.e[at["o_type"] + i] == pile:
                continue
            if self.e[at["o_type"] + i] == self.step:
                self.e[at["o_ice"] + i], self.e[at["o_solid"] + i] = 200, 2
            else:
                self.e[at["o_type"] + i] = 0
        for i in range(EBULLETS):
            self.e[self.e.symbols["e_type"] + i] = 0

    def die(self, checkpoint=None):
        """Manda a Aria al vacío y espera a que termine la derrota."""
        if checkpoint is not None:
            self.e["checkpoint"] = checkpoint
        self.e["py", 2] = 220
        for _ in range(400):
            self.run(1)
            if self.e["state"] == GAMEOVER or (self.e["state"] == PLAY and not self.e["dead_timer"]
                                               and self.e["py", 2] < 200 and self.e["hp"] == self.e["max_hp"]):
                return
        raise AssertionError("Aria no reapareció")


def wait_play(g):
    """Pasa la tarjeta de nivel y deja a Aria lista para jugar."""
    for _ in range(600):
        g.run(1)
        if g.e["state"] == PLAY:
            return
    raise AssertionError(f"no empieza el nivel (estado {g.e['state']})")


def pick_mode(g, states, dif=NORMAL):
    """Del título a la elección de dificultad, con esa señalada: un START más abre el tablero."""
    g.e.load(states["title"])
    g.e.press("START", 60)
    check(g.e["state"] == MODE, "START no lleva a elegir la dificultad")
    if dif:
        g.e.press("UP" if dif == EASY else "DOWN", 6)


def new_game(g, states, dif=NORMAL):
    """Del título, por el tablero, al rótulo del primer nivel, con esa dificultad."""
    pick_mode(g, states, dif)
    g.e.press("START", 45)
    check(g.e["state"] == BOARD, f"tras la dificultad no sale el tablero (estado {g.e['state']})")
    g.e.press("A", 45)
    check(g.e["state"] == INTRO and g.e["dif"] == dif, f"no empieza la partida con la dificultad {dif}")


def next_level(g):
    """Estando en el tablero, entra en el nivel señalado (el más nuevo) y espera a poder jugar."""
    g.run(10)
    check(g.e["state"] == BOARD, f"no está el tablero (estado {g.e['state']})")
    g.run(120)                    # el destape
    g.e.press("A", 45)
    wait_play(g)


def start_level(g, states, level, checkpoint=0, dif=NORMAL):
    """Empieza en ese nivel como quien ha llegado jugando: con sus voces y la vida que le toca."""
    new_game(g, states, dif)
    g.e["world"], g.e["reach"], g.e["checkpoint"] = level - 1, level - 1, checkpoint
    wait_play(g)
    g.run(90)                     # pasa la invulnerabilidad inicial
    g.e["frame"] = 208            # la fase de los cuadros no depende de lo que haya tardado el menú
    return g.e.save()


def open_scene(g, states, name, voice=FIRE):
    """Abre una escena de la historia: vuelve en su primer cuadro, ya a plena luz. voice es la que se libera en la de las voces."""
    e = g.e
    if "story" not in states:
        e.load(states["title"])
        e["title_idle"] = 224             # el título se cansa de esperar
        for _ in range(120):
            g.run(1)
            if e["state"] == STORY and e["sc_t", 2] == 2:
                break
        states["story"] = e.save()
    e.load(states["story"])
    target = e.symbols[f"SC_{name}"]
    if name == "voice":
        e["world"], e["reach"], e["sc_exit"] = voice, voice, e.symbols["SCR_VICTORY"]
        e.press("START", 0)
    elif target:
        e["sc_now"], e["sc_end"] = target - 1, target + 1
        e.press("A", 0)
    for _ in range(120):
        if e["sc_now"] == target and 0 < e["sc_t", 2] < 3:
            return
        g.run(1)
    raise AssertionError(f"no se abre la escena {name}")


def hold(g, frames, *buttons):
    """Mantiene los botones sin enemigos que estorben."""
    for _ in range(frames):
        g.clear_enemies()
        g.run(1, *buttons)


def use(g, voice):
    """Se pone esa voz, o ese traje (BREEZE, LEAP, TIDE, WING), con la barra llena."""
    e = g.e
    suit = voice - BREEZE + 1 if voice >= BREEZE else 0
    e["voice"], e["suit"], e["energy"] = CRIMSON if suit else voice, suit, 16
    if suit:
        e["suits"] = e["suits"] | 1 << suit - 1


def wearing(g):
    """Lo puesto, con los números de use()."""
    return g.e["suit"] + BREEZE - 1 if g.e["suit"] else g.e["voice"]


def tap(g, frames=0):
    g.run(1, "B")
    g.run(frames)


def special(g, frames=0):
    """Carga el especial y lo suelta."""
    e = g.e
    e["charge"] = e["charge_full"]
    e["buttons"] = 0x40               # B ya venía apretado: no sale el toque
    g.run(1, "B")
    g.run(1)
    g.run(frames)


def travel(g, x):
    """Lleva a Aria por el aire hasta x, sin que nada la toque, al paso de la cámara."""
    e = g.e
    cur = e["px", 2]
    while cur != x:
        cur = min(cur + 4, x) if cur < x else max(cur - 4, x)
        e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2], e["invuln"] = cur, 20, 0, 0, 60
        hold(g, 1)


def stand_at(g, states, x):
    """Deja a Aria quieta en el suelo en x, con la cámara ya colocada."""
    g.e.load(states["start"])
    travel(g, x)
    hold(g, 60)
    g.e["invuln"], g.e["hp"] = 0, 16


def blocks_for(g, chars):
    """Qué bloque del nivel hace de cada carácter. Significan lo que en tiles_room.txt; si el nivel no lo tiene, se inventa en la RAM."""
    e, meaning, found, kinds = g.e, {}, {}, list(art.KINDS)
    for b in art.parse(ROOT / "assets" / "art" / "tiles_room.txt")[2]:
        meaning[b.args[2]] = art.COLLISIONS.index(art.collision(b)), kinds.index(b.args[1]) + 1 if b.args[1] in kinds else 0
    coll, effect = e.symbols["mt_coll"], e.symbols["mt_kind"]
    under = 0x6000 + e["px", 2] // 16 * 16
    air, floor = e[under + (e["py", 2] + 8) // 16], e[under + (e["py", 2] + 28) // 16]
    free = 126
    for ch in chars:
        want = meaning[ch]
        if ch in ".#":
            found[ch] = air if ch == "." else floor
            continue
        found[ch] = next((i for i in range(1, 128) if (e[coll + i], e[effect + i]) == want), None)
        if found[ch] is None:             # y detrás, el sólido en el que se convierten el ventilador, la lava y el conductor
            found[ch], look = free, floor if want[0] else air
            for i, (c, k) in ((free, want), (free + 1, (1, 0))):
                e[coll + i], e[effect + i] = c, k
                for part in ("mt_tl", "mt_tr", "mt_bl", "mt_br", "mt_pal"):
                    e[e.symbols[part] + i] = e[e.symbols[part] + (floor if c == 1 else look)]
            free -= 2
    return found


def stage(g, states, level, rows=None, voice=CRIMSON, dif=NORMAL):
    """Un escenario a medida en ese nivel, con Aria de pie en la columna 15 de 32 y nada más.

    rows son 13 filas de 32 caracteres (los de tiles_room.txt: . aire, # suelo, = plataforma, ^ púas, w agua, ~ lava...);
    sin ellas, suelo llano en la fila 11. La pantalla enseña de la columna 8 a la 23.
    """
    e, key = g.e, ("stage", level, tuple(rows or ()), dif)
    if key not in states:
        rows = rows or ["." * 32] * 11 + ["#" * 32] * 2
        check(len(rows) == 13 and all(len(r) == 32 for r in rows), "el escenario son 13 filas de 32 caracteres")
        e.load(start_level(g, states, level, dif=dif))
        ids = blocks_for(g, sorted(set("".join(rows)) | set(".#")))
        for i in range(64):
            e[e.symbols["spawn_state"] + i] = 3
        for r, row in enumerate(["." * 32] * 11 + ["#" * 32] * 2):
            for c in range(16, 192):
                at = c - STAGE
                e[0x6000 + c * 16 + r] = ids[rows[r][at] if 0 <= at < 32 else row[0]]
        travel(g, (STAGE + 15) * 16 + 3)
        hold(g, 60)
        states[key] = e.save()
    e.load(states[key])
    use(g, voice)
    e["hp"], e["invuln"] = e["max_hp"], 0


def foe(g, letter, dx, y=None, slot=0, **fields):
    """Pone al enemigo de esa letra a dx píxeles de Aria, con los pies en la fila 11 y mirando hacia ella, recién aparecido.

    Devuelve una función que lee sus campos: read("o_hp"). Con el mismo argumento se cambian: o_state=2.
    """
    e, data = g.e, {n: g.level_data(n, 11)[kind(letter) - 1] for n in ("box_oy", "box_h", "foe_hp", "foe_elem")}
    y = 176 - data["box_oy"] - data["box_h"] if y is None else y
    return put_enemy(g, kind(letter), e["px", 2] + dx, y, data["foe_hp"], int(dx > 0), slot,
                     **{"o_elem": data["foe_elem"], "o_spawn": 0xFE, **fields})


def left(read):
    """La x en el nivel de ese enemigo; read es lo que devuelve foe."""
    return read("o_x") + 256 * read("o_xh")


def lost(g):
    """La vida que ha perdido Aria."""
    return g.e["max_hp"] - g.e["hp"]


def during(g, read, state, limit=120):
    """Cuadros que el enemigo pasa en ese estado, contados desde que entra en él."""
    for _ in range(limit):
        if read("o_state") == state:
            break
        g.run(1)
    check(read("o_state") == state, f"no llega al estado {state}")
    n = 0
    while read("o_state") == state and n < limit:
        g.run(1)
        n += 1
    return n


def hits_to_kill(g, read, letter, dy):
    """Disparos normales, a la altura dy de su dibujo, que hacen falta para matarlo."""
    n = 0
    while read("o_type") == kind(letter) and n < 20:
        put_shot(g.e, 0, 1, left(read) - 10, read("o_y") + dy)
        g.run(12)
        n += 1
    return n


def flying(g):
    """Las balas enemigas en vuelo: (x, y) de cada una."""
    s = g.e.symbols
    return [(g.e[s["e_x"] + i] + 256 * g.e[s["e_xh"] + i], g.e[s["e_y"] + i]) for i in range(EBULLETS) if g.e[s["e_type"] + i]]


def arena(g, states, level, voice=CRIMSON, dif=NORMAL):
    """El combate con el jefe de ese nivel, recién acabada su entrada, con Aria en el suelo a la izquierda."""
    e, key = g.e, ("arena", level, dif)
    if key not in states:
        e.load(start_level(g, states, level, checkpoint=3, dif=dif))
        for i in range(64):
            e[e.symbols["spawn_state"] + i] = 3
        travel(g, MAX_CAM + 128)
        travel(g, MAX_CAM + 40)
        for _ in range(600):
            e["invuln"] = 60
            g.run(1)
            if e["boss_state"] > B_INTRO:
                break
        check(e["boss_state"] > B_INTRO, "el jefe no empieza a pelear")
        states[key] = e.save()
    e.load(states[key])
    use(g, voice)
    e["hp"], e["invuln"] = e["max_hp"], 0


def put_enemy(g, kind, x, y, hp=2, direction=1, slot=0, **extra):
    """Coloca un objeto en ese hueco y devuelve una función que lee sus campos por nombre."""
    e = g.e
    fields = dict(o_type=kind, o_ysub=0, o_vxl=0, o_vxh=0, o_vyl=0, o_vyh=0, o_aux=0, o_x=x & 255, o_xh=x >> 8, o_xsub=0, o_y=y, o_base=y, o_hp=hp, o_dir=direction,
                  o_timer=0, o_flash=0, o_spawn=0xFF, o_state=0, o_elem=0, o_ice=0, o_solid=0)
    fields.update(extra)
    for name, value in fields.items():
        e[e.symbols[name] + slot] = value
    return lambda name: e.ram[e.symbols[name] + slot]


def put_shot(e, slot, kind, x, y):
    """Coloca un disparo de Aria que vuela hacia la derecha."""
    for name, value in (("s_type", kind), ("s_x", x & 255), ("s_xh", x >> 8), ("s_y", y), ("s_dir", 0), ("s_hit", 0), ("s_hith", 0)):
        e[e.symbols[name] + slot] = value


def put_bullet(g, slot, kind, x, y, vx=0, vy=0):
    """Coloca una bala enemiga; las velocidades, en 256avos de píxel por cuadro."""
    e = g.e
    for name, value in (("e_type", kind), ("e_x", x & 255), ("e_xh", x >> 8), ("e_y", y), ("e_vxl", vx & 255),
                        ("e_vxh", vx >> 8 & 255), ("e_vyl", vy & 255), ("e_vyh", vy >> 8 & 255), ("e_time", 0)):
        e[e.symbols[name] + slot] = value


def drawn(g, metasprite):
    """Dice si el primer tile de ese metasprite está ahora en pantalla."""
    tile = g.rom(metasprite, 4)[3]
    return any(g.e.ram[i] < 239 and g.e.ram[i + 1] == tile for i in range(0x200, 0x300, 4))


def looks_like(g, block, x, y, flip):
    """El dibujo, tal como está en assets, se ve en (x, y): cada número tiene un solo color y no lo comparte."""
    data, w, h, pitch = g.e.raw
    size = 4 if g.e.pixel_format == 1 else 2
    colors = {}
    for r, row in enumerate(block.rows):
        for c, index in enumerate(reversed(row) if flip else row):
            if index:
                at = (y + r - (240 - h) // 2) * pitch + (x + c - (256 - w) // 2) * size
                colors.setdefault(index, set()).add(data[at:at + min(size, 3)])
    return all(len(seen) == 1 for seen in colors.values()) and len(set.union(*colors.values())) == len(colors)


GLYPHS = {tuple(tuple(p == 3 for p in row) for row in px): ch for ch, px in read_font(ROOT / "assets/art/font.txt").items()}


def read_screen(g):
    """El texto que hay en pantalla: 30 filas de 32 letras, con un espacio donde no hay ninguna."""
    img = g.e.image()
    left, top, pixels = (256 - img.width) // 2, (240 - img.height) // 2, img.load()

    def white(x, y):
        return 0 <= x < img.width and 0 <= y < img.height and min(pixels[x, y]) > 200
    return ["".join(GLYPHS.get(tuple(tuple(white(col * 8 + x - left, row * 8 + y - top) for x in range(8)) for y in range(8)), " ")
                    for col in range(32)) for row in range(30)]


# Movimientos del explorador: botones y cuadros, uno detrás de otro
MOVES = [
    (("RIGHT", 12),),
    (("RIGHT A", 26), ("RIGHT", 18)),
    (("RIGHT A", 7), ("RIGHT", 14)),
    (("A", 16), ("RIGHT", 24)),
    (("DOWN", 2), ("DOWN A", 40)),
    (("DOWN", 2), ("DOWN A", 14), ("", 1), ("A", 16)),        # sale del derrape saltando
    (("", 16),),
    (("LEFT", 10),),
    (("LEFT A", 24), ("LEFT", 12)),
    (("A", 30),),                                             # a una pasarela que tiene justo encima
]
TAPS = [(("B", 2), ("", 46)), (("DOWN", 4), ("DOWN B", 20)), (("A", 14), ("A B", 20))]      # de pie, agachada y saltando
GLIDES = [(("RIGHT A", 100),), (("LEFT A", 100),), (("RIGHT A", 16), ("", 22), ("LEFT A", 100))]      # hasta tocar suelo; la última, de vuelta bajo un alero


def twice(first, then):
    """BREEZE: un salto y, soltando un cuadro, el segundo toque."""
    return (("", 1), ("A", first), ("", 1)) + then


def fly(*then):
    """WING: un salto y una A nueva que ya no se suelta."""
    return (("", 1), ("A", 14), ("", 1)) + then


# Las jugadas de cada traje; el explorador solo las prueba con él puesto
SUIT_MOVES = {
    BREEZE: [twice(20, (("A", 30),)),
             twice(20, (("A", 12), ("RIGHT A", 50))), twice(20, (("A", 12), ("LEFT A", 50))),
             twice(20, (("RIGHT A", 60),)), twice(20, (("LEFT A", 60),)),
             twice(6, (("RIGHT A", 60),)), twice(6, (("LEFT A", 60),)),       # un salto corto e impulso: bajo techos
             (("", 1), ("RIGHT A", 22), ("RIGHT", 1), ("RIGHT A", 60)), (("", 1), ("LEFT A", 22), ("LEFT", 1), ("LEFT A", 60)),
             (("", 1), ("RIGHT A", 22), ("RIGHT", 11), ("RIGHT A", 60)), (("", 1), ("LEFT A", 22), ("LEFT", 11), ("LEFT A", 60))],      # apurando la caída
    LEAP: [(("", 1), ("UP A", 40)),
           (("", 1), ("UP A", 30), ("RIGHT", 45)), (("", 1), ("UP A", 30), ("LEFT", 45)),
           (("", 1), ("UP A", 16), ("RIGHT", 60)), (("", 1), ("UP A", 16), ("LEFT", 60)),
           (("", 1), ("UP RIGHT A", 70)), (("", 1), ("UP LEFT A", 70))],
    TIDE: [(("RIGHT", 30),), (("LEFT", 30),), (("UP", 30),), (("DOWN", 30),),
           (("UP RIGHT", 30),), (("UP LEFT", 30),), (("DOWN RIGHT", 30),), (("DOWN LEFT", 30),),
           (("", 1), ("A", 14), ("RIGHT A", 30)), (("", 1), ("A", 14), ("LEFT A", 30))],
    WING: [fly(("RIGHT A", 60)), fly(("LEFT A", 60)), fly(("UP A", 40), ("RIGHT A", 50)), fly(("UP A", 40), ("LEFT A", 50)),
           fly(("UP RIGHT A", 60)), fly(("UP LEFT A", 60)), fly(("UP A", 90), ("RIGHT A", 90)), fly(("UP A", 90), ("LEFT A", 90)),
           fly(("RIGHT A", 170)), fly(("LEFT A", 170)),
           fly(("UP A", 36), ("RIGHT A", 90)), fly(("UP A", 36), ("LEFT A", 90))],     # nivelada a y = 20: por una rendija alta
}
OWNER = {id(move): suit for suit, moves in SUIT_MOVES.items() for move in moves}


def swimming(g):
    """Flotando con TIDE: también es un sitio donde acabar una jugada."""
    return bool(g.e["suit"] == TIDE - BREEZE + 1 and g.e["wet"])


def presses(g, move):
    """Los botones de cada cuadro de una jugada, hasta que acaba con Aria en el suelo."""
    frames, flown = [tuple(buttons.split()) for buttons, n in move for _ in range(n)], False
    for i in range(len(frames) + 90):
        if (g.e["grounded"] or i >= len(frames) + 8 and swimming(g)) and (i >= len(frames) or flown and move in GLIDES):
            return
        yield frames[i] if i < len(frames) else ()
        flown = flown or not g.e["grounded"]


def do_move(g, move, each=lambda: None):
    """Hace una jugada sin enemigos. Devuelve False si Aria recibe daño o no acaba en el suelo."""
    e = g.e
    if id(move) in OWNER:
        e["energy"] = 16                  # la barra se rellena con cristales: aquí no cuenta
    if isinstance(move, int):             # ponerse esa voz o ese traje
        use(g, move)
        g.clear_enemies()
        e.run(1)
        return True
    for buttons in presses(g, move):
        g.clear_enemies()
        each()
        e.run(1, *buttons)
        if e["hp"] < e["max_hp"] or e["dead_timer"]:
            return False
    return bool(e["grounded"]) or swimming(g)


def columns_with(g, area, *names):
    """Las columnas de esa zona con algún bloque de esas clases (art.KINDS)."""
    ram, kinds, wanted = bytes(memoryview(g.e.wram)[:0xC00]), bytes(memoryview(g.e.wram)[0x1000:0x1080]), {list(art.KINDS).index(n) + 1 for n in names}
    return {i // 16 for i in range(0xC00) if i % 16 < 13 and area[0] <= i < area[1] and kinds[ram[i]] in wanted}


def place_key(g, step, windy):
    """Lo que distingue un sitio de otro para el explorador: dónde está (de step en step píxeles), si viene corriendo, su voz, cómo ha dejado el mapa y dónde van las plataformas."""
    e, at = g.e, g.e.symbols
    # solo las plataformas de cerca: las del nivel 8 no paran nunca, y las lejanas multiplicaban los sitios
    boats = tuple((e[at["o_x"] + i] >> 4, e[at["o_y"] + i] >> 4) for i in g.objects(PLATFORM)
                  if abs(e[at["o_x"] + i] + 256 * e[at["o_xh"] + i] + 16 - e["px", 2]) < 112)
    return (e["px", 2] // step, e["py", 2] // 8, e["pvx", 2] >> 9 == 1, wearing(g), e["px", 2] // 16 in windy and e["gust_dir"], boats, hash(bytes(memoryview(e.wram)[:0xC00])))


def search(g, start, goal, voices=(CRIMSON,), area=(0, 0xFFFF), limit=6000, step=12):
    """Busca desde start jugadas que cumplan goal() sin enemigos, sin recibir daño y solo con esas voces.

    Devuelve (partida al llegar, jugadas, cuántas ha probado). Sin camino, la partida es None y las jugadas, lo más lejos que llegó.
    Para encontrar un camino basta un paso de 12 píxeles; para fiarse de que no lo hay, 4.
    """
    e = g.e
    if BREEZE in voices:
        limit *= 4                    # sus jugadas casi doblan lo que hay que probar en cada sitio, y llega a más
    e.load(start)
    if not columns_with(g, area, "lava", "flame") and g.e["world"] != 12:      # WATER no serviría más que para hacer rocas fuera de la zona, y cada una multiplica los sitios
        voices = [v for v in voices if v != WATER] or [CRIMSON]
    moves = MOVES + (TAPS if len(voices) > 1 or voices[0] else []) + (GLIDES if WIND in voices else [])
    moves += [m for v in voices for m in SUIT_MOVES.get(v, [])] + (list(voices) if len(voices) > 1 else [])
    use(g, voices[0])
    windy = {near for c in columns_with(g, area, "gust_level") for near in range(c - 12, c + 13)}      # solo ahí importa hacia dónde sopla
    stack, seen, tried, best = [(e.save(), 0, None)], set(), 0, 0
    while stack:
        state, n, path = stack.pop()
        if n >= len(moves):
            continue
        stack.append((state, n + 1, path))
        e.load(state)
        move = moves[n]
        if move == wearing(g) and isinstance(move, int) or OWNER.get(id(move), wearing(g)) != wearing(g) or move in GLIDES and e["voice"] != WIND or move in TAPS and not e["voice"]:
            continue
        tried += 1
        check(tried < limit, f"no acaba de buscar: {tried} jugadas y lo más lejos fue x={best}")
        if not do_move(g, move) or not area[0] <= e["px", 2] < area[1]:
            continue
        best = max(best, e["px", 2])
        if goal():
            steps = [move]
            while path:
                steps.append(path[0])
                path = path[1]
            return e.save(), steps[::-1], tried
        key = place_key(g, step, windy)
        if key not in seen:
            seen.add(key)
            stack.append((e.save(), 0, (move, path)))
    return None, best, tried


def explore(g, start):
    """Recorre un nivel sin enemigos hasta el jefe. Devuelve la partida guardada allí y las jugadas probadas."""
    state, way, tried = search(g, start, lambda: g.e["boss_state"], limit=60000)
    check(state, f"sin camino: lo más lejos fue x={way}")
    check(g.e["checkpoint"] == 3, f"no se activaron los checkpoints: {g.e['checkpoint']}")
    return state, tried


def fight(g, cheat):
    """Bot sencillo: mantiene la distancia, dispara y salta los ataques. Devuelve los estados vistos."""
    seen, sym = set(), g.e.symbols
    jump = 0
    for frame in range(9000):
        if g.e["state"] != PLAY:
            break
        boss, x = g.e["boss_state"], g.e["px", 2]
        seen.add(boss)
        if cheat:
            g.e["invuln"] = 60
        dist = g.e["boss_x", 2] - x
        danger = any(g.e.ram[sym["e_type"] + i]
                     and abs((g.e.ram[sym["e_x"] + i] + 256 * g.e.ram[sym["e_xh"] + i]) - x) < 46
                     for i in range(EBULLETS))
        danger |= boss == B_CHARGE and abs(dist) < 80
        if danger and g.e["grounded"] and not jump:
            jump = 28
        buttons = []
        left_edge = g.e["cam_x", 2] + 24
        if abs(dist) < 70 and x > left_edge and dist > 0:
            buttons.append("LEFT")
        elif -24 < dist <= 0:     # encima del jefe: en el borde, los disparos nacen fuera de la pantalla
            buttons.append("RIGHT")
        elif abs(dist) > 120 or (g.e["facing"] == 1) != (dist < 0):
            buttons.append("RIGHT" if dist > 0 else "LEFT")
        if jump:
            buttons.append("A")
            jump -= 1
        if frame % 10 < 2:
            buttons.append("B")
        g.run(1, *buttons)
        if frame == 400:
            g.shot("11_fight")
        if boss == B_DYING and g.e["boss_timer"] == 60:
            g.shot("12_boss_dying")
    return seen


def reach_arena(g, states, level):
    """Carga la partida con el jefe de ese nivel recién aparecido."""
    key = f"arena{level}"
    if key not in states:
        states[key], _ = explore(g, start_level(g, states, level, checkpoint=3))
    g.e.load(states[key])


def boot(core, build=ROOT / "build", shots=None):
    """Enciende la consola y se salta la historia. Devuelve (partida, estados) con el título ya en pantalla."""
    g, begun = Game(core, build, shots), False
    for _ in range(600):
        begun |= g.e["state"] == STORY
        g.run(1, *(["START"] if begun and g.e["frame"] % 32 < 4 else []))
        if begun and g.e["state"] == TITLE:
            break
    g.run(60)
    return g, {"title": g.e.save()}


def run_group(core, build, shots, tests):
    """Las pruebas de un grupo, en este proceso. Todas empiezan con el título ya cargado en states."""
    g, states = boot(core, build, shots)
    failed, begin = 0, time.time()
    for test in tests:
        try:
            note = test(g, states)
            print(f"  OK    {test.__name__[5:]}" + (f"  ({note})" if note else ""), flush=True)
        except (AssertionError, KeyError, IndexError) as e:
            failed += 1
            print(f"  FALLO {test.__name__[5:]}: {e!r}", flush=True)
    print(f"        cuadros perdidos desde el último arranque de nivel: {g.e['lag_count']}; "
          f"máximo de sprites en una línea: {g.max_line}; {time.time() - begin:.0f} s", flush=True)
    return failed


def groups_of(module):
    """Los grupos de un archivo de pruebas: su lista GROUPS o, si no la tiene, todas sus pruebas juntas."""
    mod = importlib.import_module(module)
    return getattr(mod, "GROUPS", None) or [[f for n, f in vars(mod).items() if n.startswith("test_")]]


def run_modules(modules, core, build, shots=None):
    """Cada grupo de cada archivo en su proceso, varios a la vez. Devuelve cuántas pruebas fallan."""
    jobs = [(m, i) for m in modules for i in range(len(groups_of(m)))]

    def one(job, limit=GROUP_LIMIT):
        args = [sys.executable, __file__, core, "--build", str(build), "--module", job[0], "--group", str(job[1])]
        if shots:
            args += ["--shots", str(shots)]
        try:
            return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", timeout=limit)
        except subprocess.TimeoutExpired as e:
            text = e.stdout or ""                             # en Windows llega ya como texto
            text = text if isinstance(text, str) else text.decode("utf-8", "replace")
            return subprocess.CompletedProcess(args, 1, text + f"  FALLO: el grupo {job[1]} no termina en {limit} s\n")
    failed = 0
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) * 3 // 4)) as pool:
        for job, done in zip(jobs, pool.map(one, jobs)):
            module = job[0]
            if "no termina en" in done.stdout:      # con la máquina cargada o en Mesen, que va a la mitad
                done = one(job, 3 * GROUP_LIMIT)
            print(f"{module}:\n{done.stdout}", flush=True)
            failed += done.returncode != 0 if done.returncode < 0 else done.returncode
    return failed


def main():
    ap = argparse.ArgumentParser(description="Uso interno: un grupo de pruebas en este proceso.")
    ap.add_argument("core")
    ap.add_argument("--build", type=Path, default=ROOT / "build")
    ap.add_argument("--shots", type=Path)
    ap.add_argument("--module", required=True)
    ap.add_argument("--group", type=int, required=True)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(run_group(args.core, args.build, args.shots, groups_of(args.module)[args.group]))


if __name__ == "__main__":
    main()
