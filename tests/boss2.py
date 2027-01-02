"""The Black Sentinel: llamarada, aliento de horno, pisotón y, en la segunda fase, la corona."""
from bosses import *  # noqa: F401,F403

IDLE, RAISE, PILLARS, INHALE, BLOW, CROUCH, LEAP, LAND, WARN, SPIN, THROW = range(2, 13)
PILLAR, PUFF, EMBER, RING, THROWN = range(5)                    # las balas, desde EB_OWN
EB_OWN = 3
LOWERED = [4, 14, 24, 34, 5, 16, 22, 32]
CALM = [RAISE, INHALE, CROUCH, INHALE, RAISE, CROUCH, INHALE, RAISE]
FURY = [WARN, RAISE, INHALE, CROUCH, RAISE, WARN, INHALE, CROUCH]
CLOSE = [WARN, CROUCH, RAISE, INHALE, WARN, RAISE, CROUCH, INHALE]      # furiosa y con Aria cerca
WARNING = {RAISE: 36, INHALE: 30, CROUCH: 30, WARN: 30}
# la caja de cada bala: dx, dy, ancho, alto, daño
BOXES = [(0, 8, 16, 24, 3), (0, 0, 16, 16, 3), (0, 8, 16, 8, 2), (0, 2, 8, 12, 3), (0, 2, 8, 12, 3)]


def stand(e, x, y=148):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, y, 0, 0


def attack(g, states, state, rage=0, aria=40, boss=180):
    """Ese ataque, con su aviso recién empezado."""
    arena(g, states, 2)
    e = g.e
    stand(e, aria)
    e["boss_x", 2] = CAM + boss
    g.run(3)
    turns = active_row(e, rage, CALM, FURY, CLOSE)
    e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, turns.index(state), IDLE, 1
    e["hp"], e["invuln"] = e["max_hp"], 0
    stand(e, aria)
    e["boss_x", 2] = CAM + boss
    e[e.symbols["boss2.walk_sub"]] = 0
    g.run(1)
    check(e["boss_state"] == state, f"sale el estado {e['boss_state']}, no {state}")
    return e


def bul(e, kind=None):
    """Las balas en vuelo: (tipo, x en la arena, y, hueco)."""
    s = e.symbols
    out = []
    for i in range(EBULLETS):
        t = e[s["e_type"] + i]
        if t and (kind is None or t - EB_OWN == kind):
            out.append((t - EB_OWN, e[s["e_x"] + i] + 256 * e[s["e_xh"] + i] - CAM, e[s["e_y"] + i], i))
    return out


def posed(g, name):
    """Esa postura entera está en pantalla, donde está él (o 1 px a la derecha, si tiembla) y vuelta hacia donde mira."""
    e, data = g.e, g.rom("boss2.ms_boss_" + name, 130)
    width, parts = data[0], []
    for i in range(1, 129, 4):
        if data[i] == 0x80:
            break
        parts.append(data[i:i + 4])
    on = {(e.ram[i + 3], e.ram[i], e.ram[i + 1], e.ram[i + 2] & 0x40) for i in range(0x200, 0x300, 4)}
    left = e["boss_dir"]
    x, y = e["boss_x", 2] - e["cam_x", 2], e["boss_y", 2] + 31
    return any({((x + sway + (dx if left else width - 8 - dx)) & 255, y + dy, tile, (attr ^ (0 if left else 0x40)) & 0x40)
                for dx, dy, tile, attr in parts} <= on for sway in ((0, 1, -e["shake"]) if not e["shake"] else range(-4, 5)))


def safe(e):
    e["invuln"] = 60


def finish(g, aria=None, limit=400):
    """Deja acabar el ataque, hasta el reposo."""
    for _ in range(limit):
        if g.e["boss_state"] == IDLE:
            return
        safe(g.e)
        if aria is not None:
            stand(g.e, aria)
        g.run(1)
    raise AssertionError(f"el ataque no acaba: estado {g.e['boss_state']}")


def test_intro(g, states):
    arena(g, states, 2)
    e = g.e
    check(e["boss_elem"] == FIRE and e["boss_hp"] == 32 and not e["boss_rage"], f"elemento {e['boss_elem']}, vida {e['boss_hp']}, furia {e['boss_rage']}")
    check(e["boss_y", 2] == 128 and x_of(e) == 192, f"queda en x={x_of(e)}, y={e['boss_y', 2]}")
    check(boxes(e) == STANDING and e["boss_touch"] == 4, f"cajas {boxes(e)}, toque {e['boss_touch']}")
    g.run(2)
    pal = e.symbols["pal_buf"]
    check([e[pal + i] for i in (0, 25, 26, 27, 29, 30, 31)] == [0x07, 0x16, 0x27, 0x37, 0x0F, 0x00, 0x27],
          f"paleta {[e[pal + i] for i in (0, 25, 26, 27, 29, 30, 31)]}")
    stand(e, 40)
    photo(g, "boss2_intro", 2)


def test_order(g, states):
    """Los turnos de las dos fases, dando la vuelta, con 48 de reposo en calma y 24 furioso."""
    for rage, turns, x in ((0, CALM, 200), (1, FURY, 200), (1, CLOSE, 40)):
        arena(g, states, 2)
        e = g.e
        e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, 0, IDLE, 1
        seen, rests, timers = [], [], []
        for _ in range(4000):
            safe(e)
            stand(e, 20)
            before = e["boss_state"]
            if before == IDLE and e["boss_timer"] == 1:
                e["boss_x", 2] = CAM + x                    # lejos o encima: de ahí sale la fila
            g.run(1)
            now = e["boss_state"]
            if before == IDLE and now != IDLE:
                seen.append(now)
                timers.append(e["boss_timer"])
            if before != IDLE and now == IDLE:
                rests.append(e["boss_timer"])
            if len(seen) > 8:
                break
        check(seen == turns + turns[:1], f"furia {rage}: salen {seen}")
        check(timers == [WARNING[s] for s in seen], f"furia {rage}: avisos de {timers}")
        check(set(rests) == {24 if rage else 48}, f"furia {rage}: reposos de {sorted(set(rests))}")


def test_walk(g, states):
    """Anda a medio píxel hacia Aria, a los dos lados, y se planta a 56 px entre centros."""
    for aria, boss, sign in ((20, 180, -1), (220, 20, 1)):
        arena(g, states, 2)
        e = g.e
        stand(e, aria)
        e["boss_x", 2], e["boss_state"], e["boss_timer"] = CAM + boss, IDLE, 250
        g.run(1)
        x = x_of(e)
        looks = set()
        for _ in range(40):
            safe(e)
            stand(e, aria)
            g.run(1)
            looks |= {n for n in ("idle", "walk") if posed(g, n)}
        check(x_of(e) - x == 20 * sign, f"en 40 cuadros anda {x_of(e) - x}")
        check(looks == {"idle", "walk"}, f"no mueve las piernas: {looks}")
        for _ in range(400):
            safe(e)
            stand(e, aria)
            e["boss_timer"] = 100
            g.run(1)
        gap = abs(x_of(e) + 16 - (aria + 5))
        check(gap == 56, f"se queda a {gap}")
    e["boss_x", 2] = CAM + 80                    # ya está encima: no se mueve ni se aleja
    stand(e, 80)
    safe(e)
    g.run(20)
    check(x_of(e) == 80, f"con Aria pegada se mueve a {x_of(e)}")


def test_boxes(g, states):
    for state, want, look in ((RAISE, STANDING, "raise"), (PILLARS, LOWERED, "slam"), (INHALE, STANDING, "breath"),
                              (BLOW, STANDING, "breath"), (CROUCH, LOWERED, "crouch"), (LAND, LOWERED, "crouch"),
                              (WARN, STANDING, "crown"), (SPIN, STANDING, "crown"), (THROW, STANDING, "crown")):
        arena(g, states, 2)
        e = g.e
        stand(e, 20)
        e["boss_state"], e["boss_timer"] = state, 20
        safe(e)
        g.run(3)
        check(boxes(e) == want, f"estado {state}: cajas {boxes(e)}")
        check(posed(g, look), f"estado {state}: no se ve boss_{look}")
        for other in ("raise", "slam", "breath", "crouch", "crown"):
            check(other == look or not posed(g, other), f"estado {state}: se ve boss_{other}")
        stand(e, 20)
        photo(g, f"boss2_{state}", 0)
    arena(g, states, 2)
    e = g.e
    e["boss_state"], e["boss_vy", 2], e["boss_y", 2] = LEAP, 0, 60
    safe(e)
    g.run(2)
    check(posed(g, "air"), "en el aire no se ve boss_air")


def test_hit_low(g, states):
    """Agachado no le dan los disparos que pasan por encima."""
    for state, y, hit in ((CROUCH, 142, 1), (CROUCH, 128, 0), (RAISE, 132, 1)):
        arena(g, states, 2)
        e = g.e
        stand(e, 20)
        e["boss_state"], e["boss_timer"] = state, 25
        g.run(2)
        hp = e["boss_hp"]
        put_shot(e, 0, 1, CAM + x_of(e), y - 6)
        safe(e)
        g.run(2)
        check((e["boss_hp"] < hp) == hit, f"estado {state}, disparo en y={y - 6}: vida {hp} -> {e['boss_hp']}")


def test_bullet_boxes(g, states):
    """Cada fuego, un píxel dentro y uno fuera de su caja, y lo que quita."""
    for kind, (dx, dy, w, h, hurt) in enumerate(BOXES):
        arena(g, states, 2)
        e = g.e
        e["boss_state"], e["boss_timer"] = IDLE, 250
        e["boss_x", 2] = CAM + 200
        stand(e, 60)
        g.run(2)
        now = e.save()
        side = 156 - dy - h // 2                  # a media altura de Aria
        for x, y, want in ((60 - dx - w + 1, side, 1), (60 - dx - w, side, 0), (60 - dx + 9, side, 1), (60 - dx + 10, side, 0),
                           (60, 148 - dy - h + 1, 1), (60, 148 - dy - h, 0), (60, 176 - dy - 1, 1), (60, 176 - dy, 0)):
            if kind == PUFF and y > 165:       # las que no atraviesan paredes mueren en el suelo
                continue
            e.load(now)
            put_bullet(g, 0, EB_OWN + kind, CAM + x, y)
            e["invuln"], e["hp"] = 0, 16
            g.run(1)
            check(lost(g) == (hurt if want else 0), f"bala {kind} en ({x}, {y}): quita {lost(g)}")


def columns(g, states, rage, aria, boss):
    """Las columnas de una llamarada: {(cuadro en que sale, x)} y cuántos cuadros dura cada una."""
    e = attack(g, states, RAISE, rage, aria, boss)
    n = 0
    while e["boss_state"] == RAISE:
        safe(e)
        check(not bul(e), "hay fuego antes de tiempo")
        g.run(1)
        n += 1
    born, life, alive, t = [], [], {}, 0
    while e["boss_state"] == PILLARS or bul(e, PILLAR):
        now = {(x, i) for _, x, y, i in bul(e, PILLAR)}
        check(all(y == 144 for _, _, y, _ in bul(e, PILLAR)), "columna fuera del suelo")
        for key in now - set(alive):
            born.append((t, key[0]))
            alive[key] = t
        for key in set(alive) - now:
            life.append(t - alive.pop(key))
        safe(e)
        stand(e, aria)
        g.run(1)
        t += 1
    return n, born, life


def test_pillars(g, states):
    n, born, life = columns(g, states, 0, 20, 180)
    check(n == 36, f"avisa {n} cuadros")
    check(born == [(8 * k, 164 - 24 * k) for k in range(7)], f"columnas {born}")
    check(set(life) == {12}, f"duran {set(life)}")
    _, born, _ = columns(g, states, 0, 220, 20)
    check(born == [(8 * k, 52 + 24 * k) for k in range(8)], f"hacia la derecha {born}")
    _, born, _ = columns(g, states, 1, 20, 100)
    want = sorted([(8 * k, 84 - 24 * k) for k in range(4)] + [(8 * k, 132 + 24 * k) for k in range(5)])
    check(sorted(born) == want, f"furioso, a los dos lados: {born}")
    for boss, want in ((40, [(0, 24), (8, 0)]), (16, [(0, 0)])):          # la que cae justo en x=0 también sale
        _, born, _ = columns(g, states, 0, 0, boss)
        check(born == want, f"desde {boss}, hasta el borde izquierdo: {born}")
    _, born, _ = columns(g, states, 0, 240, 160)
    check(born == [(0, 192), (8, 216), (16, 240)], f"hasta el borde derecho: {born}")
    e = attack(g, states, RAISE, 0, 20, 180)
    stand(e, 20)
    g.run(36)
    check(e["shake"] and e["boss_state"] == PILLARS, "golpea sin temblor")
    g.run(3)
    check(drawn(g, "boss2.ms_pillar0") or drawn(g, "boss2.ms_pillar1"), "no se ve la columna")
    photo(g, "boss2_llamarada", 30)
    attack(g, states, RAISE, 0, 60, 180)
    n = damage(g, 130, lambda k: ())
    check(n == 3, f"quieta pierde {n}")


def jumps(g, states, rage, aria, boss, way=(), stop=200):
    """En cuántos cuadros seguidos se puede saltar y salir ilesa, andando hacia way."""
    e = attack(g, states, RAISE, rage, aria, boss)
    before, best, run = e.save(), 0, 0      # before: la partida sin saltar, hasta el cuadro del salto
    for at in range(100):
        e.load(before)
        e.run(1, *(way if at < stop else ()))
        following = e.save()
        e.load(before)
        for k in range(at, 110):            # sin contar sprites y hasta el primer golpe: son muchas partidas
            e.run(1, *(way if k < stop else ()), *(("A",) if k < at + 30 else ()))
            if e["hp"] < e["max_hp"] or k > 40 and e["boss_state"] == IDLE and not bul(e, PILLAR):
                break
        run = run + 1 if e["hp"] == e["max_hp"] else 0
        best = max(best, run)
        if best >= 8 and not run:          # ya está medido de sobra
            break
        before = following
    return best


def margins(g, states, rage):
    notes = []
    for name, aria, boss, way, stop in (("quieta", 60, 180, (), 0), ("hacia él", 10, 200, ("RIGHT",), 75),
                                        ("huyendo", 160, 208, ("LEFT",), 200), ("a la derecha", 200, 30, (), 0)):
        n = jumps(g, states, rage, aria, boss, way, stop)
        check(n >= 8, f"furia {rage}, {name}: {n} cuadros de margen")
        notes.append(n)
    return f"margen {notes}"


def test_pillars_jump(g, states):
    return margins(g, states, 0)


def test_pillars_jump_fury(g, states):
    return margins(g, states, 1)


def test_breath(g, states):
    for aria, boss, sign, first in ((20, 180, -1, 169), (220, 30, 1, 56)):
        e = attack(g, states, INHALE, 0, aria, boss)
        n = 0
        while e["boss_state"] == INHALE:
            safe(e)
            check(not bul(e), "sopla antes de tiempo")
            g.run(1)
            n += 1
        check(n == 30 and e["boss_state"] == BLOW, f"avisa {n}")
        out, t = [], 0
        seen = set()
        while e["boss_state"] == BLOW:
            for _, x, y, i in bul(e, PUFF):
                check(y == 144, f"a la altura {y}")
                if i not in seen:
                    seen.add(i)
                    out.append((t, x, i))
            safe(e)
            g.run(1)
            t += 1
        check([(t, x) for t, x, _ in out] == [(0, first), (12, first), (24, first)] and t == 36, f"bocanadas {out}, {t} cuadros")
        e = attack(g, states, INHALE, 0, aria, boss)
        stand(e, aria)
        g.run(30)
        x = bul(e, PUFF)[0][1]
        safe(e)
        g.run(10)
        check(bul(e, PUFF)[0][1] - x == 25 * sign, f"no va a 2,5: {bul(e, PUFF)[0][1] - x} en 10")
    for rage in (0, 1):
        for held, want in (((), 3), (("DOWN",), 0)):
            attack(g, states, INHALE, rage, 60, 180)
            n = damage(g, 110, lambda k: held)
            check(n == want, f"furia {rage}, {held}: pierde {n}")
    e = attack(g, states, INHALE, 0, 60, 180)
    stand(e, 60)
    g.run(36)
    check(drawn(g, "boss2.ms_fireball0") or drawn(g, "boss2.ms_fireball1"), "no se ve la bocanada")
    photo(g, "boss2_aliento", 8)


def test_stomp(g, states):
    for aria, boss in ((40, 180), (200, 30), (100, 170)):
        e = attack(g, states, CROUCH, 0, aria, boss)
        n = 0
        while e["boss_state"] == CROUCH:
            safe(e)
            g.run(1)
            n += 1
        check(n == 30 and e["boss_state"] == LEAP, f"se agacha {n} cuadros")
        top = 128
        while e["boss_state"] == LEAP:
            safe(e)
            stand(e, aria)
            top = min(top, e["boss_y", 2])
            check(not bul(e), "brasas antes de caer")
            g.run(1)
        x = x_of(e)
        check(top < 90, f"solo sube hasta {top}")
        want = max(boss - 120, min(boss + 120, aria - 11))       # como el jefe 1, no salta más de 120 px
        check(abs(x - want) <= 8, f"Aria en {aria}: cae en {x}, no en {want}")
        embers = sorted((a, b) for _, a, b, _ in bul(e, EMBER))
        want = [(a, 160) for a in (x - 16, x + 32) if 0 <= a <= 240]
        check(embers == want and e["shake"], f"brasas {embers}, él en {x}")
        n = lasts(g, LAND)
        check(n == 24 and e["boss_state"] == IDLE, f"descansa {n}")
    e = attack(g, states, CROUCH, 0, 100, 170)
    while e["boss_state"] != LAND:
        safe(e)
        g.run(1)
    stand(e, 20)
    n = 0
    while bul(e, EMBER) and n < 200:
        safe(e)
        e["boss_state"], e["boss_timer"] = IDLE, 200
        g.run(1)
        n += 1
    check(n == 90, f"las brasas duran {n}")
    e = attack(g, states, CROUCH, 0, 100, 170)
    stand(e, 100)
    g.run(30 + 45)
    check(drawn(g, "boss2.ms_ember0") or drawn(g, "boss2.ms_ember1"), "no se ven las brasas")
    photo(g, "boss2_pisoton", 1)
    n = damage(g, 100)
    check(e["hp"] < e["max_hp"], f"quieta, el pisotón no la toca: {n}")


def test_stomp_slide(g, states):
    """Derrapando se pasa por debajo del salto."""
    e = attack(g, states, CROUCH, 0, 80, 180)
    stand(e, 80)
    while e["boss_state"] != LEAP:
        g.run(1)
    while e["boss_y", 2] >= 100:
        g.run(1)
    g.run(2, "DOWN")
    g.run(1, "DOWN", "A")
    g.run(50)
    check(e["hp"] == e["max_hp"] and e["px", 2] - CAM > x_of(e) + 32, f"pierde {lost(g)}, Aria en {e['px', 2] - CAM}, él en {x_of(e)}")


def flames(e):
    """Los centros de las llamas de la corona que giran."""
    return [(x + 4, y + 8) for _, x, y, _ in bul(e, RING)]


def test_crown(g, states):
    e = attack(g, states, WARN, 1, 20, 140)
    n = 0
    while e["boss_state"] == WARN:
        safe(e)
        check(not bul(e), "llamas antes de tiempo")
        g.run(1)
        n += 1
    check(n == 30 and e["boss_state"] == SPIN, f"avisa {n}")
    x, cx, cy = x_of(e), x_of(e) + 16, e["boss_y", 2] + 24
    n, turned, moves, before = 0, [], 0, None
    while e["boss_state"] == SPIN:
        got = flames(e)
        check(len(got) == 4 and all(30 <= ((a - cx) ** 2 + (b - cy) ** 2) ** .5 <= 33 for a, b in got), f"giran en {got}")
        check(sorted(got) == sorted((2 * cx - a, 2 * cy - b) for a, b in got), f"mal repartidas: {got}")
        turned += [p for p in got if p not in turned]
        check(x_of(e) == x, "se mueve")
        first = next((a - cx, b - cy) for _, a, b, i in ((t, x_ + 4, y_ + 8, i) for t, x_, y_, i in bul(e, RING)) if i == 0)
        if before and first != before:
            moves += 1
            check(before[0] * first[1] - before[1] * first[0] < 0, f"gira al revés: {before} -> {first}")
        before = first
        safe(e)
        g.run(1)
        n += 1
    check(n == 72, f"giran {n} cuadros")
    check(len(turned) == 32 and moves == 36, f"pasan por {len(turned)} puntos en {moves} pasos")
    check(drawn(g, "boss2.ms_halo0") or drawn(g, "boss2.ms_halo1"), "no se ven")
    out, t, gone = [], 0, set()
    while e["boss_state"] == THROW:
        for _, a, b, i in bul(e, THROWN):
            if i not in gone:
                gone.add(i)
                s = e.symbols
                vx = (e[s["e_vxl"] + i] + 256 * e[s["e_vxh"] + i] + 0x8000) % 0x10000 - 0x8000
                vy = (e[s["e_vyl"] + i] + 256 * e[s["e_vyh"] + i] + 0x8000) % 0x10000 - 0x8000
                to = (25 - (a + 4), 162 - (b + 8))
                speed, dist = (vx * vx + vy * vy) ** .5 / 256, (to[0] ** 2 + to[1] ** 2) ** .5
                cos = (vx * to[0] + vy * to[1]) / 256 / speed / dist
                check(1.8 <= speed <= 2.2 and cos > .94, f"sale a {speed:.2f}, desviada {cos:.2f}")
                out.append(t)
        check(x_of(e) == x, "se mueve al lanzar")
        safe(e)
        stand(e, 20)
        g.run(1)
        t += 1
    check(out == [1, 25, 49, 73] and t == 96, f"las lanza en {out}, {t} cuadros")
    e = attack(g, states, WARN, 1, 20, 140)
    stand(e, 20)
    g.run(50)
    photo(g, "boss2_corona", 0)
    g.run(72)
    photo(g, "boss2_corona_tiro", 20)


def test_crown_edges(g, states):
    """Pegado a un borde no pierde llamas: se quedan en la arena."""
    for boss, aria in ((4, 200), (208, 20)):
        e = attack(g, states, WARN, 1, aria, boss)
        e["boss_x", 2] = CAM + boss
        while e["boss_state"] != THROW:
            safe(e)
            stand(e, aria)
            g.run(1)
            if e["boss_state"] == SPIN:
                xs = [x for _, x, _, _ in bul(e, RING)]
                check(len(xs) == 4 and all(0 <= x <= 248 for x in xs), f"en {boss}: {xs}")


def test_crown_dodge(g, states):
    attack(g, states, WARN, 1, 118, 140)
    check(damage(g, 220) >= 3, "las llamas no tocan a quien no se mueve")
    notes = []
    for aria, boss in ((20, 160), (60, 160), (220, 60)):
        e = attack(g, states, WARN, 1, aria, boss)
        start = e.save()
        clean = 0
        for way in (("LEFT",), ("RIGHT",), ()):
            for first in range(20, 140, 8):
                for gap in (30, 40, 50):
                    e.load(start)
                    def press(k):
                        go = way if 100 <= k < 170 else ()
                        return go + (("A",) if k >= first and (k - first) % gap < 24 else ())
                    clean += not damage(g, 215, press)
                    if clean:
                        break
                if clean:
                    break
            if clean:
                break
        check(clean, f"Aria en {aria}: no hay manera de salir ilesa")


def test_rage(g, states):
    """Se enfurece en las tres dificultades cuando dice el motor, se pone al rojo y saca la corona."""
    notes = []
    for dif, life, at in ((EASY, 24, 13), (NORMAL, 32, 17), (HARD, 48, 37)):
        arena(g, states, 2, dif=dif)
        e = g.e
        check((e["boss_hp"], e["boss_rage_at"], e["boss_rage"], e["mus_tempo"]) == (life, at, 0, 5),
              f"dif {dif}: vida {e['boss_hp']}, umbral {e['boss_rage_at']}, tempo {e['mus_tempo']}")
        e["boss_state"], e["boss_timer"], e["boss_hp"] = IDLE, 250, at
        stand(e, 20)
        g.run(2)
        check(not e["boss_rage"], "se enfurece sin que le den")
        put_shot(e, 0, 1, e["boss_x", 2] + 6, e["boss_y", 2] + 16)
        g.run(3)
        check(e["boss_state"] == B_RAGE and e["boss_rage"] == 1 and e["mus_tempo"] == 5, f"dif {dif}: estado {e['boss_state']}")
        g.run(20)
        check(e.ram[e.symbols["pal_buf"] + 30] == 0x17, "no se pone al rojo")
        photo(g, f"boss2_furia{dif}", 0)
        for _ in range(60):
            safe(e)
            g.run(1)
        check(e["boss_state"] == IDLE and e["mus_tempo"] == 4, f"dif {dif}: estado {e['boss_state']}, tempo {e['mus_tempo']}")
        for _ in range(60):
            safe(e)
            g.run(1)
            if e["boss_state"] != IDLE:
                break
        check(e["boss_state"] == WARN, f"dif {dif}: el primer ataque furioso es {e['boss_state']}")
        g.run(2)
        check(e.ram[e.symbols["pal_buf"] + 30] == 0x17 and e.ram[e.symbols["pal_buf"]] == 4, "el cielo no se queda violeta")
        notes.append(at)
    return f"umbrales {notes}"


def test_retry(g, states):
    """Al reintentar vuelven la calma, el hollín y el tempo."""
    arena(g, states, 2)
    e = g.e
    e["boss_state"], e["boss_timer"], e["boss_hp"] = IDLE, 250, 17
    put_shot(e, 0, 1, e["boss_x", 2] + 6, e["boss_y", 2] + 16)
    for _ in range(90):
        safe(e)
        g.run(1)
    check(e["mus_tempo"] == 4, f"tempo {e['mus_tempo']}")
    g.die(checkpoint=3)
    check(not e["boss_state"], "sigue el combate")
    travel(g, MAX_CAM + 200)
    travel(g, MAX_CAM + 40)
    for _ in range(600):
        safe(e)
        g.run(1)
        if e["boss_state"] > B_INTRO:
            break
    check(e["boss_state"] > B_INTRO and not e["boss_rage"] and e["mus_tempo"] == 5, f"tempo {e['mus_tempo']}, furia {e['boss_rage']}")
    g.run(2)
    check(e.ram[e.symbols["pal_buf"] + 30] == 0, "sigue al rojo")


def test_long_fury(g, states):
    """Un combate furioso largo: queda sitio en las 8 balas y los sprites por línea no se disparan (él y Aria ya son 7)."""
    arena(g, states, 2, dif=HARD)
    e = g.e
    e["boss_rage"], e["boss_attack"] = 1, 0
    most, crowded, worse, frames = 0, 0, 0, 3000
    for k in range(frames):
        safe(e)
        g.run(1, *(("LEFT",) if k // 90 % 2 else ("RIGHT",)))
        most = max(most, len(bul(e)))
        line = [0] * 256
        for i in range(1, 64):
            y = e.ram[0x200 + i * 4]
            if y < 239:
                for at in range(y + 1, min(y + 17, 240)):
                    line[at] += 1
        crowded += max(line) > 8
        worse += max(line) > 10
    check(most < 8, f"{most} balas: no queda sitio")
    check(crowded < frames // 2 and worse < frames // 6, f"de {frames} cuadros, {crowded} pasan de 8 sprites en una línea y {worse} de 10")
    return f"{most} balas como mucho; cuadros con más de 8 sprites en una línea {100 * crowded / frames:.0f} %, con más de 10 {100 * worse / frames:.0f} %"


def test_dying(g, states):
    e = attack(g, states, WARN, 1, 20, 140)
    stand(e, 20)
    g.run(60)
    e["boss_hp"] = 1
    put_shot(e, 0, 1, e["boss_x", 2] + 6, e["boss_y", 2] + 16)
    g.run(4)
    check(e["boss_state"] == B_DYING and not bul(e), f"estado {e['boss_state']}, quedan {bul(e)}")


GROUPS = [(test_intro, test_order, test_walk, test_boxes, test_hit_low, test_bullet_boxes),
          (test_pillars, test_breath, test_stomp, test_stomp_slide), (test_pillars_jump,), (test_pillars_jump_fury,),
          (test_crown, test_crown_edges, test_crown_dodge), (test_rage, test_retry, test_long_fury, test_dying)]
