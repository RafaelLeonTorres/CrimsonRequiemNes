"""Las dos ROMs: la melodía que guarda la partida vale en la otra y ningún texto español se sale de la pantalla."""
import os
import subprocess

from game import *  # noqa: F401,F403
from game import ROOT, SUFFIX, boot
from story import digits, sing

SAVE = ("reach", "dif", "tanks", "pages", "suits")


def played(g, states):
    """Una partida cualquiera, hasta GAME OVER: lo que guarda y los números de su melodía."""
    e = g.e
    start_level(g, states, 3, dif=HARD)
    e["lives"], e["pages"], e["tanks"] = 1, 1, 4
    g.die()
    g.run(60)
    return [e[n] for n in SAVE], digits(read_screen(g))


def typed(g, states, notes):
    """CONTINUE con esos números: la partida que queda."""
    sing(g, states, notes)
    return [g.e[n] for n in SAVE]


def other(core, *notes):
    """Este mismo archivo con la otra ROM, en otro proceso (un núcleo no admite dos partidas)."""
    env = os.environ | {"NES_IDIOMA": "" if SUFFIX else "es"}
    out = subprocess.run([sys.executable, __file__, core, *map(str, notes)], env=env, capture_output=True, encoding="utf-8")
    check(out.returncode == 0, out.stderr)
    return [list(map(int, line.split())) for line in out.stdout.splitlines()]


def test_save(g, states):
    save, notes = played(g, states)
    theirs, their_notes = other(g.core)
    check((save, list(notes)) == (theirs, their_notes), f"la misma partida da {notes} aquí y {their_notes} en la otra ROM")
    check(typed(g, states, their_notes) == save, "la melodía de la otra ROM no deja la misma partida")
    check(other(g.core, *notes) == [save], "la melodía de esta ROM no vale en la otra")


def test_fit(g, states):
    """Cada texto de la ROM española: de la columna 1 a la 30."""
    build = ROOT / "build"
    rom = (build / "crimson_requiem_es.nes").read_bytes()[16:]
    offsets = {p[0]: int(p[2]) for p in map(str.split, (build / "symbols_es.txt").read_text(encoding="utf-8").splitlines()) if len(p) == 3}
    screens = ("gameover", "cells", "charge", "own", "open", "clear", "song", "over", "sing", "mode")
    labels = [f"{n}_text" for n in screens] + ["board_title", "e6_last"]
    labels += [f"e6_{n}" for n in ("one", "two", "three", "four", "five", "six", "seven", "eight")]
    labels += [n for n in offsets if n.startswith("text_")]
    strings = 0
    for label in labels:                 # las escenas sin texto (la melodía, la página) solo tienen el 0
        at = offsets[label]
        while rom[at]:
            col, end = rom[at + 1] & 31, rom.index(0xFF, at + 2)
            check(col >= 1 and col + end - at - 2 <= 31, f"{label}: un texto va de la columna {col} a la {col + end - at - 3}")
            at, strings = end + 1, strings + 1
    return f"{strings} textos"


if __name__ == "__main__":
    g, states = boot(sys.argv[1], ROOT / "build", None)
    notes = list(map(int, sys.argv[2:]))
    if notes:
        print(*typed(g, states, notes))
    else:
        save, mine = played(g, states)
        print(*save)
        print(*mine)
