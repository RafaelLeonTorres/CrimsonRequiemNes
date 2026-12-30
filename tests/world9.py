"""Los enemigos del nivel 9, la campana, los conductores, el espejo y las paletas de las salas."""
from foes import *  # noqa: F401,F403

LEVEL = 9
WHEEL = (FIRE, ICE, WIND, THUNDER, WATER)
DARK = {FIRE: 0x16, ICE: 0x11, WIND: 0x1A, THUNDER: 0x18, WATER: 0x02}
LIGHT = {FIRE: 0x27, ICE: 0x31, WIND: 0x2A, THUNDER: 0x28, WATER: 0x12}
CONDUCTORS = (6 * 16 + 7, 6 * 16 + 3, 6 * 16 + 12)      # por orden de velas: una, dos y tres
GRATE = 6 * 16 + 13


def var(g, name, n=None):
    at = g.e.symbols["world9." + name]
    if n is None:
        return g.e[at]
    g.e[at] = n


def bell(g, frames=0, elem=None):
    """Pone la campana a esos cuadros de la última campanada."""
    at = g.e.symbols["world9.bell_t"]
    g.e[at], g.e[at + 1] = frames & 255, frames >> 8
    if elem is not None:
        var(g, "bell_elem", elem)


def block(g, name):
    return g.e.symbols["world9.BLOCK_" + name]


def cell(g, col, row):
    return g.e[0x6000 + col * 16 + row]


def bullets(g):
    """Las balas enemigas: (x, y, vx con signo, hueco)."""
    s, e = g.e.symbols, g.e
    return [(e[s["e_x"] + i] + 256 * e[s["e_xh"] + i], e[s["e_y"] + i], (e[s["e_vxh"] + i] ^ 128) - 128, i)
            for i in range(EBULLETS) if e[s["e_type"] + i]]


def hit_by(g, frames, jump_at=None, held=20, voice=CRIMSON):
    """Lo que pierde Aria en esos cuadros, sin moverse o saltando en ese."""
    e, total = g.e, 0
    use(g, voice)
    e["invuln"] = 0
    for k in range(frames):
        before = e["hp"]
        g.run(1, *(("A",) if jump_at is not None and jump_at <= k < jump_at + held else ()))
        total += before - e["hp"]
    return total


def test_table(g, states):
    stage(g, states, LEVEL)
    names = ("box_ox", "box_oy", "box_w", "box_h", "foe_hp", "foe_elem")
    want = {"E": [4, 2, 16, 30, 3, 0], "D": [2, 2, 12, 13, 2, 0], "N": [3, 0, 10, 16, 1, 0], "O": [1, 0, 14, 32, 3, 0],
            "Q": [4, 2, 16, 30, 4, 0], "X": [1, 1, 14, 31, 1, 0]}
    for letter, row in want.items():
        got = [g.level_data(n, 11)[kind(letter) - 1] for n in names]
        check(got == row, f"{letter} tiene {dict(zip(names, got))}")


# ---------------------------------------------------------- la campana

def test_bell(g, states):
    """Cada 300 cuadros suena y la guardia, la gárgola y la armadura pasan al siguiente; también las recién puestas y las heladas."""
    stage(g, states, LEVEL)
    guard = foe(g, "E", 90)
    armor = put_enemy(g, kind("Q"), g.e["px", 2] - 60, 144, hp=4, slot=1, o_spawn=0xFE)
    singer = foe(g, "O", -90, slot=2)
    bell(g, 0, FIRE)
    seen = [FIRE]
    for n in range(1, 6 * 300 + 1):
        g.e["invuln"] = 60
        g.run(1)
        now = var(g, "bell_elem")
        if now != seen[-1]:
            check(n % 300 == 0, f"suena en el cuadro {n}")
            seen.append(now)
    check(seen == [*WHEEL, FIRE, ICE], f"la rueda va {seen}")
    check(guard("o_elem") == ICE and armor("o_elem") == ICE, f"guardia {guard('o_elem')}, armadura {armor('o_elem')}")
    check(singer("o_elem") == 0, "al cantor no le toca")
    gargoyle = put_enemy(g, kind("D"), g.e["px", 2] + 60, 48, slot=3, o_spawn=0xFE)
    g.run(2)
    check(gargoyle("o_elem") == ICE, f"la recién puesta lleva {gargoyle('o_elem')}")
    guard = foe(g, "E", 90, o_ice=200)
    g.run(2)
    check(guard("o_elem") == ICE, f"helada lleva {guard('o_elem')}")


def test_bell_colors(g, states):
    """sprites 3 con el color del elemento, y 30 cuadros antes parpadea con el que viene."""
    stage(g, states, LEVEL)
    pal = g.e.symbols["pal_buf"]
    for elem in WHEEL:
        bell(g, 0, elem)
        g.run(3)
        check((g.e[pal + 30], g.e[pal + 31]) == (DARK[elem], LIGHT[elem]), f"{VOICES[elem]}: {g.e[pal + 30]:02X} {g.e[pal + 31]:02X}")
    bell(g, 200, FIRE)
    seen = []
    for n in range(201, 300):
        g.run(1)
        seen.append((n, g.e[pal + 30]))
    early = {c for n, c in seen if n < 270}
    late = {c for n, c in seen if n >= 271}
    check(early == {DARK[FIRE]}, f"antes del aviso se ve {early}")
    check(late == {DARK[FIRE], DARK[ICE]}, f"en el aviso se ve {late}")
    changes = sum(a[1] != b[1] for a, b in zip(seen, seen[1:]))
    check(changes >= 6, f"parpadea {changes} veces")


def test_bell_elements(g, states):
    """El elemento de la campana cuenta: la voz que lo vence quita el doble y la suya, nada."""
    for letter, dy, fields in (("E", 12, {"o_state": 1}), ("Q", 12, {}), ("D", 6, {})):
        for elem in (FIRE, THUNDER):
            double = next(v for v, loser in BEATS.items() if loser == elem)
            for voice, lose in ((CRIMSON, 1), (double, 2), (elem, 0)):
                stage(g, states, LEVEL)
                bell(g, 0, elem)
                read = foe(g, letter, 90, o_hp=6, **fields)
                use(g, voice)
                g.run(1)
                shoot(g, read, dy)
                check(6 - read("o_hp") == lose, f"{letter} de {VOICES[elem]} con {VOICES[voice]} pierde {6 - read('o_hp')}")


# ---------------------------------------------------------- E

def test_guard(g, states):
    """El guardián de siempre: escudo de frente, el cargado lo rompe, se gira en 30 cuadros y no cae a los fosos."""
    stage(g, states, LEVEL)
    read = foe(g, "E", 90)
    shoot(g, read, 12)
    check(read("o_hp") == 3, f"con escudo le quedan {read('o_hp')}")
    check(watch(g, ("E0", "E1"), 40) == {"E0", "E1"}, "no anda con el escudo")
    g.shot("w9-guardia")
    special(g, 60)
    check(read("o_state") == 1 and read("o_hp") == 3, f"el cargado: estado {read('o_state')}, vida {read('o_hp')}")
    check(watch(g, ("E2", "E3"), 60) == {"E2", "E3"}, "no anda sin el escudo")
    got = hits_to_kill(g, read, "E", 12)
    check(got == 3, f"aguanta {got}")
    for aria, o_dir, want in ((13, 1, (-6, 2)), (25, 0, (26, 30))):       # ni se tira al foso ni atraviesa el muro
        stage(g, states, LEVEL, PEN)
        g.e["px", 2] = (STAGE + aria) * 16
        read = put_enemy(g, kind("E"), (STAGE + 19) * 16, 144, hp=3, direction=o_dir)
        for _ in range(500):
            pinned(g, 1)
        at = left(read) - (STAGE + 18) * 16
        check(read("o_type") == kind("E") and want[0] <= at <= want[1], f"queda en {at}")
    stage(g, states, LEVEL)
    read = foe(g, "E", 60, o_dir=0)
    n = 0
    while read("o_dir") == 0 and n < 60:
        g.run(1)
        n += 1
    check(n == 30, f"tarda {n} en girarse")
    stage(g, states, LEVEL)
    foe(g, "E", -2)
    g.run(2)
    check(lost(g) == 3, f"al tocarlo quita {lost(g)}")


# ---------------------------------------------------------- D

def gargoyle(g, states, dx=30, y=80):
    stage(g, states, LEVEL)
    return put_enemy(g, kind("D"), g.e["px", 2] + dx, y, hp=2, o_spawn=0xFE)


def test_gargoyle(g, states):
    """De piedra hasta que Aria pasa por debajo; 24 cuadros de aviso, se tira, espera y vuelve a su sitio."""
    read = gargoyle(g, states, dx=60)
    x = left(read)
    pinned(g, 60)
    check(read("o_state") == 0 and left(read) == x and read("o_y") == 80, "se mueve con Aria lejos")
    check(oam(g, "D0"), "quieta no es de piedra")
    g.shot("w9-gargola")
    read = gargoyle(g, states)
    x = left(read)
    n = during(g, read, 1)
    check(23 <= n <= 25, f"avisa {n} cuadros")
    lowest = 80
    for _ in range(90):
        pinned(g, 1)
        lowest = max(lowest, read("o_y"))
        if read("o_state") == 3:
            break
    check(read("o_state") == 3 and lowest == 160 and left(read) < x - 10, f"baja a {lowest}, x {left(read) - x}")
    n = during(g, read, 3)
    check(29 <= n <= 31, f"espera {n}")
    g.e["px", 2] -= 100
    pinned(g, 160)
    check((read("o_state"), left(read), read("o_y")) == (0, x, 80), f"no vuelve: {read('o_state')}, {left(read) - x}, {read('o_y')}")
    for dx, wakes in ((38, True), (39, False), (-43, True), (-44, False)):
        read = gargoyle(g, states, dx)
        pinned(g, 3)
        check((read("o_state") == 1) == wakes, f"a {dx} px: estado {read('o_state')}")
    read = gargoyle(g, states, 20, 170)
    pinned(g, 10)
    check(read("o_state") == 0, "despierta con Aria por encima")


def test_gargoyle_hurts(g, states):
    """Quieta, la caída quita 3; andando en cuanto avisa se libra."""
    read = gargoyle(g, states)
    got = hit_by(g, 80)
    check(got == 3, f"quita {got}")
    read = gargoyle(g, states)
    e = g.e
    g.run(2)
    check(read("o_state") == 1, "no avisa")
    g.run(10)
    e["invuln"] = 0
    for _ in range(80):
        g.run(1, "LEFT")
    check(lost(g) == 0, f"andando desde el aviso pierde {lost(g)}")
    read = gargoyle(g, states)
    dies(g, states, LEVEL, "D", 6, 2, y=120, o_state=3, o_aux=1, o_timer=250)


# ---------------------------------------------------------- N

def chandelier(g, states, dx=20, y=64):
    stage(g, states, LEVEL)
    return put_enemy(g, kind("N"), g.e["px", 2] + dx, y, hp=1, o_spawn=0xFE)


def test_chandelier(g, states):
    """Tiembla 24 cuadros, cae a plomo y se rompe en el suelo."""
    read = chandelier(g, states, 60)
    pinned(g, 40)
    check(read("o_state") == 0 and read("o_y") == 64, "cae con Aria lejos")
    check(watch(g, ("N0", "N1"), 30) == {"N0", "N1"}, "las velas no se mueven")
    read = chandelier(g, states)
    x = left(read)
    n = during(g, read, 1)
    check(23 <= n <= 25 and read("o_y") <= 66, f"avisa {n}, y={read('o_y')}")
    g.shot("w9-candelabro")
    for _ in range(80):
        if read("o_type") != kind("N"):
            break
        check(left(read) == x, "no cae a plomo")
        low = read("o_y")
        pinned(g, 1)
    check(read("o_type") != kind("N") and low >= 150, f"no se rompe en el suelo: se queda en {low}")
    check(FX_SPARK in fx(g), "se rompe sin chispa")
    chandelier(g, states, 0)
    got = hit_by(g, 80)
    check(got == 2, f"quita {got}")
    chandelier(g, states, 6)
    g.run(8)
    for _ in range(80):
        g.run(1, "LEFT")
    check(lost(g) == 0, f"apartándose pierde {lost(g)}")
    dies(g, states, LEVEL, "N", 6, 1, y=120, o_state=1, o_timer=250)


# ---------------------------------------------------------- O

def test_singer(g, states):
    """Canta 180 cuadros y toma aire 60; no ataca; aguanta 3 y al tocarlo quita 2."""
    stage(g, states, LEVEL)
    read = foe(g, "O", 80)
    g.run(1)
    check(var(g, "singing") == 1, "no canta nada más salir")
    log = []
    for _ in range(600):
        pinned(g, 1)
        log.append((read("o_state"), var(g, "singing")))
    runs, last, n = [], log[0][0], 0
    for state, _ in log:
        if state != last:
            runs.append((last, n))
            last, n = state, 0
        n += 1
    check(runs[1:4] == [(1, 60), (0, 180), (1, 60)], f"turnos {runs}")
    wrong = sum(sings != (state == 0) for state, sings in log)
    check(wrong <= 6, f"{wrong} cuadros en los que protege sin cantar, o al revés")
    check(not bullets(g), "el cantor dispara")
    stage(g, states, LEVEL)
    foe(g, "O", 80)
    check(watch(g, ("O1", "O2", "note0"), 80) == {"O1", "O2", "note0"}, "no se le ve cantar")
    g.shot("w9-cantor")
    stage(g, states, LEVEL)
    read = foe(g, "O", 80, o_state=1, o_aux=1, o_timer=200)
    check(watch(g, ("O0", "note0"), 20) == {"O0"}, "tomando aire sigue la nota")
    stage(g, states, LEVEL)
    foe(g, "O", -2)
    g.run(2)
    check(lost(g) == 2, f"al tocarlo quita {lost(g)}")
    dies(g, states, LEVEL, "O", 12, 3)


def test_singer_guards(g, states):
    """Mientras uno canta en pantalla a los demás no les entra nada, ni el especial; a él sí."""
    for letter, dy, fields in (("E", 12, {"o_state": 1}), ("Q", 12, {}), ("D", 6, {}), ("N", 6, {"o_state": 1, "o_timer": 250, "o_y": 140}), ("X", 14, {})):
        for how in ("tap", "special"):
            stage(g, states, LEVEL)
            read = foe(g, letter, 60, **fields)
            singer = foe(g, "O", -90, slot=1)
            g.run(2)
            hp = read("o_hp")
            if how == "tap":
                shoot(g, read, dy)
            else:
                special(g, 50)
            check(read("o_type") == kind(letter) and read("o_hp") == hp, f"{letter} ({how}) con cantor: vida {read('o_hp')} de {hp}")
            if how == "tap":
                check(not bullets(g) or letter == "Q", f"{letter}: con cantor hay balas {bullets(g)}")
            check(singer("o_hp") == 3, "al cantor de atrás le han dado")
    for fields, why in (({"o_state": 1, "o_timer": 200, "o_aux": 1}, "toma aire"), ({"o_ice": 200, "o_aux": 1}, "está helado")):
        stage(g, states, LEVEL)
        read = foe(g, "Q", 60)
        foe(g, "O", -90, slot=1, **fields)
        g.run(2)
        shoot(g, read, 12)
        check(read("o_hp") == 3, f"el cantor {why} y aun así protege: {read('o_hp')}")
    stage(g, states, LEVEL)
    read = foe(g, "Q", 60)
    put_enemy(g, kind("O"), g.e["px", 2] - 160, 144, hp=3, slot=1, o_spawn=0xFE)
    g.run(2)
    shoot(g, read, 12)
    check(read("o_hp") == 3, f"protege desde fuera de la pantalla: {read('o_hp')}")
    stage(g, states, LEVEL)
    read = foe(g, "Q", 60)
    singer = foe(g, "O", -90, slot=1)
    g.run(2)
    g.e[g.e.symbols["o_type"] + 1] = 0
    g.run(2)
    shoot(g, read, 12)
    check(read("o_hp") < 4, "muerto el cantor, sigue protegiendo")


# ---------------------------------------------------------- Q

def armor(g, states, dx=-60, facing=0, y=144):
    """Una armadura a dx de Aria, mirando a facing (0 = derecha): con dx < 0 y 0, Aria la tiene delante de ella."""
    stage(g, states, LEVEL)
    return put_enemy(g, kind("Q"), g.e["px", 2] + dx, y, hp=4, direction=facing, o_spawn=0xFE)


def test_armor(g, states):
    """Un adorno hasta que Aria la deja atrás, de 24 a 112 px: cruje 30 cuadros, se vuelve y lanza la alabarda."""
    for dx, facing, wakes in ((-60, 1, True), (60, 0, True), (-60, 0, False), (60, 1, False), (-24, 1, False), (-40, 1, True), (-106, 1, True), (-130, 1, False)):
        read = armor(g, states, dx, facing)
        pinned(g, 4)
        check((read("o_state") == 1) == wakes, f"a {dx} px mirando {facing}: estado {read('o_state')}")
    read = armor(g, states, -60, 1, y=90)
    pinned(g, 4)
    check(read("o_state") == 0, "despierta sin Aria a su altura")
    read = armor(g, states, -60, 0)
    pinned(g, 30)
    check(read("o_state") == 0 and oam(g, "Q0"), "quieta se mueve")
    g.e["invuln"] = 0
    read = armor(g, states, -10, 0)
    pinned(g, 1)
    check(lost(g) == 0, "tocarla quieta duele")
    read = armor(g, states, -60, 1)
    n = during(g, read, 1)
    check(29 <= n <= 31, f"cruje {n}")
    shot = bullets(g)
    check(len(shot) == 1 and shot[0][2] > 0 and read("o_dir") == 0, f"lanza {shot}, mira {read('o_dir')}")
    pinned(g, 6)
    check(oam(g, "Q1"), "no se ve sin la alabarda")
    g.shot("w9-armadura")
    n = 6 + during(g, read, 2, 200)
    check(148 <= n <= 151, f"queda desarmada {n}")
    pinned(g, 55)
    check(read("o_state") == 0, "no respeta el descanso")
    pinned(g, 12)
    check(read("o_state") == 0, "despierta teniéndola ya delante")
    g.e["px", 2] -= 120
    pinned(g, 4)
    check(read("o_state") == 1, "no vuelve a lanzar")
    dies(g, states, LEVEL, "Q", 12, 4)


def test_halberd(g, states):
    """La alabarda quita 2, a la altura del pecho: saltando se libra con 8 cuadros de margen."""
    armor(g, states, -90, 1)
    start = g.e.save()
    got = hit_by(g, 120)
    check(got == 2, f"quita {got}")
    free = []
    for at in range(20, 80):
        g.e.load(start)
        if not hit_by(g, 120, jump_at=at):
            free.append(at)
    check(len(free) >= 8, f"solo se salta en {len(free)} cuadros")


# ---------------------------------------------------------- X y foe_reflect

def mirror(g, states, dx=60):
    stage(g, states, LEVEL)
    return foe(g, "X", dx)


def test_reflect(g, states):
    """El toque vuelve como bala enemiga hacia quien disparó, a 3 px por cuadro, y el espejo no se entera."""
    for dx, sdir, sign in ((60, 0, -3), (-60, 1, 3)):
        read = mirror(g, states, dx)
        put_shot(g.e, 0, 1, left(read) + (-10 if sdir == 0 else 24), read("o_y") + 14)
        g.e["s_dir"] = sdir
        for _ in range(12):
            g.run(1)
            if bullets(g):
                break
        shot = bullets(g)
        check(len(shot) == 1 and shot[0][2] == sign and not g.e["s_type"], f"disparo hacia {sdir}: vuelve {shot}")
        check(read("o_type") == kind("X") and read("o_hp") == 1, "el toque lo daña")
        check(abs(shot[0][0] - left(read)) <= 24, f"vuelve desde x={shot[0][0]}, y el espejo está en {left(read)}")
        g.shot("w9-espejo")
        e = g.e
        e["invuln"] = 0
        g.run(40)
        check(lost(g) > 0, "lo devuelto no hace daño")
    for voice in (FIRE, ICE, WIND, THUNDER, WATER):
        read = mirror(g, states)
        use(g, voice)
        g.run(1)
        shoot(g, read, 14)
        check(read("o_type") == kind("X"), f"el toque de {VOICES[voice]} lo rompe")


def test_mirror_breaks(g, states):
    """Cualquier especial lo rompe: el cargado, el arranque de FIRE, el torbellino y los rayos."""
    for voice in (CRIMSON, FIRE, ICE, WIND, THUNDER, WATER):
        read = mirror(g, states, 24 if voice == WIND else 50)       # el torbellino solo llega alrededor de ella
        use(g, voice)
        special(g)
        for _ in range(90):
            g.e["invuln"] = 60
            g.run(1)
            if read("o_type") != kind("X"):
                break
        check(read("o_type") != kind("X"), f"el especial de {VOICES[voice]} no lo rompe")


# ---------------------------------------------------------- los conductores

def light(g, col):
    """Un toque de THUNDER contra ese conductor, desde su izquierda."""
    put_shot(g.e, 0, 1, col * 16 - 8, 164)
    use(g, THUNDER)
    g.run(8)


def at_conductors(g, states):
    key = "conductores"
    if key not in states:
        e = g.e
        e.load(start_level(g, states, LEVEL, checkpoint=2))
        for i in range(64):
            e[e.symbols["spawn_state"] + i] = 3
        travel(g, 6 * 256 + 112)
        e["px", 2], e["py", 2] = 6 * 256 + 112, 40
        states[key] = e.save()
    g.e.load(states[key])


def test_conductors(g, states):
    """Por orden de velas: a destiempo se apagan los tres; bien, se abre la reja."""
    at_conductors(g, states)
    lit, off = block(g, "conductor_lit"), block(g, "conductor")
    grate = block(g, "grate")
    check([cell(g, c, 10) for c in CONDUCTORS] == [off] * 3 and cell(g, GRATE, 10) == grate, "no está el puzle")
    light(g, CONDUCTORS[0])
    check(cell(g, CONDUCTORS[0], 10) == lit and var(g, "step") == 1, f"el primero: paso {var(g, 'step')}")
    g.run(30)
    light(g, CONDUCTORS[2])
    check(cell(g, CONDUCTORS[2], 10) == lit, "no se ve encendido antes de fallar")
    g.run(60)
    check([cell(g, c, 10) for c in CONDUCTORS] == [off] * 3 and var(g, "step") == 0, f"no se apagan: paso {var(g, 'step')}")
    check(cell(g, GRATE, 10) == grate, "la reja se ha abierto")
    for c in CONDUCTORS:
        light(g, c)
    g.run(30)
    check([cell(g, GRATE, r) for r in range(0, 11)].count(grate) == 0, f"la reja sigue: {[cell(g, GRATE, r) for r in range(11)]}")
    check([cell(g, c, 10) for c in CONDUCTORS] == [lit] * 3, "no quedan encendidos")


# ---------------------------------------------------------- las paletas y el borde de página

def test_room_colors(g, states):
    """El color de la urna que se ve cambia con la sala, y en la de las cinco se ven los cinco."""
    e = g.e
    e.load(start_level(g, states, LEVEL))
    for i in range(64):
        e[e.symbols["spawn_state"] + i] = 3
    pal = e.symbols["pal_buf"]
    for x, want in ((100, (0x16, 0x26, 0x06, 0x15)), (672, (0x2C, 0x26, 0x06, 0x15)), (1008, (0x2A, 0x26, 0x06, 0x15)),
                    (1536, (0x28, 0x26, 0x06, 0x15)), (2128, (0x12, 0x26, 0x06, 0x15)), (2784, (0x2C, 0x2A, 0x28, 0x12))):
        travel(g, x)
        g.run(3)
        got = tuple(e[pal + i] for i in (2, 3, 9, 10))
        check(got == want, f"en x={x}: {[hex(c) for c in got]}")


def test_far(g, states):
    """La gárgola cruza de página en los dos sentidos y vuelve a su sitio."""
    stage(g, states, LEVEL)
    e = g.e
    edge = (e["px", 2] + 128) // 256 * 256
    for start, aria in ((edge + 4, edge - 30), (edge - 16, edge + 18)):
        stage(g, states, LEVEL)
        e["px", 2] = aria
        read = put_enemy(g, kind("D"), start, 80, hp=2, o_spawn=0xFE)
        xs, dived = [], False
        for _ in range(450):
            dived |= read("o_state") == 3
            pinned(g, 1, px=aria if not dived else aria + (100 if aria > start else -100))
            xs.append(left(read))
        check(min(xs) < edge <= max(xs) or (start - edge) * (xs[40] - edge) <= 0, f"de {start} no cruza: {min(xs)}..{max(xs)}")
        check(xs[-1] == start and read("o_y") == 80 and read("o_state") == 0, f"no vuelve a {start}: {xs[-1]}")


def test_guard_page(g, states):
    """El guardia sigue andando al pasar de una página a otra, en los dos sentidos."""
    stage(g, states, LEVEL)
    edge = (g.e["px", 2] + 128) // 256 * 256
    for start, aria, facing in ((edge - 10, edge + 60, 0), (edge + 6, edge - 60, 1)):
        stage(g, states, LEVEL)
        read = put_enemy(g, kind("E"), start, 144, hp=3, o_spawn=0xFE, o_state=1, o_dir=facing)
        pinned(g, 40, px=aria)
        check(abs(left(read) - start - (-30 if facing else 30)) <= 4, f"de {start} acaba en {left(read)}")


def test_respawn(g, states):
    """Al morir se rehacen la reja y los conductores y la campana vuelve a empezar; del menú se vuelve con el mismo color."""
    pal = g.e.symbols["pal_buf"]
    for checkpoint in (0, 1, 2, 3):
        at_conductors(g, states)
        for c in CONDUCTORS:
            light(g, c)
        g.run(30)
        bell(g, 280, THUNDER)
        g.run(2)
        g.die(checkpoint)
        g.run(60)
        e = g.e
        check(var(g, "step") == 0 and var(g, "bell_elem") == FIRE, f"baliza {checkpoint}: paso {var(g, 'step')}, campana {var(g, 'bell_elem')}")
        check((e[pal + 30], e[pal + 31]) == (DARK[FIRE], LIGHT[FIRE]), f"baliza {checkpoint}: {e[pal + 30]:02X} {e[pal + 31]:02X}")
    at_conductors(g, states)
    check([cell(g, c, 10) for c in CONDUCTORS] == [block(g, "conductor")] * 3, "no empiezan apagados")
    bell(g, 0, WIND)
    g.run(2)
    g.run(2, "START")
    g.run(60)
    g.run(2, "START")
    g.run(60)
    check(g.e["state"] == PLAY and var(g, "bell_elem") == WIND, f"estado {g.e['state']}, campana {var(g, 'bell_elem')}")
    check((g.e[pal + 30], g.e[pal + 31]) == (DARK[WIND], LIGHT[WIND]), f"del menú: {g.e[pal + 30]:02X} {g.e[pal + 31]:02X}")
