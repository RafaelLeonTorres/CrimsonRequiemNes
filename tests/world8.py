"""El reloj de la música, los enemigos del nivel 8 y sus plataformas."""
from foes import *  # noqa: F401,F403

LEVEL = 8
HOME = HERE + 3                                   # donde stage deja a Aria
WHEEL_HEIGHT = 8                                  # a media rueda


def at(g, name):
    return g.e[name]


def clock(g, bar, frame):
    """Pone el reloj en ese cuadro: el que sigue es el siguiente."""
    e = g.e
    e["mus_bar"], e["mus_frame"], e["mus_beat"], e["mus_tick"] = bar, frame, frame // 6, 6 - frame % 6


def now(g):
    e = g.e
    return e["mus_bar"], e["mus_frame"]


def still(g, n, **where):
    """n cuadros sin que Aria reciba daño."""
    for _ in range(n):
        g.e["invuln"] = 60
        for name, value in where.items():
            g.e[name, 2] = value
        g.run(1)


def position(g):
    """Cuadros desde que empezó la canción, según el reloj; de paso, que cuadre con el secuenciador."""
    e, t = g.e, g.e["mus_tempo"]
    check(e["mus_frame"] == e["mus_beat"] * t + t - e["mus_tick"],
          f"el cuadro {e['mus_frame']} no es el del paso {e['mus_beat']} con {e['mus_tick']} por delante")
    return e["mus_bar"] * 16 * t + e["mus_frame"]


def test_clock(g, states):
    """Tras 60 segundos, saltando y disparando, sigue clavado al primer tick de cada compás; el menú lo para."""
    g.e.load(start_level(g, states, LEVEL))
    e = g.e
    check(e["mus_tempo"] == 6, f"tempo {e['mus_tempo']}")
    begin, sounds = position(g), set()
    for n in range(3600):
        e["invuln"], e["hp"] = 60, e["max_hp"]
        g.run(1, *(["B"] if n % 20 < 3 else []), *(["A"] if n % 70 < 12 else []))
        sounds.add((e["sfx_on"], e[e.symbols["sfx_on"] + 1]))
        got = position(g)
        check(got == begin + n + 1, f"a los {n + 1} cuadros va por {got - begin}")
        check((e["mus_frame"] == 0) == (e["mus_beat"] == 0 and e["mus_tick"] == 6), "el compás no empieza en su primer tick")
    check(len(sounds) > 1, "no ha sonado ningún efecto")
    check(e["mus_bar"] == (begin + 3600) // 96, f"compás {e['mus_bar']}")
    g.run(2, "START")
    g.run(30)
    check(e["state"] == MENU, "no se abre el menú")
    stopped = now(g)
    g.run(200)
    check(now(g) == stopped, "el menú no para el reloj")
    g.run(2, "START")
    g.run(30)
    check(e["state"] == PLAY and now(g) != stopped, "no vuelve a andar")
    e["mus_tempo"] = 5                                  # lo que hace el jefe al enfurecerse
    clock_at = e["mus_bar"]
    lengths, last, n = [], None, 0
    while len(lengths) < 3:
        still(g, 1)
        n += 1
        if e["mus_bar"] != clock_at:
            lengths.append(n)
            clock_at, n = e["mus_bar"], 0
        check(n < 200, "el compás no acaba")
    check(lengths[1:] == [80, 80], f"con tempo 5 el compás dura {lengths}")


# ------------------------------------------------------------------ N

def test_wheel(g, states):
    stage(g, states, LEVEL)
    read = foe(g, "N", 90)
    x = left(read)
    still(g, 40)
    check(x - left(read) == 60 and read("o_y") == 160, f"en 40 cuadros rueda {x - left(read)} a y={read('o_y')}")
    check(watch(g, ("N0", "N1"), 40) == {"N0", "N1"}, "no gira")
    dies(g, states, LEVEL, "N", WHEEL_HEIGHT, 3)
    elements(g, states, LEVEL, "N", WHEEL_HEIGHT)
    stage(g, states, LEVEL)
    foe(g, "N", 20)
    g.run(20)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")


def test_wheel_walls(g, states):
    """Salta un escalón de un bloque, rebota en una pared de dos y no se tira a un foso hondo."""
    rows = rows_with({(20, 10): "#", (21, 10): "#", (22, 10): "#"})
    stage(g, states, LEVEL, rows)
    read = foe(g, "N", -40)                           # a su izquierda, mirando a la derecha
    top, xs = 160, []
    for _ in range(100):
        still(g, 1)
        top = min(top, read("o_y"))
        xs.append(left(read))
    check(read("o_dir") == 0 and top < 146 and left(read) > (STAGE + 20) * 16, f"no sube el escalón: y={top}, x={left(read)}")
    rows = rows_with({(20, 10): "#", (20, 9): "#", (10, 10): "#", (10, 9): "#"})
    stage(g, states, LEVEL, rows)
    read = foe(g, "N", -40)
    xs, dirs = [], set()
    for _ in range(260):
        still(g, 1)
        xs.append(left(read))
        dirs.add(read("o_dir"))
    check(dirs == {0, 1}, "no rebota")
    check(min(xs) >= (STAGE + 11) * 16 - 2 and max(xs) <= (STAGE + 20) * 16 - 14, f"atraviesa: de {min(xs)} a {max(xs)}")
    pen(g, states, LEVEL, "N", 160, 300, (-6, 6), (28, 40))
    # un solo bloque más abajo sí se deja caer
    base = ["." * 32] * 11 + ["#" * 16 + "." * 16] + ["#" * 32]
    stage(g, states, LEVEL, base)
    read = foe(g, "N", -40)
    still(g, 80)
    check(read("o_y") == 176 and left(read) > HERE, f"no baja el escalón: y={read('o_y')}")


# ------------------------------------------------------------------ O

def soldier(g, states, column_odd, dx=60):
    """Un soldado en una columna par (hielo) o impar (agua)."""
    stage(g, states, LEVEL)
    if ((HOME + dx) >> 4) % 2 != column_odd:
        dx += 16
    read = foe(g, "O", dx)
    clock(g, 0, 20)
    g.run(1)
    return read


def test_soldier(g, states):
    for odd, element, weak, look in ((0, ICE, FIRE, ("O0", "O1")), (1, WATER, THUNDER, ("O2", "O3"))):
        read = soldier(g, states, odd)
        check(read("o_elem") == element and read("o_aux") == 1, f"columna {odd}: elemento {read('o_elem')}")
        clock(g, 0, 0)
        check(watch(g, ("O0", "O1", "O2", "O3", "O4", "O5"), 60) == set(look), f"elemento {element}: no se ve {look}")
        g.shot(f"w8-soldado{odd}")
        for voice in (CRIMSON, weak):
            read = soldier(g, states, odd)
            use(g, voice)
            clock(g, 0, 20)
            put_shot(g.e, 0, 1, left(read) - 10, read("o_y") + 14)
            still(g, 6)
            if voice == CRIMSON:
                check(read("o_hp") == 3 and read("o_aux") == 1 and not g.e["s_type"], f"el escudo no para a CRIMSON: {read('o_hp')}")
            else:
                put_shot(g.e, 0, 1, left(read) - 10, read("o_y") + 14)
        for voice in (CRIMSON, weak, element):
            read = soldier(g, states, odd)
            use(g, voice)
            tap(g, 24)
            want = {CRIMSON: (3, 1), weak: (3, 2), element: (3, 1)}[voice]
            check((read("o_hp"), read("o_aux")) == want, f"escudo {element} con {VOICES[voice]}: vida {read('o_hp')}, escudo {read('o_aux')}")
        read = soldier(g, states, odd)
        use(g, weak)
        tap(g, 24)
        check(read("o_elem") == 0, "roto, sigue teniendo elemento")
        clock(g, 0, 0)
        check(watch(g, ("O0", "O1", "O2", "O3", "O4", "O5"), 60) == {"O4", "O5"}, "roto, no se le ve sin escudo")
        use(g, CRIMSON)
        n = 0
        while read("o_type") == kind("O") and n < 10:
            g.e[g.e.symbols["s_time"]] = 0                  # put_shot no la toca: queda la del último toque
            shoot(g, read, 14)
            n += 1
        check(n == 3, f"sin escudo aguanta {n}")
    # por la espalda, el escudo no cuenta
    read = soldier(g, states, 0)
    g.e[g.e.symbols["o_dir"]] = 0
    use(g, CRIMSON)
    clock(g, 0, 20)
    shoot(g, read, 14)
    check(read("o_hp") == 2 and read("o_aux") == 1, f"por la espalda le quedan {read('o_hp')}")


def test_soldier_march(g, states):
    """Avanza 12 cuadros de cada medio compás, a 1,5 px; quita 2."""
    read = soldier(g, states, 0, 90)
    clock(g, 0, 95)
    xs = []
    for _ in range(96):
        still(g, 1)
        xs.append(left(read))
    moving = [n for n in range(1, 96) if xs[n] != xs[n - 1]]
    check(xs[0] - xs[-1] in (34, 35, 36) and all(n % 48 < 12 for n in moving) and len(moving) >= 22, f"anda {xs[0] - xs[-1]} en {moving}")
    read = soldier(g, states, 0, 90)
    clock(g, 0, 95)
    steps = beats(g, ("O0", "O1"), 96)
    check(steps >= 6, f"mueve las piernas {steps} veces en dos tirones")
    read = soldier(g, states, 0, 60)
    g.e["px", 2] = left(read)
    g.run(10)
    check(lost(g) == 2, f"al tocarlo quita {lost(g)}")
    pen(g, states, LEVEL, "O", 146, 700, (-6, 8), (28, 40))


# ------------------------------------------------------------------ Q

def test_cuckoo(g, states):
    """En el primero de cada cuatro compases se asoma 30 cuadros, sale 48 px y vuelve; el resto, ni se ve ni toca."""
    stage(g, states, LEVEL)
    read = foe(g, "Q", 70, y=100, o_state=0)
    home = HOME + 70
    clock(g, 1, 10)
    still(g, 2)
    check(read("o_y") == 240 and not watch(g, ("Q0", "Q1"), 4), f"fuera de hora está en y={read('o_y')}")
    clock(g, 3, 95)
    xs, ys, looks = [], [], []
    for _ in range(96):
        still(g, 1)
        xs.append(home - left(read))
        ys.append(read("o_y"))
        looks.append(bool(oam(g, "Q0") or oam(g, "Q1")))
    check(set(ys) == {100}, f"sale a y={set(ys)}")
    check(xs[:30] == [-8] * 30, f"no se asoma 30 cuadros: {xs[:32]}")
    check(xs[30:54] == [2 * n for n in range(24)], f"no sale a 2 px: {xs[30:54]}")
    check(xs[54:70] == [48] * 16, f"no aguanta fuera: {xs[54:70]}")
    check(xs[70:94] == [48 - 2 * n for n in range(24)], f"no vuelve: {xs[70:94]}")
    check(all(looks[2:]), "no se le ve")
    check(read("o_dir") == 1, "no mira a la izquierda")
    still(g, 3)
    check(read("o_y") == 240, "no se mete")
    clock(g, 0, 60)                                     # a destiempo no sale
    still(g, 2)
    check(read("o_y") == 240, "sale fuera de hora")
    clock(g, 1, 95)                                     # ni cada dos compases
    still(g, 10)
    check(read("o_y") == 240, "sale cada dos compases")
    for dx, heard in ((150, True), (170, False)):       # se le oye a menos de 160 px
        stage(g, states, LEVEL)
        foe(g, "Q", dx, y=100, o_state=0)
        clock(g, 3, 95)
        g.e["sfx_on"] = g.e[g.e.symbols["sfx_on"] + 1] = 0
        still(g, 2)
        sound = bool(g.e["sfx_on"] or g.e[g.e.symbols["sfx_on"] + 1])
        check(sound == heard, f"a {dx} px se le oye: {sound}")


def test_cuckoo_hit(g, states):
    def out(y=146):
        stage(g, states, LEVEL)
        read = foe(g, "Q", 70, y=y, o_state=0)
        clock(g, 3, 95)
        still(g, 3)
        return read
    read = out()
    clock(g, 0, 60)
    g.run(1)
    g.e["invuln"] = 0
    g.e["px", 2] = left(read)
    g.run(2)
    check(lost(g) == 2, f"al tocarlo quita {lost(g)}")
    read = out()
    put_shot(g.e, 0, 1, left(read) - 10, read("o_y") + 6)
    still(g, 6)
    check(read("o_hp") == 1, f"asomado aguanta: {read('o_hp')}")
    read = out()
    n = 0
    while read("o_type") == kind("Q") and n < 5:
        put_shot(g.e, 0, 1, left(read) - 10, read("o_y") + 6)
        still(g, 9)
        n += 1
    check(n == 2, f"muere a los {n}")


# ------------------------------------------------------------------ X

def jack(g, states, dx=40):
    """Una caja en columna par, ya asentada y con el reloj en calma."""
    stage(g, states, LEVEL)
    if ((HOME + dx) >> 4) % 2:
        dx += 16
    read = foe(g, "X", dx)
    clock(g, 0, 70)
    still(g, 1)
    return read


def test_jack(g, states):
    read = jack(g, states)
    check((read("o_y"), read("o_base"), read("o_solid")) == (160, 160, 1), f"cerrada: y={read('o_y')}, base {read('o_base')}")
    check(watch(g, ("X0", "X1", "X2", "X3", "X4"), 6) == {"X0"}, "cerrada no se ve su caja")
    clock(g, 1, 65)                                      # el cuadro 161 del ciclo
    n, seen = 0, set()
    for _ in range(40):
        still(g, 1)
        if read("o_y") != 160:
            break
        n += read("o_state") == 1
        seen |= {x for x in ("X0", "X1") if oam(g, x)}
    check(n == 30 and seen == {"X0", "X1"}, f"la tapa tiembla {n} cuadros y se ve {seen}")
    check(now(g) == (2, 0), f"salta en {now(g)}, no al empezar el compás")
    heights = [160 - read("o_y")]
    for _ in range(63):
        still(g, 1)
        heights.append(160 - read("o_y"))
    check(heights[:6] == [8, 16, 24, 32, 40, 48] and heights[6:48] == [48] * 42, f"sube {heights[:8]}")
    check(heights[48:60] == [44, 40, 36, 32, 28, 24, 20, 16, 12, 8, 4, 0], f"baja {heights[48:]}")
    read = jack(g, states)
    clock(g, 1, 95)
    looks = []
    for _ in range(62):
        still(g, 1)
        looks.append(tuple(x for x in ("X0", "X2", "X3", "X4") if oam(g, x)))
    check(("X2",) in looks and "X4" in looks[20], f"se ve {sorted(set(looks))}")
    clock(g, 1, 95)
    still(g, 20)
    g.shot("w8-caja")
    ys = sorted({g.e.ram[i] for i in range(0x200, 0x300, 4) if g.e.ram[i] < 239 and g.e.ram[i + 1] in {s[1] for s in oam(g, "X4")}})
    check(ys[0] == 32 + 112 - 1 and ys[-1] == 32 + 160 - 1, f"la caja abierta va de {ys}")


def test_jack_sound(g, states):
    """La tapa que tiembla se oye desde media pantalla."""
    jack(g, states, 80)
    clock(g, 1, 65)
    heard = False
    for _ in range(4):
        g.e["sfx_on"] = g.e[g.e.symbols["sfx_on"] + 1] = 0
        still(g, 1)
        heard |= bool(g.e["sfx_on"] or g.e[g.e.symbols["sfx_on"] + 1])
    check(heard, "no se oye temblar")


def test_jack_odd(g, states):
    """En una columna impar salta un compás antes o después."""
    stage(g, states, LEVEL)
    dx = 40 if ((HOME + 40) >> 4) % 2 else 56
    read = foe(g, "X", dx)
    clock(g, 0, 90)
    still(g, 10)
    check(read("o_y") < 160, "la impar no salta en el compás 1")


def test_jack_hurt(g, states):
    read = jack(g, states, 8)                            # encima: cerrada no daña, y sostiene
    g.e["py", 2] = 120
    g.e["invuln"] = 0
    g.e["px", 2] = left(read) + 3
    g.run(30)
    check(lost(g) == 0 and g.e["py", 2] == 132, f"no se puede pisar: y={g.e['py', 2]}, pierde {lost(g)}")
    clock(g, 1, 95)
    g.run(20)
    check(lost(g) == 2, f"la cabeza quita {lost(g)}")
    read = jack(g, states, 80)
    clock(g, 1, 95)
    g.run(20)
    check(lost(g) == 0, "daña de lejos")
    # cerrada, los disparos rebotan; abierta, le dan a la altura de Aria
    read = jack(g, states, 60)
    put_shot(g.e, 0, 1, left(read) - 10, 162)
    still(g, 6)
    check(read("o_hp") == 3 and not g.e["s_type"], f"cerrada: vida {read('o_hp')}")
    for n, want in ((1, 2), (2, 1), (3, 0)):
        if n == 1:
            clock(g, 1, 95)
            still(g, 8)
        put_shot(g.e, 0, 1, left(read) - 10, 157)
        still(g, 9)
        check((read("o_hp") if read("o_type") == kind("X") else 0) == want, f"abierta, al tiro {n} le quedan {read('o_hp')}")


# ------------------------------------------------------------------ Y

MOUSE_EDGE = 109                                  # el último dx de foe en el que foe_near da menos de 112


def test_mouse(g, states):
    stage(g, states, LEVEL)
    read = foe(g, "Y", 120, o_state=0)
    x = left(read)
    still(g, 40)
    check(left(read) == x and read("o_state") == 0, "arranca de lejos")
    for dx, wakes in ((MOUSE_EDGE, True), (MOUSE_EDGE + 1, False)):
        stage(g, states, LEVEL)
        read = foe(g, "Y", dx, o_state=0)
        still(g, 2)
        check((read("o_state") != 0) == wakes, f"a {dx} px arranca: {read('o_state') != 0}")
    walls = rows_with({(c, r): "#" for c in (9, 22) for r in (9, 10)})
    stage(g, states, LEVEL, walls)
    read = foe(g, "Y", 100, o_state=0)
    g.e[g.e.symbols["o_dir"]] = 0
    n = during(g, read, 2)
    check(n == 30 and read("o_dir") == 1, f"se da cuerda {n} cuadros mirando a {read('o_dir')}")
    xs, run = [left(read)], 0
    while read("o_state") == 1 and run < 300:
        still(g, 1)
        run += 1
        xs.append(left(read))
    check(run == 180, f"corre {run}")
    check(abs(xs[40] - xs[0]) == 100, f"en 40 cuadros corre {abs(xs[40] - xs[0])}")
    check(during(g, read, 2) == 60 and read("o_state") == 1, "no se para un segundo")
    stage(g, states, LEVEL)
    read = foe(g, "Y", 100, o_state=0)
    check(watch(g, ("Y0", "Y2"), 24) == {"Y0", "Y2"}, "no se le ve la llave dar vueltas")
    still(g, 30)
    check(watch(g, ("Y0", "Y1"), 24) == {"Y0", "Y1"}, "no corre con las patas")
    pen(g, states, LEVEL, "Y", 160, 300, (-6, 8), (24, 40), o_state=1, o_timer=255)


def test_mouse_low(g, states):
    """De pie el disparo le pasa por encima; agachada, muere. Saltándolo no toca."""
    for held, want in (((), 1), (("DOWN",), 0)):
        stage(g, states, LEVEL)
        read = foe(g, "Y", 60, o_state=0)
        g.run(4, *held)
        g.run(2, "B", *held)
        for _ in range(14):
            g.run(1, *held)
        alive = int(read("o_type") == kind("Y"))
        check(alive == want, f"{held}: queda {alive}")
    stage(g, states, LEVEL)
    read = foe(g, "Y", 4, o_state=1, o_timer=1)
    g.run(3)
    check(lost(g) == 2, f"al tocarlo quita {lost(g)}")


# ------------------------------------------------------------------ Z

def dancer(g, states, dx=70, frame=50):
    stage(g, states, LEVEL)
    read = foe(g, "Z", dx)
    clock(g, 0, frame)
    g.run(1)
    return read


def test_dancer(g, states):
    read = dancer(g, states)
    clock(g, 1, 95)
    states_seen = []
    for _ in range(192):
        still(g, 1)
        states_seen.append(read("o_state"))
    check(states_seen == [1] * 40 + [0] * 152, f"se para {states_seen.count(1)} cuadros, desde {states_seen.index(1)}")
    read = dancer(g, states)
    check(watch(g, ("Z0", "Z1", "Z2"), 20) == {"Z0", "Z1"}, "no se le ve girar")
    clock(g, 0, 0)
    g.run(1)
    check(watch(g, ("Z0", "Z1", "Z2"), 20) == {"Z2"}, "parada no se ve")
    g.shot("w8-bailarina")
    read = dancer(g, states, 8)
    g.run(8)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")


def test_reflect(g, states):
    """Girando, el disparo vuelve como bala; parada, le caben tres toques."""
    read = dancer(g, states)
    put_shot(g.e, 0, 1, left(read) - 10, 158)
    g.run(3)
    shots = flying(g)
    check(read("o_hp") == 3 and len(shots) == 1 and not g.e["s_type"], f"girando: vida {read('o_hp')}, balas {shots}")
    x, y = shots[0]
    check(y == 156, f"la bala sale a y={y}")
    g.run(10)
    check(x - flying(g)[0][0] == 30, f"no vuelve a 3 px: {x - flying(g)[0][0]}")
    g.run(30)
    check(lost(g) == 2, f"la bala devuelta quita {lost(g)}")
    read = dancer(g, states, -70)
    put_shot(g.e, 0, 1, left(read) + 20, 158)
    g.e[g.e.symbols["s_dir"]] = 1
    g.run(3)
    x = flying(g)[0][0]
    g.run(10)
    check(flying(g)[0][0] - x == 30, "hacia la izquierda no vuelve a la derecha")
    read = dancer(g, states)
    for want in (2, 1, 0):
        clock(g, 0, 0)
        g.run(1)
        tap(g, 20)
        check((read("o_hp") if read("o_type") == kind("Z") else 0) == want, f"parada: {read('o_hp')}, se esperaba {want}")
    check(not flying(g), "parada devuelve")
    read = dancer(g, states)                              # congelada no devuelve nada
    g.e[g.e.symbols["o_ice"]] = 200
    shoot(g, read, 14)
    check(read("o_hp") == 2 and not flying(g), f"congelada: {read('o_hp')}")


# ------------------------------------------------------------------ M

def platform(g, states, number, x, y, rows=None):
    """La M de ese número, con su celda en (x, y) píxeles respecto a Aria."""
    stage(g, states, LEVEL, rows)
    read = put_enemy(g, kind("M"), HOME - 3 + x, y, 0, 1, 0, o_aux=number, o_spawn=0xFE)
    return read, HOME - 3 + x


def test_paths(g, states):
    """Cada M repite su camino con el reloj: la de lado 64 px y las que suben 32, quietas 16 cuadros en cada punta."""
    for number, axis, far, phase in ((1, 0, 64, 0), (2, 1, -32, 0), (3, 1, -32, 96), (4, 1, -32, 96),
                                     (5, 1, -32, 0), (8, 1, -32, 96)):
        read, home = platform(g, states, number, 40, 100)
        clock(g, 1, 95)
        path = []
        for _ in range(192):
            still(g, 1)
            path.append((left(read) - home, read("o_y") - 100))
        got = [p[axis] for p in path]
        want = []
        for n in range(192):
            t = (n + phase) % 192
            u = t if t < 96 else 191 - t
            v = min(max(u - 16, 0), 64)
            want.append(v if axis == 0 else -(v >> 1))
        check(got == want, f"M{number}: {got[::12]}, no {want[::12]}")
        check({p[1 - axis] for p in path} == {0}, f"M{number} se mueve en el otro eje")
    read, home = platform(g, states, 1, 40, 100)
    check(watch(g, ("M0", "M1"), 100) == {"M0", "M1"}, "no giran sus dientes")


def test_side_page(g, states):
    """El engranaje de lado cruza el borde de una pantalla sin saltar atrás."""
    read, home = platform(g, states, 1, -120, 100)
    clock(g, 1, 95)
    far = 0
    for _ in range(96):
        still(g, 1)
        far = max(far, left(read) - home)
        check(0 <= left(read) - home <= 64, f"salta a {left(read) - home}")
    check(far == 64 and home // 256 != (home + 64) // 256, f"llega a {far} desde x={home}")


def test_hands(g, states):
    """Las agujas dan un cuarto de vuelta por compás, quietas dos tercios; las dos, opuestas y sobre el mismo centro."""
    spots = []
    for number, shift in ((6, 0), (7, 16)):
        read, home = platform(g, states, number, 40 + shift, 100)
        center = home + 16 - shift
        rests = []
        for bar in range(5):
            clock(g, bar, 20)
            still(g, 2)
            a = (left(read) + 16 - center, read("o_y") - 100)
            clock(g, bar, 62)
            still(g, 1)
            check((left(read) + 16 - center, read("o_y") - 100) == a, "se mueve antes del cuadro 64")
            rests.append(a)
        spots.append(rests)
        clock(g, 0, 63)
        path = []
        for _ in range(33):
            still(g, 1)
            path.append((left(read) + 16 - center, read("o_y") - 100))
        check(all(46 <= (x * x + y * y) ** .5 <= 50 for x, y in path), f"M{number} no va en círculo: {path}")
        check(max(max(abs(a[0] - b[0]), abs(a[1] - b[1])) for a, b in zip(path, path[1:])) <= 3, f"M{number} da saltos")
        check(path[0] == rests[0] and path[-1] == rests[1], f"M{number} no llega a su hora: {path[0]}, {path[-1]}")
        check(watch(g, ("M2",), 4) == {"M2"}, "no se ve la aguja")
    check(spots[0] == [(0, -48), (48, 0), (0, 48), (-48, 0), (0, -48)], f"la primera: {spots[0]}")
    check(spots[1] == [(0, 48), (-48, 0), (0, -48), (48, 0), (0, 48)], f"la segunda: {spots[1]}")


def test_ride(g, states):
    """Aria viaja con ellas, de lado, hacia arriba y hacia abajo y dando la vuelta."""
    for number, frames, tol in ((1, 192, 1), (2, 192, 1), (6, 384, 2)):
        read, home = platform(g, states, number, 0, 132 if number != 6 else 100)
        e = g.e
        clock(g, 3, 95)
        g.run(1)
        e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = left(read) + 11, read("o_y") - 32, 0, 0
        g.run(8)
        check(e["ride"] == 1, f"M{number}: no se sube (y={e['py', 2]}, ella {read('o_y')})")
        off = e["px", 2] - left(read)
        for n in range(frames):
            g.run(1)
            check(e["ride"] == 1 and abs(e["px", 2] - left(read) - off) <= tol * 2, f"M{number} a los {n}: {e['px', 2] - left(read)} y no {off}")
            check(abs(e["py", 2] + 28 - read("o_y")) <= 3, f"M{number} a los {n}: pies en {e['py', 2] + 28}, ella en {read('o_y')}")
        check(e["hp"] == e["max_hp"], "hace daño")


def solid_cells():
    """Los bloques macizos del mapa de verdad, (columna, fila)."""
    tiles = (ROOT / "assets" / "art" / "tiles8.txt").read_text(encoding="utf-8").split("\n")
    kinds = {p[4]: p[3] for p in (line.split() for line in tiles) if len(p) == 5 and p[0] == "metatile"}
    chunks = [c.split("\nend")[0].split("\n") for c in (ROOT / "assets" / "level8.txt").read_text(encoding="utf-8").split("chunk\n")[1:]]
    return {(16 * n + c, r) for n, rows in enumerate(chunks) for r, row in enumerate(rows)
            for c, ch in enumerate(row) if kinds.get(ch, "air") not in ("air", "platform", "lava", "flame", "blow_left")}


def test_never_buried(g, states):
    """Subida a cualquier M del mapa desde donde se puede subir, Aria no acaba dentro de un bloque en toda la vuelta."""
    solid, bad, tried = solid_cells(), [], set()

    def inside(x, y):
        return any(((x + dx) // 16, (y + dy) // 16) in solid for dx in (1, 8) for dy in (1, 14, 26))

    for number, col in enumerate((4, 35, 37, 39, 67, 119, 120, 137), 1):
        e = g.e
        e.load(start_level(g, states, LEVEL))
        travel(g, col * 16 - 60)
        start = e.save()
        mine = [i for i in range(MAX_OBJ) if e[e.symbols["o_type"] + i] == kind("M") and e[e.symbols["o_aux"] + i] == number]
        check(mine, f"M{number} no está en su sitio")
        read = lambda name: g.e[g.e.symbols[name] + mine[0]]
        for bar in range(4):
            for off in (-6, 11, 28):
                e = g.e
                e.load(start)
                clock(g, bar, 95)
                still(g, 1, py=20, pvy=0)
                x, y = read("o_x") + 256 * read("o_xh") + off, read("o_y") - 28
                if inside(x, y):
                    continue
                e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = x, y - 4, 0, 0
                tried.add(number)
                for n in range(392):
                    e["invuln"], e["hp"] = 60, e["max_hp"]
                    g.run(1)
                    x, y = e["px", 2], e["py", 2]
                    if inside(x, y):
                        bad.append((number, bar, off, n, x, y))
                        break
    check(tried == set(range(1, 9)), f"solo se ha subido a {sorted(tried)}")
    check(not bad, f"acaba dentro de un bloque (M, compás, desde, cuadro, x, y): {bad[:8]}")


def on_clock(g, number, col, row, when):
    """La M de ese número está donde dice el reloj (M1 de lado, M6 aguja, M5 y M8 suben)."""
    e = g.e
    travel(g, col * 16 - 60)
    mine = [i for i in range(MAX_OBJ) if e[e.symbols["o_type"] + i] == kind("M") and e[e.symbols["o_aux"] + i] == number]
    check(mine, f"{when}: M{number} no está")
    read = lambda name: e[e.symbols[name] + mine[0]]
    for n in range(100):
        still(g, 1, py=20, pvy=0)
        bar, frame = now(g)
        dx, dy = read("o_x") + 256 * read("o_xh") - col * 16, read("o_y") - row * 16
        t = (frame + 96 * (bar & 1) + (96 if number == 8 else 0)) % 192
        v = min(max((t if t < 96 else 191 - t) - 16, 0), 64)
        if number == 1:
            off = abs(dx - v) + abs(dy)
        elif number == 6:
            if not 8 < frame < 60:
                continue
            want = [(0, -48), (48, 0), (0, 48), (-48, 0)][bar & 3]
            off = abs(dx - want[0]) + abs(dy - want[1])
        else:
            off = abs(dx) + abs(dy + (v >> 1))
        check(off <= 1, f"{when}: M{number} en ({dx}, {dy}) en el compás {bar}, cuadro {frame}")


def test_platforms_keep_time(g, states):
    """Al volver del menú y al reaparecer en cada baliza, las M siguen donde dice el reloj."""
    for checkpoint, number, col, row in ((0, 1, 4, 10), (1, 5, 67, 9), (2, 6, 119, 9), (2, 8, 137, 9)):
        e = g.e
        e.load(start_level(g, states, LEVEL, checkpoint))
        on_clock(g, number, col, row, "al empezar")
        g.run(2, "START")
        g.run(200)
        check(e["state"] == MENU, "no se abre el menú")
        g.run(2, "START")
        g.run(30)
        on_clock(g, number, col, row, "tras el menú")
        e["mus_tempo"] = 5                              # muerta con el jefe furioso: la canción vuelve a su paso
        g.die(checkpoint)
        g.run(10)                                       # la canción vuelve a sonar al fundir
        check(e["mus_tempo"] == 6, f"reaparece con tempo {e['mus_tempo']}")
        g.run(60)
        on_clock(g, number, col, row, f"tras morir, baliza {checkpoint}")


def test_map_shields(g, states):
    """En el tramo de los soldados hay uno de hielo (columna par) y otro de agua (impar): se prueban las dos voces."""
    rows = (ROOT / "assets" / "level8.txt").read_text(encoding="utf-8").split("; 4\nchunk\n")[1].split("\nend")[0].split("\n")
    check(sorted(c % 2 for row in rows for c, ch in enumerate(row) if ch == "O") == [0, 1], "los dos escudos son del mismo elemento")


def test_tick(g, states):
    """En la antesala el tictac suena cada 32 cuadros y, pasada la baliza, cada 16."""
    counts = []
    for x in (154 * 16, 163 * 16, 120 * 16, 173 * 16):
        g.e.load(start_level(g, states, LEVEL, checkpoint=3))
        g.e["checkpoint"] = 3
        travel(g, x + 116)
        for i in range(64):
            g.e[g.e.symbols["spawn_state"] + i] = 3
        hold(g, 40)
        e, starts, last = g.e, 0, 0
        for _ in range(160):
            e["sfx_on"] = e[e.symbols["sfx_on"] + 1] = 0
            g.run(1)
            starts += bool(e["sfx_on"] or e[e.symbols["sfx_on"] + 1])
        counts.append(starts)
    check(counts == [5, 10, 0, 0], f"suena {counts} veces en 160 cuadros")


GROUPS = [[test_clock], [test_wheel, test_wheel_walls], [test_soldier, test_soldier_march], [test_cuckoo, test_cuckoo_hit],
          [test_jack, test_jack_odd, test_jack_hurt, test_jack_sound], [test_mouse, test_mouse_low], [test_dancer, test_reflect],
          [test_paths, test_side_page, test_hands], [test_ride, test_tick, test_map_shields], [test_never_buried, test_platforms_keep_time]]
