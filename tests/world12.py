"""La etapa II: la nota, el atril, el andante y el cirio."""
from foes import *  # noqa: F401,F403

LEVEL = 12
EB_OWN = 3
FLOOR_Y = 148


def ms(g, name):
    return drawn(g, "world12.ms_" + name)


def shots(g):
    s = g.e.symbols
    return [(g.e[s["e_x"] + i] + 256 * g.e[s["e_xh"] + i], g.e[s["e_y"] + i]) for i in range(EBULLETS) if g.e[s["e_type"] + i]]


# ---------------------------------------------------------- N

def test_note(g, states):
    """Cuelga; a 48 px se enciende 24 cuadros, cae y corre 64 px."""
    stage(g, states, LEVEL)
    read = foe(g, "N", 70, y=80)
    g.run(30)
    check(read("o_state") == 0 and read("o_y") == 80 and ms(g, "N0"), "lejos no se queda colgada")
    stage(g, states, LEVEL)
    read = foe(g, "N", 40, y=80)
    g.run(1)
    n = during(g, read, 1)
    check(n == 24, f"avisa {n} cuadros")
    g.shot("w12-nota-cae")
    during(g, read, 2)
    x = left(read)
    n = 0
    while read("o_type") and n < 90:
        last = left(read)
        g.run(1)
        n += 1
    check(30 <= n <= 33 and 60 <= x - last <= 66, f"corre {x - last} px en {n} cuadros")


# ---------------------------------------------------------- O

def test_stand(g, states):
    """A 96 px se endereza en 30 cuadros, lanza tres hojas y descansa 60."""
    stage(g, states, LEVEL)
    read = foe(g, "O", 130)
    g.run(40)
    check(read("o_state") == 0 and not shots(g), "lejos se levanta")
    stage(g, states, LEVEL)
    read = foe(g, "O", 80)
    g.run(1)
    g.shot("w12-atril-humea")
    n = during(g, read, 1)
    check(n == 30 and len(shots(g)) == 3, f"se endereza en {n} y lanza {len(shots(g))}")
    g.run(8)
    g.shot("w12-atril-hojas")
    check(len({y for _, y in shots(g)}) == 3, f"las hojas no abren en abanico: {shots(g)}")
    n = during(g, read, 2) + 8
    check(n == 60, f"descansa {n}")


def test_leaves(g, states):
    """De pie las hojas dan; saltar la baja y agacharse bajo la alta las esquiva."""
    for dodge, hurt in ((False, True), (True, False)):
        stage(g, states, LEVEL)
        foe(g, "O", 90)
        total = 0
        for i in range(120):
            keys = []
            if dodge:
                near = [(x - g.e["px", 2], y) for x, y in shots(g) if -8 < x - g.e["px", 2] < 34]
                if any(y > FLOOR_Y + 8 for _, y in near) or not g.e["grounded"]:
                    keys = ["A"]
                elif near:
                    keys = ["DOWN"]
            g.run(1, *keys)
            total = max(total, lost(g))
        check(total == (2 if hurt else 0), f"{'esquivando' if dodge else 'quieta'} pierde {total}")


# ---------------------------------------------------------- W y X

def test_slag_and_candle(g, states):
    """El andante deja llama al morir salvo con WATER; el cirio derrama una gota a cada lado cada segundo y medio."""
    for letter, hp, dmg, elem in (("N", 1, 2, FIRE), ("O", 3, 0, 0), ("W", 3, 2, FIRE), ("X", 2, 2, FIRE)):
        stage(g, states, LEVEL)
        got = [g.level_data(n, LEVEL)[kind(letter) - 1] for n in ("foe_hp", "foe_dmg", "foe_elem")]
        check(got == [hp, dmg, elem], f"{letter}: {got}")
    stage(g, states, LEVEL)
    read = foe(g, "X", 90)
    g.run(89)
    check(not shots(g), "la gota sale antes")
    g.run(3)
    check(len(shots(g)) == 2, "el cirio no derrama las dos gotas")
    start = sorted(s[0] for s in shots(g))
    g.shot("w12-cirio")
    check(start[0] < start[1], f"no salen una a cada lado: {start}")
    x = last = shots(g)[0][0]
    for _ in range(90):
        g.e["invuln"] = 60
        g.run(1)
        if not shots(g):
            break
        last = shots(g)[0][0]
    check(56 <= x - last <= 70, f"la gota rueda {x - last} px")   # unos 18 cayendo y 48 rodando
    stage(g, states, LEVEL)
    foe(g, "X", 40)
    for _ in range(200):
        g.run(1)
        if lost(g):
            break
    check(lost(g) == 2, f"la gota quita {lost(g)}")
    stage(g, states, LEVEL)
    read = foe(g, "W", 60)
    x = left(read)
    g.run(20)
    check(left(read) < x and (ms(g, "W0") or ms(g, "W1")), "el andante no anda")
    g.shot("w12-andante")


def test_slag_flame(g, states):
    """La llama del andante dura 40 cuadros; vencido con WATER no la deja."""
    for voice in (CRIMSON, WATER):
        stage(g, states, LEVEL)
        read = foe(g, "W", 80, o_hp=1)
        use(g, voice)
        col = (left(read) + 8) // 16
        cell = 0x6000 + col * 16 + 10
        shoot(g, read, 12)
        flame = g.e.symbols["world12.BLOCK_flame_top"]
        near = [0x6000 + c * 16 + 10 for c in (col - 1, col, col + 1)]
        check(not read("o_type"), f"con {VOICES[voice]} no muere")
        lit = [c for c in near if g.e[c] == flame]
        check(bool(lit) == (voice == CRIMSON), f"con {VOICES[voice]}: llamas {len(lit)}")
        n = 0
        while lit and g.e[lit[0]] == flame and n < 90:
            g.run(1)
            n += 1
        check(not lit or 25 <= n <= 41, f"la llama dura {n}")


def test_note_wall(g, states):
    """La nota que choca con una pared se apaga."""
    stage(g, states, LEVEL)
    px = g.e["px", 2]
    g.e[0x6000 + (px + 20) // 16 * 16 + 10] = g.e.symbols["world12.BLOCK_body"]
    read = foe(g, "N", 46, y=80)
    for _ in range(120):
        g.e["invuln"] = 60
        g.run(1)
        if read("o_state") == 3:
            break
    x = last = left(read)
    n = 0
    while read("o_type") and n < 60:
        last = left(read)
        g.run(1)
        n += 1
    check(n < 20 and x - last < 24, f"atraviesa la pared: corre {x - last} px en {n} cuadros")
