#!/usr/bin/env python3
"""Enseña y mide escenas de la historia: python tests/escena.py intro3 [voice ...]

Construye, las pone en marcha y deja en build/escenas/<nombre>.png doce momentos de cada una, de principio a fin y de izquierda
a derecha. Comprueba que no haya más de 8 sprites en una línea, ni cuadros perdidos, ni más de un destello por segundo.
"""
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from game import *  # noqa: F401,F403
from game import ROOT
from nivel import brightness

SHOTS = 12


def watch(name, voice, shots):
    """La escena entera. Devuelve (fotos, lo que está mal, resumen)."""
    g, states = boot("fceumm")
    e = g.e
    open_scene(g, states, name, voice)
    total = e["sc_left"] * 4 or 600       # las que esperan un botón, 10 segundos
    e["lag_count"], pictures, worst, light, flashes, wrong = 0, [], (0, 0), None, [], []
    for n in range(total - 4):
        if n * shots // total >= len(pictures) and n >= total // shots // 2:
            pictures.append(e.image().copy())
        e.run(1)
        lines = Counter()
        for i in range(1, 64):
            y = e.ram[0x200 + i * 4]
            if y < 239:
                lines.update(range(y + 1, y + 17))
        worst = max(worst, (max(lines.values(), default=0), n))
        if n % 2 == 0:
            now = brightness(e)
            if light is not None and abs(now - light) > 25:
                flashes.append(n)
            light = now
    if worst[0] > 8:
        wrong.append(f"{worst[0]} sprites en una línea en el cuadro {worst[1]}")
    if e["lag_count"]:
        wrong.append(f"{e['lag_count']} cuadros perdidos")
    busiest = max((sum(f <= x < f + 60 for x in flashes) for f in flashes), default=0)
    if busiest > 2:
        wrong.append(f"{busiest} cambios fuertes de luz en un segundo")
    return pictures, wrong, f"{total // 60} s, {worst[0]} sprites por línea como mucho"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    names = sys.argv[1:]
    if not names:
        sys.exit(__doc__)
    built = subprocess.run([sys.executable, str(ROOT / "build.py")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
    if built.returncode:
        sys.exit(built.stdout)
    print("\n".join(line for line in built.stdout.splitlines() if any(f"escena {n}:" in line for n in names) or "bancos" in line))
    ok = True
    with ProcessPoolExecutor(max_tasks_per_child=1) as pool:
        jobs = {n: [pool.submit(watch, n, v, SHOTS // 5 + 1 if n == "voice" else SHOTS) for v in (range(1, 6) if n == "voice" else (FIRE,))] for n in names}
        for name, runs in jobs.items():
            done = [r.result() for r in runs]
            pictures, across = [p for d in done for p in d[0]], 3 if name == "voice" else 4
            w, h = pictures[0].size
            sheet = Image.new("RGB", (across * (w + 4), (len(pictures) + across - 1) // across * (h + 4)), (90, 90, 90))
            for i, p in enumerate(pictures):
                sheet.paste(p, (i % across * (w + 4), i // across * (h + 4)))
            out = ROOT / "build" / "escenas" / f"{name}.png"
            out.parent.mkdir(exist_ok=True)
            sheet.save(out)
            wrong = sorted({w for d in done for w in d[1]})
            ok &= not wrong
            print(f"{'OK   ' if not wrong else 'FALLO'} {name}: {done[0][2]}" + "".join(f"; {w}" for w in wrong) + f" -> build/escenas/{name}.png")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
