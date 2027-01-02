#!/usr/bin/env python3
"""La medida única de los 14 jefes: mismas semillas, tres dificultades, con CRIMSON y con la voz que lo vence.

python tests/dificultad.py [--jefes 1 2] [--semillas 10] [--torpeza .5] [--obreros 8] [--build DIR] [--salida docs/dificultad.md]

El robot es el de nivel.py (job_fight) y falla --torpeza de cada vez. Sirve para comparar jefes y versiones entre sí, no
para saber cuánto le cuesta a una persona.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import nivel
from game import CRIMSON, EASY, FIRE, HARD, ICE, NORMAL, ROOT, THUNDER, WATER, WIND, boot

LEVELS = range(1, 15)
DIFS = {"EASY": EASY, "NORMAL": NORMAL, "HARD": HARD}
# la voz que vence a cada jefe; los demás cambian de elemento o no tienen
WEAK = {2: WATER, 3: FIRE, 4: ICE, 5: WIND, 6: THUNDER, 7: WATER, 12: WATER, 13: THUNDER}


def begin(build):
    nivel.G, nivel.STATES = boot("fceumm", Path(build))


def cell(done):
    wins = sum(d["won"] for d in done)
    return f"{wins}/{len(done)} · {sum(d['time'] for d in done) / len(done):.0f} s"


def table(results, levels):
    head = [f"{d} {w}" for d in DIFS for w in ("CRIMSON", "débil")]
    lines = ["| Jefe | " + " | ".join(head) + " |", "|---" * (len(head) + 1) + "|"]
    for level in levels:
        row = [cell(results[level, d, w]) if (level, d, w) in results else "—" for d in DIFS for w in ("CRIMSON", "débil")]
        lines.append(f"| {level} | " + " | ".join(row) + " |")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--jefes", type=int, nargs="+", default=list(LEVELS))
    p.add_argument("--semillas", type=int, default=10)
    p.add_argument("--torpeza", type=float, default=.5)
    p.add_argument("--obreros", type=int, default=8)
    p.add_argument("--build", default=str(ROOT / "build"))
    p.add_argument("--salida")
    a = p.parse_args()
    with ProcessPoolExecutor(a.obreros, initializer=begin, initargs=(a.build,)) as pool:
        jobs = {(level, d, w): [pool.submit(nivel.job_fight, level, seed, dif, a.torpeza, voice=voice)
                                for seed in range(a.semillas)]
                for level in a.jefes for d, dif in DIFS.items()
                for w, voice in (("CRIMSON", CRIMSON), ("débil", WEAK.get(level))) if voice is not None}
        results = {}
        for key, fights in jobs.items():
            results[key] = [f.result() for f in fights]
            print(*key, cell(results[key]), flush=True)
    text = (f"Victorias del robot que falla {a.torpeza:.0%} de las veces, {a.semillas} semillas (0 a {a.semillas - 1}), "
            f"y duración media del combate.\n\n{table(results, a.jefes)}\n")
    print("\n" + text)
    if a.salida:
        Path(a.salida).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
