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
from emu import Emu  # noqa: E402

TITLE, INTRO, PLAY, MENU, GAMEOVER, VICTORY, MODE = range(7)
NORMAL, EASY, HARD = range(3)
CRIMSON, FIRE, ICE, WIND, THUNDER, WATER = range(6)
CRYSTAL, HEALTH, SURGE, ONEUP, BEACON, PAGE = range(12, 18)
PLATFORM = 11                     # M: lo único de los enemigos que no lo es
B_INTRO, B_IDLE = 1, 2
B_SHOOT, B_SHOCK, B_WARN, B_CHARGE, B_LEAP, B_RAGE, B_DYING = 3, 4, 5, 6, 7, 0x80, 0x81
MAX_OBJ, EBULLETS = 10, 8
GROUP_LIMIT = 150                 # segundos: un grupo que tarda más está colgado


def kind(letter):
    """El tipo de objeto de una letra de enemigo del mapa."""
    return "WDTENOQXYZM".index(letter) + 1


WALKER, DRONE, TURRET, GUARD = map(kind, "WDTE")


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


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
        for i in self.objects(*range(1, PLATFORM)):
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


def new_game(g, states, dif=NORMAL):
    """Del título a la tarjeta del primer nivel, con esa dificultad."""
    g.e.load(states["title"])
    g.e.press("START", 60)
    check(g.e["state"] == MODE, "START no lleva a elegir la dificultad")
    if dif:
        g.e.press("UP" if dif == EASY else "DOWN", 6)
    g.e.press("START", 60)
    check(g.e["state"] == INTRO and g.e["dif"] == dif, f"no empieza la partida con la dificultad {dif}")


def start_level(g, states, level, checkpoint=0, dif=NORMAL):
    """Empieza en ese nivel como quien ha llegado jugando: con sus voces y la vida que le toca."""
    new_game(g, states, dif)
    g.e["world"], g.e["reach"], g.e["checkpoint"] = level - 1, level - 1, checkpoint
    wait_play(g)
    g.run(90)                     # pasa la invulnerabilidad inicial
    return g.e.save()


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
    for name, value in (("s_type", kind), ("s_x", x & 255), ("s_xh", x >> 8), ("s_y", y), ("s_dir", 0)):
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


def run_group(core, build, shots, tests):
    """Las pruebas de un grupo, en este proceso. Todas empiezan con el título ya cargado en states."""
    g = Game(core, build, shots)
    g.run(90)
    states, failed, begin = {"title": g.e.save()}, 0, time.time()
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

    def one(job):
        args = [sys.executable, __file__, core, "--build", str(build), "--module", job[0], "--group", str(job[1])]
        if shots:
            args += ["--shots", str(shots)]
        try:
            return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", timeout=GROUP_LIMIT)
        except subprocess.TimeoutExpired as e:
            text = (e.stdout or b"").decode("utf-8", "replace")
            return subprocess.CompletedProcess(args, 1, text + f"  FALLO: el grupo {job[1]} no termina en {GROUP_LIMIT} s\n")
    failed = 0
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) * 3 // 4)) as pool:
        for (module, _), done in zip(jobs, pool.map(one, jobs)):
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
