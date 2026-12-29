#!/usr/bin/env python3
"""Hace las imágenes del README jugando la ROM ya construida: python tools/capturas.py [nombre...]

Las deja en docs/capturas/. Con nombres, solo las que empiecen por alguno: nivel6, voz, enemigo7. Necesita Pillow.
Un nivel nuevo lleva su línea en NIVELES, en JEFES y en ENEMIGOS.
"""
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools")]
import nivel  # noqa: E402
from foes import *  # noqa: E402,F401,F403

OUT = ROOT / "docs" / "capturas"


def play(frames, keys="RIGHT"):
    """Anda, o se queda quieta con keys="", y dispara cada 14 cuadros."""
    return [(1, keys + " B" if f > 20 and f % 14 < 2 else keys) for f in range(1, frames + 1)]


def special(after):
    """El especial, tantos cuadros después de soltarlo."""
    return [(30, ""), (66, "B"), (after, "")]


# Cada escena: la columna del mapa en la que cae Aria y los botones hasta la foto, como (cuadros, botones).
# La voz es la que vence a los de ese nivel.
NIVELES = {
    1: (CRIMSON, [(46, play(52)), (62, play(64)), (105, play(86))]),
    2: (CRIMSON, [(6, play(60)), (42, play(34)), (132, play(34))]),
    3: (FIRE, [(33, play(60)), (78, play(34)), (141, play(60))]),
    4: (ICE, [(17, play(96)), (60, play(86)), (114, play(60))]),
    5: (WIND, [(134, play(54, "")), (78, play(34)), (114, play(48, ""))]),
    6: (THUNDER, [(78, play(60)), (101, play(54)), (150, play(60))]),
    7: (WATER, [(24, play(60)), (56, play(56)), (78, play(112))]),
}
# El combate lo juega el robot de tests/nivel.py: voz y cuadro de la foto.
JEFES = {1: (CRIMSON, 264), 2: (CRIMSON, 280), 3: (FIRE, 388), 4: (ICE, 488), 5: (WIND, 64), 6: (THUNDER, 312), 7: (WATER, 192)}
# Cada enemigo en su sitio del mapa: letra, columna, fila y cuadro de la foto. Después, si hace falta, a cuántos
# píxeles está Aria, cuánto sube el encuadre y si se la deja libre: la mano de hielo solo sale si pisa el suelo.
ENEMIGOS = {
    1: [("T", 55, 5, 16), ("E", 72, 7, 24), ("W", 15, 10, 8), ("D", 36, 6, 24), ("N", 25, 7, 32), ("O", 90, 6, 24)],
    2: [("N", 42, 6, 32), ("O", 28, 5, 128, -40), ("Q", 52, 1, 40), ("X", 76, 10, 96)],
    3: [("W", 27, 8, 152, -96), ("E", 137, 10, 24), ("N", 36, 6, 24), ("O", 77, 7, 96), ("Q", 121, 9, 56, 0, 0, True), ("X", 93, 6, 24)],
    4: [("D", 38, 3, 8), ("N", 101, 6, 64), ("O", 68, 4, 48), ("Q", 118, 5, 16), ("X", 156, 10, 16), ("Y", 90, 9, 8)],
    5: [("N", 56, 3, 24), ("O", 69, 3, 24), ("Q", 117, 8, 24, -72, 13), ("X", 39, 4, 8), ("Y", 29, 2, 200, -24), ("Z", 88, 9, 8)],
    6: [("N", 117, 9, 16), ("O", 38, 7, 16), ("Q", 68, 8, 48), ("X", 84, 11, 32), ("Y", 53, 8, 24), ("Z", 143, 5, 32, -72, 5)],
    7: [("W", 36, 9, 16), ("N", 24, 9, 64), ("O", 51, 8, 8), ("Q", 139, 5, 16), ("X", 150, 9, 24), ("Y", 71, 5, 24)],
}
VOCES = {
    CRIMSON: (2, 12, special(6)), FIRE: (3, 15, special(14)), ICE: (4, 118, special(18)),
    WIND: (5, 117, special(18)), THUNDER: (6, 80, special(6)), WATER: (7, 44, special(12)),
}


def save(name, image, scale=2):
    OUT.mkdir(parents=True, exist_ok=True)
    big = image.resize((image.width * scale, image.height * scale), Image.NEAREST)
    small = big.quantize(64, dither=Image.Dither.NONE)
    assert small.convert("RGB").tobytes() == big.tobytes(), f"{name} pierde colores"
    small.save(OUT / f"{name}.png", optimize=True)


def choose(g, voice):
    """Cambia de voz con el menú, como quien juega."""
    if voice:
        g.e.press("START", 16)
        for _ in range(voice):
            g.e.press("DOWN", 6)
        g.e.press("START", 24)
    check(g.e["voice"] == voice, f"la voz es {g.e['voice']}, no {voice}")


def arrive(g, states, level, column, voice=CRIMSON):
    """Aria cae en esa columna del mapa con los enemigos de alrededor recién aparecidos."""
    e, at = g.e, g.e.symbols
    if (level, voice) not in states:
        e.load(start_level(g, states, level))
        choose(g, voice)
        states[level, voice] = e.save()
    e.load(states[level, voice])
    travel(g, column * 16)
    for i in range(MAX_OBJ):
        e[at["o_type"] + i] = 0
    for i in range(64):
        if e[at["spawn_state"] + i] != 3:
            e[at["spawn_state"] + i] = 0
    e["hp"], e["energy"], e["invuln"] = e["max_hp"], 16, 0


def act(g, script):
    for frames, keys in script:
        g.run(frames, *keys.split())
    return g.e.image()


def scene(g, states, level, column, voice, script):
    arrive(g, states, level, column, voice)
    return act(g, script)


def card(g, states, level, letter, column, row, frame, dx=-72, up=0, free=False):
    """48x48 píxeles alrededor de ese enemigo."""
    e, at = g.e, g.e.symbols
    x = column * 16 + dx
    arrive(g, states, level, max(x // 16, 3))
    slot = None
    for n in range(frame + 1):
        if free and n:
            g.run(1)
        else:
            pinned(g, 1, px=x, py=row * 16 - 14 if free else min(row * 16 - 4, 148))
        if slot is None:
            slot = next((i for i in range(MAX_OBJ) if e[at["o_type"] + i] == kind(letter)), None)
    check(slot is not None, f"no aparece {letter} en la columna {column}")
    box = lambda name: g.level_data(name, 11)[kind(letter) - 1]  # noqa: E731
    cx = e[at["o_x"] + slot] + 256 * e[at["o_xh"] + slot] - e["cam_x", 2] + box("box_ox") + box("box_w") // 2
    cy = e[at["o_y"] + slot] + 32 + box("box_oy") + box("box_h") // 2 - up
    return e.image().crop((cx - 24, cy - 24, cx + 24, cy + 24))


def whole(g, states, level):
    """El nivel entero en tres filas de cuatro tramos, sin marcador y con Aria escondida en su parpadeo."""
    e, sheet = g.e, Image.new("RGB", (4 * 256, 3 * 208 + 2 * 6), (90, 90, 90))
    for n in range(12):
        x = n * 256 + 120
        arrive(g, states, level, x // 16)
        for _ in range(16):
            e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2], e["invuln"] = x, 20, 0, 0, 62
            g.run(1)
            x += n * 256 - e["cam_x", 2]
        sheet.paste(e.image().crop((0, 32, 256, 240)), (n % 4 * 256, n // 4 * 214))
    return sheet


def boss(g, states, level, voice, frame):
    """El robot mira 36 cuadros por delante y se queda con la mejor jugada, sin fallar."""
    e, f = g.e, 0
    nivel.G, nivel.STATES = g, states
    arena(g, states, level)
    choose(g, voice)
    e["energy"] = 16
    random.seed(1)
    e.run(random.randrange(1, 60))

    def worth():
        d = e["boss_x", 2] + 11 - e["px", 2]
        return (e["hp"] * 100 * (not e["dead_timer"]) - e["boss_hp"] * 4 - abs(abs(d) - 90) * .15
                - (20 if (d > 0) == (e["facing"] == 1) else 0) + random.random() * 30)
    while True:
        now, values = e.save(), []
        for a in nivel.ACTIONS:
            e.load(now)
            for k in range(36):
                e.run(1, *nivel.trigger(e, f + k), *a(k))
            values.append(worth())
        e.load(now)
        best = nivel.ACTIONS[values.index(max(values))]
        for k in range(16):
            e.run(1, *nivel.trigger(e, f), *best(k))
            f += 1
            if f == frame:
                return e.image()


def screens(g, states, name):
    """Las pantallas que no son un nivel."""
    e = g.e
    if name.startswith("intro"):
        open_scene(g, states, name)
        e.run(e["sc_left"] * 4 * 4 // 5)
    elif name == "voz-libre":
        open_scene(g, states, "voice", WATER)
        e.run(420)
    elif name == "contrasena":
        new_game(g, states, NORMAL)
        e["state"], e["state_timer"], e["pages"], e["world"] = VICTORY, 0, 0, 5
        e.press("START", 90)
        e.run(150)
    elif name == "menu":
        arrive(g, states, 7, 38, THUNDER)
        act(g, play(20))
        e.press("START", 16)
        e.press("DOWN", 12)
    elif name == "agacharse":
        arrive(g, states, 3, 113)
        e["px", 2], e["py", 2] = 1848, 148
        return act(g, [(108, "DOWN")])
    elif name == "planear":
        return scene(g, states, 5, 19, WIND, [(54, "RIGHT A")])
    elif name == "derrapar":
        return scene(g, states, 2, 144, CRIMSON, [(56, ""), (8, "RIGHT"), (2, "RIGHT DOWN A"), (18, "RIGHT DOWN")])
    else:
        e.load(states["title"])
        e.run(30)
        if name == "continuar":
            e.press("DOWN", 6)
            e.press("A", 90)
            for steps in (3, 5, 1, 6, 2):
                for _ in range(steps):
                    e.press("UP", 6)
                e.press("RIGHT", 6)
        elif name == "dificultad":
            e.press("START", 60)
    return e.image()


def jobs():
    """nombre de la imagen -> (escala, función, argumentos)"""
    out = {n: (2, screens, (n,)) for n in ("titulo", "dificultad", "continuar", "contrasena", "menu", "voz-libre", "agacharse", "derrapar", "planear",
                                           *(f"intro{i}" for i in range(1, 7)))}
    for voice, (level, column, script) in VOCES.items():
        out[f"voz-{VOICES[voice].lower()}"] = 2, scene, (level, column, voice, script)
    for level, (voice, scenes) in NIVELES.items():
        for i, (column, script) in enumerate(scenes, 1):
            out[f"nivel{level}-{i}"] = 2, scene, (level, column, voice, script)
        out[f"nivel{level}-mapa"] = 1, whole, (level,)
        out[f"nivel{level}-jefe"] = 2, boss, (level, *JEFES[level])
        for foe_ in ENEMIGOS[level]:
            out[f"enemigo{level}{foe_[0]}"] = 2, card, (level, *foe_)
    return out


def work(names):
    g, states = boot("fceumm")
    todo, wrong = jobs(), []
    for name in names:
        scale, make, args = todo[name]
        try:
            save(name, make(g, states, *args), scale)
        except AssertionError as error:
            wrong.append(f"{name}: {error}")
    return wrong


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    names = [n for n in jobs() if not sys.argv[1:] or n.startswith(tuple(sys.argv[1:]))]
    groups = {}
    for name in names:                 # las de un mismo nivel comparten proceso; cada jefe, el suyo
        groups.setdefault(name if "jefe" in name or name[:3] in ("voz", "int") else name[:8], []).append(name)
    with ProcessPoolExecutor(12, max_tasks_per_child=1) as pool:
        wrong = [w for part in pool.map(work, groups.values()) for w in part]
    print(f"{len(names) - len(wrong)} imágenes en {OUT.relative_to(ROOT)}", *wrong, sep="\n")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
