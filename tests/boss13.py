"""The Weeping Bell: balanceo, badajo, lágrimas, tañido, marea y segunda fase."""
from bosses import *  # noqa: F401,F403

INTRO, REST, CLAPPER, TEARS, TOLL, TIDE = 1, 2, 3, 4, 5, 6
EB_OWN = 3
TEAR, RING, BWAVE = range(3)
CALM = [CLAPPER, TEARS, TOLL, CLAPPER, TOLL, TEARS, CLAPPER, TEARS, TOLL]
FURY = [TIDE, CLAPPER, TEARS, TIDE, TOLL, CLAPPER, TIDE, TEARS, TOLL]


def var(e, name, i=0):
    return e[e.symbols["boss13." + name] + i]


def bul(e, kind=None):
    """Las balas en vuelo: (tipo, x en la arena, y)."""
    s, out = e.symbols, []
    for i in range(EBULLETS):
        t = e[s["e_type"] + i]
        if t and (kind is None or t - EB_OWN == kind):
            out.append((t - EB_OWN, e[s["e_x"] + i] + 256 * e[s["e_xh"] + i] - CAM, e[s["e_y"] + i]))
    return out


def block(g, col, row):
    e = g.e
    return e[e.symbols["level_ram"] + (CAM // 16 + col) * 16 + row]


def water_rows(g):
    return [[block(g, c, r) for r in (8, 9, 10)] for c in range(16)]


def stand(e, x):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, 148, 0, 0


def start(g, states, dif=NORMAL, aria=40, boss=112, rage=0):
    """Colgando en (boss, 104), en reposo largo."""
    arena(g, states, 13, dif=dif)
    e = g.e
    stand(e, aria)
    e["boss_x", 2], e["boss_y", 2] = CAM + boss, 104
    e["boss_state"], e["boss_timer"], e["boss_rage"] = REST, 200, rage
    return e


def attack(g, states, kind, aria=40, boss=112, rage=0):
    """Desde el reposo, el ataque de ese tipo, recién empezado."""
    e = start(g, states, aria=aria, boss=boss, rage=rage)
    turns = FURY if rage else CALM
    e["boss_attack"], e["boss_timer"] = turns.index(kind), 1
    g.run(1)
    check(e["boss_state"] == kind, f"sale el estado {e['boss_state']}")
    return e


def safe(g, frames, aria=None):
    for _ in range(frames):
        g.e["invuln"] = 60
        if aria is not None:
            stand(g.e, aria)
        g.run(1)


def hop(g, frames=140):
    """Saltando cada lágrima cuando llega: lo que pierde Aria."""
    e, hold = g.e, 0

    def press(k):
        nonlocal hold
        x = x_of(e, "px")
        if not hold and e["grounded"] and any(0 < abs(t[1] - x) <= 22 and t[2] >= 150 for t in bul(e, TEAR)):
            hold = 24
        hold = max(hold - 1, 0)
        return ("A",) if hold else ()
    e["invuln"] = 0
    return damage(g, frames, press)


def until(g, cond, limit=300, aria=None):
    for n in range(limit):
        if cond():
            return n
        safe(g, 1, aria)
    raise AssertionError("no llega")


def test_intro(g, states):
    arena(g, states, 13)
    e = g.e
    check(e["boss_hp"] == 48 and e["boss_elem"] == WATER and e["boss_state"] == REST and not e["boss_rage"],
          f"vida {e['boss_hp']}, elemento {e['boss_elem']}, estado {e['boss_state']}")
    check(e["boss_y", 2] == 104 and not var(e, "tide_on"), f"cuelga en y={e['boss_y', 2]}")
    check([e[e.symbols["pal_buf"] + i] for i in (25, 26, 27, 29, 30, 31)] == [15, 0, 39, 15, 17, 49], "paletas")
    check(boxes(e) == [2, 4, 28, 54, 4, 8, 24, 48], f"cajas {boxes(e)}")
    check(len({block(g, c, 11) for c in range(16)}) == 1 and block(g, 5, 5) != block(g, 1, 0), "la nave")
    check(drawn(g, "boss13.ms_bell_idle") and drawn(g, "boss13.ms_chain") and drawn(g, "boss13.ms_clapper"), "no se ve")
    start(g, states, aria=20, boss=150)
    g.run(1)
    photo(g, "boss13_colgada", 1)


def test_entry(g, states):
    """Baja sola desde la bóveda sin recibir daño y sin la marea."""
    arena(g, states, 13)
    e = g.e
    e["boss_state"], e["boss_timer"] = INTRO, 90
    e["boss_y", 2] = 65536 - 48
    ys = []
    while e["boss_state"] == INTRO and len(ys) < 200:
        safe(g, 1, 20)
        ys.append(e["boss_y", 2])
    check(e["boss_state"] == REST and ys[-1] == 104 and e["boss_timer"] == 60, f"acaba en {ys[-1]}")
    check(75 <= len(ys) <= 78, f"tarda {len(ys)}")


def test_swing(g, states):
    """De lado a lado a 1,5 px, con el borde a 24 px: agachada pasa por encima; de pie, no."""
    e = start(g, states, aria=4, boss=112)
    xs = []
    for _ in range(300):
        e["invuln"], e["boss_timer"] = 60, 200
        g.run(1)
        xs.append(x_of(e))
    check((min(xs), max(xs)) == (8, 200), f"va de {min(xs)} a {max(xs)}")
    check(148 <= abs(xs[100] - xs[0]) <= 152 or len(set(xs)) > 100, "no se mueve")
    steps = {abs(b - a) for a, b in zip(xs, xs[1:])}
    check(steps <= {0, 1, 2} and {1, 2} <= steps, f"pasos {steps}")
    e = start(g, states, aria=100, boss=60)
    now = e.save()
    check(damage(g, 100) == 6, "de pie no la golpea")
    e.load(now)
    check(not damage(g, 100, lambda k: ("DOWN",)), "agachada la golpea")


def test_shots(g, states):
    """De pie se le da; agachada, no. En la bóveda, desde el suelo no."""
    for press, hits in ((("B",), True), (("B", "DOWN"), False)):
        e = start(g, states, aria=40, boss=120)
        hp = e["boss_hp"]
        for n in range(90):
            e["invuln"], e["boss_timer"] = 60, 200
            stand(e, 40)
            e["boss_x", 2], e["facing"] = CAM + 120, 0
            g.run(1, *(press if n % 30 < 20 else press[1:]))
        check((e["boss_hp"] < hp) == hits, f"con {press}: {e['boss_hp']}")


def test_order(g, states):
    """Cada fase en su orden, con un reposo de 24 o más entre ataques y la marea uno de cada tres solo furiosa."""
    for rage, turns in ((0, CALM), (1, FURY)):
        e = start(g, states, rage=rage)
        e["boss_attack"], e["boss_timer"] = 0, 1
        seen, rests, last, quiet = [], [], REST, 0
        for _ in range(4000):
            e["invuln"] = 60
            stand(e, 30)
            g.run(1)
            now = e["boss_state"]
            if now != last:
                if last == REST:
                    seen.append(now)
                    rests.append(quiet)
                quiet = 0
            quiet += now == REST
            last = now
            if len(seen) >= 10:
                break
        check(seen[:10] == turns + turns[:1], f"furia {rage}: {seen}")
        check(min(rests[1:]) >= 24, f"reposos {rests}")


def test_clapper(g, states):
    for aria in (6, 100, 222):
        e = attack(g, states, CLAPPER, aria=aria, boss=112)
        until(g, lambda: var(e, "step") == 1, aria=aria)
        x = x_of(e)
        check(x == min(max(aria - 11, 8), 200) and e["boss_y", 2] == 72, f"sobre Aria ({aria}): {x}, y={e['boss_y', 2]}")
        check(until(g, lambda: var(e, "step") == 2, aria=aria) == 30, "no vibra 30")
        check(x_of(e) == x, "se mueve vibrando")
        n = until(g, lambda: var(e, "step") == 3, aria=aria)
        check(e["boss_y", 2] == 128 and 8 <= n <= 30, f"cae en {n} hasta {e['boss_y', 2]}")
        waves = sorted(bul(e, BWAVE))
        check(len(waves) == 2 and {w[2] for w in waves} == {162} and waves[0][1] < x < waves[1][1], f"ondas {waves}")
        check(until(g, lambda: var(e, "step") == 4, aria=aria) == 48, "no se queda 48")
        until(g, lambda: e["boss_state"] == REST)
        check(e["boss_y", 2] == 104, f"vuelve a {e['boss_y', 2]}")
    e = attack(g, states, CLAPPER, aria=100)
    until(g, lambda: var(e, "step") == 1, aria=100)
    photo(g, "boss13_badajo", 6)
    now = e.save()
    until(g, lambda: var(e, "step") == 3, aria=20)
    photo(g, "boss13_suelo", 8)
    e.load(now)
    stand(e, 100)
    e["invuln"] = 0
    check(damage(g, 45) == 6, "quieta debajo no le da")
    e.load(now)
    # saliendo de debajo y saltando la onda
    e["invuln"] = 0
    until(g, lambda: var(e, "step") == 1) if not var(e, "step") else None
    ok = 0
    for jump in range(40, 80, 2):
        e.load(now)
        e["invuln"] = 0
        ok += not damage(g, 110, lambda k: ("LEFT",) if k < 34 else ("A",) if jump <= k < jump + 24 else ())
    check(ok >= 4, f"saliendo y saltando solo se libra en {ok} momentos")


def test_floor_hit(g, states):
    """En el suelo se le da de pie y agachada no se pasa."""
    e = attack(g, states, CLAPPER, aria=100)
    until(g, lambda: var(e, "step") == 3, aria=100)
    safe(g, 2)
    hp = e["boss_hp"]
    for n in range(40):
        e["invuln"] = 60
        stand(e, 20)
        e["facing"] = 0
        g.run(1, *(["B"] if n % 20 < 14 else []))
    check(e["boss_hp"] < hp, "en el suelo no se le da")


def test_tears(g, states):
    for aria in (8, 120, 220):
        e = attack(g, states, TEARS, aria=aria, boss=112)
        safe(g, 28, aria)
        check(not bul(e) and e["boss_y", 2] == 80, f"aviso: y={e['boss_y', 2]}, {bul(e)}")
        check(abs(x_of(e) + 11 - aria) >= 56, f"llora encima de Aria ({aria}): {x_of(e)}")
        check(drawn(g, "boss13.ms_bell_cry") and drawn(g, "boss13.ms_eye"), "no se le llenan los ojos")
        born = []
        for n in range(29, 108):
            safe(g, 1, aria)
            if len(bul(e, TEAR)) > (len(born) and born[-1][1]):
                born.append((n, len(bul(e, TEAR))))
        check(len(born) == 3 or len(born) == 2, f"lágrimas {born}")
        check([b - a for (a, _), (b, _) in zip(born, born[1:])] in ([24, 24], [24]), f"cada 24: {born}")
    e = attack(g, states, TEARS, aria=30)
    safe(g, 30, 30)
    photo(g, "boss13_ojos", 0)
    until(g, lambda: bul(e, TEAR), aria=30)
    x = bul(e, TEAR)[0][1]
    safe(g, 20, 30)
    check(x - bul(e, TEAR)[0][1] == 30, f"a 1,5 px: {x} -> {bul(e, TEAR)[0][1]}")
    photo(g, "boss13_lagrimas", 20)
    safe(g, 20, 30)
    check(bul(e, TEAR)[0][2] == 164, f"rueda por el suelo: y={bul(e, TEAR)[0][2]}")
    now = e.save()
    e["invuln"] = 0
    check(damage(g, 90) == 3, "de pie no le da")
    e.load(now)
    check(not hop(g), "saltándolas una a una le dan")


def test_toll(g, states):
    for aria, side, way in ((20, 200, -5), (220, 8, 5)):
        e = attack(g, states, TOLL, aria=aria, boss=112)
        safe(g, 29, aria)
        check(not bul(e) and x_of(e) == side and e["boss_y", 2] == 104, f"a un lado: {x_of(e)}, {e['boss_y', 2]}")
        check(drawn(g, "boss13.ms_bell_tilt"), "no se inclina")
        safe(g, 1, aria)
        ring = bul(e, RING)
        check(len(ring) == 1 and ring[0][2] == 142, f"anillo {ring}")
        safe(g, 2, aria)
        check(bul(e, RING)[0][1] - ring[0][1] == way, f"a 2,5 px: {ring[0][1]} -> {bul(e, RING)[0][1]}")
        now = e.save()
        e["invuln"] = 0
        check(damage(g, 90) == 3, "de pie no le da")
        e.load(now)
        e["invuln"] = 0
        check(not damage(g, 90, lambda k: ("DOWN",)), "agachada le da")
    e = attack(g, states, TOLL, aria=20)
    safe(g, 36, 20)
    photo(g, "boss13_tanido", 8)


def test_tide(g, states):
    """El suelo se moja 48 cuadros, el agua sube tres bloques 300 y se va sin dejar un bloque."""
    e = attack(g, states, TIDE, aria=40, rage=1)
    dry = water_rows(g)
    surf, deep = None, None
    safe(g, 17, 40)
    wet = water_rows(g)
    surf = wet[3][2]
    check(all(wet[c][2] == surf and wet[c][:2] == dry[c][:2] for c in range(15)) and wet[15] == dry[15], "suelo mojado")
    check(e["boss_state"] == TIDE and not e["wet"], "en el aviso ya flota")
    photo(g, "boss13_mojado", 0)
    check(until(g, lambda: e["boss_state"] == REST, aria=40) == 31, "no avisa 48")
    safe(g, 17, 40)
    full = water_rows(g)
    deep = full[3][1]
    check(all(full[c] == [surf, deep, deep] for c in range(15)) and full[15] == dry[15], f"agua: {full[3]}")
    check(e["wet"] == 1, "Aria no está dentro")
    e["boss_timer"] = 200
    photo(g, "boss13_marea", 40)
    n = 0
    while water_rows(g) != dry and n < 500:
        e["boss_state"], e["boss_timer"] = REST, 200
        safe(g, 1, 40)
        n += 1
    check(280 <= n <= 302, f"dura {n}")
    safe(g, 30, 40)
    check(water_rows(g) == dry and not var(e, "tide_on") and not e["wet"], "quedan bloques sueltos")


def test_whirl(g, states):
    """El remolino tira hacia el centro menos de lo que Aria anda."""
    e = attack(g, states, TIDE, aria=40, rage=1)
    safe(g, 80, 40)
    for x, sign in ((40, 1), (200, -1)):
        stand(e, x)
        e["boss_state"], e["boss_timer"] = REST, 200
        for _ in range(40):
            e["invuln"] = 60
            g.run(1)
        check(20 <= (x_of(e, "px") - x) * sign <= 32, f"tira de {x} a {x_of(e, 'px')}")
        stand(e, x)
        for _ in range(40):
            e["invuln"] = 60
            g.run(1, "LEFT" if sign > 0 else "RIGHT")
        check((x_of(e, "px") - x) * sign <= -12, f"no se puede contra él: {x} -> {x_of(e, 'px')}")
    def jump():
        stand(e, 122)
        safe(g, 2)
        air = 0
        for k in range(80):
            e["invuln"], e["boss_state"], e["boss_timer"] = 60, REST, 200
            g.run(1, *(["A"] if k < 40 else []))
            air += e["py", 2] < 148
        return air
    wet = jump()
    start(g, states, aria=122)
    dry = jump()
    check(wet >= dry + 8, f"dentro está {wet} cuadros en el aire y fuera {dry}")


def test_drain(g, states):
    """Al cambiar de fase, al caer o al morir Aria no queda agua."""
    for state in (128, 129):
        e = attack(g, states, TIDE, aria=40, rage=1)
        dry = water_rows(g)
        safe(g, 90, 40)
        check(water_rows(g) != dry, "no hay agua")
        e["boss_state"], e["boss_timer"] = state, 60 if state == 128 else 180
        safe(g, 40, 40)
        check(water_rows(g) == dry and not var(e, "tide_on"), f"estado {state}: queda agua")
    e = attack(g, states, TIDE, aria=40, rage=1)
    dry = water_rows(g)
    safe(g, 90, 40)
    e["boss_hp"] = 1
    e["hp"], e["invuln"] = 0, 0
    e["dead_timer"] = 1
    for _ in range(400):
        g.run(1)
        if e["boss_state"] == 0 and not e["dead_timer"]:
            break
    g.run(5)
    check(e["boss_state"] == 0 and water_rows(g)[3] == dry[3], "al morir queda agua")


def test_phase(g, states):
    """La segunda fase llega en las tres dificultades y empieza por la marea; en calma no sale."""
    for dif, hp, at in ((NORMAL, 48, 24), (EASY, 36, 18), (HARD, 48, 36)):
        e = start(g, states, dif=dif, aria=20, boss=100)
        check(e["boss_hp"] == hp, f"vida {e['boss_hp']}")
        e["boss_hp"] = at + 1
        for n in range(300):
            e["invuln"], e["boss_timer"] = 60, 200
            stand(e, 20)
            e["boss_x", 2], e["facing"] = CAM + 100, 0
            g.run(1, *(["B"] if n % 30 < 20 else []))
            if e["boss_rage"]:
                break
        check(e["boss_rage"] == 1 and e["boss_hp"] <= at, f"dificultad {dif}: no se enfurece")
        until(g, lambda: e["boss_state"] == TIDE, aria=20)
        until(g, lambda: var(e, "tide_on") and e["boss_state"] == CLAPPER, aria=20)
    arena(g, states, 13)
    dry = water_rows(g)
    for _ in range(2500):
        g.e["invuln"] = 60
        g.run(1)
        check(g.e["boss_state"] != TIDE, "en calma sale la marea")
    check(water_rows(g) == dry, "en calma cambian bloques")


def test_fall(g, states):
    e = start(g, states, boss=100)
    e["boss_hp"] = 1
    for n in range(200):
        e["invuln"], e["boss_timer"] = 60, 200
        stand(e, 20)
        e["facing"] = 0
        if e["boss_state"] == REST:
            e["boss_x", 2] = CAM + 100
        g.run(1, *(["B"] if n % 30 < 20 else []))
        if e["boss_state"] >= 128:
            break
    check(e["boss_state"] >= 128 and not bul(e), "no cae")
    safe(g, 100)
    check(e["boss_y", 2] == 128, f"no llega al suelo: {e['boss_y', 2]}")


def test_approach(g, states):
    """Sube antes de pasar sobre ella: al colocarse no la toca, y en el suelo el badajo no asoma."""
    e = attack(g, states, CLAPPER, aria=40, boss=56)
    stand(e, 40)
    e["invuln"] = 0
    lost = 0
    while var(e, "step") == 0:
        before = e["hp"]
        g.run(1)
        lost += before - e["hp"]
    check(not lost, f"al colocarse le quita {lost}")
    until(g, lambda: var(e, "step") == 3, aria=20)
    safe(g, 2, 20)
    check(not drawn(g, "boss13.ms_clapper"), "el badajo sale por debajo del suelo")


def test_tide_once(g, states):
    """Si le toca la marea con la marea puesta, no vuelve a empezar."""
    e = attack(g, states, TIDE, aria=40, rage=1)
    dry = water_rows(g)
    safe(g, 100, 40)
    e["boss_state"], e["boss_attack"], e["boss_timer"] = REST, 0, 1
    safe(g, 1, 40)
    check(e["boss_state"] == TIDE, f"sale {e['boss_state']}")
    n = 101
    while water_rows(g) != dry and n < 600:
        safe(g, 1, 40)
        e["boss_state"], e["boss_timer"] = REST, 200
        n += 1
    check(n <= 370, f"la marea dura {n}")
