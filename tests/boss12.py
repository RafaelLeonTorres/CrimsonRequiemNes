"""The Last Measure: los tiempos del suelo, compás, anacrusa, redoble, descanso y segunda fase."""
from bosses import *  # noqa: F401,F403

REST, COMPAS, ANACRUSA, REDOBLE = 2, 3, 4, 5
ORDERS = [[0, 1, 2, 3], [3, 2, 1, 0], [1, 3, 0, 2]]


def var(e, name, i=0):
    return e[e.symbols["boss12." + name] + i]


def stand(e, x):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, 148, 0, 0


def floor(g):
    """Qué tiempos se ven encendidos en el mapa, un bit cada uno."""
    e, mask = g.e, 0
    for col in range(16):
        b = e[e.symbols["level_ram"] + (CAM // 16 + col) * 16 + 11]
        lit = b in (e.symbols["world12.BLOCK_beat_a_lit"], e.symbols["world12.BLOCK_beat_b_lit"])
        mask |= lit << col // 4
    return mask


def start(g, states, state, rage=0, aria=40, dif=NORMAL):
    arena(g, states, 12, dif=dif)
    e = g.e
    stand(e, aria)
    pat = [COMPAS, ANACRUSA] * 4 + [REDOBLE, COMPAS, ANACRUSA, COMPAS, REDOBLE, ANACRUSA, COMPAS, ANACRUSA]
    e["boss_rage"], e["boss_attack"] = rage, pat[8 * rage:].index(state)
    e["boss_state"], e["boss_timer"] = REST, 1
    for _ in range(100):
        e["invuln"] = 60
        stand(e, aria)
        g.run(1)
        if e["boss_state"] != REST:
            break
    check(e["boss_state"] == state, f"sale el estado {e['boss_state']}, no {state}")
    return e


def strikes(g, aria, frames):
    """(cuadro, tiempos que arden) cada vez que empieza a arder, y el aviso que tuvo cada tiempo."""
    e, out, lit, warns, old = g.e, [], {}, [], 0
    for n in range(frames):
        e["invuln"] = 60
        stand(e, aria)
        g.run(1)
        shown, fire = floor(g), var(e, "fire")
        for i in range(4):
            if shown >> i & 1:
                lit.setdefault(i, n)
            if (fire & ~old) >> i & 1:
                warns.append(n - lit.pop(i, n))
        if fire & ~old:
            out.append((n, fire & ~old))
        old = fire
    return out, warns


def test_intro(g, states):
    arena(g, states, 12)
    e = g.e
    check(e["boss_hp"] == 32 and not e["boss_rage"] and e["boss_state"] == REST, f"vida {e['boss_hp']}, estado {e['boss_state']}")
    check(not floor(g), "empieza con un tiempo encendido")
    check(e["boss_elem"] == FIRE, f"su elemento es {e['boss_elem']}")
    photo(g, "boss12_arena")


def test_compas(g, states):
    e = start(g, states, COMPAS)
    before, g.max_line = g.max_line, 0
    got, warns = strikes(g, 40, 450)
    check(g.max_line <= 8, f"{g.max_line} sprites en una línea")
    g.max_line = max(g.max_line, before)
    want = [1 << i for i in ORDERS[0] + ORDERS[1]]
    check([m for _, m in got[:8]] == want, f"orden {[m for _, m in got]}")
    check(all(w >= 30 for w in warns[:8]), f"avisos {warns}")
    check(all(b - a == 52 for (a, _), (b, _) in zip(got, got[1:8])), f"cadencia {got}")


def test_third_order(g, states):
    e = start(g, states, COMPAS)
    e[e.symbols["boss12.tandas"]] = 2
    got, _ = strikes(g, 40, 200)
    check([m for _, m in got[:4]] == [1 << i for i in ORDERS[2]], f"tercer orden {[m for _, m in got]}")


def flames(g):
    """Las x en pantalla de las llamas que se dibujan ahora."""
    tile, ram = g.rom("boss12.ms_boss_fire", 4)[3], g.e.ram
    return {ram[i + 3] for i in range(0x200, 0x300, 4) if ram[i] < 239 and ram[i + 1] == tile}


def test_flames(g, states):
    """Un tiempo: dos llamas separadas 32 px; dos tiempos: una cada uno, que alterna entre las dos."""
    for rage, want in ((0, 2), (1, 4)):
        e = start(g, states, COMPAS, rage=rage)
        now, seen = [], set()
        for n in range(48):
            e["invuln"] = 60
            stand(e, 100)
            g.run(1)
            if 39 <= n <= 44:
                now.append(len(flames(g)))
                seen |= {x // 16 * 16 for x in flames(g)}      # la sacudida mueve unos px
        xs = sorted(seen)
        check(len(xs) == want and all(b - a == 32 for a, b in zip(xs[::2], xs[1::2])), f"llamas en {xs}")
        check(set(now) == {2}, f"llamas por cuadro {now}")


def test_double(g, states):
    start(g, states, COMPAS, rage=1)
    before, g.max_line = g.max_line, 0
    got, _ = strikes(g, 40, 200)
    check(g.max_line <= 8, f"{g.max_line} sprites en una línea")
    g.max_line = max(g.max_line, before)
    check([m for _, m in got[:4]] == [5, 10, 5, 10], f"furiosa golpea {got}")


def test_redoble(g, states):
    sides = []
    for rolls in (0, 1):
        e = start(g, states, REDOBLE, rage=1) if not rolls else None
        if rolls:
            arena(g, states, 12)
            e = g.e
            e["boss_rage"], e["boss_attack"], e[e.symbols["boss12.rolls"]] = 1, 0, 1
            e["boss_state"], e["boss_timer"] = REST, 1
            while e["boss_state"] == REST:
                e["invuln"] = 60
                g.run(1)
        facing = e["boss_dir"]
        g.run(2)
        check(drawn(g, "boss12.ms_boss_lean"), "no se tumba")
        got, warns = strikes(g, 40, 128)
        check(facing == (1 if got[0][1] == 1 else 0), f"se tumba hacia el otro lado: {facing}, empieza por {got[0][1]}")
        sides.append([m for _, m in got])
        check(all(b - a == 20 for (a, _), (b, _) in zip(got, got[1:])), f"cadencia {got}")
        check(all(w >= 16 for w in warns), f"avisos {warns}")
        check(e["boss_state"] == REST and not floor(g), "no acaba o deja el suelo encendido")
    check(sorted(sides) == [[1, 2, 4, 8], [8, 4, 2, 1]], f"lados {sides}")


def test_fire_burns(g, states):
    for aria, hurts in ((27, True), (100, False)):
        e = start(g, states, COMPAS, aria=aria)
        hp = e["hp"]
        for _ in range(48):
            e["invuln"] = 0
            stand(e, aria)
            g.run(1)
        check((e["hp"] < hp) == hurts, f"en x={aria}: de {hp} a {e['hp']}")


def test_fire_reaches_jump(g, states):
    """Saltando sobre el tiempo que arde también quema, y quita 3."""
    e = start(g, states, COMPAS, aria=27)
    hp = e["hp"]
    for _ in range(48):
        e["invuln"] = 0
        stand(e, 27)
        e["py", 2] = 96
        g.run(1)
        if e["hp"] < hp:
            break
    check(hp - e["hp"] == 3, f"quita {hp - e['hp']}")


def test_touch(g, states):
    arena(g, states, 12)
    e = g.e
    for _ in range(100):
        e["invuln"] = 60
        g.run(1)
        if e["boss_state"] == REST and e["boss_y", 2] == 124:
            break
    hp = e["hp"]
    e["invuln"] = 0
    stand(e, e["boss_x", 2] - CAM)
    e["py", 2] = 130
    g.run(2)
    check(hp - e["hp"] == 4, f"tocarle quita {hp - e['hp']}")


def test_walk_out(g, states):
    """Desde el centro del tiempo, andando tras 8 cuadros de duda, se libra."""
    e = start(g, states, COMPAS, aria=27)
    hp = e["hp"]
    e["invuln"] = 0
    for n in range(48):
        g.run(1, *(("RIGHT",) if n >= 6 else ()))
    check(e["hp"] == hp, f"no da tiempo a salir: {hp} -> {e['hp']}")


def test_anacrusa(g, states):
    e = start(g, states, ANACRUSA, aria=100)
    s = e.symbols
    for n in range(40):
        e["invuln"] = 60
        stand(e, 100)
        g.run(1)
        if any(e[s["e_type"] + i] for i in range(EBULLETS)):
            break
    check(n >= 24, f"sin aviso: {n}")
    check(sum(bool(e[s["e_type"] + i]) for i in range(EBULLETS)) == 3, "no salen tres brasas")
    low = {}
    for _ in range(80):
        e["invuln"] = 60
        stand(e, 100)
        g.run(1)
        for i in range(EBULLETS):
            if e[s["e_type"] + i] and e[s["e_y"] + i] >= 150:
                low.setdefault(i, e[s["e_x"] + i] - 2)
    xs = sorted(low.values())
    check(len(xs) == 3 and abs(xs[1] - 100) <= 12 and all(b - a >= 32 for a, b in zip(xs, xs[1:])), f"caen en {xs}, Aria en 100")
    check(e["boss_state"] == COMPAS, "la anacrusa no enlaza con el compás")


def test_rest(g, states):
    """Baja junto a un tiempo que no es el suyo, 78 cuadros en NORMAL, a tiro."""
    for aria in (20, 90, 150, 210):
        e = start(g, states, COMPAS, aria=aria)
        for _ in range(500):
            e["invuln"] = 60
            stand(e, aria)
            g.run(1)
            if e["boss_state"] == REST:
                break
        mine, its = (aria + 5) // 64, (var(e, "goal") + 8) // 64
        check(abs(mine - its) == 1, f"Aria en el {mine}, él junto al {its}")
        n = 0
        while e["boss_state"] == REST:
            e["invuln"] = 60
            stand(e, aria)
            g.run(1)
            n += 1
        check(78 <= n <= 118 and var(e, "goal_y") == 24, f"descansa {n}")


def test_never_calm(g, states):
    arena(g, states, 12)
    e, seen = g.e, set()
    for _ in range(2000):
        e["invuln"] = 60
        g.run(1)
        seen.add(e["boss_state"])
    check(seen >= {REST, COMPAS, ANACRUSA} and REDOBLE not in seen, f"en calma salen {seen}")


def test_rage(g, states):
    for dif in (EASY, NORMAL, HARD):
        e = start(g, states, COMPAS, dif=dif)
        for _ in range(45):
            e["invuln"] = 60
            stand(e, 40)
            g.run(1)
        check(floor(g), "nada encendido")
        e["boss_state"], e["boss_timer"], e["boss_rage"], e["boss_attack"] = 0x80, 60, 1, 0
        y = e["boss_y", 2]
        g.run(20)
        check(not floor(g) and not var(e, "fire"), "la furia deja el suelo encendido")
        check(e["boss_y", 2] == y, f"en la furia se cae: {y} -> {e['boss_y', 2]}")
        for _ in range(200):
            e["invuln"] = 60
            g.run(1)
            if e["boss_state"] == REDOBLE:
                break
        check(e["boss_state"] == REDOBLE, f"tras la furia no hay redoble: {e['boss_state']}")


TESTS = [v for k, v in list(globals().items()) if k.startswith("test_") and v.__module__ == __name__]
