"""Las seis voces, los bloques con efecto, los elementos, la dificultad y el menú, en la sala de pruebas (banco 26)."""
from cpu import frozen
from game import *  # noqa: F401,F403

ROOM = BANK_ROOM + 1              # su mundo es su banco, contando desde 1
TAP, SPECIAL = 0, 3               # huecos de los disparos


def col(chunk, c):
    """x del borde izquierdo de esa columna de ese tramo."""
    return (chunk * 16 + c) * 16


def at(g, states, x, voice=CRIMSON, dif=NORMAL, y=FLOOR):
    """Aria quieta en el suelo de la sala, sin enemigos, con la cámara en su sitio."""
    e, key = g.e, f"room{dif}"
    if key not in states:
        states[key] = start_level(g, states, ROOM, dif=dif)
    if (key, x) not in states:
        e.load(states[key])
        travel(g, x)
        states[key, x] = e.save()
    e.load(states[key, x])
    e["px", 2], e["py", 2], e["pvy", 2], e["pvx", 2], e["invuln"] = x, y, 0, 0, 0
    use(g, voice)
    hold(g, 3)                        # lo que le hiciera el sitio en estos cuadros no cuenta
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = x, y, 0, 0
    e["hurt_timer"], e["invuln"], e["hp"] = 0, 0, 20


def block(g, chunk, c, r):
    """El bloque del mapa que hay ahora en la RAM, por su nombre en tiles_room.txt."""
    names = [b.name for b in art.parse(ROOT / "assets" / "art" / "tiles_room.txt")[2]]
    return names[g.e[0x6000 + (chunk * 16 + c) * 16 + r]]


def dummy(g, x, y=FLOOR + 8, hp=100, **extra):
    """Un andante quieto de goma: congela su paso escribiendo su sitio en cada cuadro."""
    return put_enemy(g, WALKER, x, y, hp=hp, **extra)


def damage(g, launch, elem, frames=60, x=None, **extra):
    """Cuánta vida pierde un enemigo de ese elemento con el golpe que da launch()."""
    e = g.e
    x = e["px", 2] + 40 if x is None else x
    read = dummy(g, x, o_elem=elem, **extra)
    launch()
    for _ in range(frames):
        for name, value in (("o_x", x & 255), ("o_xh", x >> 8), ("o_y", FLOOR + 8)):
            e[e.symbols[name]] = value
        e["invuln"] = 2
        g.run(1)
    check(read("o_type") == WALKER, "el enemigo de goma ha desaparecido")
    return 100 - read("o_hp")


def test_damage_table(g, states):
    """El daño de cada toque y cada especial contra cada elemento es el de la rueda."""
    base = {(v, s): d for v, ds in enumerate(((1, 4), (1, 4), (1, 4), (1, 2), (1, 4), (1, 4))) for s, d in enumerate(ds)}
    for v in range(6):
        for elem in range(6):
            want = 0 if v and v == elem else 2 if v and BEATS[v] == elem else 1
            for s, launch in enumerate((lambda: tap(g), lambda: special(g))):
                at(g, states, col(0, 2), v)
                n = 12 if v == WIND else 45
                if v == WIND and s:           # el torbellino ya está girando cuando llega el enemigo
                    launch()
                    launch = lambda: None  # noqa: E731
                got = damage(g, launch, elem, n, x=g.e["px", 2] + (14 if v == WIND and s else 40))
                check(got == base[v, s] * want, f"{VOICES[v]} {('toque', 'especial')[s]} contra el elemento {elem}: quita {got}, "
                                                f"debía quitar {base[v, s] * want}")
    return "72 golpes"


def test_boss_is_hit(g, states):
    """Los seis toques y los especiales dañan a un jefe; la escarcha no lo congela."""
    e = g.e
    states.setdefault("arena1", None)
    if not states["arena1"]:
        states["arena1"], _ = explore(g, start_level(g, states, 1, checkpoint=3))
    for v in range(6):
        for s, want in ((0, 1), (1, 2 if v == WIND else 4)):
            e.load(states["arena1"])
            while e["boss_state"] == B_INTRO:
                e["invuln"] = 60
                g.run(1)
            e["boss_state"], e["boss_timer"], e["boss_flash"] = B_IDLE, 250, 0
            e["px", 2], e["py", 2], e["facing"] = e["boss_x", 2] - (16 if v == WIND else 56), FLOOR, 0
            use(g, v)
            g.run(1)
            e["boss_hp"] = 48
            (special if s else tap)(g)
            for _ in range(14 if v == WIND else 26):
                e["invuln"], e["boss_timer"] = 60, 200
                g.run(1)
            check(48 - e["boss_hp"] == want, f"{VOICES[v]} ({s}) quita {48 - e['boss_hp']} al jefe, debía quitar {want}")


def test_energy(g, states):
    """El especial gasta 4; sin barra no sale; cristales, balizas y cápsulas la devuelven. CRIMSON no gasta."""
    e = g.e
    at(g, states, col(1, 2), ICE)
    for left in (12, 8, 4, 0, 0):
        special(g, 2)
        check(e["energy"] == left, f"quedan {e['energy']} unidades, debían quedar {left}")
        for i in range(4):
            e[e.symbols["s_type"] + i] = 0
    special(g, 2)
    check(e[e.symbols["s_type"] + SPECIAL] == 0, "sin barra sale el especial")
    e["voice"] = CRIMSON
    special(g, 2)
    check(e[e.symbols["s_type"] + SPECIAL] == 3 and e["energy"] == 0, "CRIMSON gasta barra o no carga")
    for item, want in ((CRYSTAL, 1), (HEALTH, 16)):
        at(g, states, col(1, 2), FIRE)
        e["energy"] = 0
        put_enemy(g, item, e["px", 2], FLOOR + 12, hp=0)
        g.run(3)
        check(e["energy"] == want, f"el objeto {item} deja la barra en {e['energy']}, debía dejarla en {want}")
    at(g, states, col(0, 5), FIRE)
    e["energy"] = 0
    hold(g, 60, "RIGHT")
    check(e["checkpoint"] == 1 and e["energy"] == 16, f"la baliza no llena la barra: {e['energy']}")


def test_fire(g, states):
    """La llama llega a 64 px y atraviesa; la embestida corre 96 px, no recibe daño y no cruza vacíos."""
    e = g.e
    for far, want in ((58, 1), (96, 0)):
        at(g, states, col(0, 2), FIRE)
        got = damage(g, lambda: tap(g), 0, 40, x=e["px", 2] + far)
        check(got == want, f"la llama quita {got} a {far} px")
    at(g, states, col(0, 2), FIRE)
    x = e["px", 2]
    a = [put_enemy(g, WALKER, x + 24 + 20 * i, FLOOR + 8, hp=50, slot=i) for i in range(2)]
    tap(g, 20)
    check([50 - r("o_hp") for r in a] == [1, 1], f"la llama no atraviesa: {[r('o_hp') for r in a]}")

    at(g, states, col(1, 1), FIRE)
    x = e["px", 2]
    special(g)
    n = 0
    while e["dash"] and n < 60:
        put_bullet(g, 0, 1, e["px", 2] + 4, FLOOR + 10)
        g.run(1)
        n += 1
    far = e["px", 2] - x
    g.run(8)
    check(94 <= far <= 100 and e["hp"] == 20, f"embestida de {far} px en {n} cuadros, vida {e['hp']}")
    e[e.symbols["e_type"]] = 0
    at(g, states, col(9, 7), FIRE)
    special(g, 30)
    check(e["py", 2] > FLOOR and e["dash"] == 0, "la embestida cruza un vacío")
    return f"{far} px"


def test_ice(g, states):
    """La escarcha congela 4 segundos y el enemigo congelado sirve de escalón; no remata."""
    e = g.e
    at(g, states, col(0, 2), ICE)
    x = e["px", 2] + 44
    read = put_enemy(g, WALKER, x, FLOOR + 12, hp=3)
    special(g)
    n = 0
    while not read("o_ice") and n < 60:
        g.run(1)
        n += 1
    check(read("o_ice") and read("o_hp") == 1, f"no congela, o remata: vida {read('o_hp')}")
    where = read("o_x")
    g.run(20)
    check(read("o_x") == where, "congelado se mueve")
    e["px", 2], e["py", 2], e["pvy", 2] = where, 90, 0
    for _ in range(60):
        g.run(1)
        if e["grounded"]:
            break
    top = read("o_y") + g.level_data("box_oy", 1)[0] - 28
    check(e["py", 2] == top and e["ride"] == 1 and e["hp"] == 20, f"no se puede pisar: py={e['py', 2]} (debía ser {top}), vida {e['hp']}")
    g.shot("sala_congelado")
    n = 0
    while read("o_ice") and n < 300:
        g.run(1)
        n += 1
    g.run(8)
    check(e["ride"] == 0 and read("o_solid") == 0, "al descongelarse se sigue pudiendo pisar")
    at(g, states, col(0, 2), ICE)
    e["shoot_timer"] = 0
    put_enemy(g, WALKER, e["px", 2] + 60, FLOOR + 12, hp=3)
    special(g)
    begin = None
    for i in range(400):
        g.run(1)
        ice = e[e.symbols["o_ice"]]
        if ice and begin is None:
            begin = i
        if begin is not None and not ice:
            check(236 <= i - begin <= 244, f"congelado {i - begin} cuadros (deben ser 240)")
            return f"{i - begin} cuadros"
    raise AssertionError("no se descongela")


def test_wind(g, states):
    """La cuchilla vuelve y da dos veces; el torbellino borra balas; con A apretada planea."""
    e = g.e
    at(g, states, col(1, 1), WIND)
    got = damage(g, lambda: tap(g), 0, 70, x=e["px", 2] + 50)
    check(got == 2, f"la cuchilla da {got} veces entre la ida y la vuelta")
    at(g, states, col(1, 1), WIND)
    x = e["px", 2]
    tap(g)
    far = 0
    for _ in range(90):
        if e[e.symbols["s_type"]]:
            far = max(far, e[e.symbols["s_x"]] + 256 * e[e.symbols["s_xh"]] - x)
        g.run(1)
    check(80 <= far <= 100 and not e[e.symbols["s_type"]], f"la cuchilla llega a {far} px o no vuelve")

    at(g, states, col(1, 1), WIND)
    special(g)
    n = 0
    for _ in range(200):
        put_bullet(g, 0, 1, e["px", 2] + 24, FLOOR + 10)
        g.run(1)
        if e["whirl"]:
            check(not e[e.symbols["e_type"]], "el torbellino no borra las balas")
            n += 1
        else:
            break
    check(170 <= n <= 182, f"el torbellino dura {n} cuadros")
    air = {}
    for voice in (CRIMSON, WIND):
        at(g, states, col(1, 1), voice)
        top, n = FLOOR, 0
        g.run(1, "A")
        while not e["grounded"] and n < 200:
            g.run(1, "A")
            top, n = min(top, e["py", 2]), n + 1
        air[voice] = n
        check(FLOOR - top == 52, f"el salto con {VOICES[voice]} sube {FLOOR - top} px")
    check(38 <= air[CRIMSON] <= 42 and 72 <= air[WIND] <= 80, f"en el aire: {air}")
    return f"en el aire {air[CRIMSON]} cuadros, planeando {air[WIND]}"


def test_thunder(g, states):
    """La chispa atraviesa escudos; el rayo busca a los tres más cercanos; el conductor abre su reja."""
    e = g.e
    at(g, states, col(0, 2), THUNDER)
    x = e["px", 2]
    read = put_enemy(g, GUARD, x + 60, 144, hp=3)
    tap(g)
    for _ in range(20):
        e["invuln"] = 60
        g.run(1)
    check(read("o_hp") == 2 and read("o_state") == 0, f"la chispa no atraviesa el escudo: vida {read('o_hp')}")
    at(g, states, col(0, 2), THUNDER)
    far = (150, 50, 90, 30)
    reads = [put_enemy(g, WALKER, x + d, FLOOR + 12, hp=20, slot=i) for i, d in enumerate(far)]
    special(g)
    g.shot("sala_rayos")
    lost = [20 - r("o_hp") for r in reads]
    check(lost == [0, 4, 4, 4], f"los rayos no caen en los tres más cercanos: {lost}")
    at(g, states, col(0, 2), THUNDER)
    special(g)
    check(e["energy"] == 16, "gasta barra sin nadie a quien darle")

    at(g, states, col(4, 1), THUNDER)
    e["py", 2] = 100
    g.run(2)
    check(block(g, 4, 3, 8) == "coil" and block(g, 4, 10, 9) == "grate", "la sala no es la que era")
    for _ in range(40):
        e["py", 2], e["pvy", 2] = 116, 0
        g.run(1, *(["B"] if _ == 2 else []))
    check(block(g, 4, 3, 8) == "coil_lit" and block(g, 4, 10, 9) != "grate" and block(g, 4, 10, 10) != "grate",
          "el conductor no abre la reja")


def test_water(g, states):
    """La gota rueda; la ola cruza la pantalla; la lava se hace roca y las llamas se apagan."""
    e = g.e
    at(g, states, col(1, 1), WATER)
    got = damage(g, lambda: tap(g), 0, 90, x=e["px", 2] + 130)
    check(got == 1, f"la gota no rueda hasta 130 px: quita {got}")
    at(g, states, col(0, 1), WATER)
    x = e["px", 2]
    reads = [put_enemy(g, WALKER, x + 40 + 70 * i, FLOOR + 12, hp=20, slot=i) for i in range(3)]
    special(g)
    for _ in range(75):
        e["invuln"] = 2
        g.run(1)
    check([20 - r("o_hp") for r in reads] == [4, 4, 4], f"la ola no cruza la pantalla: {[20 - r('o_hp') for r in reads]}")

    at(g, states, col(8, 1), WATER)
    n = 0
    while block(g, 8, 3, 11) == "lava" and n < 5:
        tap(g, 50)
        n += 1
    check(n == 1 and block(g, 8, 3, 11) == "rock", f"la lava no se hace roca al primer toque ({n})")
    for _ in range(8):                # andando, un toque por bloque
        tap(g, 45)
        hold(g, 10, "RIGHT")
    rocks = sum(block(g, 8, c, 11) == "rock" for c in range(3, 12))
    check(rocks >= 6 and e["dead_timer"] == 0, f"no se cruza la lava haciendo roca: {rocks} bloques")
    g.shot("sala_lava")
    at(g, states, col(9, 2), WATER)
    tap(g, 30)
    check(block(g, 9, 5, 10) != "flame" and block(g, 9, 5, 9) != "flame", "la gota no apaga la llama")
    return f"{rocks} rocas"


def slide_after_run(g, voice, states):
    """Cuánto patina en el hielo desde que se suelta la cruceta, corriendo."""
    e = g.e
    at(g, states, col(1, 1), voice)
    hold(g, 26, "RIGHT")
    e["pvx", 2] = 0x220
    x = e["px", 2]
    for _ in range(200):
        hold(g, 1)
        if e["pvx", 2] == 0:
            break
    return e["px", 2] - x


def test_ground_blocks(g, states):
    """Hielo, cintas, hierro al rojo y muro de hielo."""
    e = g.e
    slip, firm = slide_after_run(g, CRIMSON, states), slide_after_run(g, FIRE, states)
    check(54 <= slip <= 62 and firm <= 16, f"en el hielo patina {slip} px, con FIRE {firm}")
    for c, want in ((4, 30), (10, -30)):
        at(g, states, col(2, c))
        x = e["px", 2]
        hold(g, 30)
        check(e["px", 2] - x == want, f"la cinta la lleva {e['px', 2] - x} px en 30 cuadros (deben ser {want})")
    for voice, want in ((CRIMSON, 18), (WATER, 20), (ICE, 18)):
        at(g, states, col(3, 4), voice)
        g.run(5)
        check(e["hp"] == want, f"el hierro al rojo deja a {VOICES[voice]} con {e['hp']} (deben ser {want})")
    at(g, states, col(3, 9), CRIMSON)
    hold(g, 30, "RIGHT")
    x = e["px", 2]
    tap(g, 20)
    check(block(g, 3, 12, 9) == "frozen" and x < col(3, 12), "el muro de hielo no cierra el paso a CRIMSON")
    use(g, FIRE)
    tap(g, 20)
    check([block(g, 3, 12, r) for r in range(6, 11)] == ["wall"] + ["sky"] * 4, "FIRE no derrite la columna entera")
    hold(g, 40, "RIGHT")
    check(e["px", 2] > col(3, 13), "por el muro derretido no se pasa")
    at(g, states, col(3, 7), FIRE)
    special(g, 30)
    check(block(g, 3, 12, 10) == "sky" and e["px", 2] > col(3, 11), "la embestida no derrite")
    return f"patina {slip} px"


def test_wind_blocks(g, states):
    """Ventilador, ráfagas y corriente de aire."""
    e = g.e
    at(g, states, col(5, 9))
    x = e["px", 2]
    hold(g, 10)
    check(x - e["px", 2] == 30, f"el ventilador empuja {x - e['px', 2]} px en 10 cuadros (deben ser 30)")
    check(T("SHOOT THE FAN WITH ICE") in read_screen(g)[2], f"no dice con qué se para: {read_screen(g)[2]!r}")
    at(g, states, col(5, 9), ICE)
    hold(g, 10)
    check(not e["hint_t"], "lo dice también con ICE puesta")
    at(g, states, col(5, 9), ICE)
    for n in range(60):
        hold(g, 1, "RIGHT", *(["B"] if n == 10 else []))
        if n == 45:
            x = e["px", 2]
    check(block(g, 5, 13, 10) == "fan_off" and block(g, 5, 13, 9) == "fan_off" and e["px", 2] > x + 10, "ICE no para el ventilador")
    for n in range(400):
        hold(g, 1)
        if block(g, 5, 13, 10) == "fan":
            break
    check(210 <= n <= 300 and e["fan_timer"] <= 1, f"el ventilador vuelve a los {n} cuadros, reloj {e['fan_timer']}")
    for c, voice, want in ((4, CRIMSON, -25), (8, CRIMSON, 25), (4, ICE, 0), (8, ICE, 0)):
        at(g, states, col(6, c), voice)
        x = e["px", 2]
        hold(g, 20)
        check(e["px", 2] - x == want, f"la ráfaga de la columna {c} mueve a {VOICES[voice]} {e['px', 2] - x} px (deben ser {want})")
    at(g, states, col(6, 13), y=100)
    low = 0
    for _ in range(50):
        hold(g, 1)
        low = max(low, e["py", 2])
    check(e["py", 2] < 60 and low < 130, f"la corriente no la sube: py={e['py', 2]}")


def test_water_blocks(g, states):
    """Dentro del agua se sube más y se cae despacio; la electrificada quita 2 menos con THUNDER."""
    e = g.e
    at(g, states, col(7, 7))
    top, n = FLOOR, 0
    g.run(1, "A")
    while not e["grounded"] and n < 200:
        g.run(1, "A")
        top, n = min(top, e["py", 2]), n + 1
    check(66 <= FLOOR - top <= 82 and 70 <= n <= 95, f"salto en el agua: {FLOOR - top} px y {n} cuadros")
    for voice, want in ((CRIMSON, 18), (THUNDER, 20)):
        at(g, states, col(7, 3), voice)
        e["live_timer"] = 0
        g.run(10)
        check(e["hp"] == want, f"el agua electrificada deja a {VOICES[voice]} con {e['hp']} (deben ser {want})")
        e["live_timer"], e["hp"], e["invuln"] = 70, 20, 0
        g.run(100)
        check(e["hp"] == 20, "el agua electrificada hace daño apagada")
    for c, want in ((8, 1), (10, -1)):
        at(g, states, col(7, c))
        x = e["px", 2]
        hold(g, 8)
        check((e["px", 2] - x) * want >= 5, f"la corriente de la columna {c} la mueve {e['px', 2] - x} px en 8 cuadros")
    return f"salta {FLOOR - top} px en {n} cuadros"


def test_deadly_blocks(g, states):
    """La lava es vacío y las llamas queman."""
    e = g.e
    at(g, states, col(8, 1))
    hold(g, 40, "RIGHT")
    check(e["dead_timer"], "la lava no mata")
    at(g, states, col(9, 3))
    hold(g, 34, "RIGHT")
    check(e["hp"] == 18, f"la llama la deja con {e['hp']} de vida (deben ser 18)")


def test_platform(g, states):
    """La plataforma la lleva encima, y saltando se sale de ella."""
    e = g.e
    at(g, states, col(9, 6))
    M = e.symbols["OBJ_M"]
    e.load(states["room0", col(9, 6)])
    for _ in range(40):
        g.run(1)
    boat = next(i for i in g.objects(M))
    read = lambda n: e[e.symbols[n] + boat]  # noqa: E731
    e["px", 2], e["py", 2], e["pvy", 2], e["pvx", 2] = read("o_x") + 256 * read("o_xh") + 10, read("o_y") - 50, 0, 0
    for _ in range(40):
        g.run(1)
    check(e["ride"] == boat + 1 and e["grounded"], "no aterriza en la plataforma")
    seen = set()
    for _ in range(130):
        g.run(1)
        seen.add(e["px", 2] - read("o_x") - 256 * read("o_xh"))
        check(e["py", 2] == read("o_y") - 28, "se separa de la plataforma")
    check(len(seen) <= 2, f"la plataforma no la lleva: se desplaza sobre ella {sorted(seen)}")
    g.run(12, "A")
    check(e["ride"] == 0 and e["pvy", 2] >= 0x8000, "no puede saltar desde la plataforma")


def test_own_bullets(g, states):
    """Las tres balas de la sala: una cae y rueda, otra atraviesa paredes y se revienta, y otra no se gasta."""
    e = g.e
    at(g, states, col(1, 2))
    put_bullet(g, 0, 3, e["px", 2] + 60, 60, 128)
    y = [0]
    for _ in range(80):
        g.run(1)
        y.append(e[e.symbols["e_y"]])
    check(e[e.symbols["e_type"]] == 3 and y[-1] == y[-10] and y[-1] > 150, f"la bala que rueda no se posa: {y[-3:]}")
    at(g, states, col(3, 9))
    put_bullet(g, 0, 4, col(3, 14), FLOOR + 6, -512)
    for _ in range(45):
        g.run(1)
    check(e["hp"] == 20 - 3, f"la bala fantasma no llega a través del muro: vida {e['hp']}")
    at(g, states, col(1, 2))
    put_bullet(g, 0, 4, e["px", 2] + 70, FLOOR + 8, 0)
    tap(g, 20)
    check(not e[e.symbols["e_type"]], "el disparo no revienta la bala")
    at(g, states, col(1, 2))
    put_bullet(g, 0, 5, e["px", 2], FLOOR + 10, 0)
    g.run(3)
    check(e["hp"] == 16 and e[e.symbols["e_type"]] == 5, f"la bala que no se gasta: vida {e['hp']}")


def test_elements_shield(g, states):
    """Con la voz que vence a su elemento, el golpe se queda en la mitad."""
    e = g.e
    for bullet, dmg, elem in ((3, 2, FIRE), (4, 3, WIND), (5, 4, 0)):
        for voice in range(6):
            at(g, states, col(1, 2), voice)
            put_bullet(g, 0, bullet, e["px", 2], FLOOR + 10)
            g.run(2)
            want = (dmg + 1) // 2 if voice and elem and BEATS[voice] == elem else dmg
            check(20 - e["hp"] == want, f"la bala {bullet} quita {20 - e['hp']} a {VOICES[voice]} (deben ser {want})")


def test_difficulty(g, states):
    """EASY quita la mitad y salva de los vacíos; HARD, la mitad más."""
    e = g.e
    for dif, want, heal in ((NORMAL, 3, 6), (EASY, 2, 20), (HARD, 5, 4)):
        at(g, states, col(1, 2), dif=dif)
        put_bullet(g, 0, 4, e["px", 2], FLOOR + 10)
        g.run(2)
        check(20 - e["hp"] == want, f"dificultad {dif}: un golpe de 3 quita {20 - e['hp']} (deben ser {want})")
        e["hp"], e["invuln"] = 5, 60
        put_enemy(g, HEALTH, e["px", 2], FLOOR + 12, hp=0)
        g.run(3)
        check(e["hp"] == min(20, 5 + heal), f"dificultad {dif}: la cápsula deja {e['hp']}")
    at(g, states, col(9, 7), dif=EASY)
    x = e["px", 2]
    hold(g, 12)
    n = 0
    while e["py", 2] == FLOOR and n < 60:
        hold(g, 1, "RIGHT")
        n += 1
    for _ in range(90):
        hold(g, 1)
        if e["py", 2] == FLOOR and e["grounded"]:
            break
    check(e["hp"] == 16 and not e["dead_timer"] and x - 4 <= e["px", 2] < col(9, 8),
          f"EASY no la devuelve al borde: vida {e['hp']}, px {e['px', 2]}, py {e['py', 2]}")
    g.run(60)
    for hp, ground in ((3, True), (3, False)):     # con poca vida le queda 1; sin su suelo firme, muere
        e["hp"], e["invuln"] = hp, 0
        for _ in range(200):
            hold(g, 1, *(["RIGHT"] if e["py", 2] == FLOOR else []))
            if not ground and e["py", 2] > FLOOR:
                e["safe_x", 2] = col(9, 8) + 4         # como si el suelo firme se hubiera derretido
            if e["hp"] != hp or e["dead_timer"]:
                break
        if ground:
            check(e["hp"] == 1 and not e["dead_timer"], f"en EASY una caída quita una vida: vida {e['hp']}")
            g.run(100)
        else:
            check(e["dead_timer"], "sin suelo al que volver, caer no la derrota")


def picture(g):
    """La pantalla de juego sin sprites: lo que hay en la nametable."""
    e = g.e
    shown = e["ppumask"]
    e["ppumask"] = 0x0A
    g.run(2)
    data = bytes(e.raw[0])
    e["ppumask"] = shown
    g.run(1)
    return data


def test_menu_clean(g, states):
    """El menú se abre y se cierra en diez puntos sin dejar restos, y cambia de voz."""
    e = g.e
    for level, xs in ((ROOM, (80, 330, 700, 1000, 1500)), (1, (90, 420, 800, 1300, 1700))):
        start = start_level(g, states, level)
        for x in xs:
            e.load(start)
            travel(g, x)
            e["hint_t"] = 1                 # el consejo del principio se cierra solo antes de mirar
            hold(g, 3)
            e["pal_dirty"] = 1
            g.run(2)
            voice = e["voice"]
            before = picture(g)
            e.press("START", 14)
            check(e["state"] == MENU and e["menu_step"] == 6, "el menú no se abre")
            opened = picture(g)
            check(opened != before, "la ventana no se ve")
            if e["voice_count"] > 1:
                for _ in range(e["voice_count"] + 2):      # las voces, BREEZE y el bote
                    e.press("DOWN", 3)
            check((e["voice"], e["suit"]) == (voice, 0), "abajo no da la vuelta a la lista")
            e.press("START", 14)
            check(e["state"] == PLAY, "el menú no se cierra")
            after = picture(g)
            check(after == before, f"el menú deja restos en el nivel {level}, x={x}")
    at(g, states, col(0, 2))
    colors = []
    e.press("START", 14)
    for want in (1, 2, 3, 4, 5, 0):
        e.press("DOWN", 4)
        check(e["voice"] == want, f"abajo elige la voz {e['voice']}, no la {want}")
        colors.append(e[e.symbols["pal_buf"] + 18])
    check(len(set(colors)) == 6, f"Aria no cambia de color: {colors}")
    e.press("UP", 4)
    check(e["voice"] == 5, "arriba no da la vuelta")
    e.press("A", 14)
    check(e["state"] == PLAY and e["voice"] == 5, "A no cierra el menú")


def test_busy_frame(g, states):
    """El peor caso: ocho balas, cinco enemigos y disparos sin parar, con cada voz, sin perder un cuadro."""
    e = g.e
    worst = 0
    for voice in range(6):
        at(g, states, col(1, 4), voice)
        x = e["px", 2]
        for i in range(5):
            put_enemy(g, (WALKER, DRONE, TURRET, GUARD, WALKER)[i], x + 50 + 24 * i, (FLOOR + 12, 90, 156, 144, FLOOR + 12)[i], hp=200, slot=i)
        lag = e["lag_count"]
        for n in range(150):
            e["invuln"], e["energy"] = 60, 16
            for i in range(8):
                if not e[e.symbols["e_type"] + i]:
                    put_bullet(g, i, 1 + (i + n) % 5, x - 60 + 30 * i, 60 + 10 * i, 128)
            if n % 40 == 5:
                e["charge"] = e["charge_full"]
            g.run(1, *(["B"] if n % 6 < 3 else []), *(["RIGHT"] if n % 30 < 15 else ["LEFT"]))
        worst = max(worst, e["lag_count"] - lag)
        if voice == WIND:
            g.shot("sala_lleno")
    check(worst <= 1, f"se pierden {worst} cuadros de 150")
    return f"{worst} cuadros perdidos con la voz que más"


def test_block_queue(g, states):
    """Veinte columnas cambiadas en el mismo cuadro: todas vuelven a subir a la pantalla."""
    at(g, states, col(1, 2))
    e, sym = g.e, g.e.symbols
    slots = [e.ram[sym["col_slot"] + i] for i in range(32)]
    columns = [c for c in slots if c < 192][:20]
    check(len(columns) == 20, f"solo hay {len(columns)} columnas puestas")
    cpu = frozen(g)
    before = bytes(cpu.mem)
    for column in columns:
        cpu.mem[sym["cy"]], cpu.mem[sym["cy"] + 1] = 20, 0
        cpu.mem[sym["cx"]], cpu.mem[sym["cx"] + 1] = column * 16 & 255, column * 16 >> 8
        cpu.call("block_set", a=1)
    for at_ in [*range(0x100), *range(0x200, 0x800), *range(0x6000, 0x8000)]:      # sin la pila de la consola
        if cpu.mem[at_] != before[at_]:
            e[at_] = cpu.mem[at_]
    sent = set()
    for _ in range(40):
        hold(g, 1)
        if e["col_pending"]:
            low, high = e["col_addr_lo"], e["col_addr_hi"]
            sent.add((high >> 2 & 1) * 16 + (low & 31) // 2)
    lost = [c for c in columns if c % 32 not in sent]
    check(not lost, f"se quedan sin subir las columnas {lost}")


GROUPS = [(test_damage_table,), (test_boss_is_hit, test_energy, test_fire, test_ice, test_wind),
          (test_thunder, test_water, test_ground_blocks, test_wind_blocks, test_water_blocks, test_deadly_blocks),
          (test_platform, test_own_bullets, test_elements_shield, test_difficulty), (test_menu_clean, test_busy_frame), (test_block_queue,)]
