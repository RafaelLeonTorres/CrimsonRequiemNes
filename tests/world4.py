"""Los enemigos del nivel 4."""
from foes import *  # noqa: F401,F403

LEVEL = 4
HOME = (STAGE + 15) * 16 + 3                      # donde stage deja a Aria
WINDY = ["v" * 32] * 11 + ["#" * 32] * 2          # el mismo suelo llano, con el viento que diga el reloj
EVERYWHERE = {c: [c * 32] * 11 + FLAT[11:] for c in "rlu{}"}      # y con otros: a cada lado, hacia arriba y el chorro de un ventilador


def wind(g, way, left=200):
    """Pone el reloj del viento: hacia dónde sopla (1 derecha, 2 izquierda) y cuántos cuadros faltan para que cambie."""
    g.e["world4.wind_dir"], g.e["world4.wind_left"], g.e["gust_dir"] = way, left, way


def test_kite(g, states):
    """El dron cometa caza como el dron, pero el viento lo arrastra: medio píxel por cuadro, y uno en el picado."""
    e = g.e
    dive = dict(o_state=2, o_xsub=160)                # los dos últimos pasan de una página de 256 a otra
    for fields, frames, want, at, dx in ((dict(o_base=60), 40, 20, HOME, 100), (dive, 20, 20, HOME, 100), (dive, 20, 20, 1024, 5), (dive, 20, 20, 1024, -6)):
        moved = {}
        for way in (0, 1, 2):
            stage(g, states, LEVEL, WINDY if way else None)
            travel(g, at)
            wind(g, way or 1)
            read = foe(g, "D", dx, y=60, **fields)
            x = left(read)
            pinned(g, frames, px=e["px", 2])
            moved[way] = left(read) - x
        check((moved[1] - moved[0], moved[2] - moved[0]) == (want, -want), f"con {fields} el viento lo mueve {moved}")
    drift = []
    for rows in (None, EVERYWHERE["u"]):
        stage(g, states, LEVEL, rows)
        read = foe(g, "D", 100, y=60, o_base=60)
        x = left(read)
        pinned(g, 40, px=e["px", 2])
        drift.append(left(read) - x)
    check(drift[0] == drift[1], f"la corriente que sube lo mueve de lado: {drift}")
    for dx, warns in ((47, 1), (48, 0)):
        stage(g, states, LEVEL)
        read = foe(g, "D", dx, y=60)
        g.run(1)
        check(read("o_state") == warns, f"a {dx} px está en el estado {read('o_state')}")
    stage(g, states, LEVEL)
    read = foe(g, "D", 20, y=60)
    n = during(g, read, 1)
    check(n == 20, f"avisa {n} cuadros")
    g.shot("w4-cometa")
    g.run(60)
    check(lost(g) == 3, f"el picado quita {lost(g)}")
    stage(g, states, LEVEL)
    foe(g, "D", 90, y=60)
    check(watch(g, ("D0", "D1"), 10) == {"D0", "D1"}, "no aletea")
    dies(g, states, LEVEL, "D", 8, 2, y=60)
    elements(g, states, LEVEL, "D", 8, y=60)


def test_moth(g, states):
    """La polilla espera escondida, aletea 30 cuadros y cruza la pantalla con el viento, ondulando a la altura de Aria."""
    e = g.e
    for dx, wakes in ((94, 1), (93, 2), (-99, 1), (-98, 2)):
        stage(g, states, LEVEL)
        read = foe(g, "N", dx)
        g.run(3)
        check(read("o_state") == wakes, f"a {dx} px está en el estado {read('o_state')}")
        check(not watch(g, ("N0", "N1"), 10), "se la ve mientras espera")
    # con un viento fijo donde está Aria manda ese y no el del reloj
    for way, rows in ((1, None), (2, None), (2, ["r" * 32] * 11 + FLAT[11:])):
        stage(g, states, LEVEL, rows)
        wind(g, way)
        read = foe(g, "N", 0)
        n = during(g, read, 2)
        check(n == 30 and lost(g) == 0, f"avisa {n} cuadros y quita {lost(g)}")
        x, base, right = left(read), read("o_base"), way == 1 or rows
        check((x - e["cam_x", 2], read("o_dir"), base) == ((-8, 0, 154) if right else (248, 1, 154)), f"con {way} entra en {x - e['cam_x', 2]}, {read('o_dir')}, {base}")
        ys, px = set(), e["px", 2]
        for _ in range(64):
            pinned(g, 1, px=px)
            ys.add(read("o_y") - base)
        g.shot(f"w4-polilla-{way}")
        check(left(read) - x == (96 if right else -96), f"en 64 cuadros avanza {left(read) - x}")
        check((min(ys), max(ys)) == (-12, 12), f"ondula de {min(ys)} a {max(ys)}")
        check(watch(g, ("N0", "N1"), 12) == {"N0", "N1"}, "no aletea")
    for way in (1, 2):
        stage(g, states, LEVEL)
        wind(g, way)
        read, n = foe(g, "N", 60), 0
        home = left(read) & ~15
        during(g, read, 2)
        while read("o_state") == 3 and n < 300:
            g.run(1)
            n += 1
        check(lost(g) == 2, f"al cruzar quita {lost(g)}")
        check((left(read), read("o_y")) == (home, 240), f"no vuelve a su sitio: {left(read)}, {read('o_y')}")
        n = during(g, read, 1)
        check(n == 61 and read("o_state") == 2, f"descansa {n} cuadros")
    pose = dict(y=150, o_state=3, o_base=150)
    dies(g, states, LEVEL, "N", 8, 2, **pose)
    elements(g, states, LEVEL, "N", 8, **pose)


def test_bellows(g, states):
    """El fuelle descansa 45 cuadros, se hincha 30 y sopla 60: a quien tiene delante lo empuja 1,25 px por cuadro."""
    e = g.e
    for dx, wakes in ((110, 0), (109, 1), (-115, 0), (-114, 1)):
        stage(g, states, LEVEL)
        read = foe(g, "O", dx)
        g.run(45)
        check(read("o_state") == 0, "no descansa")
        g.run(1)
        check(read("o_state") == wakes and read("o_dir") == (dx > 0), f"a {dx} px está en el estado {read('o_state')}")
    stage(g, states, LEVEL)
    read = foe(g, "O", 60)
    seen = [during(g, read, s) for s in (1, 2)]
    check(seen == [30, 60] and read("o_state") == 0, f"se hincha y sopla {seen}")

    for state, names in ((0, {"O0"}), (1, {"O1"}), (2, {"O2", "wind0"})):
        stage(g, states, LEVEL)
        foe(g, "O", 60, o_state=state)
        check(watch(g, ("O0", "O1", "O2", "wind0"), 5) == names, f"en el estado {state} no se ve {names}")
        g.shot(f"w4-fuelle-{state}")
    for dx in (60, -84):
        stage(g, states, LEVEL)
        read, xs = foe(g, "O", dx, o_state=2), []
        for _ in range(16):
            pinned(g, 1, px=e["px", 2])
            xs += [x for x, _, _ in oam(g, "wind0")]
        edge = left(read) - e["cam_x", 2]
        lo, hi = (edge - 76, edge - 8) if dx > 0 else (edge + 24, edge + 92)
        check(xs and (min(xs), max(xs)) == (lo, hi), f"a {dx} las rayas van de {min(xs) - edge} a {max(xs) - edge}")

    def pushed(dx, voice=CRIMSON, buttons=(), **fields):
        stage(g, states, LEVEL)
        use(g, voice)
        foe(g, "O", dx, o_state=2, **fields)
        x = e["px", 2]
        g.run(17, *buttons)                           # el primer cuadro todavía no la mueve
        return e["px", 2] - x

    for dx, want in ((40, -20), (-54, 20)):
        got = pushed(dx)
        check(abs(got - want) <= 1, f"a {dx} px la empuja {got}")
    for dx, some in ((70, True), (71, False), (-83, True), (-84, False)):
        check((pushed(dx) != 0) == some, f"a {dx} px la empuja {pushed(dx)}")
    for y, some in ((131, True), (130, False), (162, True), (163, False)):
        check((pushed(40, y=y) != 0) == some, f"con la boca en {y} la empuja {pushed(40, y=y)}")
    check(pushed(40, o_dir=0) == pushed(-54, o_dir=1) == 0, "empuja por la espalda")
    check(pushed(40, ICE) == 0, "con ICE en el suelo la mueve")
    check(pushed(40, ICE, ("A",), y=124) < -3, "con ICE en el aire no la mueve")
    stage(g, states, LEVEL)
    foe(g, "O", 4)
    g.run(2)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")
    dies(g, states, LEVEL, "O", 10, 4)
    elements(g, states, LEVEL, "O", 10)


def test_vane(g, states):
    """La veleta apunta al viento, gira 30 cuadros antes de que cambie y lanza una pluma hacia el lado nuevo."""
    for way in (1, 2):
        dx = 100 if way == 1 else -100                # la pluma va hacia Aria
        stage(g, states, LEVEL)
        wind(g, way, 60)
        read = foe(g, "Q", dx)
        g.run(2)
        check(read("o_dir") == way - 1 and oam(g, "Q0"), f"con el viento {way} apunta a {read('o_dir')}")
        n = during(g, read, 1)
        check(n == 30 and read("o_dir") == 2 - way and read("o_state") == 0, f"gira {n} cuadros y queda en {read('o_dir')}, {read('o_state')}")
        start = flying(g)
        check(len(start) == 1 and (start[0][0] - left(read), start[0][1]) == ((-11 if way == 1 else 10), 150), f"lanza {start} desde {left(read)}")
        g.run(20)
        g.shot(f"w4-veleta-{way}")
        check(flying(g)[0][0] - start[0][0] == (-50 if way == 1 else 50), f"la pluma va de {start} a {flying(g)}")
        g.run(30)
        check(lost(g) == 2, f"de pie, la pluma quita {lost(g)}")
        stage(g, states, LEVEL)
        wind(g, way, 5)
        foe(g, "Q", dx)
        g.run(60, "DOWN")
        check(lost(g) == 0, f"agachada, la pluma quita {lost(g)}")
    stage(g, states, LEVEL)
    wind(g, 1, 180)
    read = foe(g, "Q", 90)
    g.run(100)
    check(read("o_state") == 0 and not flying(g), "dispara sin que cambie el viento")
    stage(g, states, LEVEL)
    wind(g, 1, 28)
    foe(g, "Q", 90)
    poses, seen = set(), set()
    for _ in range(20):
        g.run(1)
        seen |= {n for n in ("Q0", "Q1") if oam(g, n)}
        poses.add(tuple(sorted(oam(g, "Q0"))))
    check(seen == {"Q0", "Q1"} and len(poses - {()}) == 2, f"al girar se ve {seen}, en {len(poses)} posturas")
    stage(g, states, LEVEL)
    foe(g, "Q", 90, o_state=1)
    wind(g, 1, 28)
    n = beats(g, ("Q0", "Q1"), 25)
    check(n == 6, f"al girar cambia de postura {n} veces en 24 cuadros")
    stage(g, states, LEVEL)
    foe(g, "Q", 2)
    g.run(2)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")
    dies(g, states, LEVEL, "Q", 8, 3)
    elements(g, states, LEVEL, "Q", 8)


def test_goat(g, states):
    """La cabra rasca 30 cuadros y embiste 96 px; contra un muro se queda aturdida 60 cuadros, y sin suelo se cae."""
    e = g.e
    pen(g, states, LEVEL, "X", 160, 400, (-2, 2), (22, 27))
    stage(g, states, LEVEL)
    read = foe(g, "X", 110)
    x = left(read)
    check(watch(g, ("X0", "X1", "X2", "X3"), 40) == {"X0", "X1"} and x - left(read) == 20, f"en 40 cuadros anda {x - left(read)}")
    for dx, sees in ((79, 0), (78, 1), (-83, 0), (-82, 1)):
        stage(g, states, LEVEL)
        read = foe(g, "X", dx)
        g.run(1)
        check(read("o_state") == sees, f"a {dx} px está en el estado {read('o_state')}")
    for dx in (78, -82):
        stage(g, states, LEVEL)
        read = foe(g, "X", dx)
        n = during(g, read, 1)
        x = left(read)
        m = during(g, read, 2)
        check((n, m, left(read) - x) == (30, 32, -96 if dx > 0 else 96), f"rasca {n} cuadros y embiste {m}: {left(read) - x} px")
        check(lost(g) == 2, f"al embestirla quita {lost(g)}")
        check(read("o_state") == 0 and read("o_timer") == 30, "no descansa")
    stage(g, states, LEVEL)
    read = foe(g, "X", 60)
    pinned(g, 20, py=108)
    check(read("o_state") == 0, "embiste a quien está más arriba")
    stage(g, states, LEVEL, rows_with({(c, 10): "#" for c in range(18, 24)}))
    read = foe(g, "X", 60, y=144)
    g.run(20)
    check(read("o_state") == 0 and read("o_y") == 144, "embiste a quien está un bloque más abajo")
    stage(g, states, LEVEL)
    foe(g, "X", 78, o_state=1, o_timer=30)
    n = beats(g, ("X0", "X2"), 25)
    check(n == 3, f"al rascar cambia de postura {n} veces en 24 cuadros")
    stage(g, states, LEVEL, rows_with({(18, 9): "#", (18, 10): "#"}))
    read = foe(g, "X", -60, o_state=2, o_timer=60)
    n = during(g, read, 3)
    gap = (STAGE + 18) * 16 - left(read) - 22
    check(n == 60 and -3 < gap <= 0, f"aturdida {n} cuadros, a {gap} px del muro")
    stage(g, states, LEVEL, PEN)
    read = put_enemy(g, kind("X"), (STAGE + 19) * 16, 160, hp=4, o_state=2, o_timer=60)
    g.run(100)
    check(read("o_type") == 0, "no se cae por el foso")
    for fields, names in ((dict(o_state=1, o_timer=30), {"X0", "X2"}), (dict(o_state=2, o_timer=30), {"X2"}), (dict(o_state=3, o_timer=60), {"X3"})):
        stage(g, states, LEVEL)
        foe(g, "X", 90, **fields)
        got = watch(g, ("X0", "X1", "X2", "X3"), 18)
        check(got == names, f"con {fields} se ve {got}")
        g.shot(f"w4-cabra-{fields['o_state']}")
    dies(g, states, LEVEL, "X", 8, 4)
    elements(g, states, LEVEL, "X", 8)


def test_thistle(g, states):
    """El cardo rueda con el viento; FIRE lo prende, a los 20 cuadros salta a los que tenga a menos de 32 px y a los 40 estalla."""
    e = g.e
    for way, dx, want in ((1, 60, 60), (2, 110, -60), (0, 60, 0)):
        stage(g, states, LEVEL, WINDY if way else None)
        wind(g, way or 1)
        read = foe(g, "Y", dx)
        x = left(read)
        pinned(g, 40)
        check(left(read) - x == want, f"con el viento {way} rueda {left(read) - x}")
    # cada clase de viento: a los lados, hacia arriba y el chorro, que se para con su ventilador
    for char, off, want in (("r", 0, 60), ("r", 200, 60), ("l", 0, -60), ("u", 0, 0), ("}", 0, 60), ("{", 0, -60), ("{", 200, 0), ("}", 200, 0)):
        stage(g, states, LEVEL, EVERYWHERE[char])
        travel(g, HOME)                               # el ventilador se la había llevado
        e["fan_timer"] = off
        read = foe(g, "Y", 90)
        x = left(read)
        pinned(g, 40, px=HOME)
        check(left(read) - x == want, f"en '{char}', con el ventilador {'parado' if off else 'en marcha'}, rueda {left(read) - x}")
    stage(g, states, LEVEL, [r[:17] + "v" * 3 + r[20:] for r in FLAT[:11]] + FLAT[11:])
    wind(g, 1)
    read = put_enemy(g, kind("Y"), (STAGE + 17) * 16 + 4, 160, hp=1)
    pinned(g, 60)
    check(left(read) + 8 == (STAGE + 20) * 16, f"fuera del viento sigue rodando hasta {left(read) + 8 - (STAGE + 20) * 16}")
    stage(g, states, LEVEL)
    read = foe(g, "Y", 60, y=100)
    g.run(60)
    check(read("o_y") == 160, f"suelto en el aire se queda en {read('o_y')}")
    stage(g, states, LEVEL, rows_with({(21, 9): "#", (21, 10): "#"}, WINDY))
    wind(g, 1)
    read = put_enemy(g, kind("Y"), (STAGE + 19) * 16, 160, hp=1)
    pinned(g, 40)
    gap = (STAGE + 21) * 16 - left(read) - 14
    check(-2 <= gap <= 0, f"el muro lo para a {gap} px")

    stage(g, states, LEVEL)
    use(g, FIRE)
    read, near, far = foe(g, "Y", 60), foe(g, "Y", 91, slot=1), foe(g, "Y", 28, slot=2)
    put_shot(e, 0, 1, left(read) - 10, read("o_y") + 8)
    n = 0
    while not read("o_state") and n < 20:
        g.run(1)
        n += 1
    check(read("o_state") == 1, "FIRE no lo prende")
    n = 0
    while read("o_type") and n < 99:
        if n == 10:                                   # otro disparo no lo reaviva, pero se gasta
            put_shot(e, 0, 1, left(read) - 10, read("o_y") + 8)
        if n == 19:
            check(near("o_state") == 0, "el fuego salta antes de tiempo")
            check(read("o_elem") == FIRE and e[e.symbols["s_type"]] == 0, "ardiendo no gasta el disparo")
            g.shot("w4-cardo")
        g.run(1)
        n += 1
    check(n == 40 and FX_BOOM in fx(g), f"arde {n} cuadros")
    check((near("o_state"), far("o_state")) == (1, 0), f"el fuego salta a {near('o_state')}, {far('o_state')}")

    stage(g, states, LEVEL)
    foe(g, "Y", 2)
    g.run(2)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")
    stage(g, states, LEVEL, WINDY)
    wind(g, 1)
    foe(g, "Y", 60)
    check(watch(g, ("Y0", "Y1", "Y2"), 20) == {"Y0", "Y1"}, "no rueda")
    stage(g, states, LEVEL)
    foe(g, "Y", 60, o_state=1, o_timer=40)
    check(watch(g, ("Y0", "Y1", "Y2"), 10) == {"Y2"}, "no se le ve arder")
    n = beats(g, ("Y2",), 25)
    check(n == 6, f"la llama cambia {n} veces en 24 cuadros")
    dies(g, states, LEVEL, "Y", 8, 1)
    elements(g, states, LEVEL, "Y", 8)


def test_wind_clock(g, states):
    """El viento cambia de lado cada 180 cuadros y calla en la antesala."""
    e = g.e
    stage(g, states, LEVEL)
    wind(g, 1, 10)
    got = []
    for n in (9, 1, 179, 1):
        g.run(n)
        got.append(e["gust_dir"])
    check(got == [1, 2, 2, 1], f"el reloj da {got}")
    for x, want in ((10 * 256 - 1, 1), (10 * 256, 0)):
        pinned(g, 1, px=x)
        check(e["gust_dir"] == want, f"en x = {x} sopla {e['gust_dir']}")


def test_wind_push(g, states):
    """El viento empuja a Aria hacia donde sopla; con ICE en el suelo, no."""
    e = g.e

    def drift(rows, way, voice=CRIMSON):
        stage(g, states, LEVEL, rows)
        wind(g, way)
        use(g, voice)
        g.run(1)                                      # el primero todavía la asienta
        x = e["px", 2]
        g.run(30)
        return e["px", 2] - x

    right, other = drift(WINDY, 1), drift(WINDY, 2)
    check(right > 10 and abs(right + other) <= 2, f"la mueve {right} y {other}")
    check(drift(None, 1) == drift(WINDY, 1, ICE) == 0, "la mueve sin viento o con ICE")


def test_wind_streaks(g, states):
    """Unas rayas vuelan 4 px por cuadro hacia donde sopla el viento que le da a Aria."""
    for way, step in ((1, 4), (2, -4)):
        stage(g, states, LEVEL, WINDY)
        wind(g, way)
        g.run(2)
        old = {(x, t) for x, t, _ in oam(g, "wind0")}
        g.run(1)
        new = {(x, t) for x, t, _ in oam(g, "wind0")}
        check(len({((x + step) % 256, t) for x, t in old} & new) >= 6, f"con {way} las rayas pasan de {sorted(old)} a {sorted(new)}")
    stage(g, states, LEVEL)
    check(not watch(g, ("wind0", "wind1"), 5), "hay rayas sin viento")
    stage(g, states, LEVEL, ["u" * 32] * 11 + FLAT[11:])
    pinned(g, 3, py=100)
    check(oam(g, "wind1") and not oam(g, "wind0"), "con el viento de abajo no suben")
