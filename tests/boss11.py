"""The Empty Choir: turnos, cinco ataques, segunda fase y acorde."""
from bosses import *  # noqa: F401,F403

REST, SING, CHORD = 2, 3, 4
EMBER, ICENOTE, GUST, BOLT, DROP, BEAM = range(6)      # las balas, desde EB_OWN
E_FIRE, E_ICE, E_WIND, E_THUNDER, E_WATER = range(5)
EB_OWN = 3
CALM = [0, 1, 2, 3, 4, 1, 3, 2]
FURY = [4, 3, 2, 1, 0, 3, 1, 2]
WARN = [30, 36, 30, 36, 30]
CHAIRS = [48, 80, 112, 144, 176]


def var(e, name, i=0):
    return e[e.symbols["boss11." + name] + i]


def bul(e, kind=None):
    """Las balas en vuelo: (tipo, x en la arena, y)."""
    s = e.symbols
    out = []
    for i in range(EBULLETS):
        t = e[s["e_type"] + i]
        if t and (kind is None or t - EB_OWN == kind):
            out.append((t - EB_OWN, e[s["e_x"] + i] + 256 * e[s["e_xh"] + i] - CAM, e[s["e_y"] + i]))
    return out


def block(g, col, row):
    """El bloque del mapa en esa columna de la arena."""
    e = g.e
    return e[e.symbols["level_ram"] + (CAM // 16 + col) * 16 + row]


def stand(e, x):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, 148, 0, 0


def sing(g, states, elem, rage=0, aria=40, dif=NORMAL):
    """La de ese elemento, recién levantada."""
    arena(g, states, 11, dif=dif)
    e = g.e
    stand(e, aria)
    e["boss_rage"], e["boss_attack"] = rage, (FURY if rage else CALM).index(elem)
    e[e.symbols["boss11.turns"]] = 4 if rage else 0
    e["boss_state"], e["boss_timer"] = REST, 1
    g.run(1)
    check(e["boss_state"] == SING and var(e, "sg_e") == elem, f"sale el estado {e['boss_state']} con {var(e, 'sg_e')}")
    return e


def until_warn(g, aria):
    """Hasta que empieza el aviso."""
    for _ in range(200):
        g.e["invuln"] = 60
        stand(g.e, aria)
        g.run(1)
        if var(g.e, "sg_w"):
            return
    raise AssertionError("no avisa")


def until_shot(g, aria):
    for n in range(1, 80):
        g.e["invuln"] = 60
        stand(g.e, aria)
        g.run(1)
        if bul(g.e):
            return n
    raise AssertionError("no dispara")


def test_intro(g, states):
    arena(g, states, 11)
    e = g.e
    check(e["boss_hp"] == 96 and not e["boss_rage"] and e["boss_state"] == REST, f"vida {e['boss_hp']}, estado {e['boss_state']}")
    check(e["boss_y", 2] >= 512, f"en silencio su caja sigue en pantalla: y={e['boss_y', 2]}")
    hood = [block(g, 3 + 2 * i, 9) for i in range(5)]
    check(len(set(hood)) == 1 and hood[0] != block(g, 4, 9), f"las sillas: {hood}")
    photo(g, "boss11_sillas", 2)


def test_order(g, states):
    """Las dos fases dando la vuelta: su elemento, su silla vacía, 180 de turno y 40 de silencio."""
    for rage, turns in ((0, CALM), (1, FURY)):
        arena(g, states, 11)
        e = g.e
        seated, legs, both = block(g, 3, 9), block(g, 3, 10), 0
        e["boss_rage"], e["boss_attack"] = rage, 0
        e[e.symbols["boss11.turns"]] = 4
        seen, silence, quiet = [], [], 0
        alive = [0, 0]
        for _ in range(3000):
            e["invuln"] = 60
            stand(e, 20)
            g.run(1)
            for i in (0, 1):
                t = var(e, "sg_t", i)
                if t and not alive[i]:
                    k = var(e, "sg_e", i)
                    seen.append(k)
                    check(block(g, 3 + 2 * k, 9) != seated, f"la silla {k} sigue ocupada")
                    check(i == 0 or var(e, "sg_t") == 89, f"la segunda entra con la primera en {var(e, 'sg_t')}")
                if alive[i] and not t:
                    k = var(e, "sg_e", i)
                    check((block(g, 3 + 2 * k, 9), block(g, 3 + 2 * k, 10)) == (seated, legs), f"la {k} no se vuelve a sentar")
                alive[i] = t
            both += bool(alive[0] and alive[1])
            if e["boss_state"] == REST:
                check(not quiet or e["boss_y", 2] >= 512, "en el silencio se le puede pegar")
                quiet += 1
            elif quiet:
                silence.append(quiet)
                quiet = 0
            if len(seen) >= 8:
                break
        check(seen[:8] == turns, f"furia {rage}: cantan {seen[:8]}")
        check(bool(both) == bool(rage), f"furia {rage}: cantan a la vez {both} cuadros")
        check(all(s == 40 for s in silence[1:]), f"silencios {silence}")


def test_voice(g, states):
    """Elemento, color, flota entre 16 y 39 px y solo recibe daño mientras canta."""
    colors = [[6, 22, 38], [12, 44, 60], [10, 26, 42], [7, 40, 56], [2, 18, 34]]
    for k in range(5):
        e = sing(g, states, k)
        g.run(2)
        check(e["boss_elem"] == FIRE + k, f"elemento {e['boss_elem']}")
        check([e[e.symbols["pal_buf"] + i] for i in (29, 30, 31)] == colors[k], f"color de {k}")
        check(x_of(e) == CHAIRS[k], f"canta en x={x_of(e)}")
    e = sing(g, states, E_FIRE)
    feet = []
    for _ in range(170):
        e["invuln"] = 60
        g.run(1)
        feet.append(176 - e["boss_y", 2] - 32)
    check(min(feet) == 16 and 36 <= max(feet) <= 40, f"flota entre {min(feet)} y {max(feet)}")
    check(boxes(e) == [0, 2, 16, 32, 2, 4, 12, 26], f"cajas {boxes(e)}")
    photo(g, "boss11_canta", 0)


def test_hit(g, states):
    """Se le pega mientras canta; en el silencio, no."""
    e = sing(g, states, E_FIRE, aria=4)
    hp = e["boss_hp"]
    for n in range(150):
        e["invuln"] = 60
        stand(e, 4)
        e["facing"] = 0
        g.run(1, *(["B"] if n % 30 < 20 else []))
    check(e["boss_hp"] < hp, "cantando no recibe daño")


def test_fire(g, states):
    e = sing(g, states, E_FIRE, aria=8)
    until_warn(g, 8)
    check(var(e, "sg_w") == WARN[E_FIRE] + 8, f"aviso {var(e, 'sg_w')}")
    check(drawn(g, "boss11.ms_boss_up") or (g.run(1), drawn(g, "boss11.ms_boss_up"))[1], "no alza la cabeza")
    n = until_shot(g, 8)
    check(n == 38, f"dispara a los {n}")
    first = sorted(bul(e, EMBER))
    check([b[2] for b in first] == [160, 160], f"no van a ras de suelo: {first}")
    g.run(4)
    second = sorted(bul(e, EMBER))
    check(len(first) == 2 and [b[1] - a[1] for a, b in zip(first, second)] == [-10, 10], f"notas {first} -> {second}")
    stand(e, 8)
    e["invuln"] = 0
    check(damage(g, 60) == 3, "de pie no le da")


def test_fire_jump(g, states):
    sing(g, states, E_FIRE, aria=8)
    until_warn(g, 8)
    g.e["invuln"] = 0
    check(window(g, 75) >= 8, "no hay margen para saltarla")


def test_ice(g, states):
    for aria in (8, 100, 220):
        e = sing(g, states, E_ICE, aria=aria)
        until_warn(g, aria)
        n = until_shot(g, aria)
        xs = sorted(b[1] for b in bul(e, ICENOTE))
        check(n == 44 and len(xs) == 3 and xs[1] - xs[0] == 64 == xs[2] - xs[1], f"aviso {n}, caen en {xs}")
        check(min(abs(x + 3 - aria) for x in xs) <= 3, f"ninguna cae sobre Aria ({aria}): {xs}")
        e["invuln"] = 0
        check(damage(g, 45) == 3, f"quieta en {aria} no le da")
    sing(g, states, E_ICE, aria=100)
    until_warn(g, 100)
    g.e["invuln"] = 0
    check(not damage(g, 90, lambda k: ("RIGHT",) if 10 <= k < 26 else ()), "apartándose le da")


def test_wind(g, states):
    for aria in (8, 220):
        e = sing(g, states, E_WIND, aria=aria)
        until_warn(g, aria)
        check(until_shot(g, aria) == 38, "aviso")
        x = bul(e, GUST)[0][1]
        g.run(5)
        check(bul(e, GUST)[0][1] - x == (10 if aria > 112 else -10), f"va de {x} a {bul(e, GUST)[0][1]}")
        e["invuln"] = 0
        now = e.save()
        check(damage(g, 90) == 3, "de pie no le da")
        e.load(now)
        check(not damage(g, 90, lambda k: ("DOWN",)), "agachada le da")


def test_thunder(g, states):
    for aria in (8, 70, 220):
        e = sing(g, states, E_THUNDER, aria=aria)
        until_warn(g, aria)
        g.run(2)
        tile = g.rom("boss11.ms_gleam", 4)[3]
        high = [e.ram[i + 3] for i in range(0x200, 0x300, 4) if e.ram[i] < 165 and e.ram[i + 1] == tile]
        check(any(abs(x - aria) <= 12 for x in high), f"la marca no se ve sobre su cabeza ({aria}): {high}")
        check(until_shot(g, aria) == 42, "aviso")
        last = None
        for _ in range(60):
            e["invuln"] = 60
            stand(e, 20 if aria != 8 else 200)
            g.run(1)
            last = bul(e, BOLT) or [None]
            if last[0] is None:
                break
            end = last[0]
        check(abs(end[1] + 3 - aria) <= 8 and end[2] >= 160, f"apuntaba a {aria} y acaba en {end}")


def test_water(g, states):
    e = sing(g, states, E_WATER, aria=8)
    until_warn(g, 8)
    check(until_shot(g, 8) == 38, "aviso")
    ys, xs = [], []
    for _ in range(90):
        e["invuln"] = 60
        stand(e, 8)
        g.run(1)
        if not bul(e, DROP):
            break
        xs.append(bul(e, DROP)[0][1])
        ys.append(bul(e, DROP)[0][2])
    check(30 <= len(xs) and xs[0] - xs[20] == 30, f"rueda {xs[:21]}")
    check(max(ys) <= 156, f"bota en y={max(ys)}")
    low = ys.index(max(ys))
    top = min(ys[low:low + 45])
    check(28 <= max(ys) - top <= 36, f"bota {max(ys) - top} px")


def test_phase(g, states):
    """La segunda fase llega en las tres dificultades, empieza por el acorde y en calma no sale."""
    for dif, hp, at in ((NORMAL, 96, 48), (EASY, 72, 36), (HARD, 96, 72)):
        e = sing(g, states, E_FIRE, dif=dif)
        check(e["boss_hp"] == hp, f"vida {e['boss_hp']}")
        e["boss_hp"] = at + 1
        for n in range(400):
            e["invuln"] = 60
            stand(e, 4)
            e["facing"] = 0
            g.run(1, *(["B"] if n % 30 < 20 else []))
            if e["boss_rage"]:
                break
        check(e["boss_rage"] == 1 and e["boss_hp"] <= at, f"dificultad {dif}: no se enfurece")
        for _ in range(200):
            e["invuln"] = 60
            g.run(1)
            if e["boss_state"] == CHORD:
                break
        check(e["boss_state"] == CHORD, "no llega el acorde")
        check(block(g, 3, 9) == block(g, 5, 9), "las que cantaban no se sientan")
    arena(g, states, 11)
    for _ in range(2500):
        g.e["invuln"] = 60
        g.run(1)
        check(g.e["boss_state"] != CHORD and not var(g.e, "sg_t", 1), "en calma sale lo de la furia")


def test_chord(g, states):
    for aria in (4, 60, 119, 120, 180, 228):
        arena(g, states, 11)
        e = g.e
        stand(e, aria)
        seated = block(g, 3, 9)
        e["boss_rage"], e["boss_state"], e["boss_timer"] = 1, REST, 1
        e[e.symbols["boss11.turns"]] = 0
        for _ in range(12):
            e["invuln"] = 60
            stand(e, aria)
            g.run(1)
        check(e["boss_state"] == CHORD and all(block(g, 3 + 2 * i, 8) == seated for i in range(5)), "no se levantan todas")
        check(e["boss_y", 2] >= 512, "en el acorde se le puede pegar")
        gap = var(e, "gap")
        check(abs(gap + 24 - (aria + 5)) <= 64 and gap <= 192, f"Aria en {aria}, hueco en {gap}")
        if aria == 60:
            photo(g, "boss11_hueco", 1)
        # se llega andando: al centro del hueco desde que brilla
        e["invuln"], e["hp"] = 0, e["max_hp"]
        hp, warned, xs = e["hp"], 0, []
        for _ in range(120):
            d = gap + 19 - (e["px", 2] - CAM)
            g.run(1, *(["RIGHT"] if d > 6 else ["LEFT"] if d < -6 else []))
            check(e["hp"] == hp, f"desde {aria}, andando, le da")
            if bul(e, BEAM) and not xs:
                xs = sorted(b[1] for b in bul(e, BEAM))
            warned += not xs
            if warned == 20 and not xs:
                tile = g.rom("boss11.ms_gleam", 4)[3]
                lit = {e.ram[i + 3] for i in range(0x200, 0x300, 4) if e.ram[i] < 239 and e.ram[i + 1] == tile}
                check({gap, gap + 32} <= lit, f"los bordes del hueco {gap} brillan en {sorted(lit)}")
            if aria == 60 and warned == 20 and not xs:
                photo(g, "boss11_hueco", 1)
        check(warned >= 42, f"el hueco brilla {warned + 6}")
        free = [x for x in range(240) if not any(b <= x < b + 32 for b in xs)]
        check(free == list(range(gap, gap + 48)), f"notas en {xs}, hueco {gap}")
        finish = [block(g, 3 + 2 * i, 9) for i in range(5)]
        check(finish == [seated] * 5 and e["boss_state"] in (REST, SING), f"no se sientan: {finish}")


def test_death(g, states):
    e = sing(g, states, E_ICE)
    until_warn(g, 100)
    e["boss_hp"] = 0
    e["hp"], e["invuln"] = 1, 0
    e["boss_state"] = 0x81
    e["boss_timer"] = 180
    for _ in range(60):
        e["invuln"] = 60
        g.run(1)
    check(not bul(e) and e["boss_state"] == 0x81, "caída sigue atacando")


def test_touch(g, states):
    e = sing(g, states, E_FIRE, aria=8)
    g.run(2)
    stand(e, 50)
    e["invuln"], e["hp"] = 0, e["max_hp"]
    check(damage(g, 3) == 4, "tocarla no quita 4")


def test_fifth(g, states):
    """En la furia, el acorde cada cinco turnos: cuatro dobles entre dos."""
    arena(g, states, 11)
    e = g.e
    e["boss_rage"], e["boss_state"], e["boss_timer"] = 1, REST, 1
    e[e.symbols["boss11.turns"]] = 0
    seen, before = [], REST
    for _ in range(3000):
        e["invuln"] = 60
        stand(e, 20)
        g.run(1)
        now = e["boss_state"]
        if now != before and now != REST:
            seen.append(now)
        before = now
        if len(seen) == 6:
            break
    check(seen == [CHORD] + [SING] * 4 + [CHORD], f"turnos de la furia: {seen}")
