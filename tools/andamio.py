#!/usr/bin/env python3
"""Monta un nivel provisional que ya construye y se juega: python tools/andamio.py N

N = 8, 9 o 10, un nivel; 11 a 14, una etapa del mapa del nivel oculto. Van en orden: cada uno se añade tras el anterior.

Sale de los bocetos de docs/plan/bocetos/ y de las tablas de PLAN.md. El mapa es llano, con los enemigos y los premios de
cada tramo en su sitio; ni los enemigos ni el jefe hacen nada. Sobre él trabaja cada agente, en su copia del proyecto.
Una etapa no tiene boceto: sale llana y sin enemigos, con los bloques del nivel 10, y con su rótulo en story.txt.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import art  # noqa: E402
import nivel  # noqa: E402

# la música del nivel y la de su jefe
SONGS = {3: ("CRYPT", "BOSS"), 4: ("PASS", "BOSS"), 5: ("SPIRES", "BOSS"), 6: ("AQUEDUCT", "BOSS"), 7: ("FOUNDRY", "COURT"),
         8: ("CLOCK", "METRONOME"), 9: ("KEEP", "COURT"), 10: ("ENGINE", "MAESTRO"),
         11: ("KYRIE", "COURT"), 12: ("DIES", "BOSS"), 13: ("LACRIMOSA", "COURT"), 14: ("LUX", "MAESTRO")}
STAGES = {11: "KYRIE\nTHE CHOIR IS EMPTY.\nIT SINGS ALL THE SAME.", 12: "DIES IRAE\nSEVEN DOORS BURN.\nYOU KNOW WHO WAITS INSIDE.",      # su rótulo
          13: "LACRIMOSA\nTHE NAVE HAS WEPT FOR YEARS.\nMIND THE TIDE.", 14: "LUX AETERNA\nCLIMB TO THE LIGHT.\nITS HEART STILL BEATS."}
FLOORS = ("ice_floor", "grass", "block", "core_floor", "metal", "masonry")      # el suelo, por orden de preferencia

BOSS = """; Jefe del nivel {n}, provisional: entra, se queda quieto y recibe golpes.
HIT_X     = 4
HIT_Y     = 4
HIT_W     = 24
HIT_H     = 44
TOUCH_X   = 5
TOUCH_Y   = 8
TOUCH_W   = 22
TOUCH_H   = 40
TOUCH_DMG = 4
STAND     = BOSS_FLOOR - 48
MAX_X     = MAX_CAM + 240 - 32

bank_start:
    lda #{elem}
    sta boss_elem
    lda #<(MAX_X-16)
    sta boss_x
    lda #>(MAX_X-16)
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    rts

bank_tick:
    lda boss_state
    beq @done
    bmi @fall
    cmp #B_INTRO
    bne @done
    jsr boss_gravity
    bcc @done
    dec boss_timer
    bne @done
    lda #2
    sta boss_state
@done:
    rts
@fall:
    jmp boss_gravity

bank_draw:
    ldy #MS_boss_idle
    jmp paint

bullets:
"""


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def write(name, text):
    (ROOT / name).write_text(text, encoding="utf-8", newline="\n")
    print("  " + name)


def swap(text, pattern, new):
    """Cambia lo único que casa con el patrón."""
    text, times = re.subn(pattern, new, text, flags=re.M)
    assert times == 1, f"{pattern}: {times} veces"
    return text


def level_map(n, chunks, floor, wall):
    # shortcut: la arena sale lisa; la que pide el apartado Jefe de cada nivel se dibuja al empezar su fase
    lines = [f"; Nivel {n}, provisional: llano, con lo que lleva cada tramo"]
    for k, chunk in enumerate(chunks):
        rows, hard = [["."] * 16 for _ in range(11)] + [[floor] * 16, [wall] * 16], []
        if k == 11:
            rows[0] = [wall] * 16
            for row in rows[1:11]:
                row[15] = wall
        else:
            if k == 0:
                rows[10][3] = "P"
            if chunk["beacon"]:
                rows[10][2] = "K"
            for i, letter in enumerate(chunk["foes"]):
                rows[10][4 + 3 * i] = letter
            for i, letter in enumerate([*chunk["prizes"]] + ["H"] * chunk["capsules"]):
                rows[8][4 + 3 * i] = letter
            hard = [f"hard {letter} {5 + 3 * i} 10" for i, letter in enumerate(chunk["hard"])]
        lines += ["", f"; {k}", "chunk", *("".join(row) for row in rows), "end", *hard]
    return "\n".join(lines) + "\n"


def foe_stub(letter, elem, hp, drawing):
    """Un enemigo quieto, con la caja justa de su primer dibujo."""
    rows = drawing.rows or [[1] * 24] * 32                      # un compose no tiene filas: es el guardián
    ys, xs = [y for y, row in enumerate(rows) if any(row)], [x for row in rows for x, dot in enumerate(row) if dot]
    box = dict(DX=min(xs), DY=min(ys), W=max(xs) - min(xs) + 1, H=max(ys) - min(ys) + 1)
    consts = dict(HP=hp, DMG=2, ELEM=elem, **box)
    return "\n".join(["", *(f"{letter}_{name:<4} = {value}" for name, value in consts.items()), f"upd_{letter}:", "    rts",
                      f"drw_{letter}:", f"    ldy #MS_{letter}0", "    jmp paint", f"hit_{letter} = foe_none"])


def main():
    n = int(sys.argv[1])
    assert n in SONGS and not (ROOT / f"assets/level{n}.txt").exists(), f"el nivel {n} no está en el plan o ya existe"
    assert (ROOT / f"assets/level{n - 1}.txt").exists(), f"antes va el {n - 1}: los niveles se numeran por su orden en LEVELS"
    if n in STAGES:
        foes, chunks = {}, [dict(foes="", hard="", prizes={}, beacon=k in (3, 6, 9), capsules=0) for k in range(12)]
    else:
        foes, chunks = nivel.plan(n)
    names = {code: f"V_{name}" if code else "0" for name, code in nivel.ELEMENTS.items()}
    found = "" if n in STAGES else re.search(r"\*\*Jefe: .*?\*\* Elemento: (\w+)", read("PLAN.md").split(f"### Nivel {n}:")[1])[1]
    sketch = min(n, 10)
    for kind in ("tiles", "sprites"):
        shutil.copy(ROOT / f"docs/plan/bocetos/{kind}{sketch}.txt", ROOT / f"assets/art/{kind}{n}.txt")
        print(f"  assets/art/{kind}{n}.txt")
    blocks = {b.name: b for b in art.parse(ROOT / f"assets/art/tiles{n}.txt")[2]}
    floor = next(name for name in FLOORS if name in blocks)
    wall = next(name for name, b in blocks.items() if art.collision(b) == "solid")
    write(f"assets/level{n}.txt", level_map(n, chunks, blocks[floor].args[2], blocks[wall].args[2]))
    drawings = {b.name: b for name in ("foes", f"sprites{n}") for b in art.parse(ROOT / f"assets/art/{name}.txt")[2]}
    write(f"src/world{n}.asm", f"; Nivel {n}, provisional: los enemigos están en su sitio y no hacen nada.\n"
          + "\n".join(foe_stub(ch, names[elem or 0], hp, drawings[ch + "0"]) for ch, (elem, hp) in foes.items())
          + "\n\nbank_start:\nbank_tick:\nbank_draw:\n    rts\nbullets:\n")
    write(f"src/boss{n}.asm", BOSS.format(n=n, elem=f"V_{found}" if found in nivel.ELEMENTS else "0"))
    colors = re.search(r"^palette sp3 .*$", read(f"assets/art/sprites{n}.txt"), re.M)[0]
    write(f"assets/art/boss{n}.txt", f"; Jefe del nivel {n}, provisional: el del nivel 1.\n"
          + swap(read("assets/art/boss1.txt"), r"^palette sp3 .*$", colors).split("\n", 1)[1])
    level, boss = SONGS[n]
    text = swap(read("tools/assets.py"), r"^LEVELS = \[(.*)\]$", rf'LEVELS = [\1, ({n}, "{level}")]')
    write("tools/assets.py", swap(text, r"^BOSSES = \{(.*)\}$", rf'BOSSES = {{\1, {n}: "{boss}"}}'))
    if n in STAGES:                     # sin su rótulo, saldría el del nivel 1
        write("assets/story.txt", read("assets/story.txt").rstrip() + f"\n\nlevel {n} {STAGES[n]}\n")
    bank = '.bank {b}, $A000\n.scope {name}\n.include "../build/gen/{gen}.asm"\n.include "bank.asm"\n.include "{name}.asm"\n.endscope\n\n'
    before, after = read("src/main.asm").split(".bank BANK_ROOM, $A000")
    write("src/main.asm", (before + bank.format(b=f"BANK_LEVEL+{n - 1}", name=f"world{n}", gen=f"level{n}") + ".bank BANK_ROOM, $A000" + after.rstrip()
                           + "\n\n" + bank.format(b=f"BANK_BOSS+{n - 1}", name=f"boss{n}", gen=f"boss{n}")).rstrip() + "\n")


if __name__ == "__main__":
    main()
