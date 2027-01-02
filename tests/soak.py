"""Aguante: arranque con la RAM llena de basura y reset, y partidas largas con el mando al azar (semilla fija)."""
import random

from game import *  # noqa: F401,F403

PADS = ["", "A", "B", "LEFT", "RIGHT", "UP", "DOWN", "START", "SELECT"]
WEIGHT = [10, 12, 14, 10, 30, 4, 6, 1, 2]
FRAMES = 4000             # por nivel
STACK = 128               # bytes de pila que no se deben pasar (de 256)
RAM = [a for a in range(0x800) if not 0x100 <= a < 0x300]      # sin la pila ni los sprites


def after_reset(e, start, fill):
    """La RAM de la consola un rato después de un reset dado con ella llena de fill()."""
    e.load(start)
    for a in range(0x800):
        e.ram[a] = fill()
    for a in range(0x2000):
        e.wram[a] = fill()
    e.reset()
    e.run(200)
    return bytes(e.ram)


def test_reset_garbage(g, states):
    """El reset no deja que lo que hubiera en la memoria cambie la partida."""
    e, rng = g.e, random.Random(1)
    clean = after_reset(e, states["title"], lambda: 0)
    dirty = after_reset(e, states["title"], lambda: rng.randrange(256))
    changed = [hex(a) for a in RAM if clean[a] != dirty[a]]
    check(not changed, f"tras el reset queda basura en {changed[:8]} ({len(changed)} bytes)")
    check(e["state"] == STORY, f"tras el reset no vuelve a la historia: estado {e['state']}")


def play_random(g, states, level):
    """Juega ese nivel con el mando al azar. Devuelve los bytes de pila que llega a usar."""
    e, rng = g.e, random.Random(level)
    start = start_level(g, states, level)
    def paint():
        for a in range(0x100, 0x1C0):
            e.ram[a] = 0xA5

    def used():                                 # bytes de pila desde la última vez que se pintó
        return 0x200 - next((a for a in range(0x100, 0x1C0) if e.ram[a] != 0xA5), 0x1C0)

    paint()
    held, seen, stuck, depth = [], None, 0, 0
    for n in range(FRAMES):
        if n % 12 == 0:
            held = [p for p in rng.choices(PADS, WEIGHT, k=2) if p]
        if n % 900 == 899 and e["state"] != PLAY:
            depth = max(depth, used())
            e.load(start)                       # una pausa, un menú o el fin de la partida
            paint()
        if e["state"] == PLAY:
            e["lives"] = 3
            if n % 1200 < 900:
                e["invuln"] = 60                # para llegar lejos; el resto del tiempo, que la maten
            check(e["hp"] <= e["max_hp"] and e["tanks"] <= 4, f"nivel {level}, cuadro {n}: vida {e['hp']}/{e['max_hp']}, botes {e['tanks']}")
        e.run(1, *held)
        check(e["state"] <= 11, f"nivel {level}, cuadro {n}: estado {e['state']}")
        if n % 60 == 59:
            stuck = stuck + 1 if e["frame"] == seen else 0
            seen = e["frame"]
            check(stuck < 5, f"nivel {level}, cuadro {n}: el juego no avanza (estado {e['state']})")
    depth = max(depth, used())
    check(depth <= STACK, f"nivel {level}: la pila llega a {depth} bytes")
    return depth


def test_random_first(g, states):
    return f"pila: como mucho {max(play_random(g, states, n) for n in range(1, 8))} bytes"


def test_random_second(g, states):
    return f"pila: como mucho {max(play_random(g, states, n) for n in range(8, 15))} bytes"


GROUPS = [(test_reset_garbage,), (test_random_first,), (test_random_second,)]
