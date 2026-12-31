#!/usr/bin/env python3
"""Hace las imágenes del README jugando la ROM ya construida: python tools/capturas.py [nombre...]

Las deja en docs/capturas/. Con nombres, solo las que empiecen por alguno: nivel6, voz, enemigo7. Necesita Pillow.
Un nivel nuevo lleva su línea en NIVELES, en JEFES (o sus ataques en ATAQUES) y en ENEMIGOS.
"""
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools")]
import ending as final  # noqa: E402
import nivel  # noqa: E402
import world14 as sala  # noqa: E402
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
    2: (CRIMSON, [(8, play(60)), (44, play(34)), (132, play(34))]),
    3: (FIRE, [(33, play(60)), (78, play(34)), (141, play(60))]),
    4: (ICE, [(17, play(96)), (73, play(86)), (114, play(60))]),
    5: (WIND, [(134, play(54, "")), (78, play(34)), (114, play(48, ""))]),
    6: (THUNDER, [(78, play(60)), (101, play(54)), (148, play(60))]),
    7: (WATER, [(22, [(20, "B"), (42, "")]), (56, play(56)), (78, play(112))]),
    8: (WIND, [(36, play(54)), (66, play(64)), (112, play(44))]),
    9: (FIRE, [(62, play(76)), (88, play(44)), (168, play(60, ""))]),
    10: (WATER, [(18, play(54)), (78, [(80, "")]), (137, [(120, "")])]),
    11: (FIRE, [(22, play(54, "LEFT")), (82, play(54)), (118, [(10, ""), (18, "RIGHT A")])]),
    12: (WATER, [(26, [(10, ""), (30, "RIGHT A")]), (118, play(44)), (138, play(24))]),
    13: (THUNDER, [(38, play(34, "LEFT")), (68, play(34)), (120, play(48, ""))]),
    14: (FIRE, [(38, play(48, "")), (84, play(34)), (118, play(34, "LEFT"))]),
}
# Los trajes en uso: nivel, columna, traje y botones.
TRAJES = {
    "breeze": (1, 64, BREEZE, [(14, "A"), (2, ""), (6, "A")]),
    "leap": (1, 96, LEAP, [(1, ""), (22, "UP A")]),
    "tide": (6, 35, TIDE, [(50, "DOWN"), (14, "UP RIGHT")]),
    "wing": (5, 100, WING, [(20, "A"), (1, ""), (16, "UP RIGHT A"), (20, "RIGHT A")]),
}
# Un ataque de un jefe: nivel, voz, dónde se queda Aria, si es de la segunda fase, estado del jefe y cuadros dentro.
ATAQUES = {
    "jefe2-llamarada": (2, CRIMSON, 48, False, 4, 23),
    "jefe2-corona": (2, CRIMSON, 48, True, 11, 40),
    "jefe4-succion": (4, ICE, 40, False, 10, 40),
    "jefe4-tornados": (4, ICE, 118, True, 2, 40),
    "jefe5-rayos": (5, WIND, 56, False, 4, 4),
    "jefe5-centella": (5, WIND, 48, True, 11, 6),
    "jefe8-pendulo": (8, CRIMSON, 80, False, 4, 40),
    "jefe8-agujas": (8, CRIMSON, 64, True, 9, 42),
    "jefe9-cargado": (9, CRIMSON, 56, False, 7, 30),
    "jefe9-voz": (9, WATER, 56, True, 15, 6),
    "jefe10-maestro": (10, CRIMSON, 56, False, 3, 24),
    "jefe10-tubos": (10, CRIMSON, 56, True, 12, 60),
    "jefe11-coro": (11, CRIMSON, 60, False, 3, 60),
    "jefe11-acorde": (11, CRIMSON, 60, True, 4, 66),
    "jefe12-compas": (12, CRIMSON, 60, False, 3, 44),
    "jefe12-redoble": (12, CRIMSON, 60, True, 5, 70),
    "jefe13-badajo": (13, CRIMSON, 60, False, 3, 80),
    "jefe13-marea": (13, CRIMSON, 60, True, 6, 60),
    "jefe14-anillo": (14, CRIMSON, 60, False, 3, 30),
}
TABLEROS = {"tablero-inicio": (0,), "tablero-tres": (3,), "tablero-nueve": (9, 9), "mapa-llegada": (10,), "mapa-etapas": (13, 14)}
# La tercera fase de The Heart: estado (no está, avisa, ha vuelto) y cuadros dentro.
CORAZON = {"jefe14-invisible": (8, 40), "jefe14-aviso": (9, 12), "jefe14-vuelve": (10, 90)}
PORTALES = {"portales": 0, "portales-abierto": 0x1FF}      # los que ya están sellados
# Los finales: los fragmentos reunidos, la escena y los cuadros dentro de ella.
FINALES = {"final-cantoras": (5, "end2", 300), "final-voz": (5, "end3", 240), "final-muertos": (5, "end4", 300),
           "final-pagina": (0x7F, "page1", 200), "final-maestro": (0xFF, "page3", 200), "final-teclado": (0xFF, "page4", 150)}
# El combate lo juega el robot de tests/nivel.py: voz y cuadro de la foto.
JEFES = {1: (CRIMSON, 264), 3: (FIRE, 540), 6: (THUNDER, 312), 7: (WATER, 192)}       # los demás, en ATAQUES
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
    8: [("N", 43, 10, 8), ("O", 69, 10, 96), ("Q", 141, 9, 150), ("X", 132, 10, 32, -40), ("Y", 22, 10, 64), ("Z", 157, 10, 120, -40)],
    9: [("E", 9, 10, 16), ("D", 47, 5, 16), ("N", 27, 6, 40), ("O", 72, 10, 8), ("Q", 89, 10, 16, -40), ("X", 106, 10, 48)],
    10: [("E", 142, 10, 24), ("N", 23, 8, 16), ("O", 53, 10, 16), ("Q", 85, 10, 40), ("X", 110, 10, 180), ("Y", 135, 10, 180)],
    11: [("N", 92, 7, 16), ("O", 27, 5, 8, -72), ("Q", 55, 3, 16), ("Y", 41, 7, 24, -72)],
    12: [("N", 9, 7, 16), ("O", 41, 10, 60), ("W", 35, 10, 16), ("X", 68, 10, 16)],
    13: [("N", 13, 10, 40), ("O", 36, 9, 8), ("Q", 101, 8, 32), ("X", 57, 3, 40), ("Z", 67, 10, 8)],
    14: [("N", 39, 2, 24), ("O", 58, 7, 24), ("E", 69, 8, 24), ("X", 126, 6, 40)],
}
VOCES = {
    CRIMSON: (2, 12, special(6)), FIRE: (3, 15, special(14)), ICE: (4, 116, special(18)),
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
    taken = [e[at["spawn_state"] + i] == 3 for i in range(64)]        # en NORMAL, los de HARD
    kept = {k: e[k] for k in ("lives", "crystals", "total_crystals", "checkpoint", "tanks", "pages")}
    e["suits"] = 15               # con todos, el viaje no se pone el traje de ningún sabueso
    travel(g, column * 16)
    e["suits"] = 1
    for i in range(MAX_OBJ):
        e[at["o_type"] + i] = 0
    for i in range(64):           # lo que el viaje ha recogido vuelve a estar
        e[at["spawn_state"] + i] = 3 if taken[i] else 0
    for name, value in kept.items():
        e[name] = value
    e["hp"], e["energy"], e["invuln"], e["hud_dirty"] = e["max_hp"], 16, 0, 0xFF


def act(g, script):
    for frames, keys in script:
        g.run(frames, *keys.split())
    return g.e.image()


def scene(g, states, level, column, voice, script):
    arrive(g, states, level, column, voice)
    image = act(g, script)
    check(g.e["hp"] == g.e["max_hp"] and not g.e["invuln"], f"a Aria le dan en la columna {column}")
    return image


def wear(g, suit):
    """Se pone ese traje (BREEZE, LEAP, TIDE, WING) desde el menú, que es como cambia de color."""
    e, number = g.e, suit - BREEZE + 1
    e["suits"] = 15
    e.press("START", 16)
    for _ in range(12):
        if e["suit"] == number:
            break
        e.press("DOWN", 8)
    e.press("START", 24)
    check(e["suit"] == number, f"el traje es {e['suit']}, no {number}")


def suit_shot(g, states, level, column, suit, script):
    """Aria con ese traje, en plena jugada."""
    e = g.e
    arrive(g, states, level, column)
    wear(g, suit)
    e["hint_t"], e["hud_dirty"] = 1, 0xFF                  # sin el aviso de cómo se usa
    image = act(g, script)
    check(e["hp"] == e["max_hp"] and not e["invuln"], f"a Aria le dan con el traje en la columna {column}")
    return image


def hub(g, states, reach, levels=None):
    """El tablero, o el mapa, con esos niveles vencidos."""
    e = g.e
    pick_mode(g, states)
    e["reach"], e["unveil"], e["suits"], e["tanks"] = reach, 0, (1, 3, 7, 15)[min(reach // 3, 3)], min(reach, 3)
    if levels:
        e["open_levels"] = levels
    e.press("START", 90)
    check(e["state"] == (MAP if reach >= 10 else BOARD), f"no sale el tablero (estado {e['state']})")
    return e.image()


def attack(g, states, level, voice, aria, rage, state, after):
    """El jefe en mitad de un ataque, con Aria a `aria` px del borde de la arena. Con rage llega a la segunda fase
    a tiros, como quien juega, y espera al primer ataque que sea ese."""
    e = g.e
    arena(g, states, level)
    choose(g, voice)

    def step(*keys, x=aria):
        e["px", 2], e["pvx", 2], e["invuln"], e["hp"] = MAX_CAM + x, 0, 59, e["max_hp"]
        g.run(1, *keys)
    if rage:
        e["boss_hp"] = 1 if e["boss_more"] else min(25, e["boss_hp"] // 2 + 1)          # con dos barras, la furia es la segunda
        for n in range(900):
            if e["boss_rage"]:
                break
            d = e["boss_x", 2] + 11 - e["px", 2]
            face = "RIGHT" if d > 0 else "LEFT"
            step(*([face] if (d > 0) != (e["facing"] == 0) else []), *(["B"] if n % 12 < 2 else []), *(["A"] if n % 50 < 20 else []))
        check(e["boss_rage"], f"el jefe {level} no llega a la segunda fase")
    for _ in range(900):
        if e["boss_state"] == state:
            break
        step()
    check(e["boss_state"] == state, f"el jefe {level} no llega al estado {state}")
    for _ in range(after):
        step()
    check(e["boss_hp"] > 0, f"el jefe {level} ya ha caído")
    return e.image()


def heart(g, states, state, after):
    """The Heart en su tercera fase."""
    e = g.e
    arena(g, states, 14)
    e["boss_part"] = 1
    for _ in range(900):
        if e["boss_state"] == state:
            break
        e["invuln"] = 59
        g.run(1)
    for _ in range(after):
        e["invuln"] = 59
        g.run(1)
    check(e["boss_state"] == state, f"The Heart está en el estado {e['boss_state']}")
    e["invuln"] = 0
    g.run(1)
    return e.image()


def portals(g, states, sealed):
    """La sala de los portales, con esos jefes ya vencidos."""
    sala.room(g, states, sealed)
    travel(g, 169 * 16)
    hold(g, 60)
    return g.e.image()


def ending(g, states, pages, name, after):
    """Una escena de los finales, desde que cae The Heart y pasándolas con A."""
    final.finale(g, states, pages)
    order = final.SECRET_END if pages == 0xFF else (*final.NORMAL_END, "page1")
    for scene_ in order[1:order.index(name) + 1]:
        final.next_scene(g, scene_)
    g.run(after)
    return g.e.image()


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
        for _ in range(16):       # por encima de la pantalla, para que no recoja nada
            e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2], e["invuln"] = x, 0xFFC0, 0, 0, 62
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
        e["state"], e["state_timer"], e["pages"], e["world"], e["reach"] = VICTORY, 0, 0, 5, 5
        e.press("START", 90)
        e.run(150)
    elif name == "menu":
        arrive(g, states, 7, 38, THUNDER)
        act(g, play(20))
        e["suits"], e["tanks"], e["pages"] = 15, 3, 0x1A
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
    for suit, args in TRAJES.items():
        out[f"traje-{suit}"] = 2, suit_shot, args
    for name, args in ATAQUES.items():
        out[name] = 2, attack, args
    for name, args in CORAZON.items():
        out[name] = 2, heart, args
    for name, sealed in PORTALES.items():
        out[name] = 2, portals, (sealed,)
    for name, args in FINALES.items():
        out[name] = 2, ending, args
    for name, args in TABLEROS.items():
        out[name] = 2, hub, args
    for level, (voice, scenes) in NIVELES.items():
        for i, (column, script) in enumerate(scenes, 1):
            out[f"nivel{level}-{i}"] = 2, scene, (level, column, voice, script)
        out[f"nivel{level}-mapa"] = 1, whole, (level,)
        if level in JEFES:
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
        groups.setdefault(name if "jefe" in name or name[:3] in ("voz", "int", "tra", "tab", "map") else name[:8], []).append(name)
    with ProcessPoolExecutor(12, max_tasks_per_child=1) as pool:
        wrong = [w for part in pool.map(work, groups.values()) for w in part]
    print(f"{len(names) - len(wrong)} imágenes en {OUT.relative_to(ROOT)}", *wrong, sep="\n")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
