#!/usr/bin/env python3
"""Cuánto parpadea cada combate: cuadros con más de 8 sprites en una línea, con Aria moviéndose y disparando sin parar.

python tests/parpadeo.py          mide los 14 jefes en calma y furiosos (NORMAL)

Es una medida, no una prueba: varios pasan del tope de los niveles porque el cuerpo del jefe, Aria y sus disparos caen en
las mismas líneas (y las piezas de sus ataques); bajar de ahí pide redibujar jefes o quitarles piezas, y cambia la pelea.
"""
from game import *  # noqa: F401,F403

LIMIT = 22                # tanto por ciento, el mismo tope que en los niveles (nivel.py)
FRAMES = 1500             # por fase
PADS = [[], ["LEFT"], [], ["RIGHT"], ["A"], ["RIGHT", "A"], ["DOWN"], ["LEFT", "A"]]


def crowded(e):
    """¿Alguna línea tiene más de 8 sprites? Sin contar el 0, el del marcador."""
    lines = [0] * 256
    for i in range(1, 64):
        y = e.ram[0x200 + i * 4]
        if y < 239:
            for line in range(y + 1, min(y + 17, 240)):
                lines[line] += 1
    return max(lines) > 8


def share(g, states, level):
    """(tanto por ciento en calma, tanto por ciento en la segunda fase)."""
    result = []
    for rage in (0, 1):
        arena(g, states, level)
        e = g.e
        if rage:
            e["boss_hp"] = e["boss_rage_at"] or 1            # el 10 cambia de fase al vaciar la barra
            for n in range(900):
                e["hp"] = e["max_hp"]
                put_bullet_at_boss(g, n)
                if e["boss_rage"] and e["boss_state"] < B_RAGE:
                    break
        count = 0
        for n in range(FRAMES):
            e["hp"] = e["max_hp"]                             # no invulnerable: parpadeando ocuparía menos
            e["boss_hp"] = max(e["boss_hp"], 2)               # y el jefe no cae a mitad de la medida
            g.run(1, *PADS[n // 40 % len(PADS)], *(["B"] if n % 30 < 27 else []))
            count += crowded(e)
        result.append(round(100 * count / FRAMES))
    return tuple(result)


def put_bullet_at_boss(g, n):
    g.run(1, *(["B"] if n % 8 < 2 else []))
    if n % 30 == 0:
        put_shot(g.e, 0, 1, g.e["boss_x", 2] + 8, g.e["boss_y", 2] + 16)


def main():
    g, states = boot("fceumm")
    print(f"% de cuadros con más de 8 sprites en una línea (tope de los niveles: {LIMIT})")
    for level in range(1, 15):
        calm, fury = share(g, states, level)
        print(f"jefe {level:2}: calma {calm:2} %, segunda fase {fury:2} %", flush=True)


if __name__ == "__main__":
    main()
