"""Los enemigos del nivel 3."""
from game import *  # noqa: F401,F403

LEVEL = 3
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
    data = g.rom("world3.ms_" + name, 64)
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


def fx(g):
    return [g.e[g.e.symbols["f_type"] + i] for i in range(6)]


def shoot(g, read, dy, kind_=1):
    put_shot(g.e, 0, kind_, left(read) - 10, read("o_y") + dy)
    g.run(12)


def elements(g, states, letter, dy, y=None, **fields):
    """De 6 de vida: CRIMSON quita 1, FIRE el doble y ICE, su elemento, nada."""
    for voice, rest in ((CRIMSON, 5), (FIRE, 4), (ICE, 6)):
        stage(g, states, LEVEL)
        read = foe(g, letter, 90, y=y, o_hp=6, **fields)
        use(g, voice)
        shoot(g, read, dy)
        check(read("o_hp") == rest, f"{letter} con {VOICES[voice]} le quedan {read('o_hp')} de 6")


def dies(g, states, letter, dy, n, y=None, **fields):
    stage(g, states, LEVEL)
    read = foe(g, letter, 90, y=y, **fields)
    got = hits_to_kill(g, read, letter, dy)
    check(got == n, f"{letter} aguanta {got} disparos")


def pen(g, states, letter, slot_y, frames, lo, hi, **fields):
    """Va entre el foso y el muro sin caerse ni atravesarlo: devuelve por dónde anda, desde la columna 18."""
    e = g.e
    stage(g, states, LEVEL, PEN)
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


def test_frost_walker(g, states):
    """El andante helado anda medio píxel por cuadro, da la vuelta en muros y fosos, quita 3 y aguanta 3."""
    stage(g, states, LEVEL)
    read = foe(g, "W", 80)
    x = left(read)
    g.run(64)
    check(x - left(read) == 32, f"anda {x - left(read)} px en 64 cuadros")
    g.shot("w3-andante")
    check(watch(g, ("W0", "W1"), 40) == {"W0", "W1"}, "no mueve las patas")

    _, seen = pen(g, states, "W", 160, 500, (-4, 0), (32, 36))
    check(len({d for _, d in seen}) == 2, "no se vuelve")

    stage(g, states, LEVEL)
    read = foe(g, "W", 30)
    g.run(90)
    check(lost(g) == 3, f"quita {lost(g)}")

    stage(g, states, LEVEL)
    read = foe(g, "W", 30)
    g.run(20)
    g.run(20, "RIGHT", "A")
    g.run(30, "RIGHT")
    check(lost(g) == 0 and g.e["px", 2] > left(read) + 16, "no se salta")
    dies(g, states, "W", 8, 3)
    elements(g, states, "W", 8)


def test_frost_guard(g, states):
    """El guardián helado avanza 0,375 px por cuadro con escudo y 0,75 sin él, tarda 30 en girarse, quita 3 y aguanta 3."""
    e = g.e
    for state, step in ((0, 24), (1, 48)):
        stage(g, states, LEVEL)
        read = foe(g, "E", 100, o_state=state)
        g.run(8)
        x = left(read)
        g.run(64)
        check(x - left(read) == step, f"estado {state}: anda {x - left(read)} px en 64 cuadros")
        g.shot(f"w3-guardian{state}")
        names = {f"E{2 * state}", f"E{2 * state + 1}"}
        check(watch(g, names, 40) == names, f"estado {state}: no mueve las piernas")
        check(drawn(g, "world3.ms_E0") == (state == 0), f"estado {state}: el escudo no se ve como toca")

    stage(g, states, LEVEL)
    read = foe(g, "E", 90)
    e["px", 2] = left(read) + 70                  # se le pone detrás
    x, n = left(read), 0
    while read("o_dir") == 1 and n < 60:
        g.run(1)
        n += 1
    check(28 <= n <= 31 and left(read) == x, f"tarda {n} cuadros en girarse y anda {x - left(read)}")
    g.run(64)
    check(20 <= left(read) - x <= 24, f"tras girarse anda {left(read) - x}")

    for state in (0, 1):                          # va hacia ella y se para ante el foso y ante el muro
        stage(g, states, LEVEL, PEN)
        e["px", 2] = (STAGE + 13) * 16
        read = put_enemy(g, kind("E"), (STAGE + 19) * 16, 144, hp=3, o_state=state)
        for at, turn, lo, hi in ((13, 1, -4, 0), (25, 0, 23, 28)):
            e["px", 2] = (STAGE + at) * 16
            for _ in range(300):
                e["invuln"] = 60
                g.run(1)
            x = left(read) - (STAGE + 18) * 16
            check(read("o_type") == kind("E") and read("o_dir") == turn and lo <= x <= hi, f"estado {state}: se queda en {x}")

    wall = rows_with({(13, r): "#" for r in (9, 10)})    # al girarse no anda hasta haber mirado: hay un muro a su espalda
    for wait in (0, 2):
        stage(g, states, LEVEL, wall)
        g.run(wait)
        at = HERE + 3                     # la sonda de la derecha cae en el muro
        read = put_enemy(g, kind("E"), (STAGE + 13) * 16 - 21, 144, hp=3, direction=1, o_state=1)
        e["px", 2], e["invuln"] = at, 255
        for _ in range(100):
            e["invuln"] = 60
            g.run(1)
        check(read("o_dir") == 0 and left(read) == (STAGE + 13) * 16 - 21, f"se mete en el muro: {left(read) - (STAGE + 13) * 16}")

    stage(g, states, LEVEL)
    foe(g, "E", 25)
    g.run(60)
    check(lost(g) == 3, f"quita {lost(g)}")

    stage(g, states, LEVEL)
    read = foe(g, "E", 40)
    g.run(90, "LEFT")
    check(lost(g) == 0, "andando no se le deja atrás")

    dies(g, states, "E", 14, 3, o_state=1)
    elements(g, states, "E", 14, o_state=1)


def test_frost_shield(g, states):
    """El escudo lo rompe un toque de FIRE o un cargado de cualquier voz; lo demás rebota si llega de frente."""
    e = g.e
    for voice in (CRIMSON, ICE, WIND, THUNDER, WATER):
        stage(g, states, LEVEL)
        read = foe(g, "E", 90)
        use(g, voice)
        shoot(g, read, 14)
        check(read("o_state") == 0 and read("o_hp") == 3, f"el toque de {VOICES[voice]} le hace algo de frente")

    for voice, shot in ((FIRE, 1), (FIRE, 2), (CRIMSON, 3), (FIRE, 3)):
        stage(g, states, LEVEL)
        read = foe(g, "E", 90)
        use(g, voice)
        shoot(g, read, 14, shot)
        check(read("o_state") == 1 and read("o_hp") == 3, f"{VOICES[voice]}, disparo {shot}: estado {read('o_state')}, vida {read('o_hp')}")

    stage(g, states, LEVEL)
    read = foe(g, "E", 90)
    use(g, FIRE)
    put_shot(e, 0, 1, left(read) - 10, read("o_y") + 14)
    for _ in range(12):
        g.run(1)
        if read("o_state"):
            break
    check(read("o_flash") and FX_BOOM in fx(g), "el escudo se rompe sin estallido o sin destello")

    for voice in range(6):                        # los especiales de verdad, mirándolo y de espaldas
        for facing in (0, 1) if voice == THUNDER else (0,):
            stage(g, states, LEVEL)
            read = foe(g, "E", 40)
            use(g, voice)
            e["facing"] = facing
            special(g, 60)
            check(read("o_state") == 1, f"el especial de {VOICES[voice]} no lo rompe (facing {facing})")
            g.shot("w3-guardian-roto")

    for voice, state, hp in ((CRIMSON, 0, 2), (FIRE, 1, 3)):     # por la espalda
        stage(g, states, LEVEL)
        read = foe(g, "E", 90, o_dir=0)
        use(g, voice)
        shoot(g, read, 14)
        check(read("o_state") == state and read("o_hp") == hp, f"por la espalda, {VOICES[voice]}: estado {read('o_state')}, vida {read('o_hp')}")

    for state in (0, 1):
        stage(g, states, LEVEL)
        read = foe(g, "E", 70, o_state=state)
        g.run(150 if state else 30)
        check(read("o_state") == state, "cambia de estado solo")


def test_icicle(g, states):
    """El carámbano tiembla 20 cuadros a 32 px, cae, quita 3 y se rompe en el suelo. Derrapando o apartándose no da."""
    e = g.e
    stage(g, states, LEVEL)
    for dx, y in ((31, 112), (-36, 112), (20, 151)):   # a 33 px por cada lado, y con Aria por encima
        read = foe(g, "N", dx, y=y)
        g.run(30)
        check(read("o_state") == 0 and read("o_y") == y, f"se suelta a {dx}, {y}")

    for dx in (30, -35):
        stage(g, states, LEVEL)
        read = foe(g, "N", dx, y=112)
        n = during(g, read, 1)
        check(n == 20, f"avisa {n} cuadros")

    stage(g, states, LEVEL)
    read = foe(g, "N", -3, y=112)
    during(g, read, 1)
    g.shot("w3-carambano-cae")
    stage(g, states, LEVEL)
    foe(g, "N", -3, y=112)
    g.run(3)
    xs = set()
    for _ in range(12):
        g.run(1)
        xs.add(min((x for x, _, _ in oam(g, "N0")), default=0))
    check(len(xs) == 2, f"no tiembla: {xs}")
    stage(g, states, LEVEL)
    read = foe(g, "N", -3, y=112)
    during(g, read, 1)
    low, n = 0, 0
    while read("o_type") and n < 60:
        low = read("o_y")
        g.run(1)
        n += 1
    check(12 <= n <= 22 and 152 <= low <= 160, f"tarda {n} cuadros en romperse, a y={low}")
    check(lost(g) == 3, f"a quien se queda debajo le quita {lost(g)}")
    check(FX_SPARK in fx(g), "no salta en pedazos")
    g.run(120)
    check(read("o_type") == 0, "vuelve estando en pantalla")

    stage(g, states, LEVEL)
    e[e.symbols["spawn_col"]] = e["cam_col"] + 8   # un hueco de la lista que está a la vista
    read = foe(g, "N", -3, y=112, o_spawn=0)
    g.run(60)
    check(read("o_type") == 0 and e[e.symbols["spawn_state"]] == 2, "no queda como eliminado")

    stage(g, states, LEVEL, rows_with({(c, r): "." for c in (16, 17) for r in (11, 12)}))
    read, seen = foe(g, "N", 20, y=112), set()
    for _ in range(90):
        g.run(1)
        seen |= set(fx(g))
    check(read("o_type") == 0 and FX_SPARK not in seen, "en el foso se rompe contra algo")

    stage(g, states, LEVEL)
    read = foe(g, "N", -3, y=112)
    during(g, read, 1)
    g.run(60, "LEFT")
    check(lost(g) == 0, "no se esquiva apartándose")

    stage(g, states, LEVEL)
    read, x = foe(g, "N", 30, y=112), e["px", 2]
    g.run(1)
    g.run(2, "DOWN", "RIGHT")
    g.run(40, "DOWN", "A", "RIGHT")
    check(lost(g) == 0 and e["px", 2] > x + 45, f"derrapando pierde {lost(g)} y llega a {e['px', 2] - x}")

    stage(g, states, LEVEL)
    read = foe(g, "N", 90, y=112)
    g.run(2)
    g.shot("w3-carambano")
    dies(g, states, "N", 8, 1, y=150)
    elements(g, states, "N", 8, y=150)


def test_singer(g, states):
    """El cantor toma aire 30 cuadros cada 2 segundos y sopla una nube de 48 px que se pasa agachada."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "O", 40)
    g.run(2)
    g.shot("w3-cantor")
    n = during(g, read, 1)
    check(n == 30, f"toma aire {n} cuadros")
    puffs = flying(g)
    check(sorted(b[0] - left(read) for b in puffs) == [-48, -20] and {b[1] for b in puffs} == {150}, f"la nube: {puffs}")
    n = 0
    while flying(g) and n < 90:
        g.run(1)
        n += 1
    check(29 <= n <= 31, f"la nube dura {n}")
    check(lost(g) == 2, f"de pie le quita {lost(g)}")
    while read("o_state") != 1:
        g.run(1)
        n += 1
    g.run(3)
    n += 3
    g.shot("w3-cantor-aire")
    check(drawn(g, "world3.ms_O1"), "no se le ve tomar aire")
    while read("o_state") != 2:
        g.run(1)
        n += 1
    check(n == 120 - 0, f"sopla cada {n} cuadros")
    g.run(2)
    g.shot("w3-cantor-sopla")
    check(drawn(g, "world3.ms_O2"), "no se le ve soplar")
    check(watch(g, ("breath0", "breath1"), 20) == {"breath0", "breath1"}, "la nube no se mueve")

    for dx in (40, -40):                          # el dibujo, a 2 px de cada punta de la nube
        stage(g, states, LEVEL)
        read = foe(g, "O", dx)
        during(g, read, 1)
        g.run(2)
        xs = [x for n in ("breath0", "breath1") for x, _, _ in oam(g, n)]
        start = left(read) - e["cam_x", 2] + (-48 if dx > 0 else 16)
        check(xs and (min(xs) - start, start + 48 - max(xs) - 8) == (2, 2), f"a {dx} el dibujo no está centrado: {sorted(xs)}, {start}")

    stage(g, states, LEVEL)
    read = foe(g, "O", 40)
    use(g, FIRE)
    g.run(130)
    check(lost(g) == 1, f"con FIRE, que vence al hielo, la nube quita {lost(g)}")

    for dx, buttons, want in ((40, ("DOWN",), 0), (57, (), 2), (58, (), 0), (-63, (), 2), (-64, (), 0), (-40, ("DOWN",), 0)):
        stage(g, states, LEVEL)
        read = foe(g, "O", dx)
        g.run(130, *buttons)
        check(lost(g) == want, f"a {dx} con {buttons} pierde {lost(g)}")

    stage(g, states, LEVEL)
    read, x = foe(g, "O", 40), e["px", 2]
    during(g, read, 0)                            # ya está tomando aire
    e["px", 2] = x + 80                           # se le cambia de lado: se vuelve
    g.run(2)
    check(read("o_dir") == 0, "no se vuelve hacia ella")
    during(g, read, 1)
    e["px", 2] = x
    g.run(2)
    check(read("o_dir") == 0, "se vuelve mientras sopla")

    dies(g, states, "O", 16, 4)
    elements(g, states, "O", 16)


def test_ice_hand(g, states):
    """La mano cruje 30 cuadros bajo los pies de Aria y sale; escondida ni da ni recibe."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "Q", 47)                        # a 49 px
    g.run(60)
    check(read("o_state") == 1, "cruje de lejos")

    stage(g, states, LEVEL)
    read, x = foe(g, "Q", 46), e["px", 2]          # a 48 px: el borde
    g.run(2)
    check(read("o_state") == 2, "no cruje a 48 px")

    stage(g, states, LEVEL)
    read, x = foe(g, "Q", 30), e["px", 2]
    home = left(read)
    g.run(2)
    check(read("o_state") == 2 and left(read) == x - 3, f"cruje en {left(read) - x}")
    g.run(6)
    g.shot("w3-mano-cruje")
    check(drawn(g, "world3.ms_Q2"), "no se ve el aviso en el suelo")
    looks = set()
    for _ in range(12):
        g.run(1)
        looks.add(tuple(sorted(oam(g, "Q2"))))
    check(len(looks) == 2, f"la grieta no se mueve: {len(looks)}")
    n = 18 + during(g, read, 2)
    check(n == 30, f"avisa {n} cuadros")
    g.run(3)
    g.shot("w3-mano-asoma")
    check(drawn(g, "world3.ms_Q1"), "no asoma poco a poco")
    g.run(9)
    g.shot("w3-mano")
    check(drawn(g, "world3.ms_Q0"), "no sale entera")
    check(lost(g) == 2, f"a quien se queda le quita {lost(g)}")
    n = 12 + during(g, read, 3)
    check(44 <= n <= 46, f"fuera {n} cuadros")
    g.run(1)
    check(left(read) == home, "no vuelve a su sitio")
    e["px", 2], e["py", 2] = x, 148               # el golpe la había empujado
    n = 1 + during(g, read, 1)
    check(n == 31 and read("o_state") == 2, f"descansa {n} cuadros")

    stage(g, states, LEVEL)
    read, x = foe(g, "Q", 20), e["px", 2]
    g.run(5)
    g.run(60, "LEFT")
    check(read("o_state") == 3 and left(read) == x - 3, "la grieta se mueve")
    check(lost(g) == 0, "no se esquiva apartándose")

    stage(g, states, LEVEL)                       # escondida, aunque Aria esté encima
    read = foe(g, "Q", -3, o_state=1, o_timer=200)
    g.run(20)
    check(lost(g) == 0, "escondida hace daño")
    for state in (1, 2):
        stage(g, states, LEVEL)
        read = foe(g, "Q", 90, o_state=state, o_timer=200)
        put_shot(e, 0, 1, left(read) - 10, 164)
        g.run(4)
        check(read("o_hp") == 2 and e["s_type"], f"en el estado {state} le dan")

    stage(g, states, LEVEL)
    g.run(8, "A")
    read = foe(g, "Q", 10, y=160)
    g.run(20, "A")
    check(read("o_state") == 1, "en el aire la dispara")

    step = rows_with({(c, 10): "#" for c in range(13, 18)})
    stage(g, states, LEVEL, step)
    e["py", 2] = 132
    read = foe(g, "Q", 10, y=160)
    g.run(20)
    check(e["py", 2] == 132 and read("o_state") == 1, "sale a otra altura")

    pit = rows_with({(c, r): "." for c in (16, 17) for r in (11, 12)})
    wall = rows_with({(16, r): "#" for r in (9, 10)})
    behind = rows_with({(14, r): "#" for r in (9, 10)})
    ledge = rows_with({(c, 11): "=" for c in range(32)})
    for name, rows, at, want in (("plataforma", ledge, 0, None), ("foso", pit, 5, -1), ("muro", wall, 6, 0), ("muro detrás", behind, 0, 0), ("medio foso", pit, 8, None)):
        stage(g, states, LEVEL, rows)
        e["px", 2] = HERE + at
        g.run(1)
        read = foe(g, "Q", -20, y=160)
        g.run(4)
        if want is None:
            check(read("o_state") == 1 and left(read) == e["px", 2] - 20, f"{name}: sale sin suelo")
        else:
            check(read("o_state") == 2 and left(read) == HERE + want, f"{name}: sale en {left(read) - HERE}, estado {read('o_state')}")

    dies(g, states, "Q", 8, 2, o_state=3, o_timer=200)
    elements(g, states, "Q", 8, o_state=3, o_timer=200)


def test_shroud(g, states):
    """El sudario avanza 0,75 px en x y en y, a través de todo, solo si Aria le da la espalda. A menos de 48 px no despierta."""
    e = g.e
    for dx, facing in ((90, 1), (-90, 0)):
        stage(g, states, LEVEL, rows_with({(c, r): "#" for c in (18, 19, 12, 11) for r in range(5, 11)}))
        e["facing"] = facing ^ 1
        read = foe(g, "X", dx, y=101)
        x = left(read)
        g.run(64)
        check(left(read) == x and read("o_y") == 101, "se mueve mientras lo mira")
        g.shot(f"w3-sudario-tapado{facing}")
        check(drawn(g, "world3.ms_X2"), "no se tapa la cara")
        e["facing"] = facing
        g.run(64)
        check(abs(x - left(read)) == 48 and read("o_y") == 149, f"anda {x - left(read)} y {read('o_y') - 101} en 64 cuadros")
        g.shot(f"w3-sudario{facing}")
        check(not drawn(g, "world3.ms_X2"), "no se destapa")
        check(watch(g, ("X0", "X1"), 40) == {"X0", "X1"}, "no flota")

    stage(g, states, LEVEL)
    read = foe(g, "X", -130)                      # empieza a la izquierda del píxel 768 y lo cruza
    x = left(read)
    g.run(64)
    check(x < 768 < left(read) == x + 48, f"no cruza los 256 px: de {x} a {left(read)}")

    stage(g, states, LEVEL)
    e["facing"] = 1
    read = foe(g, "X", 90, y=40)
    for _ in range(10):
        e["py", 2], e["pvy", 2] = 0xFFEC, 0       # ella, por encima de la pantalla
        g.run(1)
    check(read("o_y") < 40, f"baja a buscarla a {read('o_y')}")

    stage(g, states, LEVEL)
    e["facing"] = 1
    read = foe(g, "X", 90, y=190)
    g.run(32)
    check(read("o_y") == 166, f"no sube: {read('o_y')}")
    g.run(40)
    check(read("o_y") == 149, f"no se queda a su altura: {read('o_y')}")

    stage(g, states, LEVEL)
    e["facing"] = 1
    read = foe(g, "X", 45)                        # a 47 px
    x = left(read)
    g.run(30)
    check(left(read) == x and lost(g) == 0, "despierta encima de ella")
    e["px", 2] -= 1
    g.run(120)
    check(lost(g) == 2, f"no llega o quita {lost(g)}")

    stage(g, states, LEVEL)
    e["facing"] = 1
    read = foe(g, "X", 46)
    x = left(read)
    g.run(8)
    check(x - left(read) == 6, "no despierta a 48 px")

    stage(g, states, LEVEL)
    read = foe(g, "X", 90)
    shoot(g, read, 12)
    check(read("o_hp") == 1, "tapado no recibe golpes")
    dies(g, states, "X", 12, 2)
    elements(g, states, "X", 12)
