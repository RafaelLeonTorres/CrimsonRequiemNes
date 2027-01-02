#!/usr/bin/env python3
"""Todo lo que hay que pasar antes de un commit, con un solo código de salida.

python tests/todo.py          construye, juega las dos ROMs en los tres núcleos y comprueba los 14 mapas

Con la máquina cargada, NES_LENTO=4 alarga los topes de tiempo. La salida completa queda en build/todo.log.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORES = ("fceumm", "mesen", "nestopia")


def steps():
    yield "construir", ["build.py"], {}
    yield "ensamblador", ["tests/test_asm.py"], {}
    for lang in ("", "es"):
        for core in CORES:
            yield f"pruebas {core} {lang or 'en'}", ["tests/playtest.py", core], {"NES_IDIOMA": lang}
    for level in range(1, 15):
        yield f"mapa del nivel {level}", ["tests/nivel.py", str(level), "--mapa"], {}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    log, failed = ROOT / "build" / "todo.log", []
    log.parent.mkdir(exist_ok=True)
    with log.open("w", encoding="utf-8") as out:
        for name, args, extra in steps():
            begin = time.time()
            done = subprocess.run([sys.executable, *args], cwd=ROOT, env={**os.environ, "PYTHONIOENCODING": "utf-8", **extra},
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
            out.write(f"=== {name}\n{done.stdout}\n")
            out.flush()
            if done.returncode:
                failed.append(name)
            print(f"{'FALLO' if done.returncode else 'OK   '} {name}  ({time.time() - begin:.0f} s)", flush=True)
            for line in done.stdout.splitlines():
                if line.lstrip().startswith("FALLO") or "OMITIDO" in line:
                    print(f"        {line.strip()[:200]}")
    print("TODO OK" if not failed else f"fallan: {', '.join(failed)} (detalle en {log})")
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
