"""Ayudas para probar los enemigos de cualquier nivel: las usan world3.py, world4.py y world5.py."""
from game import *  # noqa: F401,F403

FX_BOOM, FX_SPARK = 1, 3
FLAT = ["." * 32] * 11 + ["#" * 32] * 2
# entre un muro (columna 21) y un foso (columnas 16 y 17)
PEN = ["." * 32] * 9 + ["." * 21 + "#" + "." * 10] * 2 + ["#" * 16 + ".." + "#" * 14] * 2
HERE = (STAGE + 15) * 16          # la columna en la que stage deja a Aria


def rows_with(cells, base=FLAT):
    """FLAT con esos caracteres cambiados: {(columna, fila): carácter}."""
    rows = [list(r) for r in base]
    for (c, r), ch in cells.items():
        rows[r][c] = ch
    return ["".join(r) for r in rows]


def oam(g, name):
    """Los sprites en pantalla de ese dibujo, como (x, tile, atributos); vacío si no se ve entero."""
    data = g.rom(f"world{g.e['world'] + 1}.ms_{name}", 64)
    tiles = set()
    for i in range(1, 64, 4):
        if data[i] & 0x80:
            break
        tiles.add(data[i + 2])
    found = [(g.e.ram[i + 3], g.e.ram[i + 1], g.e.ram[i + 2]) for i in range(0x200, 0x300, 4) if g.e.ram[i] < 239 and g.e.ram[i + 1] in tiles]
    return found if tiles == {t for _, t, _ in found} else []


def watch(g, names, frames):
    """Cuáles de esos dibujos llegan a verse en esos cuadros."""
    seen = set()
    for _ in range(frames):
        g.e["invuln"] = 60
        g.run(1)
        seen |= {n for n in names if oam(g, n)}
    return seen


def pinned(g, frames, **where):
    """Cuadros con Aria clavada en un sitio y sin recibir daño: pinned(g, 10, px=300)."""
    for _ in range(frames):
        for name, value in where.items():
            g.e[name, 2] = value
        g.e["invuln"] = 60
        g.run(1)


def beats(g, names, frames):
    """Cuántas veces cambia lo que se ve de esos dibujos, también si solo se refleja."""
    seen = []
    for _ in range(frames):
        g.run(1)
        seen.append([sorted(sprite[1:] for sprite in oam(g, n)) for n in names])
    return sum(a != b for a, b in zip(seen, seen[1:]))


def fx(g):
    return [g.e[g.e.symbols["f_type"] + i] for i in range(6)]


def shoot(g, read, dy, kind_=1):
    put_shot(g.e, 0, kind_, left(read) - 10, read("o_y") + dy)
    g.run(12)


def elements(g, states, level, letter, dy, y=None, **fields):
    """De 6 de vida: CRIMSON quita 1, la voz que vence a su elemento el doble y la de su elemento, nada; sin elemento, todas 1."""
    stage(g, states, level)
    elem = g.level_data("foe_elem", 11)[kind(letter) - 1]
    double = next((v for v, loser in BEATS.items() if loser == elem), None)
    for voice, rest in ((CRIMSON, 5), (double, 4), (elem, 6)) if elem else ((CRIMSON, 5), (ICE, 5), (WIND, 5)):
        stage(g, states, level)
        read = foe(g, letter, 90, y=y, o_hp=6, **fields)
        use(g, voice)
        shoot(g, read, dy)
        check(read("o_hp") == rest, f"{letter} con {VOICES[voice]} le quedan {read('o_hp')} de 6")


def dies(g, states, level, letter, dy, n, y=None, **fields):
    stage(g, states, level)
    read = foe(g, letter, 90, y=y, **fields)
    got = hits_to_kill(g, read, letter, dy)
    check(got == n, f"{letter} aguanta {got} disparos")


def pen(g, states, level, letter, slot_y, frames, lo, hi, **fields):
    """Va entre el foso y el muro sin caerse ni atravesarlo: devuelve por dónde anda, desde la columna 18."""
    e = g.e
    stage(g, states, level, PEN)
    e["px", 2] = (STAGE + 13) * 16
    read, seen = put_enemy(g, kind(letter), (STAGE + 19) * 16, slot_y, hp=3, **fields), set()
    for _ in range(frames):
        e["invuln"] = 60
        g.run(1)
        seen.add((left(read) - (STAGE + 18) * 16, read("o_dir")))
    xs = [x for x, _ in seen]
    check(read("o_type") == kind(letter) and lo[0] <= min(xs) <= lo[1] and hi[0] <= max(xs) <= hi[1],
          f"{letter} anda de {min(xs)} a {max(xs)}")
    return read, seen
