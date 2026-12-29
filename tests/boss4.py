"""La Centinela de Jade: cada ataque avisa, hace el daño del plan y se esquiva como dice la tabla, con CRIMSON."""
from bosses import *  # noqa: F401,F403

IDLE, RISE, MARK, DIVE, STUCK, GALE, FEATHER, SPIN, GYRE, DOWN = range(2, 12)
B_FEATHER, B_GYRE = 3, 4                    # EB_OWN y EB_OWN + 1
TOP = 65480                                 # y = -56
FLYING = [4, 0, 24, 48, 8, 4, 16, 44]
PINNED = [4, 8, 24, 40, 5, 12, 22, 36]
CALM = [RISE, GALE, SPIN, RISE, SPIN, GALE, RISE, SPIN]
FURY = [SPIN, RISE, GALE, RISE, SPIN, RISE, GALE, SPIN]


def attack(g, states, turn, rage=0, aria=40, boss=160, voice=CRIMSON):
    """El ataque número turn de la tanda, recién empezado."""
    arena(g, states, 4, voice)
    e = g.e
    place(e, aria, boss)
    e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, turn, IDLE, 1
    e["hp"], e["invuln"] = 16, 0
    g.run(1)
    check(e["boss_state"] == (FURY if rage else CALM)[turn], f"el turno {turn} saca el estado {e['boss_state']}")
    return e


def dive(g, states, **more):
    return attack(g, states, 0, **more)


def gale(g, states, **more):
    return attack(g, states, 1, **more)


def spin(g, states, **more):
    return attack(g, states, 2, **more)


def test_order(g, states):
    """Los turnos de las dos fases, cada ataque con su reposo detrás: 48 en calma y 24 furiosa."""
    for rage, turns in ((0, CALM), (1, FURY)):
        arena(g, states, 4)
        e = g.e
        e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, 0, IDLE, 1
        seen, rests = [], []
        for _ in range(3000):
            e["invuln"] = 60
            place(e, 40)
            before = e["boss_state"]
            g.run(1)
            now = e["boss_state"]
            if before == IDLE and now != IDLE:
                seen.append(now)
            if before != IDLE and now == IDLE:
                rests.append(e["boss_timer"])
            if len(seen) > 8:
                break
        check(seen == turns + turns[:1], f"furia {rage}: salen {seen}")
        check(set(rests) == {24 if rage else 48}, f"furia {rage}: reposos de {sorted(set(rests))}")


def test_intro(g, states):
    arena(g, states, 4)
    e = g.e
    check(e["boss_elem"] == WIND and e["boss_hp"] == 48, f"elemento {e['boss_elem']}, vida {e['boss_hp']}")
    check(e["boss_y", 2] == 128 and x_of(e) == 192, f"queda en x={x_of(e)}, y={e['boss_y', 2]}")
    check(boxes(e) == STANDING and e["boss_touch"] == 4, f"cajas {boxes(e)}, toque {e['boss_touch']}")
    e["boss_y", 2], e["boss_vy", 2], e["boss_state"], e["boss_timer"], e["shake"] = 100, 0, 1, 90, 0
    while e["boss_timer"] == 90:
        g.run(1)
    check(e["boss_y", 2] == 128 and e["shake"], "cae sin golpe")


def test_dive(g, states):
    e = dive(g, states, aria=100)
    n = lasts(g, RISE)
    check(n == 46 and e["boss_y", 2] == TOP and x_of(e) == 89, f"sube {n} cuadros a y={e['boss_y', 2]}, x={x_of(e)}")
    check(e["boss_state"] == MARK and boxes(e) == FLYING, f"arriba: estado {e['boss_state']}, cajas {boxes(e)}")
    place(e, 40)
    photo(g, "aviso_picado", 4)
    n = lasts(g, MARK)
    check(n == 30 and x_of(e) == 89, f"espera {n} cuadros y queda en x={x_of(e)}")
    ys = [e["boss_y", 2]]
    while e["boss_state"] == DIVE:
        e["invuln"] = 60
        g.run(1)
        ys.append(e["boss_y", 2])
    check(len(ys) == 32 and ys[1] - ys[0] == 6 and ys[-2] - ys[-3] == 6, f"baja en {len(ys) - 1} cuadros: {ys[:3]}")
    check(e["boss_state"] == STUCK and ys[-1] == 128 and boxes(e) == PINNED and e["shake"] == 12,
          f"clavada en y={ys[-1]}, cajas {boxes(e)}, temblor {e['shake']}")
    g.shot("clavada")
    n = lasts(g, STUCK)
    check(n == 40 and e["boss_state"] == IDLE, f"clavada {n} cuadros")

    dive(g, states, aria=100)
    lost = damage(g, 150)
    check(lost == 4, f"quieta pierde {lost}")
    for button in ("LEFT", "RIGHT"):
        dive(g, states, aria=100)
        lasts(g, RISE)
        lost = damage(g, 60, lambda k: (button,) if k < 30 else ())
        check(lost == 0, f"corriendo {button} desde la marca pierde {lost}")
    for aria, x in ((2, 0), (11, 0), (13, 2), (228, 208), (218, 207)):
        dive(g, states, aria=aria, boss=100)
        lasts(g, RISE)
        check(x_of(e) == x, f"con Aria en {aria} cae en x={x_of(e)}, no en {x}")


def test_shot_down(g, states):
    """Un especial de ICE la derriba al subir y al bajar, aunque haya otro toque en el aire; los demás golpes, no."""
    for state, after in ((RISE, 8), (DIVE, 16)):
        # 3 es el especial y 1 el toque; el último número es el hueco de un toque que vuela lejos de ella
        for voice, kind, down, other in ((ICE, 3, True, None), (ICE, 3, True, 0), (ICE, 3, True, 2), (ICE, 1, False, None), (FIRE, 3, False, None)):
            e = dive(g, states, aria=100, voice=voice)
            if state == DIVE:
                lasts(g, RISE)
                lasts(g, MARK)
            g.run(after)
            put_shot(e, 1, kind, e["boss_x", 2] + 8, (e["boss_y", 2] + 20) & 255)
            if other is not None:
                put_shot(e, other, 1, CAM + 20, 40)
            hp = e["boss_hp"]
            frames = 0
            while frames < 4 and e["boss_state"] != DOWN:
                e["invuln"] = 60
                g.run(1)
                frames += 1
            check((e["boss_state"] == DOWN) == down, f"estado {state}, voz {voice} disparo {kind}: queda en {e['boss_state']}")
            if not down:
                continue
            check(frames == 2, f"la derriba al cabo de {frames} cuadros")
            check(e["boss_hp"] < hp and boxes(e) == FLYING, f"derribada con vida {e['boss_hp']} y cajas {boxes(e)}")
            y = e["boss_y", 2]
            g.run(4)
            check(e["boss_y", 2] > y or y == 128, "derribada no cae")
            e["shake"] = 0
            lasts(g, DOWN)
            check(e["boss_state"] == STUCK and e["boss_y", 2] == 128 and e["shake"] == 12, f"no se clava: {e['boss_state']}")
            n = lasts(g, STUCK)
            check(n == 80, f"derribada, clavada {n} cuadros")


def feathers(g):
    """(cuadro, x, y, x un cuadro después) de cada pluma al salir, y los cuadros que dura."""
    e, out, seen = g.e, [], 0
    k = 0
    while e["boss_state"] == FEATHER and k < 200:
        e["invuln"] = 60
        g.run(1)
        k += 1
        shots = flying(g)
        if len(shots) > seen:
            x, y = shots[-1]
            g.run(1)
            k += 1
            out.append((k - 1, x - CAM, y, flying(g)[-1][0] - CAM))
        seen = len(flying(g))
    return out, k


def test_gale(g, states):
    for aria, boss, wind in ((40, 160, 2), (200, 60, 1)):
        e = gale(g, states, aria=aria, boss=boss)
        seen = set()
        n = 0
        while e["boss_state"] == GALE:
            e["invuln"] = 60
            g.run(1)
            n += 1
            seen.add(e["gust_dir"])
        check(n == 30 and seen == {wind}, f"aviso de {n} cuadros con viento {seen}")
        out, n = feathers(g)
        x, dx = (149, -3) if wind == 2 else (87, 3)
        check(n == 96 and out == [(1, x, 160, x + dx), (49, x, 148, x + dx)], f"{n} cuadros, plumas {out}")
        g.run(1)
        check(e["gust_dir"] == 0 and e["boss_state"] == IDLE, f"después sopla {e['gust_dir']}")
    # el siguiente vendaval empieza por la alta
    e["boss_attack"], e["boss_timer"] = 1, 1
    g.run(1)
    lasts(g, GALE)
    out, _ = feathers(g)
    check([y for _, _, y, _ in out] == [148, 160], f"segundo vendaval: {out}")
    # pegada al borde, la pluma no se sale
    for boss, want in ((20, [(CAM + 9, 160)]), (4, [])):
        e = gale(g, states, aria=0, boss=boss)
        lasts(g, GALE)
        place(e, 200)
        g.run(1)
        check(flying(g) == want, f"desde {boss} hacia la izquierda la pluma queda en {flying(g)}")

    for voice, want in ((CRIMSON, 3), (ICE, 2)):
        gale(g, states, voice=voice)
        lost = damage(g)
        check(lost == want, f"voz {voice}: quieta pierde {lost}")


def test_feather_dodge(g, states):
    arena(g, states, 4)
    e = g.e
    e["boss_state"], e["boss_timer"] = IDLE, 250
    place(e, 60, 200)
    e["hp"], e["invuln"] = 16, 0
    start = e.save()
    notes = []
    for y, crouch, want in ((148, True, 0), (148, False, 3), (160, True, 3), (160, False, 3)):
        e.load(start)
        put_bullet(g, 0, B_FEATHER, CAM + 130, y, vx=-0x300)
        lost = damage(g, 40, lambda k: ("DOWN",) if crouch else ())
        check(lost == want, f"pluma a {y}, agachada {crouch}: pierde {lost}")
    e.load(start)
    put_bullet(g, 0, B_FEATHER, CAM + 180, 160, vx=-0x300)
    n = window(g, 90)
    check(n >= 11, f"saltando la baja hay {n} cuadros de margen")
    notes.append(n)
    return f"margen {notes}"


def test_gyre(g, states):
    for aria, boss, at, dx in ((40, 160, 166, -2), (200, 40, 50, 2)):
        e = spin(g, states, aria=aria, boss=boss)
        n = lasts(g, SPIN)
        check(n == 30 and e["boss_state"] == GYRE and not flying(g), f"gira {n} cuadros")
        g.run(1)
        check(flying(g) == [(CAM + at, 144)], f"sale en {[(x - CAM, y) for x, y in flying(g)]}")
        g.run(1)
        check(flying(g)[0][0] == CAM + at + dx, "no va a 2 px por cuadro")
        g.shot("remolino")
        now, seen = e.save(), set()
        wind = set(g.rom("boss4.ms_gyre0", 17)[3::4]) | set(g.rom("boss4.ms_gyre1", 17)[3::4])
        for _ in range(16):
            g.run(1)
            seen.add(tuple(sorted((e.ram[i + 1], e.ram[i + 2] & 0x40) for i in range(0x200, 0x300, 4)
                                  if e.ram[i] < 239 and e.ram[i + 1] in wind)))
        check(len(seen) > 1, f"el remolino no se mueve: {seen}")
        e.load(now)
        n = 2 + lasts(g, GYRE)
        check(n == 48 and e["boss_state"] == IDLE, f"lo suelta en {n} cuadros")
    spin(g, states)
    lost = damage(g)
    check(lost == 3, f"el remolino quita {lost}")
    spin(g, states)
    n = window(g, 150)
    check(n >= 11, f"saltando el remolino hay {n} cuadros de margen")
    return f"margen {n}"


def marks(g):
    """Las x en la arena de las marcas pintadas ahora en el suelo."""
    tile = g.rom("boss4.ms_boss_mark", 4)[3]
    return sorted(g.e.ram[i + 3] for i in range(0x200, 0x300, 4) if g.e.ram[i] < 239 and g.e.ram[i + 1] == tile)


def test_two_gyres(g, states):
    for aria, first in ((60, 224), (114, 224), (115, 0), (180, 0)):
        e = attack(g, states, 0, 1, aria=aria, boss=20 if aria > 100 else 160)
        out, shown, k = [], {}, 0
        while e["boss_state"] in (SPIN, GYRE) and k < 200:
            e["invuln"] = 60
            place(e, aria)
            g.run(1)
            k += 1
            for x in marks(g)[:1]:
                shown.setdefault(x, []).append(k)
            for x, y in flying(g):
                if x - CAM in (2, 222) and (x - CAM) not in [o[1] for o in out]:
                    out.append((k, x - CAM, y))
        at = [222, 2] if first == 224 else [2, 222]
        check([(x, y) for _, x, y in out] == [(at[0], 144), (at[1], 144)] and [o[0] for o in out] == [31, 81],
              f"Aria en {aria}: salen {out}")
        for t, x, _ in out:
            x = 224 if x > 100 else 0
            ks = shown.get(x, [])
            check(ks and t - 31 <= min(ks) <= t - 24 and max(ks) >= t - 8 and max(ks) <= t + 1,
                  f"Aria en {aria}: marca de {x} en {ks[:1]}..{ks[-1:]}, sale en {t}")
    notes = []
    for aria in (60, 120, 180):
        attack(g, states, 0, 1, aria=aria, boss=20 if aria > 100 else 160)
        start = g.e.save()
        found = two_jumps(g, start)
        check(found, f"Aria en {aria}: no hay dos saltos que la dejen ilesa")
        notes.append(found)
    return f"saltos {notes}"


def two_jumps(g, start, frames=170):
    e = g.e
    for a in range(0, 160, 4):
        for b in range(a + 36, a + 80, 4):
            e.load(start)
            first_ok = False
            for k in range(frames):
                g.run(1, *(("A",) if a <= k < a + 30 or b <= k < b + 30 else ()))
                if e["hp"] < 16:
                    break
                first_ok = k >= b
            else:
                return a, b
            if not first_ok:
                break
    return None


def test_postures(g, states):
    """Cada estado se ve distinto: son los avisos."""
    arena(g, states, 4)
    e = g.e
    check(drawn(g, "boss4.ms_boss_idle"), "en reposo no se la ve de pie")
    e = dive(g, states, aria=100)
    g.run(3)
    check(drawn(g, "boss4.ms_boss_dive") and not drawn(g, "boss4.ms_boss_idle"), "no se ve subir en pico")
    check(not marks(g), "marca antes de tiempo")
    lasts(g, RISE)
    for state in (MARK, DIVE):
        seen = set()
        for _ in range(8):
            g.run(1)
            seen.add(tuple(marks(g)))
        check(seen == {(), (97, 105)}, f"estado {state}: la marca se ve {seen}")
        e["invuln"] = 90
        lasts(g, state)
    g.run(3)
    check(drawn(g, "boss4.ms_boss_stuck"), "clavada no se ve")
    gale(g, states)
    check(not drawn(g, "boss4.ms_wind0") or e["gust_dir"], "viento sin soplar")
    g.run(3)
    check(drawn(g, "boss4.ms_boss_gale") and drawn(g, "boss4.ms_wind0"), "no se ve el vendaval")
    xs = []
    tile = g.rom("boss4.ms_wind0", 4)[3]
    for _ in range(2):
        xs.append([e.ram[i + 3] for i in range(0x200, 0x300, 4) if e.ram[i] < 239 and e.ram[i + 1] == tile])
        g.run(1)
    check(len({(x - 4) % 256 for x in xs[0]} & set(xs[1])) >= 6, f"las rayas no van a la izquierda: {xs}")
    g.shot("vendaval")
    lasts(g, GALE)
    g.run(3)
    check(drawn(g, "boss4.ms_boss_gale"), "plumas sin las alas arriba")
    spin(g, states)
    for state in (SPIN, GYRE):
        body = set(g.rom("boss4.ms_boss_spin0", 41)[3::4])
        seen = []
        for _ in range(16):
            g.run(1)
            seen.append(tuple(sorted((e.ram[i + 1], e.ram[i + 2] & 0x40) for i in range(0x200, 0x300, 4) if e.ram[i] < 239 and e.ram[i + 1] in body)))
        changes = sum(a != b for a, b in zip(seen, seen[1:]))
        check(len(set(seen)) == 2 and changes in (3, 4), f"estado {state}: no gira, {len(set(seen))} dibujos, {changes} cambios")
        check(not marks(g), "en calma no marca los bordes")
        lasts(g, state)
    check(not drawn(g, "boss4.ms_wind0"), "rayas sin viento")


def test_rage_falls(g, states):
    """La furia la pilla en el aire: cae y queda con las cajas de pie."""
    e = dive(g, states)
    g.run(30)
    check(e["boss_y", 2] != 128, "no está en el aire")
    e["boss_state"], e["boss_timer"] = 0x80, 60
    g.run(55)
    check(e["boss_y", 2] == 128 and boxes(e) == STANDING and e["gust_dir"] == 0,
          f"en la furia: y={e['boss_y', 2]}, cajas {boxes(e)}")


# cada grupo en su proceso: tests/rompe.py corta los que pasan de 20 s
GROUPS = [[test_order, test_intro, test_rage_falls], [test_dive, test_shot_down], [test_gale, test_feather_dodge],
          [test_gyre], [test_two_gyres], [test_postures]]
