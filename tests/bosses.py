"""Ayudas para probar los jefes: las usan boss3.py, boss4.py y boss5.py."""
from game import *  # noqa: F401,F403

CAM = 2816                        # x de la arena en el nivel
STANDING = [4, 4, 24, 44, 5, 8, 22, 40]       # las dos cajas de un jefe de pie


def sym(e, name, i=0):
    return e[e.symbols[name] + i]


def x_of(e, name="boss_x"):
    return e[name, 2] - CAM


def boxes(e):
    """Las dos: la que recibe el golpe y la que lo da."""
    return [e[e.symbols["boss_hit"] + i] for i in range(8)]


def place(e, aria=None, boss=None):
    """Aria en el suelo y el jefe, en esas x de la arena."""
    if aria is not None:
        e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + aria, 148, 0, 0
    if boss is not None:
        e["boss_x", 2] = CAM + boss


def active_row(e, rage, calm, fury, near):
    """La fila de ataques que toca con Aria y el jefe donde están: en la furia, otra si está a menos de 80 px."""
    middle = e["boss_x", 2] + sym(e, "boss_hit") + (sym(e, "boss_hit", 2) >> 1) - 5
    return calm if not rage else near if abs(e["px", 2] - middle) < 80 else fury


def lasts(g, state, hold_hp=True, limit=200):
    """Cuadros que quedan en ese estado, contando el de entrada."""
    n = 0
    while g.e["boss_state"] == state and n < limit:
        if hold_hp:
            g.e["invuln"] = 60
        g.run(1)
        n += 1
    return n


def photo(g, name, frames=12):
    """La foto, unos cuadros más tarde, sin gastarlos."""
    now = g.e.save()
    g.run(frames)
    g.shot(name)
    g.e.load(now)


def damage(g, frames=130, press=lambda k: ()):
    """Lo que pierde Aria en esos cuadros."""
    e, total = g.e, 0
    for k in range(frames):
        before = e["hp"]
        g.run(1, *press(k))
        total += before - e["hp"]
    return total


def window(g, frames=130):
    """En cuántos cuadros seguidos se puede saltar y salir ilesa."""
    e, best, run = g.e, 0, 0
    start = e.save()
    for at in range(frames - 40):
        e.load(start)
        free = not damage(g, frames, lambda k: ("A",) if at <= k < at + 30 else ())
        run = run + 1 if free else 0
        best = max(best, run)
    e.load(start)
    return best
