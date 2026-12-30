"""Los enemigos del nivel 5, su vagoneta y sus rayos."""
from foes import *  # noqa: F401,F403

LEVEL = 5
HOME = (STAGE + 15) * 16 + 3                      # donde stage deja a Aria


def lay(g, name, cells):
    """Pone ese bloque del nivel en esas celdas (columna, fila) del escenario: cable, rod_top..."""
    for c, r in cells:
        g.e[0x6000 + (STAGE + c) * 16 + r] = g.e.symbols["world5.BLOCK_" + name]


def rays(g):
    """Los rayos en marcha, como (borde izquierdo, altura, suelo, cuadros que le quedan). Los 12 últimos, cae."""
    at, ram = g.e.symbols, g.e.ram
    get = lambda name, i: ram[at["world5.ray_" + name] + i]
    return [(get("x", i) | get("xh", i) << 8, get("top", i), get("end", i), get("t", i)) for i in range(4) if get("t", i)]


def poke(g, name, value):
    """Escribe un campo del enemigo del primer hueco."""
    g.e[g.e.symbols[name]] = value


def test_worker(g, states):
    """El operario recorre su cable a medio píxel por cuadro y, con Aria debajo, alza el brazo 24 cuadros y suelta la llave."""
    stage(g, states, LEVEL)
    lay(g, "cable", [(c, 2) for c in range(10, 20)])
    read, xs = foe(g, "N", 40, y=32), []
    for _ in range(640):
        poke(g, "o_timer", 9)                         # sin mirar abajo
        g.run(1)
        xs.append(left(read) - (STAGE + 10) * 16)
    check((min(xs), max(xs)) == (0, 144) and xs[0] - xs[40] == 20, f"va de {min(xs)} a {max(xs)}; en 40 cuadros, {xs[0] - xs[40]}")
    stage(g, states, LEVEL)
    lay(g, "cable", [(c, 2) for c in range(10, 20)])
    foe(g, "N", 40, y=32)
    check(watch(g, ("N0", "N1", "N2"), 20) == {"N0", "N1"}, "no se balancea")

    spot = [(15, 2), (16, 2)]                         # un cable corto encima de Aria
    stage(g, states, LEVEL)
    lay(g, "cable", spot)
    read = foe(g, "N", 2, y=32)
    n, x = during(g, read, 1), left(read)
    check(n == 24, f"alza el brazo {n} cuadros")
    check(flying(g) and flying(g)[0][0] == x + 4, f"la llave sale en {flying(g)}")
    seen, looks = set(), set()
    for _ in range(50):
        g.run(1)
        seen |= {b[0] for b in flying(g)}
        looks |= {n for n in ("wrench0", "wrench1") if oam(g, n)}
        if len(looks) == 2:
            g.shot("w5-llave")
    check(seen == {x + 4} and looks == {"wrench0", "wrench1"}, f"la llave no cae recta y girando: {seen}, {looks}")
    check(lost(g) == 2, f"la llave quita {lost(g)}")
    stage(g, states, LEVEL)
    lay(g, "cable", spot)
    read = foe(g, "N", 2, y=32)
    during(g, read, 1)
    n = 0
    while read("o_state") == 0 and n < 99:            # sin que la llave la aparte
        pinned(g, 1)
        n += 1
    check(n == 61, f"descansa {n} cuadros")
    check(watch(g, ("N0", "N1", "N2"), 5) == {"N2"}, "no se le ve alzar el brazo")
    g.shot("w5-operario")

    # sin cable no se mueve: dx y altura justos
    for dx, y, want in ((21, 32, 1), (22, 32, 0), (-26, 32, 1), (-27, 32, 0), (2, 115, 1), (2, 116, 0)):
        stage(g, states, LEVEL)
        read = foe(g, "N", dx, y=y)
        g.run(1)
        check(read("o_state") == want, f"a {dx} px y en y = {y} está en el estado {read('o_state')}")
    stage(g, states, LEVEL)
    foe(g, "N", 0, y=140)
    g.run(2)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")
    dies(g, states, LEVEL, "N", 16, 2, y=100)
    elements(g, states, LEVEL, "N", 16, y=100)


def test_cloud(g, states):
    """El nubarrón se pone 64 px por encima de Aria, se oscurece 42 cuadros y descarga un rayo donde está."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "O", 100, y=60, o_timer=200)
    x, px = left(read), e["px", 2]
    g.run(40)
    check((x - left(read), read("o_y")) == (40, 84), f"en 40 cuadros anda {x - left(read)} y queda en {read('o_y')}")
    g.run(90)
    check(left(read) == px - 11, f"no se centra: {left(read) - px}")
    for dx, moves in ((110, 0), (109, 5), (-115, 0), (-114, -5)):
        stage(g, states, LEVEL)
        read = foe(g, "O", dx, y=84)
        x = left(read)
        g.run(5)
        check(x - left(read) == moves, f"a {dx} px se mueve {x - left(read)}")
    # con Aria en 56 todavía la sigue; de 55 para arriba va por encima de la tormenta: baja a 96, se queda quieto y no descarga
    for y, start, want in ((60, 40, 24), (56, 40, 24), (54, 40, 70), (0xFFF0, 40, 70), (4, 90, 96), (4, 120, 120)):
        stage(g, states, LEVEL)
        read = foe(g, "O", -11, y=start)
        if want == 24:
            poke(g, "o_timer", 200)
        x = left(read)
        for _ in range(30):
            e["py", 2], e["pvy", 2] = y, 0
            g.run(1)
        check(read("o_y") == want, f"con Aria en {y} y él en {start} queda en {read('o_y')}")
        if want != 24:
            check(read("o_state") == 0 and left(read) == x and not rays(g), f"con Aria en {y} la sigue o descarga")

    for dx, want in ((-7, 0), (-8, 1), (-14, 1), (-15, 0)):     # se mueve 1 px antes de mirar
        stage(g, states, LEVEL)
        read = foe(g, "O", dx, y=84)
        g.run(1)
        check(read("o_state") == want, f"a {dx + 11} px del centro está en el estado {read('o_state')}")

    stage(g, states, LEVEL)
    read = foe(g, "O", -11, y=84)
    g.run(1)
    x, ray = left(read), rays(g)
    check(len(ray) == 1 and ray[0][:3] == (x + 8, 96, 176), f"el rayo sale en {ray}, y ella está en {x}")
    n = 1
    while read("o_state") == 1 and n < 99:
        if n == 29:
            check(lost(g) == 0, "el aviso hace daño")
        g.run(1)
        n += 1
        if n == 35:
            g.shot("w5-nubarron")
            check(oam(g, "ray0"), "no se ve el rayo")
    check(n == 43 and lost(g) == 3, f"se oscurece {n - 1} cuadros y el rayo quita {lost(g)}")
    n = during(g, read, 0)
    check(n == 91, f"descansa {n} cuadros")

    stage(g, states, LEVEL)
    read = foe(g, "O", -11, y=84)
    g.run(1)
    x = left(read)
    g.run(41, "RIGHT")
    check(left(read) == x and lost(g) == 0, f"corriendo le quita {lost(g)} y se mueve {left(read) - x}")
    for fields, names in ((dict(o_timer=200), {"O0"}), (dict(o_state=1, o_timer=40), {"O0", "O1"}), (dict(o_state=1, o_timer=12), {"O1"})):
        stage(g, states, LEVEL)
        foe(g, "O", 60, y=84, **fields)
        got = watch(g, ("O0", "O1"), 10)
        check(got == names, f"con {fields} se ve {got}")
    stage(g, states, LEVEL)
    foe(g, "O", -11, y=150, o_state=1, o_timer=40)
    g.run(2)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")
    dies(g, states, LEVEL, "O", 8, 3, y=60)
    elements(g, states, LEVEL, "O", 8, y=60)


def test_coils(g, states):
    """La barrera está apagada 70 cuadros, chispea 20 y se enciende 60; dos seguidas van a destiempo y solo se rompe la bobina de abajo."""
    e = g.e
    starts = set()
    for dx in (64, 80):
        stage(g, states, LEVEL)
        read = foe(g, "Q", dx)
        g.run(1)
        check(read("o_state") == (left(read) >> 4) % 2, f"en la columna {left(read) >> 4} empieza en {read('o_state')}")
        starts.add(read("o_state"))
        during(g, read, 1)
        seen = [during(g, read, s) for s in (2, 0, 1)]
        check(seen == [60, 70, 20], f"encendida, apagada y chispeando: {seen}")
    check(starts == {0, 1}, "no van a destiempo")

    def hurt(state, dx, y=100):
        """Lo que quita en 3 cuadros con Aria a dx de su borde y a esa altura."""
        stage(g, states, LEVEL)
        read = foe(g, "Q", 64, o_aux=1, o_state=state)
        for _ in range(3):
            e["px", 2], e["py", 2] = left(read) + dx, y
            g.run(1)
        return lost(g)

    got = [hurt(*a) for a in ((2, 3), (0, 3), (1, 3), (2, -4), (2, -7), (2, 10), (2, 13), (2, 3, 87), (2, 3, 80))]
    check(got == [3, 0, 0, 3, 0, 3, 0, 3, 0], f"el arco quita {got}")
    for state, names in ((0, {"Q0"}), (1, {"Q0", "Q1"}), (2, {"Q2", "Q3"})):
        stage(g, states, LEVEL)
        foe(g, "Q", 64, o_aux=1, o_state=state)
        got, poses = set(), set()
        for _ in range(10):
            g.run(1)
            got |= {n for n in ("Q0", "Q1", "Q2", "Q3") if oam(g, n)}
            poses.add(tuple(sorted(oam(g, max(names)))))
        g.shot(f"w5-bobinas-{state}")
        check(names <= got and (state == 2) == ("Q2" in got) and (state == 1) == ("Q1" in got) and (len(poses) > 1) == (state > 0), f"en el estado {state} se ve {got}")
    stage(g, states, LEVEL)
    foe(g, "Q", 2, o_aux=1)
    g.run(2)
    check(lost(g) == 2, f"la bobina de abajo quita {lost(g)}")
    stage(g, states, LEVEL)
    read = foe(g, "Q", 90, o_aux=1)
    shoot(g, read, 40)
    check(read("o_hp") == 4, "se le hace daño al aire del medio")
    dies(g, states, LEVEL, "Q", 72, 4, o_aux=1)
    elements(g, states, LEVEL, "Q", 72, o_aux=1)


def test_spark(g, states):
    """La chispa da la vuelta a un bloque suelto de 3 x 2 en 224 cuadros, a 1 px por cuadro y siempre pegada."""
    e = g.e
    stage(g, states, LEVEL, rows_with({(c, r): "#" for c in (18, 19, 20) for r in (6, 7)}))
    read = put_enemy(g, kind("X"), (STAGE + 18) * 16, 82, hp=2)      # 2 px por debajo de su celda, como la pone el mapa
    path = []
    for _ in range(450):
        e["invuln"] = 60
        g.run(1)
        path.append((left(read) - (STAGE + 18) * 16, read("o_y") - 96))
        if len(path) == 100:
            g.shot("w5-chispa")
    check(path[0] == (1, -16), f"empieza en {path[0]}")
    check(path[:224] == path[224:448] and len(set(path[:224])) == 224, "no da la vuelta en 224 cuadros")
    check(all(abs(a - c) + abs(b - d) == 1 for (a, b), (c, d) in zip(path, path[1:])), "no va a 1 px por cuadro")
    check(all(x in (-16, 48) or y in (-16, 32) for x, y in path) and {x for x, _ in path} == set(range(-16, 49)), "se despega de los bloques")
    stage(g, states, LEVEL)
    foe(g, "X", 0, y=160)
    g.run(2)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")
    stage(g, states, LEVEL)
    foe(g, "X", 60, y=80)
    check(watch(g, ("X0", "X1"), 10) == {"X0", "X1"}, "no chispea")
    dies(g, states, LEVEL, "X", 8, 2, y=80)
    elements(g, states, LEVEL, "X", 8, y=80)


def test_brolly(g, states):
    """El paraguas baja meciéndose, se cierra 48 px por encima de Aria, espera 20 cuadros, cae y se queda clavado 45."""
    e = g.e
    for dx, wakes in ((70, 1), (69, 2), (-75, 1), (-74, 2)):
        stage(g, states, LEVEL)
        read = foe(g, "Y", dx)
        g.run(1)
        check((read("o_state"), read("o_y")) == (1, 240), "no empieza escondido")
        g.run(1)
        check(read("o_state") == wakes, f"a {dx} px está en el estado {read('o_state')}")

    stage(g, states, LEVEL)
    read, xs = foe(g, "Y", 40), set()
    home = left(read)
    g.run(2)
    check(read("o_y") == 16, f"sale en y = {read('o_y')}")
    for n in range(1, 65):
        g.run(1)
        xs.add(left(read) - home)
        if n == 40:
            check(read("o_y") == 46, f"en 40 cuadros baja a {read('o_y')}")
            g.shot("w5-paraguas-abierto")
            check(oam(g, "Y0") and not oam(g, "Y1"), "no baja abierto")
    check((min(xs), max(xs)) == (-12, 12), f"se mece de {min(xs)} a {max(xs)}")
    during(g, read, 2)
    check(read("o_state") == 3 and read("o_y") == 69, f"se cierra en y = {read('o_y')}")
    g.shot("w5-paraguas-cerrado")
    x, n = left(read), during(g, read, 3)
    check(n == 20 and left(read) == x and read("o_y") == 69, f"espera {n} cuadros")
    g.run(5)
    check(read("o_y") == 89 and left(read) == x and oam(g, "Y1"), f"en 5 cuadros cae a {read('o_y')}")
    n = during(g, read, 5)
    check(n == 45 and read("o_y") == 144 - 0 and lost(g) == 0, f"clavado {n} cuadros en {read('o_y')}")
    n = during(g, read, 6)
    check(n == 64 and (read("o_state"), read("o_y"), left(read)) == (1, 240, home), f"sube en {n} cuadros y queda en {read('o_y')}, {left(read) - home}")
    g.run(1)
    check(read("o_state") == 2, "no vuelve a empezar")

    stage(g, states, LEVEL)
    foe(g, "Y", -6)
    g.run(130)
    check(lost(g) == 2, f"al caerle encima quita {lost(g)}")
    stage(g, states, LEVEL)
    read = foe(g, "Y", 40, y=80, o_state=2)
    poke(g, "o_vxl", e["px", 2] + 40 & 255)
    poke(g, "o_vxh", e["px", 2] + 40 >> 8)
    for _ in range(100):
        e["py", 2] = 0xFF80                           # nadie debajo: se cierra en y = 144
        g.run(1)
        if read("o_state") == 3:
            break
    check(read("o_y") == 144, f"sin nadie debajo se cierra en {read('o_y')}")
    stage(g, states, LEVEL, PEN)
    read = foe(g, "Y", 24, y=100, o_state=4)
    g.run(40)
    check(read("o_type") == 0, "no se pierde por el foso")

    for dx, sign in ((14, 1), (-24, -1)):             # a cada lado, dentro del torbellino y sin tocarla
        stage(g, states, LEVEL)
        use(g, WIND)
        read = foe(g, "Y", dx, y=144, o_state=5, o_timer=200)
        special(g)
        n = 0
        while read("o_state") != 7 and n < 60:
            g.run(1)
            n += 1
        check(read("o_state") == 7, "el torbellino no se lo lleva")
        x, y = left(read), read("o_y")
        g.run(10)
        check((left(read) - x, read("o_y") - y) == (30 * sign, -30), f"se va {left(read) - x}, {read('o_y') - y}")
        g.shot("w5-paraguas-volando")
        booms = 0
        for _ in range(60):
            g.run(1)
            booms += FX_BOOM in fx(g)
        check(read("o_type") == 0 and not booms, "no se pierde en el cielo sin estallar")
    pose = dict(y=144, o_state=5, o_timer=200)
    dies(g, states, LEVEL, "Y", 16, 2, **pose)
    elements(g, states, LEVEL, "Y", 16, **pose)


def test_owl(g, states):
    """El búho se vuelve cada segundo; si ve a Aria a menos de 112 px, cae un rayo donde la vio."""
    e = g.e
    stage(g, states, LEVEL)
    read, turns = foe(g, "Z", 130), []
    for n in range(1, 181):
        was = read("o_dir")
        g.run(1)
        if read("o_dir") != was:
            turns.append(n)
    check(turns == [60, 120, 180] and read("o_state") == 0, f"se vuelve en {turns}")
    for dx, looks, want in ((110, 1, 0), (109, 1, 1), (-115, 0, 0), (-114, 0, 1), (100, 0, 0), (-100, 1, 0)):
        stage(g, states, LEVEL)
        read = foe(g, "Z", dx, o_dir=looks)
        g.run(1)
        check(read("o_state") == want, f"a {dx} px y mirando a {looks} está en el estado {read('o_state')}")

    stage(g, states, LEVEL)
    read, px = foe(g, "Z", 100), e["px", 2]
    g.run(1)
    check(rays(g) and rays(g)[0][:3] == (px - 3, 24, 176), f"el rayo sale en {rays(g)}, con Aria en {px}")
    n = during(g, read, 1)
    check(n == 42 and lost(g) == 3, f"llama {n} cuadros y el rayo quita {lost(g)}")
    n = 0
    while read("o_state") == 0 and n < 200:
        pinned(g, 1, px=px)
        n += 1
    check(n == 120, f"vuelve a llamar a los {n} cuadros")       # descansa 60 y para entonces ya está mirando al otro lado
    stage(g, states, LEVEL)
    read = foe(g, "Z", 100, o_aux=30)
    n = during(g, read, 0)
    check(n == 31, f"descansa {n - 1} cuadros")
    stage(g, states, LEVEL)
    foe(g, "Z", 100)
    g.run(1)
    e["px", 2] += 20
    g.run(60)
    check(lost(g) == 0, f"apartándose le quita {lost(g)}")
    for fields, frames, names in ((dict(o_timer=50), 3, {"Z0"}), (dict(o_timer=53), 6, {"Z2"}), (dict(o_state=1, o_timer=40), 5, {"Z1"})):
        stage(g, states, LEVEL)
        foe(g, "Z", 90, o_dir=0, **fields)                # de espaldas: no la ve
        got = watch(g, ("Z0", "Z1", "Z2"), frames)
        check(got == names, f"con {fields} se ve {got}")
        g.shot("w5-buho-" + min(names))
    stage(g, states, LEVEL)
    foe(g, "Z", 2, o_aux=200)
    g.run(2)
    check(lost(g) == 2, f"al tocarlo quita {lost(g)}")
    dies(g, states, LEVEL, "Z", 8, 3)
    elements(g, states, LEVEL, "Z", 8)


def test_wagon(g, states):
    """La vagoneta va y viene por su cable a 1 px por cuadro, espera 45 en cada punta y lleva a Aria encima."""
    e = g.e
    stage(g, states, LEVEL)
    lay(g, "cable", [(c, 8) for c in range(12, 21)])
    start = (STAGE + 12) * 16
    read, stops = put_enemy(g, kind("M"), start, 128, hp=0, direction=0), []
    x = still = 0
    for _ in range(330):
        g.run(1)
        if left(read) == x:
            still += 1
        elif still:
            stops.append((x - start, still))
            still = 0
        x = left(read)
    check(stops == [(112, 46), (0, 46)], f"para en {stops}")
    stage(g, states, LEVEL)
    lay(g, "cable", [(c, 8) for c in range(12, 21)])
    read = put_enemy(g, kind("M"), start, 128, hp=0, direction=0)
    e["px", 2], e["py", 2] = start + 11, 100
    g.run(2)
    x, px, py = left(read), e["px", 2], e["py", 2]
    g.run(30)
    g.shot("w5-vagoneta")
    check((left(read) - x, e["px", 2] - px, e["py", 2]) == (30, 30, py), f"ella anda {left(read) - x} y Aria {e['px', 2] - px}")


def test_rods(g, states):
    """En cada pararrayos cae un rayo cada 90 cuadros: chispea 30, dura 12 y quita 3; con WIND, 2."""
    e = g.e
    at = (STAGE + 18) * 16

    def rods(*columns):
        stage(g, states, LEVEL)
        lay(g, "rod_top", [(c, 9) for c in columns])
        lay(g, "rod", [(c, 10) for c in columns])

    rods(18)
    log = []
    for n in range(200):
        g.run(1)
        log.append((rays(g)[0] if rays(g) else None, bool(oam(g, "glint0")), bool(oam(g, "ray0"))))
        if log[-1][0] and log[-1][0][3] == 6:
            g.shot("w5-rayo")
    new = [n for n in range(1, 200) if log[n][0] and not log[n - 1][0]]
    check(len(new) == 2 and new[1] - new[0] == 90, f"cae en {new}")
    first = log[new[0]:new[0] + 60]
    check(first[0][0][:3] == (at, 24, 176), f"cae en {first[0][0]}")
    falls = [n for n, (_, _, ray) in enumerate(first) if ray]
    check(len(falls) == 12 and 30 <= falls[0] <= 31, f"se ve caer en {falls}")
    check(any(glint for _, glint, _ in first[:falls[0]]) and not any(glint for _, glint, _ in first[falls[0]:]), "no chispea antes de caer")

    for dx, voice, want in ((3, CRIMSON, 3), (3, WIND, 2), (15, CRIMSON, 3), (16, CRIMSON, 0), (-9, CRIMSON, 3), (-10, CRIMSON, 0)):
        rods(18)
        use(g, voice)
        early, seen = 0, False
        for _ in range(150):
            e["px", 2] = at + dx
            g.run(1)
            now = rays(g)
            if seen and not now:
                break
            seen |= bool(now)
            if now and now[0][3] > 13:
                early = max(early, lost(g))
        check((early, lost(g)) == (0, want), f"a {dx} px con {VOICES[voice]} quita {early} avisando y {lost(g)} en total")
    rods(10, 12, 18, 21, 22)
    most = 0
    for _ in range(200):
        g.run(1)
        most = max(most, len(rays(g)))
    check(most == 4, f"hay {most} rayos a la vez")


def test_drawings(g, states):
    """A qué ritmo cambia cada dibujo, hacia dónde mira el búho y el rayo pintado entero, del cielo al suelo."""
    e = g.e
    cable = [(c, 2) for c in range(12, 24)]
    for letter, names, want, fields in (("N", ("N0", "N1"), 4, dict(y=32, o_timer=200)), ("O", ("O0", "O1"), 6, dict(y=84, o_state=1, o_timer=42)),
                                        ("Q", ("Q2", "Q3"), 6, dict(o_aux=1, o_state=2)), ("X", ("X0", "X1"), 6, {}), ("Y", ("Y0", "Y1"), 6, dict(y=100, o_state=7))):
        stage(g, states, LEVEL)
        lay(g, "cable", cable)
        foe(g, letter, 60, **fields)
        n = beats(g, names, 65 if letter == "N" else 25)
        check(n == want, f"{letter} cambia de dibujo {n} veces")
    stage(g, states, LEVEL)
    foe(g, "Y", 90, y=100, o_state=6)
    check(watch(g, ("Y0", "Y1"), 10) == {"Y0"}, "vuelve a subir con el paraguas cerrado")
    stage(g, states, LEVEL)
    foe(g, "Z", 120)
    sides = []
    for _ in range(2):
        g.run(10)
        sides.append(oam(g, "Z0")[0][2] & 0x40)
        g.run(50)
    check(sides == [0, 0x40], f"mira hacia {sides}")
    stage(g, states, LEVEL)
    lay(g, "rod_top", [(18, 9)])
    while not rays(g) or rays(g)[0][3] != 6:
        g.run(1)
    check(rays(g)[0][1:3] == (24, 176) and len(oam(g, "ray0")) == 9, f"el rayo {rays(g)} se pinta con {len(oam(g, 'ray0'))} trozos")


def test_edges(g, states):
    """La caja del arco al píxel, lo que dura cada estado seguido, el rayo bajo techo y el paso de una página de 256 a otra."""
    e = g.e
    for looks in (0, 1):
        got = []
        for dx, y in ((-6, 100), (-5, 100), (11, 100), (12, 100), (3, 83), (3, 84)):
            stage(g, states, LEVEL)
            read = foe(g, "Q", 64, o_aux=1, o_state=2, o_dir=looks)
            for _ in range(2):
                e["px", 2], e["py", 2] = left(read) + dx, y
                g.run(1)
            got.append(lost(g))
        check(got == [0, 3, 3, 0, 0, 3], f"mirando a {looks}, en los bordes del arco quita {got}")
    stage(g, states, LEVEL)
    read, runs = foe(g, "Q", 64, o_aux=1), []
    for _ in range(330):
        g.run(1)
        if not runs or runs[-1][0] != read("o_state"):
            runs.append([read("o_state"), 0])
        runs[-1][1] += 1
    check(runs[1:4] == [[1, 20], [2, 60], [0, 70]], f"la barrera pasa por {runs}")

    stage(g, states, LEVEL)
    lay(g, "cable", [(c, 2) for c in range(12, 20)])
    read = foe(g, "N", 30, y=32, o_state=1, o_timer=1)
    g.run(1)
    check(flying(g) == [(left(read) + 4, 56)], f"la llave sale de {flying(g)}")
    stage(g, states, LEVEL, rows_with({(c, 8): "#" for c in range(12, 19)}))
    e["py", 2] = 148                                  # stage la deja encima del techo
    foe(g, "Z", 90)
    g.run(2)
    check(rays(g)[0][1:3] == (144, 176), f"bajo techo, el rayo va de {rays(g)[0][1]} a {rays(g)[0][2]}")

    for px, dx, want in ((1020, 20, 1009), (1060, -50, 1049)):
        stage(g, states, LEVEL)
        travel(g, px)
        read = foe(g, "O", dx, y=84, o_timer=200)
        pinned(g, 60, px=px)
        check(left(read) == want, f"el nubarrón acaba en {left(read)}, no en {want}")
    stage(g, states, LEVEL, rows_with({(c, r): "#" for c in (23, 24, 25) for r in (6, 7)}))
    travel(g, 1024)
    read, path = put_enemy(g, kind("X"), (STAGE + 23) * 16, 82, hp=2), set()
    for _ in range(230):
        pinned(g, 1, px=1024)
        path.add((left(read) - (STAGE + 23) * 16, read("o_y") - 96))
    check(len(path) == 224 and {x for x, _ in path} == set(range(-16, 49)), f"la chispa se pierde al pasar de página: {len(path)} sitios")
    stage(g, states, LEVEL)
    travel(g, 1024)
    lay(g, "cable", [(c, 8) for c in range(22, 28)])
    read, path = put_enemy(g, kind("M"), (STAGE + 22) * 16, 128, hp=0, direction=0), []
    for _ in range(260):
        pinned(g, 1, px=1024)
        path.append(left(read) - (STAGE + 22) * 16)
    check((min(path), max(path)) == (0, 64), f"la vagoneta va de {min(path)} a {max(path)}")
    for px, dx in ((HOME, -40), (1060, -30)):
        stage(g, states, LEVEL)
        travel(g, px)
        read = foe(g, "Y", dx, y=100, o_state=7, o_dir=1)
        x = left(read)
        pinned(g, 12, px=px)
        path.append(x - left(read))
    check(0 < path[-1] == path[-2], f"el paraguas se va {path[-2:]}")
