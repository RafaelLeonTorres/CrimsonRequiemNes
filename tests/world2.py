"""Los enemigos del nivel 2."""
from game import *  # noqa: F401,F403

LEVEL = 2


def test_acolyte(g, states):
    """El monaguillo anda despacio; su incensario gira a 24 px y quita 2. Desde fuera se le dispara; aguanta 3."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "N", 75)
    x = left(read)
    g.run(64)
    check(14 <= x - left(read) <= 18, f"anda {x - left(read)} px en 64 cuadros")
    check(lost(g) == 0, "llega más lejos que su círculo")

    stage(g, states, LEVEL)
    read = foe(g, "N", 30)                        # fuera de su cuerpo, dentro del círculo
    g.run(64)
    check(lost(g) == 2, f"el incensario quita {lost(g)}")

    stage(g, states, LEVEL)
    read = foe(g, "N", 75)
    taps = 0
    while read("o_type") == kind("N") and taps < 6:
        tap(g, 16)
        taps += 1
    check(taps == 3 and lost(g) == 0, f"{taps} disparos desde fuera y pierde {lost(g)}")

    # entre un muro y un foso: va y viene sin caerse ni atravesarlo (el muro, en la columna 21; el foso, desde la 17)
    stage(g, states, LEVEL, ["." * 32] * 9 + ["." * 21 + "#" + "." * 10] * 2 + ["#" * 17 + ".." + "#" * 13] * 2)
    e["px", 2], e["invuln"] = (STAGE + 13) * 16, 255
    read, seen = put_enemy(g, kind("N"), (STAGE + 19) * 16 + 4, 144, hp=3), set()
    for _ in range(400):
        g.run(1)
        e["invuln"] = 60
        seen.add((left(read), read("o_dir")))
    xs = [x - (STAGE + 19) * 16 for x, _ in seen]
    check(read("o_type") == kind("N") and -8 <= min(xs) <= 0 and 12 <= max(xs) <= 18 and len({d for _, d in seen}) == 2,
          f"no da la vuelta en el foso y en el muro: de {min(xs)} a {max(xs)}")


def test_bat(g, states):
    """El murciélago se balancea 20 cuadros, cae 24 px y se va en zigzag hacia Aria. Quita 2; aguanta 2."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "O", 80, y=128)
    g.run(40)
    check(read("o_state") == 0 and read("o_y") == 128, "se mueve con Aria lejos")

    read = foe(g, "O", 50, y=128)
    n = during(g, read, 1)
    check(n == 20, f"avisa {n} cuadros")
    during(g, read, 2)
    check(read("o_y") == 152, f"cae {read('o_y') - 128} px")
    x, ys = left(read), []
    for _ in range(64):
        g.run(1)
        ys.append(read("o_y"))
    check(x - left(read) == 64, "no va hacia ella")
    check(max(ys) - min(ys) == 16 and sum(a != b for a, b in zip(ys, ys[1:])) > 50, f"no hace zigzag: {min(ys)}-{max(ys)}")
    check(lost(g) == 2, f"a quien se queda quieta le quita {lost(g)}")

    stage(g, states, LEVEL)
    read = foe(g, "O", 50, y=128)
    during(g, read, 1)
    g.run(90, "LEFT")
    check(lost(g) == 0, "no se esquiva apartándose")

    stage(g, states, LEVEL)
    read = foe(g, "O", 50, y=128)
    during(g, read, 1)
    e["px", 2] += 90                              # se le cuela por debajo mientras cae
    during(g, read, 2)
    check(read("o_dir") == 0, "no se vuelve hacia ella al acabar de caer")

    stage(g, states, LEVEL)
    read = foe(g, "O", 90, y=128)
    n = hits_to_kill(g, read, "O", 8)
    check(n == 2, f"aguanta {n} disparos")


def test_bell(g, states):
    """La campana vibra 24 cuadros, cae, suelta dos ondas de 48 px que se saltan, espera 40 y vuelve a subir."""
    e = g.e
    stage(g, states, LEVEL)
    for dx, y in ((15, 80), (-2, 151)):           # a 17 px, y con Aria por encima
        read = foe(g, "Q", dx, y=y)
        e["invuln"] = 60
        g.run(40)
        check(read("o_state") == 0, "cae sin que pase por debajo")

    read = foe(g, "Q", -2, y=80)
    n = during(g, read, 1)
    check(n == 24, f"avisa {n} cuadros")
    g.run(30)
    check(read("o_y") == 160 and lost(g) == 2, f"a quien se queda debajo le quita {lost(g)}")

    for jump in (False, True):
        stage(g, states, LEVEL)
        read, px = foe(g, "Q", -2, y=80), e["px", 2]
        during(g, read, 1)
        e["px", 2] = px + 34                      # se ha apartado: solo le queda la onda
        while read("o_state") == 2:
            g.run(1)
        x = sorted(b[0] for b in flying(g))
        check(len(x) == 2, f"salen {len(x)} ondas")
        g.run(30, *(["A"] if jump else []))
        check(lost(g) == (0 if jump else 2), f"{'saltando' if jump else 'quieta'} pierde {lost(g)}")

    stage(g, states, LEVEL)
    read, px = foe(g, "Q", -2, y=80), e["px", 2]
    during(g, read, 1)
    while read("o_state") == 2:
        g.run(1)
    far = flying(g)
    start = [b[0] for b in far]
    while flying(g):
        far = flying(g)
        e["py", 2], e["pvy", 2] = 40, 0       # en el aire, para que no gaste ninguna
        g.run(1)
    reach = [abs(b[0] - a) for a, b in zip(start, far)]
    check(all(44 <= r <= 50 for r in reach) and len(reach) == 2, f"las ondas viven {reach} px")

    stage(g, states, LEVEL)
    read = foe(g, "Q", -2, y=80)
    n = during(g, read, 3)
    check(n == 40, f"espera {n} cuadros en el suelo")
    during(g, read, 4, 200)
    check(read("o_state") == 0 and read("o_y") == 80, "no vuelve a su sitio")

    stage(g, states, LEVEL)
    read = foe(g, "Q", 90, y=130)
    n = hits_to_kill(g, read, "Q", 8)
    check(n == 3, f"aguanta {n} disparos")


def test_candle(g, states):
    """El cirio aviva la llama 24 cuadros cada segundo y medio y suelta una gota que rueda 48 px. FIRE nada, WATER doble."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "X", 100)
    while read("o_timer") < 66:
        g.run(1)
    n = 0
    while not flying(g) and n < 40:
        g.run(1)
        n += 1
    check(n == 24, f"avisa {n} cuadros")
    path = []
    while flying(g):
        path += flying(g)
        g.run(1)
    rolled = [x for x, y in path if y == path[-1][1]]
    check(path[-1][1] == 160 and 44 <= rolled[0] - rolled[-1] <= 50, f"rueda {rolled[0] - rolled[-1]} px")
    n = len(path)
    while not flying(g) and n < 120:
        g.run(1)
        n += 1
    check(n == 90, f"repite cada {n} cuadros")

    for jump in (False, True):
        stage(g, states, LEVEL)
        read = foe(g, "X", 50, o_timer=89)
        g.run(14)
        g.run(30, *(["A"] if jump else []))
        check(lost(g) == (0 if jump else 2), f"{'saltando' if jump else 'quieta'} pierde {lost(g)}")

    for voice, left_hp in ((FIRE, 6), (CRIMSON, 5), (WATER, 4)):
        stage(g, states, LEVEL)
        read = foe(g, "X", 30, o_hp=6)
        use(g, voice)
        tap(g, 30)
        check(read("o_hp") == left_hp, f"con {VOICES[voice]} le quedan {read('o_hp')} de 6")
    stage(g, states, LEVEL)
    read = foe(g, "X", 90)
    n = hits_to_kill(g, read, "X", 16)
    check(n == 2, f"aguanta {n} disparos")
