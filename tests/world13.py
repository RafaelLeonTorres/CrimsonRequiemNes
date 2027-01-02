"""Nivel 13, Lacrimosa: el agua que sube y baja, la estatua, el banco vivo, la medusa, el nubarrón y la pila."""
from game import *  # noqa: F401,F403
from foes import *  # noqa: F401,F403

LEVEL = 13
LOW, HIGH = 0, 1
# agua: primera y última columna, y su número en level_vars
COIL1, BASIN4, COIL6, BASIN8 = (17, 24, 0), (65, 77, 1), (97, 107, 2), (129, 142, 3)


def block(g, name):
    return g.e.symbols[f"world13.BLOCK_{name}"]


def var(g, n, value=None):
    at = g.e.symbols["level_vars"] + n
    if value is not None:
        g.e[at] = value
    return g.e[at]


def high(g, w):
    return var(g, 24 + w)


def waving(g, w):
    return var(g, 28 + w)


def cell(g, col, row):
    return g.e[0x6000 + col * 16 + row]


def rows(g, col):
    return [cell(g, col, r) for r in (8, 9, 10)]


def at(g, states, col, x=3):
    """El nivel de verdad, con Aria en el suelo de esa columna y sin enemigos."""
    if LEVEL not in states:
        states[LEVEL] = start_level(g, states, LEVEL)
    g.e.load(states[LEVEL])
    travel(g, col * 16 + x)
    hold(g, 40)
    g.e["invuln"], g.e["hp"] = 0, g.e["max_hp"]


def settle(g, w, limit=80):
    """Cuadros que tarda la ola en terminar."""
    for n in range(limit):
        if not waving(g, w[2]):
            return n
        g.run(1)
    check(False, "la ola no termina")


def shoot_voice(g, voice, facing="RIGHT", frames=30, *extra):
    use(g, voice)
    g.run(1, facing)
    g.run(1, "B", *extra)
    g.run(frames)


def test_water_start(g, states):
    """El mapa empieza como dice el plan: seca la del primer conductor y llenas las otras tres, con sus restos atascados."""
    at(g, states, 3)
    check([high(g, w) for w in range(4)] == [0, 1, 1, 1], f"alturas {[high(g, w) for w in range(4)]}")
    top, body, jam = block(g, "water_top"), block(g, "water"), block(g, "jam")
    check(rows(g, 66) == [top, body, body], f"la columna 66 es {rows(g, 66)}")
    check(rows(g, 98) == [block(g, "live_top"), block(g, "live"), block(g, "live")], f"la 98 es {rows(g, 98)}")
    check(rows(g, 74)[1:] == [jam, jam] and rows(g, 106) == [jam] * 3 and rows(g, 141)[1:] == [jam, jam], "faltan restos")
    check(top not in rows(g, 20), "la primera empieza seca")


def test_coil(g, states):
    """Un toque de THUNDER al conductor llena la nave, una columna por cuadro, con el banco a flote y sin un cuadro perdido."""
    e, a, z = g.e, COIL1[0], COIL1[1]
    at(g, states, 21)
    before = {c: rows(g, c) for c in range(a - 1, z + 2)}
    shoot_voice(g, CRIMSON)
    check(not waving(g, 0) and high(g, 0) == LOW, "CRIMSON mueve el agua")
    shoot_voice(g, THUNDER, frames=0)
    lag = e["lag_count"]
    for _ in range(40):
        g.run(1)
        if waving(g, 0):
            break
    check(waving(g, 0), "THUNDER no lanza la ola")
    seen = [waving(g, 0)]
    while waving(g, 0):
        g.run(1)
        seen.append(waving(g, 0))
        check(len(seen) < 20, "la ola no termina")
    check(seen == list(range(seen[0], z + 2)) + [0] and seen[0] <= a + 2, f"no va columna a columna: {seen}")
    g.run(30)
    check(e["lag_count"] == lag, f"{e['lag_count'] - lag} cuadros perdidos")
    top, body = block(g, "water_top"), block(g, "water")
    for c in range(a, z + 1):
        want = [block(g, "pew") if 18 <= c <= 24 else top, body, body]
        check(rows(g, c) == want, f"columna {c}: {rows(g, c)}")
    check(rows(g, a - 1) == before[a - 1] and rows(g, z + 1)[:2] == before[z + 1][:2], "se sale de su sitio")
    check(cell(g, 25, 10) == block(g, "coil_on") and high(g, 0) == HIGH, "el conductor no queda encendido")
    shoot_voice(g, THUNDER)
    check(not waving(g, 0) and high(g, 0) == HIGH, "un conductor encendido la vuelve a mover")


def test_coil_drain(g, states):
    """El conductor del desagüe vacía el agua electrificada y se lleva los restos; sin él no se pasa."""
    e, jam = g.e, block(g, "jam")
    at(g, states, 99)
    e["invuln"] = 255
    g.run(200, "RIGHT")
    check(e["px", 2] < 106 * 16, f"pasa por los restos: x={e['px', 2]}")
    at(g, states, 95)
    e["py", 2] = 148
    g.run(10)
    before = rows(g, 112)
    shoot_voice(g, THUNDER, frames=2)
    check(waving(g, 2), "el segundo conductor no lanza la ola")
    settle(g, COIL6)
    check(high(g, 2) == LOW and cell(g, 96, 10) == block(g, "coil_on"), "no baja")
    for c in range(COIL6[0], COIL6[1] + 1):
        got = rows(g, c)
        check(not {jam, block(g, "live"), block(g, "live_top")} & set(got), f"columna {c}: queda {got}")
    check(rows(g, 112) == before, "toca el agua de otro tramo")


def test_basin(g, states):
    """Un toque de WATER a la pila baja el agua de su tramo y otro la sube; las demás voces rebotan y no la rompen."""
    e, jam, body = g.e, block(g, "jam"), block(g, "water")
    at(g, states, 68)
    read = foe(g, "Z", -40, o_hp=1)
    e["invuln"] = 0
    for voice in (CRIMSON, FIRE, ICE, WIND, THUNDER):
        shoot_voice(g, voice, "LEFT", 50)
        check(high(g, 1) == HIGH and not waving(g, 1), f"la voz {voice} mueve el agua")
        check(read("o_type") == kind("Z") and read("o_hp") == 1 and not read("o_ice"), f"la voz {voice} daña la pila")
    shoot_voice(g, WATER, "LEFT", 4)
    lag = e["lag_count"]
    for _ in range(30):
        g.run(1)
        if waving(g, 1):
            break
    check(waving(g, 1), "WATER no la mueve")
    settle(g, BASIN4)
    check(high(g, 1) == LOW and e["lag_count"] == lag, "no baja, o pierde cuadros")
    check(body not in rows(g, 70) and jam not in rows(g, 74), f"queda agua: {rows(g, 70)} {rows(g, 74)}")
    g.run(50)
    shoot_voice(g, WATER, "LEFT", 20)
    settle(g, BASIN4)
    check(high(g, 1) == HIGH and rows(g, 70)[1] == body and rows(g, 74)[1:] == [jam, jam], "no sube")
    check(read("o_hp") == 1, "pierde vida")
    check(lost(g) == 0, "la pila hace daño")


def test_basin_twice(g, states):
    """Una gota que la atraviesa no la cambia dos veces."""
    at(g, states, 68)
    foe(g, "Z", -40, o_hp=1)
    shoot_voice(g, WATER, "LEFT", 0)
    for _ in range(40):
        g.run(1)
        if waving(g, 1):
            break
    settle(g, BASIN4)
    put_shot(g.e, 0, WATER * 2, g.e["px", 2] - 44, 164)
    g.run(6)
    check(not waving(g, 1), "vuelve a hacer caso enseguida")


def test_basin_tribune(g, states):
    """Con el agua alta el banco flota y se sube a la tribuna; desde allí el toque la baja."""
    e = g.e
    at(g, states, 134)
    check(cell(g, 134, 8) == block(g, "pew") == cell(g, 135, 8), "no flota el banco")
    pile = 137 * 16
    foe(g, "Z", pile - e["px", 2], y=48, o_hp=1)
    put_shot(e, 0, WATER * 2, pile - 14, 62)
    e["voice"] = WATER
    g.run(20)
    check(waving(g, 3) or high(g, 3) == LOW, "el toque no llega a la pila")
    settle(g, BASIN8)
    check(high(g, 3) == LOW and cell(g, 134, 8) != block(g, "pew"), "el banco sigue ahí")
    check(cell(g, 141, 9) != block(g, "jam"), "la salida sigue atascada")


def test_reach_ledge(g, states):
    """Sin trajes: a la cornisa del primer tramo no se llega en seco; con el agua, subiendo por el banco, sí."""
    e = g.e
    at(g, states, 22)
    for way in ((("RIGHT A", 60),), (("A", 16), ("RIGHT A", 60))):
        for buttons, n in way:
            g.run(n, *buttons.split())
        check(e["py", 2] + 28 > 80 or e["px", 2] < 25 * 16 - 10, "se llega en seco")
    at(g, states, 21)
    var(g, 28, 18)
    var(g, 24, HIGH)
    settle(g, COIL1)
    e["px", 2], e["py", 2] = 16 * 16 + 3, 100         # encima del dique
    g.run(20)
    g.run(20, "A", "RIGHT")                           # a los bancos
    for _ in range(200):
        g.run(1, "RIGHT")
        if e["px", 2] >= 24 * 16 - 8:
            break
    check(e["py", 2] == 100 and e["grounded"], f"no se llega por los bancos: {e['px', 2]}, {e['py', 2]}")
    g.run(30, "A", "RIGHT")
    g.run(30, "RIGHT")
    check(e["py", 2] + 28 == 80, f"no se llega a la cornisa: {e['px', 2]}, {e['py', 2]}")


def test_falls_and_floats(g, states):
    """Al subir el agua alrededor, está dentro; al bajar con ella en el banco, cae."""
    e = g.e
    at(g, states, 20)
    var(g, 28, 18)
    var(g, 24, HIGH)
    check(not e["wet"], "mojada en seco")
    settle(g, COIL1)
    g.run(10)
    check(e["wet"], "el agua sube y no se entera")
    e["px", 2], e["py", 2], e["pvy", 2] = 20 * 16 + 3, 60, 0
    g.run(60)
    check(e["py", 2] == 100, f"no se posa en el banco: {e['py', 2]}")
    var(g, 24, LOW)
    var(g, 28, 18)
    settle(g, COIL1)
    g.run(60)
    check(e["py", 2] == 148 and not e["wet"], f"no cae: y={e['py', 2]}, mojada {e['wet']}")


def test_jam_waits(g, states):
    """Los restos no se atascan encima de Aria: la ola espera a que salga, por los dos lados."""
    e, jam = g.e, block(g, "jam")
    for x in (74 * 16 - 8, 74 * 16 + 3, 74 * 16 + 14):
        at(g, states, 72)
        var(g, 24 + 1, LOW)
        var(g, 28 + 1, 66)
        settle(g, BASIN4)
        e["px", 2], e["py", 2] = x, 148
        var(g, 24 + 1, HIGH)
        var(g, 28 + 1, 66)
        g.run(40)
        check(waving(g, 1) == 75 and jam not in rows(g, 74), f"con Aria en {x - 74 * 16} se atasca encima")
        e["px", 2] = 71 * 16
        settle(g, BASIN4)
        check(rows(g, 74)[1:] == [jam, jam], "luego no aparecen")
    for x in (74 * 16 - 10, 74 * 16 + 16):                 # justo fuera no espera
        at(g, states, 72)
        var(g, 24 + 1, LOW)
        var(g, 28 + 1, 66)
        settle(g, BASIN4)
        e["px", 2], e["py", 2] = x, 148
        var(g, 24 + 1, HIGH)
        var(g, 28 + 1, 66)
        g.run(30)
        check(not waving(g, 1), f"espera a quien no toca (a {x - 74 * 16})")


def test_respawn(g, states):
    """Al perder una vida cada agua vuelve a su altura de siempre."""
    at(g, states, 68)
    var(g, 24 + 1, LOW)
    var(g, 28 + 1, 66)
    var(g, 24, HIGH)
    settle(g, BASIN4)
    g.die()
    check([high(g, w) for w in range(4)] == [0, 1, 1, 1], f"alturas {[high(g, w) for w in range(4)]}")
    check(rows(g, 74)[1] == block(g, "jam"), "el mapa no se repone")


def test_lightning(g, states):
    """Un relámpago cada 420 cuadros: enciende las vidrieras 8 cuadros, con sonido de nada, y las deja como estaban."""
    e, s = g.e, g.e.symbols
    at(g, states, 3)
    rest = e[s["pal_target"] + 9]
    var(g, 35, 0)
    var(g, 36, 0)
    lit = []
    for n in range(900):
        g.run(1)
        if e[s["pal_buf"] + 9] != rest:
            lit.append(n)
    check(len(lit) == 16 and lit[8] - lit[0] == 420 and lit[7] - lit[0] == 7, f"destellos en {lit[:2]}... ({len(lit)} cuadros)")
    check(e[s["pal_buf"] + 9] == rest, "se queda encendida")
    check(all(e[s["pal_buf"] + i] == e[s["pal_target"] + i] for i in range(16)), "toca otro color")


def test_bell(g, states):
    """En la antesala se oye la campana cada 256 cuadros; antes de llegar, no."""
    e = g.e
    for col, want in ((145, 0), (171, 2)):
        at(g, states, col)
        rings = 0
        for _ in range(512):
            e["sfx_on"] = e[e.symbols["sfx_on"] + 1] = 0
            g.clear_enemies()
            g.run(1)
            rings += bool(e["sfx_on"] or e[e.symbols["sfx_on"] + 1])
        check(rings == want, f"en la columna {col} suena {rings} veces")


# ------------------------------------------------------------------ enemigos

def statue(g, states, dx=60, rows_=None, **fields):
    stage(g, states, LEVEL, rows_)
    return foe(g, "N", dx, **fields)


def test_statue(g, states):
    """La estatua llena los ojos 30 cuadros, suelta tres lágrimas cada 16 y repite a los dos segundos."""
    e = g.e
    read = statue(g, states, 100)
    g.run(2)
    check(drawn(g, "world13.ms_N1") and read("o_state") == 1, "no avisa")
    n = during(g, read, 1) if read("o_state") != 1 else None
    read = statue(g, states, 100)
    e["invuln"] = 255
    born, states_, seen = [], [], set()
    for t in range(300):
        before = len(flying(g))
        g.run(1)
        e["invuln"] = 255
        if len(flying(g)) > before:
            born.append(t)
        states_.append(read("o_state"))
        seen |= {p for p in ("N0", "N1", "N2") if drawn(g, f"world13.ms_{p}")}
    check(born[1] - born[0] == 16 and born[2] - born[1] == 16, f"lágrimas en {born}")
    check(born[3] - born[0] == 120, f"repite a los {born[3] - born[0]} cuadros")
    check(states_.index(2) - states_.index(1) == 30, f"avisa {states_.index(2) - states_.index(1)}")
    check(seen == {"N0", "N1", "N2"}, f"solo se ven {seen}")


def test_statue_tears(g, states):
    """Una lágrima quita 2, se salta, rueda a 1,5 px por cuadro y un escalón la para."""
    e = g.e
    read = statue(g, states, 90)
    xs = []
    for _ in range(200):
        g.run(1)
        if flying(g):
            xs.append(flying(g)[0])
        if lost(g):
            break
    check(lost(g) == 2, f"quita {lost(g)}")
    run = [x for x, y in xs if y == xs[-1][1]]
    check(run[0] - run[10] == 15, f"velocidad: {run[:12]}")
    read = statue(g, states, 90)
    for _ in range(120):
        g.run(1)
        if any(x - e["px", 2] < 40 for x, y in flying(g)):
            break
    g.run(40, "A", "RIGHT")
    g.run(20)
    check(lost(g) == 0, f"no se pueden saltar: {lost(g)}")
    read = statue(g, states, 90, rows_with({(17, 10): "#"}))
    for _ in range(150):
        g.run(1)
        check(all(x > 17 * 16 - 8 + STAGE * 16 for x, y in flying(g)), f"atraviesa el escalón: {flying(g)}")
    check(lost(g) == 0, "pega a través del escalón")


def test_statue_behind(g, states):
    """A su espalda no llora, ni más allá de 144 px."""
    for dx, fields, weeps in ((-60, dict(o_dir=1), False), (142, {}, True), (143, {}, False), (60, dict(o_dir=0), False)):
        read = statue(g, states, dx, **fields)
        g.run(10)
        check((read("o_state") == 1) == weeps, f"a {dx} px {fields}: {'no ' if weeps else ''}llora")
    read = statue(g, states, 80)
    g.run(34)
    check(len(flying(g)) == 1, "no ha salido la primera")
    g.e["px", 2] = left(read) + 40
    g.run(40)
    check(len(flying(g)) <= 1 and read("o_state") == 0, "sigue llorando a su espalda")


def test_statue_body(g, states):
    """Tres disparos; tocarla quita 2."""
    read = statue(g, states, 60)
    check(hits_to_kill(g, read, "N", 12) == 3, "no muere a la tercera")
    read = statue(g, states, 2)
    g.run(2)
    check(lost(g) == 2, f"tocarla quita {lost(g)}")


def test_pew(g, states):
    """El banco se pisa; a los 30 cuadros se da la vuelta y deja de sostener; a los 60 vuelve. Antes se balancea."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "O", -12, y=160)
    g.run(2)
    check(read("o_solid") == 1 and drawn(g, "world13.ms_O0") and not read("o_state"), "no flota quieto")
    e["py", 2], e["pvy", 2] = 120, 0
    states_, ys, seen = [], [], set()
    for t in range(100):
        g.run(1)
        states_.append(read("o_state"))
        ys.append(e["py", 2])
        seen |= {p for p in ("O0", "O1", "O2") if drawn(g, f"world13.ms_{p}")}
    start = states_.index(1)
    check(ys[start] == 132, f"no la sostiene: y={ys[start]}")
    check(states_.index(2) - start == 30, f"se da la vuelta a los {states_.index(2) - start}")
    check(ys[states_.index(2) - 1] == 132 and ys[states_.index(2) + 8] > 132, "boca abajo la sigue sosteniendo")
    back = states_.index(0, states_.index(2))
    check(back - start == 60, f"vuelve a los {back - start}")
    check(read("o_solid") == 1, "no vuelve a sostener")
    check(seen == {"O0", "O1", "O2"}, f"solo se ven {seen}")
    check(lost(g) == 0, "hace daño")
    put_shot(e, 0, 1, left(read) - 10, 164)
    g.run(20)
    check(read("o_type") == kind("O"), "se rompe")


def test_jelly(g, states):
    """La medusa sube y baja sin salir del agua, quita 2 y es de WATER."""
    water = {(c, r): "w" for c in range(32) for r in (8, 9, 10)}
    stage(g, states, LEVEL, rows_with(water))
    read = foe(g, "Q", 60, y=144)
    ys = []
    for _ in range(300):
        g.run(1)
        ys.append(read("o_y"))
    check(min(ys) == 128 and max(ys) == 160, f"va de {min(ys)} a {max(ys)}")
    elements(g, states, LEVEL, "Q", 7)
    stage(g, states, LEVEL, rows_with(water))
    read = foe(g, "Q", 60, y=144)
    check(hits_to_kill(g, read, "Q", 7) == 2, "no muere a la segunda")
    stage(g, states, LEVEL)
    foe(g, "Q", 0, y=150)
    g.run(2)
    check(lost(g) == 2, f"quita {lost(g)}")


def test_cloud(g, states):
    """El nubarrón se pone 48 px por encima, se oscurece 30 cuadros, suelta el rayo, que quita 3, y repite a los 12 antes de descansar 90."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "X", 60, y=60)
    e["invuln"] = 255
    dark, rays, first = None, 0, None
    seen = set()
    for t in range(400):
        g.run(1)
        e["invuln"] = 255
        if read("o_state") == 1 and dark is None:
            dark = t
            check(abs(left(read) + 16 - (e["px", 2] + 5)) <= 4, "no está encima")
            check(read("o_y") == e["py", 2] - 64, f"está a {e['py', 2] - read('o_y')}")
        if var(g, 3) == 12 and first is None:
            first = t
        seen |= {p for p in ("X0", "X1") if drawn(g, f"world13.ms_{p}")}
    check(first - dark == 30, f"avisa {first - dark}")
    check(seen == {"X0", "X1"}, f"solo se ven {seen}")
    stage(g, states, LEVEL)
    read = foe(g, "X", 0, y=84)
    states_ = []
    first = 0
    for _ in range(360):
        g.run(1)
        states_.append(read("o_state"))
        first = first or lost(g)
    one = states_.index(1)
    two = states_.index(1, states_.index(0, one))
    three = states_.index(1, states_.index(0, two))
    check(42 + 12 <= two - one < 42 + 45, f"entre los dos rayos, {two - one}")      # lo que tarda en volver a centrarse
    check(three - two in (42 + 90, 42 + 90 + 1), f"hasta la siguiente pareja, {three - two}")
    check(first == 3, f"el rayo quita {first}")
    elements(g, states, LEVEL, "X", 7, y=100)


def test_basin_body(g, states):
    """La pila mana, no quita nada y no se muere."""
    stage(g, states, LEVEL)
    read = foe(g, "Z", 0, o_hp=1)
    seen = watch(g, ("Z1", "Z2"), 30)
    check(drawn(g, "world13.ms_Z0"), "no se ve la cabeza")
    ys = [[g.e.ram[i] for i in range(0x200, 0x300, 4) if g.e.ram[i + 1] == g.rom(f"world13.ms_{n}", 4)[3] and g.e.ram[i] < 239] for n in ("Z0", "Z1", "Z2")]
    check(ys[0] and min(ys[1] + ys[2]) - min(ys[0]) == 16, f"el agua no sale de la boca: {ys}")
    g.e["invuln"] = 0
    g.run(5)
    check(seen == {"Z1", "Z2"}, f"solo se ven {seen}")
    check(lost(g) == 0, "hace daño")
    for _ in range(3):
        put_shot(g.e, 0, 1, left(read) - 10, 164)
        g.run(12)
    check(read("o_type") == kind("Z"), "se rompe")
