#!/usr/bin/env python3
"""Prueba la ROM construida en un núcleo libretro, leyendo y escribiendo la RAM de la NES.

    python tests/playtest.py [fceumm|mesen|nestopia] [--shots CARPETA] [--build CARPETA]

Las pruebas de recorrido usan estados guardados: si un movimiento falla, se vuelve atrás.
Cada grupo corre en su propio proceso, a la vez que los demás.
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import art  # noqa: E402
from emu import Emu  # noqa: E402

TITLE, INTRO, PLAY, PAUSE, GAMEOVER, VICTORY = range(6)
WALKER, DRONE, TURRET, GUARD, CRYSTAL, HEALTH = 1, 2, 3, 4, 11, 12
B_INTRO, B_IDLE = 1, 2
B_SHOOT, B_SHOCK, B_WARN, B_CHARGE, B_LEAP, B_RAGE, B_DYING = 3, 4, 5, 6, 7, 0x80, 0x81
MAX_OBJ, EBULLETS = 10, 5


class Game:
    def __init__(self, core, build, shots):
        self.e = Emu(core, build / "crimson_requiem.nes", build / "symbols.txt")
        self.shots, self.max_line = shots, 0
        self.rom_bytes = (build / "crimson_requiem.nes").read_bytes()[16:]

    def shot(self, name):
        if self.shots:
            self.e.screenshot(self.shots / f"{name}.png")

    def run(self, frames, *buttons):
        for _ in range(frames):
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
        """Lo que hay en esa dirección en el banco del nivel actual."""
        return self.rom_bytes[self.e["world"] * 0x2000 + self.e.symbols[name] - 0xA000:][:count]

    def objects(self, *kinds):
        base = self.e.symbols["o_type"]
        return [i for i in range(MAX_OBJ) if self.e.ram[base + i] in kinds]

    def clear_enemies(self):
        for i in self.objects(*range(1, CRYSTAL)):
            self.e[self.e.symbols["o_type"] + i] = 0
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
                                               and self.e["py", 2] < 200 and self.e["hp"] == 16):
                return
        raise AssertionError("Aria no reapareció")


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


# ---------------------------------------------------------------- pruebas
def test_title(g, states):
    g.run(90)
    check(g.e["state"] == TITLE, "no arranca en el título")
    check(g.e.audio_peak > 1000, "el título no suena")
    g.shot("01_title")
    states["title"] = g.e.save()


def test_start(g, states):
    g.e.press("START", 60)
    check(g.e["state"] == INTRO, f"START no lleva a la presentación (estado {g.e['state']})")
    g.shot("02_intro")
    for _ in range(600):
        g.run(1)
        if g.e["state"] == PLAY:
            break
    g.run(90)                 # pasa la invulnerabilidad inicial
    check(g.e["state"] == PLAY, "no se llega al nivel")
    check((g.e["hp"], g.e["lives"], g.e["checkpoint"]) == (16, 3, 0), "vida o vidas iniciales mal")
    g.shot("03_level")
    states["start"] = g.e.save()


def start_level(g, states, level, checkpoint=0):
    """Empieza en ese nivel, con la partida recién estrenada."""
    g.e.load(states["title"])
    g.e.press("START", 60)
    check(g.e["state"] == INTRO, "START no lleva a la presentación")
    g.e["world"], g.e["checkpoint"] = level - 1, checkpoint
    wait_play(g)
    g.run(90)
    return g.e.save()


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


def test_art(g, states):
    """Lo que se ve en pantalla es lo que hay en assets/art: detecta páginas de gráficos mal puestas."""
    files = {b.name: b for f in ("sprites.txt", "foes.txt") for b in art.parse(ROOT / "assets" / "art" / f)[2]}
    names = {WALKER: ("W0", "W1"), DRONE: ("D0", "D1"), TURRET: ("T0", "T1"), CRYSTAL: ("crystal0", "crystal1"),
             HEALTH: ("health",), HEALTH + 1: ("surge",), HEALTH + 2: ("oneup",), HEALTH + 3: ("beacon_off", "beacon_on")}
    e, seen = g.e, set()
    for level in (1, 2):
        start = start_level(g, states, level)
        x, y = e["px", 2] - 11 - e["cam_x", 2], e["py", 2] + 28
        check(any(looks_like(g, files[f"aria_idle{i}"], x, y, False) for i in (0, 1)),
              f"nivel {level}: Aria no se parece a su dibujo")
        for baliza in range(4):
            e.load(start)
            if baliza:
                g.die(checkpoint=baliza)
                g.run(90)
            e["py", 2], e["pvy", 2] = 8, 0         # Aria arriba, para que no tape nada
            g.run(1)
            cam = e["cam_x", 2]
            fields = ("o_type", "o_x", "o_xh", "o_y", "o_dir", "o_state")
            found = [[e[e.symbols[n] + i] for n in fields] for i in g.objects(*names)]
            g.run(1)                      # la pantalla enseña lo que se calculó en el cuadro anterior
            for kind, x, high, y, flip, state in found:
                x += 256 * high - cam
                blocks = [files[n] for n in names[kind]]
                if not 8 <= x <= 248 - blocks[0].width or y < 48 or state:
                    continue
                check(any(looks_like(g, b, x, y + 32, kind < CRYSTAL and flip == 0) for b in blocks),
                      f"nivel {level}, baliza {baliza}: el objeto {names[kind][0]} de x={x} no se parece a su dibujo")
                seen.add(kind)
    kinds = [names[k][0] for k in sorted(seen)]
    check({"W0", "T0", "crystal0", "beacon_off"} <= set(kinds), f"solo se han visto {kinds}")
    return "comparados " + ", ".join(kinds)


def test_cartridge(g, states):
    """El nivel se copia a la RAM del cartucho, el marcador no se mueve con el scroll y la música cambia de banco."""
    e = g.e
    for level in (1, 2):
        start_level(g, states, level)
        rows = g.level_data("level_map", 192 * 13)
        got = [bytes(e[0x6000 + 16 * c + r] for r in range(13)) for c in range(192)]
        check(got == [rows[13 * c:13 * c + 13] for c in range(192)], f"el mapa del nivel {level} no llega entero a la RAM")
        check(e["prg_b"] == level - 1 and e["prg_a"] == e.symbols["BANK_SCREENS"], "bancos de programa mal puestos")

    def lines(first, last):
        data, _, h, pitch = e.raw
        top = (240 - h) // 2
        return data[(first - top) * pitch:(last - top) * pitch]
    e.load(states["start"])
    for i in range(MAX_OBJ):              # sin enemigos ni cristales que cambien el marcador
        e[e.symbols["o_type"] + i] = 0
    g.run(1)
    hud, field = lines(12, 30), lines(32, 230)
    for _ in range(40):
        hold(g, 1, "RIGHT")
        check(lines(12, 30) == hud, "el marcador se mueve con el nivel")
    check(e["cam_x", 2] > 20 and lines(32, 230) != field, "el nivel no se desplaza")


def test_movement(g, states):
    g.e.load(states["start"])
    g.clear_enemies()
    x0 = g.e["px", 2]
    g.run(2, "RIGHT")
    check(0 < g.e["pvx", 2] < 0x140, "no hay aceleración")
    g.run(10, "RIGHT")
    walk = g.e["pvx", 2]
    g.run(18, "RIGHT")
    run = g.e["pvx", 2]
    check((walk, run) == (0x140, 0x220), f"velocidades andar/correr: {walk:#x}/{run:#x}")
    g.run(1)
    g.run(3, "RIGHT")
    check(g.e["pvx", 2] == 0x220, "soltar la dirección un cuadro corta la carrera")
    g.run(3)
    check(0 < g.e["pvx", 2] < run, "no hay frenada gradual")
    g.run(40)
    check(g.e["pvx", 2] == 0 and g.e["px", 2] > x0 + 60, "no se detiene")
    g.run(10, "LEFT")
    check(g.e["facing"] == 1, "no mira a la izquierda")


def test_jump(g, states):
    heights = []
    for hold in (30, 3):
        g.e.load(states["start"])
        g.clear_enemies()
        ground, top = g.e["py", 2], g.e["py", 2]
        for frame in range(80):
            g.run(1, *(["A"] if frame < hold else []))
            top = min(top, g.e["py", 2])
        check(g.e["py", 2] == ground and g.e["grounded"] == 1, "no aterriza donde saltó")
        heights.append(ground - top)
    check(heights[0] >= 48 and heights[0] - heights[1] >= 20, f"salto variable: {heights}")
    return f"salto largo {heights[0]} px, corto {heights[1]} px"


def drawn(g, metasprite):
    """Dice si el primer tile de ese metasprite está ahora en pantalla."""
    tile = g.rom(metasprite, 4)[3]
    return any(g.e.ram[i] < 239 and g.e.ram[i + 1] == tile for i in range(0x200, 0x300, 4))


def test_landing(g, states):
    e = g.e
    stand_at(g, states, 170)
    base = e.symbols["f_type"]
    check(all(e.ram[base + i] == 0 for i in range(6)), "en reposo hay efectos")

    hold(g, 20, "A")
    frames = 0
    while not e["grounded"] and frames < 60:
        hold(g, 1)
        frames += 1
    check(e["grounded"] == 1, "no aterriza tras el salto")
    types = [e.ram[base + i] for i in range(6)]
    check(types.count(4) == 2 and all(t in (0, 4) for t in types),
          f"efectos de la caída: {types} (deben ser justo 2 de polvo)")
    check(e.ram[e.symbols["sfx_on"] + 1] == 1, "la caída no suena en el canal de ruido")
    g.run(1)
    check(drawn(g, "ms_dust0") or drawn(g, "ms_dust1"), "el polvo no se dibuja")
    hold(g, 30)
    check(all(e.ram[base + i] == 0 for i in range(6)), "el polvo de la caída no desaparece")

    e["py", 2], e["pvy", 2], e["grounded"] = 140, 0, 0
    noisy = False
    for _ in range(12):
        hold(g, 1)
        noisy |= e.ram[e.symbols["sfx_on"] + 1] == 1
    check(not noisy, "un escalón bajo suena como una caída")
    check(e["grounded"] == 1 and all(e.ram[base + i] == 0 for i in range(6)),
          "el escalón bajo deja efectos o no aterriza")


def test_shots(g, states):
    g.e.load(states["start"])
    g.clear_enemies()
    base, most = g.e.symbols["s_type"], 0
    for _ in range(6):
        g.run(2, "B")
        g.run(2)
        most = max(most, sum(1 for i in range(3) if g.e.ram[base + i]))
    check(most == 3, f"disparos normales simultáneos: {most} (debe ser 3)")
    g.run(120)
    g.run(75, "B")
    g.shot("04_charging")
    g.run(3)
    check(g.e.ram[base + 3] == 3, "no sale el disparo cargado")
    g.shot("05_charged_shot")


def test_combat(g, states):
    g.e.load(states["start"])
    check(g.objects(WALKER), "no hay caminante al inicio")
    for _ in range(60):
        g.run(2, "B")
        g.run(8)
        if not g.objects(WALKER):
            break
    check(not g.objects(WALKER), "los disparos no destruyen al caminante")
    check(g.e["hp"] == 16, "Aria recibió daño disparando de lejos")

    g.e.load(states["start"])
    for _ in range(600):
        g.run(1)
        if g.e["hp"] < 16:
            break
    hp = g.e["hp"]
    check(hp < 16 and g.e["invuln"] > 0, "el contacto no hace daño o no da invulnerabilidad")
    check(g.e["pvx", 2] != 0, "no hay retroceso")
    g.shot("06_hurt")
    g.run(40)
    check(g.e["hp"] == hp, "daño durante la invulnerabilidad")


def test_items(g, states):
    g.e.load(states["start"])
    g.clear_enemies()
    g.run(70, "RIGHT")
    check(g.e["crystals"] == 2, f"cristales recogidos: {g.e['crystals']}")


def test_pause(g, states):
    g.e.load(states["start"])
    g.e.press("START", 10)
    check(g.e["state"] == PAUSE, "START no pausa")
    x = g.e["px", 2]
    g.run(30, "RIGHT")
    check(g.e["px", 2] == x, "el juego avanza en pausa")
    g.shot("07_pause")
    g.e.press("START", 10)
    check(g.e["state"] == PLAY, "START no quita la pausa")


def test_death_and_gameover(g, states):
    g.e.load(states["start"])
    g.die()
    check((g.e["lives"], g.e["hp"], g.e["px", 2]) == (2, 16, 83), "reaparición al inicio mal")
    g.run(60)
    g.die(checkpoint=2)
    check(g.e["lives"] == 1 and g.e["px", 2] > 2000, f"checkpoint 2: px={g.e['px', 2]}")
    g.run(30)
    g.shot("08_checkpoint2")
    g.die()
    check(g.e["state"] == GAMEOVER, f"sin vidas no hay GAME OVER (estado {g.e['state']})")
    g.run(120)
    g.shot("09_gameover")
    saved = g.e.save()
    g.e["crystals"] = 7
    g.e.press("START", 10)
    wait_play(g)
    got = [g.e[k] for k in ("lives", "crystals", "checkpoint")]
    check(got == [3, 0, 2] and g.e["px", 2] > 2000, f"continuar tras GAME OVER: {got}, px={g.e['px', 2]}")
    g.e.load(saved)
    g.e.press("SELECT", 90)
    check(g.e["state"] == TITLE, "SELECT no vuelve al título desde GAME OVER")


# Movimientos del explorador: (botones, cuadros con ellos, botones después, cuadros)
MOVES = [
    (("RIGHT",), 12, (), 0),
    (("RIGHT", "A"), 26, ("RIGHT",), 18),
    (("RIGHT", "A"), 7, ("RIGHT",), 14),
    (("A",), 16, ("RIGHT",), 24),
    (("DOWN",), 2, ("DOWN", "A"), 40),
    ((), 16, (), 0),
    (("LEFT",), 10, (), 0),
    (("LEFT", "A"), 24, ("LEFT",), 12),
]


def wait_play(g):
    """Pasa la tarjeta de nivel y deja a Aria lista para jugar."""
    for _ in range(600):
        g.run(1)
        if g.e["state"] == PLAY:
            return
    raise AssertionError(f"no empieza el nivel (estado {g.e['state']})")


def explore(g, start):
    """Recorre un nivel sin enemigos hasta el jefe. Devuelve la partida guardada allí y los movimientos probados."""
    g.e.load(start)
    seen, tried, best = set(), 0, 0
    stack = [(g.e.save(), 0)]
    while stack:
        state, move = stack.pop()
        if move >= len(MOVES):
            continue
        stack.append((state, move + 1))
        g.e.load(state)
        hold, n, then, m = MOVES[move]
        ok = True
        for frame in range(n + m):
            g.clear_enemies()
            g.run(1, *(hold if frame < n else then))
            if g.e["hp"] < 16 or g.e["dead_timer"]:
                ok = False
                break
        tried += 1
        check(tried < 60000, f"sin camino: lo más lejos fue x={best}")
        if not ok:
            continue
        for _ in range(40):   # deja terminar el salto antes de puntuar
            if g.e["grounded"]:
                break
            g.clear_enemies()
            g.run(1)
        if not g.e["grounded"] or g.e["hp"] < 16 or g.e["dead_timer"]:
            continue
        if g.e["boss_state"]:
            check(g.e["checkpoint"] == 3, f"no se activaron los checkpoints: {g.e['checkpoint']}")
            return g.e.save(), tried
        key = (g.e["px", 2] // 12, g.e["py", 2] // 8)
        if key in seen:
            continue
        seen.add(key)
        if g.e["px", 2] > best:
            best = g.e["px", 2]
        stack.append((g.e.save(), 0))
    raise AssertionError(f"sin camino: lo más lejos fue x={best}")


def test_level_completable(g, states):
    """Recorre el nivel sin enemigos: la geometría debe poder pasarse sin recibir daño."""
    _, tried = explore(g, states["start"])
    return f"{tried} movimientos probados, 3 checkpoints"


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


def test_boss(g, states):
    reach_arena(g, states, 1)
    g.run(100)
    g.shot("10_boss")
    g.e.load(states["arena1"])
    seen = fight(g, cheat=False)
    note = f"el bot gana sin trampas con {g.e['hp']}/16 de vida"
    if g.e["state"] != VICTORY:
        note = f"el bot sin trampas NO gana (jefe {g.e['boss_hp']}/48); con invulnerabilidad sí"
        g.e.load(states["arena1"])
        seen = fight(g, cheat=True)
    check(g.e["state"] == VICTORY, f"no hay victoria (estado {g.e['state']}, jefe {g.e['boss_hp']})")
    check({B_SHOOT, B_SHOCK, B_CHARGE, B_LEAP, B_RAGE, B_DYING} <= seen, f"ataques vistos: {sorted(seen)}")
    g.run(300)
    g.shot("13_victory")
    g.e["lives"] = 5
    g.e["crystals"] = 7
    g.e.press("START", 90)
    wait_play(g)
    got = [g.e[k] for k in ("world", "checkpoint", "boss_state", "lives", "crystals")]
    check(got == [1, 0, 0, 5, 7], f"la victoria del primer mundo no lleva al segundo: {got}")
    check(g.e["chr_r"] == g.level_data("level_bg", 1)[0], "la catedral no usa sus gráficos")
    g.run(60)                 # deja terminar el fundido
    pal, song = g.e.symbols["pal_buf"], g.e.symbols["mus_start"]
    check(bytes(g.e.ram[pal:pal + 32]) == g.level_data("level_palette", 32), "la catedral no usa su paleta")
    check(bytes(g.e.ram[song:song + 8]) == g.rom("song_CATHEDRAL", 9)[1:], "la catedral no usa su música")
    g.shot("14_world2")
    return note


def test_second_world(g, states):
    """Recorre la catedral sin enemigos: la geometría debe poder pasarse sin recibir daño."""
    states["arena2"], tried = explore(g, start_level(g, states, 2))
    g.run(100)
    check(g.e[g.e.symbols["chr_r"] + 4] == g.level_data("level_boss_chr", 1)[0], "la arena no pone los dibujos del jefe")
    g.shot("15_boss2")
    return f"{tried} movimientos probados, 3 checkpoints"


def test_second_world_retry(g, states):
    """En la catedral se reaparece y se continúa en su propia baliza."""
    e = g.e
    start_level(g, states, 2)
    e["lives"] = 2
    g.die(checkpoint=2)
    x = e["px", 2]
    check(e["world"] == 1 and e["lives"] == 1 and 1500 < x < 1600, f"baliza 2: mundo {e['world']}, px={x}")
    hold(g, 40)
    check(e["grounded"] == 1 and e["hp"] == 16, "la baliza 2 no deja a Aria a salvo en el suelo")
    g.die()
    check(e["state"] == GAMEOVER, f"sin vidas no hay GAME OVER (estado {e['state']})")
    g.run(120)
    e.press("START", 10)
    wait_play(g)
    got = [e[k] for k in ("world", "checkpoint", "lives")]
    check(got == [1, 2, 3] and e["px", 2] == x, f"continuar en la catedral: {got}, px={e['px', 2]}")


def test_ending(g, states):
    """El jefe de la catedral cae y Start vuelve al título con la partida limpia."""
    reach_arena(g, states, 2)
    check(g.e["boss_rage"] == 1, "el centinela negro no empieza enfurecido")
    fight(g, cheat=True)
    check(g.e["state"] == VICTORY, f"no hay victoria final (estado {g.e['state']})")
    g.run(300)
    g.shot("16_ending")
    g.e.press("START", 90)
    check(g.e["state"] == TITLE, "el final no vuelve al título")
    g.e.press("START", 10)
    wait_play(g)
    fresh = [g.e[k] for k in ("world", "lives", "hp", "crystals", "checkpoint", "boss_state")]
    check(fresh == [0, 3, 16, 0, 0, 0], f"la partida tras el final no empieza de cero: {fresh}")


def hold(g, frames, *buttons):
    """Mantiene los botones sin enemigos que estorben."""
    for _ in range(frames):
        g.clear_enemies()
        g.run(1, *buttons)


def stand_at(g, states, x):
    """Deja a Aria quieta en el suelo en x, con la cámara ya colocada."""
    e = g.e
    e.load(states["start"])
    cur = e["px", 2]
    while cur != x:
        cur = min(cur + 4, x) if cur < x else max(cur - 4, x)
        e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = cur, 100, 0, 0
        e["invuln"], e["hp"] = 60, 16
        hold(g, 1)
    hold(g, 60)
    e["invuln"] = 0


def put_enemy(g, kind, x, y, hp=2, direction=1, **extra):
    """Coloca un objeto en el hueco 0 y devuelve una función que lee sus campos por nombre."""
    e = g.e
    fields = dict(o_type=kind, o_x=x & 255, o_xh=x >> 8, o_xsub=0, o_y=y, o_base=y, o_hp=hp, o_dir=direction,
                  o_timer=0, o_flash=0, o_spawn=0xFF, o_state=0)
    fields.update(extra)
    for name, value in fields.items():
        e[e.symbols[name]] = value
    return lambda name: e.ram[e.symbols[name]]


def test_drone_dive(g, states):
    e = g.e
    stand_at(g, states, 170)
    read = put_enemy(g, DRONE, 185, 100)
    n = 0
    for _ in range(60):
        g.run(1)
        if read("o_state") == 1:
            n += 1
        elif n:
            break
    check(18 <= n <= 21, f"el aviso del dron dura {n} cuadros (entre 18 y 21)")
    hit = False
    for _ in range(60):
        g.run(1)
        if e["hp"] < 16:
            hit = True
            break
    check(hit, "el dron en picado no hace daño")
    dived = False
    for _ in range(200):
        e["invuln"] = 60
        g.run(1)
        if read("o_state") == 0 and 86 <= read("o_y") <= 114:
            dived = True
            break
    check(dived, "el dron no vuelve a patrullar por arriba")
    return f"aviso de {n} cuadros"


def test_turret_warning(g, states):
    e = g.e
    stand_at(g, states, 170)
    read = put_enemy(g, TURRET, 250, 160, hp=4)
    n, fired = 0, False
    for _ in range(60):
        e["invuln"] = 60
        g.run(1)
        if read("o_xsub") > 0:
            n += 1
        if any(e.ram[e.symbols["e_type"] + i] for i in range(EBULLETS)):
            fired = True
            break
    check(fired, "la torreta no dispara")
    check(18 <= n <= 21, f"el aviso de la torreta dura {n} cuadros (entre 18 y 21)")


def test_walker_direction(g, states):
    e = g.e
    e.load(states["start"])
    walkers = g.objects(WALKER)
    check(walkers and e.ram[e.symbols["o_dir"] + walkers[0]] == 1, "el andante inicial no mira a Aria")
    stand_at(g, states, 760)
    for i in range(e.symbols["MAX_SPAWNS"]):
        e[e.symbols["spawn_state"] + i] = 0
    while not g.objects(WALKER) and e["px", 2] > 420:
        e["px", 2] -= 4
        e["py", 2], e["pvx", 2], e["pvy", 2] = 60, 0, 0
        e["invuln"] = 60
        g.run(1)
    walkers = g.objects(WALKER)
    check(walkers, "no aparece ningún andante al acercarse")
    check(e.ram[e.symbols["o_dir"] + walkers[0]] == 0, "el andante no camina hacia Aria")


def test_guard_shield(g, states):
    e = g.e

    def guard_read(direction):
        return put_enemy(g, GUARD, 250, 144, hp=3, direction=direction)

    stand_at(g, states, 170)
    read = guard_read(1)
    g.run(2, "B")
    for _ in range(30):
        e["invuln"] = 60
        g.run(1)
    check(read("o_hp") == 3 and read("o_state") == 0, "el disparo normal atraviesa el escudo del guardián")
    check(not any(e.ram[e.symbols["s_type"] + i] for i in range(4)), "quedan disparos vivos tras el escudo")

    stand_at(g, states, 170)
    read = guard_read(1)
    g.run(75, "B")
    for _ in range(30):
        e["invuln"] = 60
        g.run(1)
    check(read("o_state") == 1 and read("o_hp") == 3, "el cargado no rompe el escudo sin quitar vida")

    g.run(2, "B")
    for _ in range(30):
        e["invuln"] = 60
        g.run(1)
    check(read("o_hp") == 2, "sin escudo el disparo normal no daña")

    stand_at(g, states, 170)
    read = guard_read(0)
    g.run(2, "B")
    for _ in range(22):
        e["invuln"] = 60
        g.run(1)
    check(read("o_hp") == 2 and read("o_state") == 0, "por la espalda no hace daño o rompe el escudo")


def test_loot_falls(g, states):
    e = g.e
    stand_at(g, states, 170)
    read = put_enemy(g, CRYSTAL, 230, 60, hp=0, o_timer=240)
    for _ in range(90):
        e["invuln"] = 60
        g.run(1)
    check(read("o_y") == 160, f"el cristal no apoya en el suelo: y={read('o_y')}")
    for _ in range(160):
        e["invuln"] = 60
        g.run(1)
    check(read("o_type") == 0, "el cristal no desaparece a los 4 segundos")


def test_crouch(g, states):
    e = g.e
    stand_at(g, states, 170)
    hold(g, 5, "DOWN")
    check(e["duck"] == 1 and e["p_frame"] == 18, "no se agacha o el frame del sprite no es 18")
    x = e["px", 2]
    hold(g, 30, "DOWN", "RIGHT")
    check(e["px", 2] == x, "agachada camina")
    hold(g, 3, "DOWN", "LEFT")
    check(e["facing"] == 1, "agachada no puede girarse")
    hold(g, 3)
    check(e["duck"] == 0, "no se levanta al soltar DOWN")

    stand_at(g, states, 170)
    hold(g, 3, "DOWN")
    hold(g, 1, "DOWN", "B")
    y = e.ram[e.symbols["s_y"]]
    check(y == 166, f"altura del disparo agachada: {y} (debe ser 166)")

    hit = {}
    for held in ((), ("DOWN",)):
        stand_at(g, states, 170)
        hold(g, 4, *held)
        x = e["px", 2]
        for name, value in (("e_type", 1), ("e_x", x & 255), ("e_xh", x >> 8), ("e_y", 152),
                            ("e_vxl", 0), ("e_vxh", 0), ("e_vyl", 0), ("e_vyh", 0)):
            e[e.symbols[name]] = value
        e["invuln"] = 0
        g.run(1, *held)
        hit[held] = e["hp"] < 16
    crouch_hit = hit[("DOWN",)]
    check(hit[()] and not crouch_hit, f"bala a la altura del pecho: de pie {hit[()]}, agachada {crouch_hit}")


def test_slide(g, states):
    e = g.e
    stand_at(g, states, 170)
    x0 = e["px", 2]
    hold(g, 2, "DOWN")
    hold(g, 1, "DOWN", "A")
    check(e["pvx", 2] == 0x280, f"velocidad de derrape: {e['pvx', 2]:#x} (debe ser 0x280)")
    frames = 0
    while e["slide_timer"] and frames < 80:
        hold(g, 1, "DOWN")
        frames += 1
    dist = e["px", 2] - x0
    check(60 <= dist <= 72, f"distancia del derrape: {dist} px (entre 60 y 72)")

    stand_at(g, states, 170)
    hold(g, 2, "DOWN")
    hold(g, 1, "DOWN", "A")
    hold(g, 6, "DOWN")
    hold(g, 4, "A")
    check(e["pvy", 2] >= 0x8000 and e["duck"] == 0, "el salto no cancela el derrape")

    stand_at(g, states, 170)
    hold(g, 2, "DOWN")
    hold(g, 1, "DOWN", "A")
    hold(g, 3, "DOWN")
    x = e["px", 2]
    for name, value in (("e_type", 1), ("e_x", (x + 4) & 255), ("e_xh", (x + 4) >> 8), ("e_y", 168),
                        ("e_vxl", 0), ("e_vxh", 0), ("e_vyl", 0), ("e_vyh", 0)):
        e[e.symbols[name]] = value
    g.run(2)                  # la bala golpea en un cuadro y el derrape se corta en el siguiente
    check(e["hp"] < 16 and e["slide_timer"] == 0, "el golpe no corta el derrape")
    hold(g, 60)
    check(e["duck"] == 0 and e["grounded"] == 1, "tras el golpe no vuelve a estar quieta en el suelo")
    return f"derrape de {dist} px"


def test_slide_tunnel(g, states):
    e = g.e
    stand_at(g, states, 300)
    hold(g, 60, "RIGHT")
    check(e["px", 2] <= 347, f"de pie atraviesa el túnel: px={e['px', 2]}")
    hold(g, 2, "DOWN")
    hold(g, 1, "DOWN", "A")
    risen = False
    for _ in range(75):
        hold(g, 1)
        if e["duck"] == 0:
            risen = True
            break
    check(risen and 480 <= e["px", 2] <= 500, f"no se levanta al salir del túnel: px={e['px', 2]}")

    stand_at(g, states, 300)
    hold(g, 60, "RIGHT")
    hold(g, 2, "DOWN")
    hold(g, 1, "DOWN", "A")
    hold(g, 22)
    hold(g, 10, "A")
    check(e["duck"] == 1 and e["py", 2] == 148 and 360 < e["px", 2] < 470,
          f"bajo el techo se levanta o salta: duck={e['duck']}, py={e['py', 2]}, px={e['px', 2]}")
    hold(g, 2, "LEFT")
    check(e["facing"] == 1 and e["pvx", 2] >= 0x8000, "no puede dar la vuelta dentro del túnel")


def test_slide_gate(g, states):
    e = g.e
    stand_at(g, states, 2330)
    hold(g, 40, "RIGHT")
    for _ in range(3):        # tres intentos de saltarla
        hold(g, 30, "RIGHT", "A")
        hold(g, 20, "RIGHT")
    check(e["px", 2] <= 2358, f"de pie atraviesa la compuerta: px={e['px', 2]}")
    hold(g, 2, "DOWN")
    hold(g, 1, "DOWN", "A")
    hold(g, 80)
    check(e["px", 2] >= 2464, f"el derrape no cruza la compuerta: px={e['px', 2]}")


def test_spikes(g, states):
    e = g.e
    stand_at(g, states, 1220)
    e["hp"] = 16
    before = e["hp"]
    n = 0
    while e["hp"] == before and n < 40:
        hold(g, 1)
        n += 1
    check(e["hp"] == 8, f"las púas dejan a {e['hp']} de vida (deben dejar 8)")


def test_capsule_returns(g, states):
    e = g.e
    e.load(states["start"])
    n = e["spawn_end"]
    types = [e[e.symbols["spawn_type"] + i] for i in range(n)]
    check(HEALTH in types, "el nivel no tiene ninguna cápsula de corazón")
    for i in range(n):
        e[e.symbols["spawn_state"] + i] = 3
    g.die()
    for i in range(n):
        state = e.ram[e.symbols["spawn_state"] + i]
        if types[i] == HEALTH:
            check(state != 3, f"la cápsula {i} no vuelve tras morir")
        else:
            check(state == 3, f"lo recogido {i} vuelve tras morir")


# ---------------------------------------------------------------- casos límite (hallados en QA)
def arena(g, states):
    """La pelea, con el jefe ya en el suelo y sin atacar todavía."""
    reach_arena(g, states, 1)
    for _ in range(300):
        if g.e["boss_state"] != B_INTRO:
            return g.e
        g.run(1)
    raise AssertionError("el jefe no termina de entrar")


def put_shot(e, slot, kind, x, y):
    """Coloca un disparo de Aria que vuela hacia la derecha."""
    for name, value in (("s_type", kind), ("s_x", x & 255), ("s_xh", x >> 8), ("s_y", y), ("s_dir", 0)):
        e[e.symbols[name] + slot] = value


def test_double_ko(g, states):
    e = arena(g, states)
    e["boss_hp"] = e["lives"] = 1
    put_shot(e, 0, 1, e["boss_x", 2] - 16, e["boss_y", 2] + 16)
    e["py", 2] = 220          # Aria cae con su disparo en vuelo
    g.run(600)
    check(e["state"] == VICTORY, f"doble KO: el jefe cae pero se pierde la victoria (estado {e['state']})")


def test_boss_left_edge(g, states):
    e = arena(g, states)
    hits = 0
    for _ in range(2000):
        e["px", 2], e["py", 2] = e["cam_x", 2] + 4, 148
        e["pvx", 2] = e["pvy", 2] = 0
        e["invuln"] = e["hurt_timer"] = 0
        e["hp"] = 16
        for i in range(EBULLETS):
            e[e.symbols["e_type"] + i] = 0
        g.run(1)
        hits += e["hp"] == 12          # el cuerpo quita 4; el disparo 2 y la onda 3
    check(hits, "la embestida no alcanza el borde izquierdo: rincón seguro")


def test_shake(g, states):
    e = arena(g, states)
    e["shake"] = 20
    groups = {}
    for _ in range(8):
        e["invuln"], e["hp"] = 0, 16
        g.run(1)
        groups.setdefault(e["scroll_x"], set()).add(e.ram[0x200 + 4 + 3])
    check(set(groups) == {0, 253}, f"valores de scroll_x con temblor: {sorted(groups)}")
    check(all(len(v) == 1 for v in groups.values()), "el sprite no tiembla una sola cantidad fija")
    check(next(iter(groups[253])) == next(iter(groups[0])) + 3,
          "el temblor no desplaza el sprite 3 px a la izquierda")


def test_boss_rage(g, states):
    e = arena(g, states)
    e["boss_hp"] = 25
    put_shot(e, 0, 1, e["boss_x", 2] + 6, e["boss_y", 2] + 16)
    g.run(3)
    check(e["boss_state"] == B_RAGE and e["boss_rage"] == 1 and e["boss_hp"] == 24,
          f"a media vida no se enfurece: estado {e['boss_state']}, furia {e['boss_rage']}, vida {e['boss_hp']}")
    e["boss_flash"] = 0       # sin la gracia del golpe anterior: solo protege la furia
    put_shot(e, 0, 1, e["boss_x", 2] + 6, e["boss_y", 2] + 16)
    g.run(3)
    check(e["boss_hp"] == 24, "la furia no protege del daño")
    g.run(70)
    check(e["boss_state"] != B_RAGE and e.ram[e.symbols["pal_buf"]] == 6,
          f"no sale de la furia con el cielo rojo: estado {e['boss_state']}, paleta {e.ram[e.symbols['pal_buf']]}")
    leaps = False
    for _ in range(60):
        e["hp"] = 16
        g.run(1)
        if e["boss_state"] == B_LEAP:
            leaps = True
            break
    check(leaps, "el primer ataque de la furia no es el salto")


def leap(g, states, distance):
    """Prepara el salto con Aria en el suelo a distance px a la izquierda del jefe."""
    e = arena(g, states)
    e["boss_rage"], e["boss_attack"] = 1, 0
    e["boss_state"], e["boss_timer"] = B_IDLE, 1
    e["boss_x", 2] = 2990
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = 2990 - distance, 148, 0, 0
    e["facing"], e["invuln"], e["hp"] = 0, 0, 16
    for _ in range(60):
        if e["boss_state"] == B_LEAP and e["boss_timer"] == 24:
            break
        e["hp"], e["invuln"] = 16, 0
        g.run(1)
    return e


def test_boss_leap(g, states):
    e = leap(g, states, 100)
    hit = False
    for _ in range(70):
        g.run(1)
        if e["hp"] < 16:
            hit = True
            break
    check(hit, "el salto no golpea a Aria quieta")

    e = leap(g, states, 100)
    n = 0
    while e["boss_y", 2] >= 100 and n < 30:
        e["hp"] = 16
        g.run(1)
        n += 1
    check(e["boss_y", 2] < 100, "el jefe no llega a ponerse por encima de Aria")
    g.run(2, "DOWN")
    g.run(1, "DOWN", "A")
    for _ in range(40):
        g.run(1)
    check(e["hp"] == 16 and e["px", 2] > e["boss_x", 2],
          f"derrapando no pasa por debajo del salto: hp={e['hp']}, px={e['px', 2]}, jefe {e['boss_x', 2]}")


def test_boss_volley(g, states):
    results = {}
    for held in ((), ("DOWN",)):
        e = arena(g, states)
        for i in range(EBULLETS):
            e[e.symbols["e_type"] + i] = 0
        e["px", 2], e["py", 2] = 2850, 148
        e["hp"], e["invuln"] = 16, 0
        e["boss_state"], e["boss_timer"] = B_IDLE, 250
        g.run(10, *held)
        for name, value in (("e_type", 1), ("e_x", 2900 & 255), ("e_xh", 2900 >> 8), ("e_y", 150),
                            ("e_vxl", 0), ("e_vxh", 254)):
            e[e.symbols[name]] = value
        g.run(40, *held)
        results[held] = e["hp"]
    check(results[()] < 16 and results[("DOWN",)] == 16,
          f"bala a media altura: de pie {results[()]}, agachada {results[('DOWN',)]}")


def test_dying_boss_falls(g, states):
    e = arena(g, states)
    for _ in range(1500):
        e["invuln"] = 60
        g.run(1)
        if e["boss_state"] == B_SHOCK and e["boss_y", 2] < 100:
            break
    e["boss_hp"] = 1
    put_shot(e, 0, 1, e["boss_x", 2] + 6, e["boss_y", 2] + 16)
    g.run(90)
    check(e["boss_state"] == B_DYING and e["boss_y", 2] == 128, f"el jefe explota flotando en y={e['boss_y', 2]}")
    seen = 0
    for _ in range(8):
        g.run(1)
        seen += drawn(g, "boss1.ms_boss_idle")
    check(0 < seen < 8, f"vencido debe parpadear: se ve en {seen} de 8 cuadros")


def test_surge_charge(g, states):
    e = g.e
    e.load(states["start"])
    g.clear_enemies()
    e["surge_timer", 2] = 0x200
    put_shot(e, 3, 3, e["px", 2] + 20, 20)     # el cargado anterior sigue volando
    g.run(32, "B")
    for _ in range(90):
        g.run(1)
        if e[e.symbols["s_type"] + 3] == 3 and e[e.symbols["s_y"] + 3] > 100:
            return
    raise AssertionError("el disparo cargado se pierde si el anterior sigue en pantalla")


def test_charge_sound(g, states):
    e = g.e
    e.load(states["start"])
    g.clear_enemies()
    on = []
    for _ in range(50):
        hold(g, 1, "B")
        on.append(e["sfx_on"])
    starts = [i for i in range(10, 50) if on[i] == 1 and on[i - 1] == 0]
    check(len(starts) == 2, f"arranques del sonido de carga: {starts} (deben ser 2)")
    check(on[starts[0]:starts[1]].count(0) >= 5, f"la carga no calla entre los dos arranques: {on}")


def test_knockback(g, states):
    rises = []
    for held in ((), ("A",)):
        e = g.e
        e.load(states["start"])
        g.clear_enemies()
        x, ground = e["px", 2], e["py", 2]
        for name, value in (("e_type", 1), ("e_x", x & 255), ("e_xh", x >> 8), ("e_y", ground + 8),
                            ("e_vxl", 0), ("e_vxh", 0)):
            e[e.symbols[name]] = value
        g.run(1)
        check(e["hp"] < 16, "la bala no golpea")
        top = ground
        for _ in range(30):
            g.run(1, *held)
            top = min(top, e["py", 2])
        rises.append(ground - top)
    check(rises[0] == rises[1], f"el retroceso cambia al mantener A: {rises} px")


def test_beacon_jump(g, states):
    e = g.e
    e.load(states["start"])
    e["px", 2], e["py", 2] = 950, 60
    for _ in range(260):      # la cámara la alcanza
        g.clear_enemies()
        e["invuln"] = 2
        g.run(1)
    jumped = False
    for _ in range(150):
        g.clear_enemies()
        jumped |= e["px", 2] >= 1008
        g.run(1, *(["RIGHT", "A"] if jumped else ["RIGHT"]))
        if e["px", 2] > 1100:
            break
    check(e["px", 2] > 1100 and e["checkpoint"] == 1, f"la baliza 1 se puede saltar (checkpoint {e['checkpoint']})")


def test_bass(g, states):
    bass = list(g.rom("song_LEVEL_2", 3))
    # instrumento 3 (bajo) y primera nota: E2 escrito -> E3 en la tabla (el triángulo baja una octava)
    check(bass == [0xF0, 3, 16], f"bajo del nivel: {bass}")


GROUPS = [
    (test_title, test_start, test_cartridge, test_movement, test_jump, test_landing, test_shots, test_combat, test_items, test_drone_dive,
     test_turret_warning, test_walker_direction, test_guard_shield, test_loot_falls, test_pause, test_crouch, test_slide,
     test_slide_tunnel, test_slide_gate, test_spikes, test_capsule_returns, test_death_and_gameover, test_surge_charge,
     test_charge_sound, test_knockback, test_beacon_jump, test_bass),
    (test_title, test_start, test_level_completable),
    (test_title, test_boss),
    (test_title, test_double_ko, test_boss_left_edge, test_shake, test_boss_rage),
    (test_title, test_boss_leap, test_boss_volley, test_dying_boss_falls),
    (test_title, test_art, test_second_world_retry),
    (test_title, test_second_world, test_ending),
]


def run_group(core, build, shots, tests):
    g = Game(core, build, shots)
    states, failed, begin = {}, 0, time.time()
    for test in tests:
        try:
            note = test(g, states)
            print(f"  OK    {test.__name__[5:]}" + (f"  ({note})" if note else ""))
        except (AssertionError, KeyError) as e:
            failed += 1
            print(f"  FALLO {test.__name__[5:]}: {e!r}")
    print(f"        cuadros perdidos desde el último arranque de nivel: {g.e['lag_count']}; "
          f"máximo de sprites en una línea: {g.max_line}; {time.time() - begin:.0f} s")
    return failed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("core", nargs="?", default="fceumm")
    ap.add_argument("--build", type=Path, default=ROOT / "build")
    ap.add_argument("--shots", type=Path)
    ap.add_argument("--group", type=int, help="solo ese grupo, en este mismo proceso")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.group is not None:
        sys.exit(run_group(args.core, args.build, args.shots, GROUPS[args.group]))
    jobs = [subprocess.Popen([sys.executable, __file__, *sys.argv[1:], "--group", str(i)], stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, encoding="utf-8") for i in range(len(GROUPS))]
    for job in jobs:
        print(job.communicate()[0], end="")
    failed = sum(job.returncode for job in jobs)
    print(f"{args.core}: " + ("TODO OK" if not failed else f"{failed} pruebas fallan"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
