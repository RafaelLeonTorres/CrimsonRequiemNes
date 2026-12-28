#!/usr/bin/env python3
"""Rompe el código a propósito y mira si las pruebas lo notan: python tests/rompe.py cambios.txt modulo... [--copias 4]

Cada línea de cambios.txt es: archivo | texto | reemplazo. El texto sale una sola vez en su archivo, y \\n es un salto de línea.
Trabaja en copias temporales: el proyecto no se toca. Los módulos son los de tests/ (world3, boss3, story...).
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = shutil.ignore_patterns(".git", "docs", "build", "Agentes", "__pycache__")


def run(folder, *args):
    done = subprocess.run([sys.executable, *args], cwd=folder, capture_output=True, encoding="utf-8", errors="replace")
    return done.returncode, done.stdout + done.stderr


def attempt(folder, name, old, new, modules):
    path = folder / name
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        return f"??         sale {text.count(old)} veces"
    path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")
    try:
        code, out = run(folder, "build.py")
        if code:
            return f"??         no construye: {out.strip()[-120:]}"
        code, out = run(folder, "tests/playtest.py", "fceumm", "--only", *modules)
        why = next((line.strip()[:110] for line in out.splitlines() if "FALLO" in line or "Error" in line), "")
        return f"detectado  {why}" if code else "NO SE VE"
    finally:
        path.write_text(text, encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("changes", type=Path)
    ap.add_argument("modules", nargs="+")
    ap.add_argument("--copias", type=int, default=4)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    changes = [line.replace("\\n", "\n").split(" | ") for line in args.changes.read_text(encoding="utf-8").splitlines() if line.strip()]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        def worker(k):
            folder = Path(temp) / str(k)
            shutil.copytree(ROOT, folder, ignore=SKIP)
            game = folder / "tests" / "game.py"               # una rotura puede colgar el juego: que no espere tanto
            game.write_text(game.read_text(encoding="utf-8").replace("GROUP_LIMIT = 150", "GROUP_LIMIT = 20"), encoding="utf-8", newline="\n")
            return [(i, attempt(folder, *changes[i], args.modules)) for i in range(k, len(changes), args.copias)]
        with ThreadPoolExecutor(args.copias) as pool:
            results = sorted(r for group in pool.map(worker, range(args.copias)) for r in group)
    for i, result in results:
        name, old, new = changes[i]
        print(f"{result}\n             {name}: {old!r} -> {new!r}"[:260])
    sys.exit(any(not r.startswith("detectado") for _, r in results))


if __name__ == "__main__":
    main()
