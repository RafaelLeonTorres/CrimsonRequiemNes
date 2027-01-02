"""Los enemigos del nivel 6 y su agua electrificada."""
from collections import Counter

from foes import *  # noqa: F401,F403

LEVEL = 6
WET = ["." * 32] * 4 + ["#" * 8 + "w" * 14 + "#" * 10] * 7 + ["#" * 32] * 2     # un foso de agua de la columna 8 a la 21
POOL = (STAGE + 8) * 16
SFX = ("CLINK", "ALERT", "ALERT_CHARGE", "DROP", "BLADE", "ZAP")


def lay(g, name, cells):
    """Pone ese bloque del nivel en esas celdas (columna, fila) del escenario: flow, live_top..."""
    for c, r in cells:
        g.e[0x6000 + (STAGE + c) * 16 + r] = g.e.symbols["world6.BLOCK_" + name]


def sounds(g, frames=1, **where):
    """En qué cuadros empieza cada sonido de SFX."""
    e, at = g.e, g.e.symbols
    base = {n: g.rom("sfx_lo", 64)[at["SFX_" + n]] | g.rom("sfx_hi", 64)[at["SFX_" + n]] << 8 for n in SFX}
    heard = {n: [] for n in SFX}
    for i in range(1, frames + 1):
        e["sfx_on"], e[at["sfx_on"] + 1] = 0, 0
        pinned(g, 1, **where)
        for chan in (0, 1):
            if e.ram[at["sfx_on"] + chan]:
                ptr = e.ram[at["sfx_ptr"] + 2 * chan] | e.ram[at["sfx_ptr"] + 2 * chan + 1] << 8
                for n in SFX:
                    if 0 <= ptr - base[n] <= 4:
                        heard[n].append(i)
    return heard


def test_crab(g, states):
    """El cangrejo anda a medio píxel, se le dispara agachada y de frente se cierra 48 cuadros; por la espalda muere con 3."""
    stage(g, states, LEVEL)
    read = foe(g, "N", 60)
    x = left(read)
    g.run(40)
    check(x - left(read) == 20 and read("o_y") == 160, f"en 40 cuadros anda {x - left(read)} y queda en {read('o_y')}")
    stage(g, states, LEVEL)
    foe(g, "N", 60)
    check(watch(g, ("N0", "N1", "N2"), 20) == {"N0", "N1"}, "no anda")
    g.shot("w6-cangrejo")
    stage(g, states, LEVEL)
    foe(g, "N", 60)
    n = beats(g, ("N0", "N1"), 80)
    check(n == 10, f"en 40 px cambia de dibujo {n} veces")
    pen(g, states, LEVEL, "N", 160, 500, (-10, 10), (20, 40))

    for down, back, want in ((False, False, (0, 3)), (False, True, (0, 3)), (True, False, (1, 3)), (True, True, (0, 2))):
        stage(g, states, LEVEL)
        read = foe(g, "N", 60, o_dir=0 if back else 1)
        if down:
            g.run(8, "DOWN")
            g.run(3, "B", "DOWN")
            g.run(20, "DOWN")
        else:
            g.run(3, "B")
            g.run(20)
        got = (read("o_state"), read("o_hp"))
        check(got == want, f"agachada={down}, por la espalda={back}: queda en {got}")

    for looks in (1, 0):
        stage(g, states, LEVEL)
        read = foe(g, "N", 60)
        put_shot(g.e, 0, 1, left(read) - 10, 164)
        heard = sounds(g, 10)
        check(heard["CLINK"] and not g.e["s_type"] and read("o_hp") == 3, f"de frente: {heard}, {g.e['s_type']}, {read('o_hp')}")
        x = left(read)
        check(read("o_state") == 1 and watch(g, ("N0", "N1", "N2"), 3) == {"N2"}, "no se cierra")
        g.e[g.e.symbols["o_dir"]] = looks                  # cerrado, da igual por dónde venga
        put_shot(g.e, 0, 1, left(read) - 10, 164)
        n = 0
        while read("o_state") == 1 and n < 99:
            g.run(1)
            n += 1
        check(read("o_hp") == 3 and 48 <= n <= 52 and left(read) == x, f"cerrado aguanta {n} cuadros con {read('o_hp')} de vida")
    stage(g, states, LEVEL)
    read = foe(g, "N", 60)
    put_shot(g.e, 0, 1, left(read) - 10, 164)
    g.run(1)
    n = during(g, read, 1)
    check(n == 48, f"cerrado {n} cuadros")
    x = left(read)
    g.run(20)
    check(read("o_state") == 0 and x - left(read) == 10 and oam(g, "N0") + oam(g, "N1"), f"al abrirse no vuelve a andar: {x - left(read)}")

    for fields in (dict(), dict(o_state=1, o_timer=48)):
        stage(g, states, LEVEL)
        use(g, THUNDER)
        read = foe(g, "N", 60, o_hp=6, **fields)
        shoot(g, read, 4)
        check(read("o_hp") == 4 and read("o_state") == len(fields) // 2, f"THUNDER con {fields}: {read('o_hp')} de 6, estado {read('o_state')}")
    stage(g, states, LEVEL)
    use(g, THUNDER)
    read = foe(g, "N", 60, o_hp=12)
    special(g, 40)
    check(read("o_hp") == 4, f"con el especial de THUNDER le quedan {read('o_hp')} de 12")
    stage(g, states, LEVEL)
    foe(g, "N", -2)
    g.run(2)
    check(lost(g) == 2, f"al tocarlo quita {lost(g)}")
    dies(g, states, LEVEL, "N", 4, 3, o_dir=0)
    elements(g, states, LEVEL, "N", 4, o_dir=0)


def wet(g, letter, x, y, **fields):
    """Pone un nadador en ese punto del nivel (con o_spawn 0xFF parpadearía como un botín)."""
    return put_enemy(g, kind(letter), x, y, **{"o_elem": WATER, "o_spawn": 0xFE, **fields})


def swim(g, read, frames):
    """Por dónde nada: (x desde el borde del foso, y, hacia dónde mira) en cada cuadro."""
    path = []
    for _ in range(frames):
        pinned(g, 1, px=(STAGE + 15) * 16 + 3, py=20)
        path.append((left(read) - POOL, read("o_y"), read("o_dir")))
    return path


def test_eel(g, states):
    """La anguila cruza el foso entero a 1 px por cuadro ondulando 6 px, y da la vuelta donde se acaba el agua."""
    for y, block in ((112, None), (64, None), (160, None), (112, "flow"), (112, "flow_top"), (112, "live"), (112, "live_top")):
        stage(g, states, LEVEL, WET)
        if block:
            lay(g, block, [(c, r) for c in range(8, 22) for r in range(4, 11)])
        read = wet(g, "O", POOL + 96, y, direction=0)
        path = swim(g, read, 500)
        xs, ys = [p[0] for p in path], [p[1] for p in path]
        check((min(xs), max(xs)) == (0, 192), f"en {block}, a {y}, va de {min(xs)} a {max(xs)}")
        check(all(abs(a - b) == 1 for a, b in zip(xs, xs[1:])), "no nada a 1 px por cuadro")
        check((min(ys), max(ys)) == (y - 6, y + 6) and ys[:64] == ys[64:128] and ys[:32] != ys[32:64], f"ondula de {min(ys)} a {max(ys)}")
        check(all(d == (b < a) for a, b, d in zip(xs, xs[1:], [p[2] for p in path[1:]])), "no mira hacia donde nada")
    stage(g, states, LEVEL, WET)
    read = wet(g, "O", POOL + 96, 112, direction=0)
    check(watch(g, ("O0", "O1"), 16) == {"O0", "O1"}, "no colea")
    g.shot("w6-anguila")
    n = beats(g, ("O0", "O1"), 65)
    check(n == 8, f"en 64 cuadros cambia de dibujo {n} veces")
    sides = []
    for looks in (0, 1):
        stage(g, states, LEVEL, WET)
        wet(g, "O", POOL + 96, 112, direction=looks)
        g.run(3)
        sides.append(oam(g, "O0")[0][2] & 0x40)
    check(sides[0] != sides[1], "se pinta igual a los dos lados")
    stage(g, states, LEVEL)
    foe(g, "O", -12, y=150)
    g.run(2)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")
    dies(g, states, LEVEL, "O", 8, 2, y=100)
    elements(g, states, LEVEL, "O", 8, y=100)


def test_jelly(g, states):
    """La medusa sube y baja 1 px cada dos cuadros, de la superficie al fondo, y dos seguidas van a destiempo."""
    for column, down in ((10, 0), (11, 1)):
        stage(g, states, LEVEL, WET)
        x = (STAGE + column) * 16
        read = wet(g, "Q", x, 112, direction=1)
        path = swim(g, read, 500)
        ys = [p[1] for p in path]
        check((ys[40] - ys[0]) == (20 if (STAGE + column) % 2 else -20), f"en la columna {STAGE + column} en 40 cuadros va {ys[40] - ys[0]}")
        check((min(ys), max(ys)) == (64, 160) and {p[0] for p in path} == {x - POOL}, f"va de {min(ys)} a {max(ys)}")
        check(all(abs(a - b) <= 1 for a, b in zip(ys, ys[1:])) and sum(a != b for a, b in zip(ys, ys[1:])) in (249, 250), "no va a 1 px cada dos cuadros")
    low = ["." * 32] * 5 + ["#" * 8 + "w" * 14 + "#" * 10] * 5 + ["#" * 32] * 3      # con la superficie en otra fila
    for column in (10, 11):
        stage(g, states, LEVEL, low)
        ys = [p[1] for p in swim(g, wet(g, "Q", (STAGE + column) * 16, 112), 300)]
        check((min(ys), max(ys)) == (80, 144), f"en el foso bajo va de {min(ys)} a {max(ys)}")
    for state, names in ((1, {"Q0"}), (0, {"Q0", "Q1"})):
        stage(g, states, LEVEL, WET)
        read = wet(g, "Q", POOL + 96, 112 if state else 140, o_state=state, o_aux=1)
        check(watch(g, ("Q0", "Q1"), 40) == names, f"en el estado {state} no se ve {names}")
    g.shot("w6-medusa")
    n = beats(g, ("Q0", "Q1"), 65)
    check(n == 4, f"al subir 32 px cambia de dibujo {n} veces")
    stage(g, states, LEVEL)
    foe(g, "Q", 0, y=150)
    g.run(2)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")
    dies(g, states, LEVEL, "Q", 8, 2, y=100)
    elements(g, states, LEVEL, "Q", 8, y=100)


def states_of(g, read, frames, **where):
    """Los tramos de o_state, como [estado, cuadros]."""
    runs = []
    for _ in range(frames):
        pinned(g, 1, **where)
        if not runs or runs[-1][0] != read("o_state"):
            runs.append([read("o_state"), 0])
        runs[-1][1] += 1
    return runs


def test_clam(g, states):
    """La almeja tiembla 24 cuadros, se abre 60, escupe a los 12 y descansa 60; cerrada o temblando no recibe daño."""
    e = g.e
    for dx, near in ((77, 1), (78, 0), (-82, 1), (-83, 0)):
        stage(g, states, LEVEL)
        read = foe(g, "X", dx)
        g.run(1)
        check(read("o_state") == near, f"a dx {dx} está en el estado {read('o_state')}")
    stage(g, states, LEVEL)
    read = foe(g, "X", 100)
    check(sounds(g, 150)["ALERT"] == [] and read("o_state") == 0, "lejos, hace algo")
    stage(g, states, LEVEL)
    read = foe(g, "X", 60)
    runs = states_of(g, read, 250)
    check(runs[:4] == [[1, 24], [2, 60], [0, 61], [1, 24]], f"pasa por {runs}")
    stage(g, states, LEVEL)
    read = foe(g, "X", 100, o_timer=10)
    check(states_of(g, read, 150) == [[0, 150]], "al acabar de descansar, lejos, se mueve")

    for dx in (60, -60):
        stage(g, states, LEVEL)
        read = foe(g, "X", dx, o_dir=int(dx < 0))
        x, path, shot = left(read), [], 0
        heard = sounds(g, 24)
        check(heard["ALERT"] == [1] and read("o_dir") == int(dx > 0), f"avisa en {heard['ALERT']} mirando a {read('o_dir')}")
        for n in range(1, 60):
            drop = sounds(g)["DROP"]
            if flying(g):
                shot = shot or n
                path.append(flying(g)[0])
                check(drop == ([1] if n == shot else []), f"la perla suena en el cuadro {n}")
        sign = -1 if dx > 0 else 1                  # el primer cuadro ya se ha movido
        check(shot == 13 and path[0] == (x + (-1 if dx > 0 else 9), 150), f"escupe en el cuadro {shot} desde {path[0][0] - x}, {path[0][1]}")
        check(all((b[0] - a[0], b[1]) == (sign, 150) for a, b in zip(path, path[1:])), "la perla no va recta a 1 px por cuadro")
    for down, hurt in ((False, 2), (True, 0)):
        stage(g, states, LEVEL)
        foe(g, "X", 60, o_state=2, o_timer=59)
        for n in range(100):
            g.run(1, *(["DOWN"] if down else []))
            if n == 30:
                check(bool(flying(g)) and bool(oam(g, "pearl0")), "no se ve la perla")
                g.shot("w6-perla")
        check(lost(g) == hurt, f"agachada={down}, la perla quita {lost(g)}")

    stage(g, states, LEVEL)
    foe(g, "X", 60, o_timer=200)
    g.run(2)
    base = oam(g, "X0")
    check(base and watch(g, ("X0", "X1"), 10) == {"X0"}, "cerrada no se ve X0")
    stage(g, states, LEVEL)
    foe(g, "X", 60)
    g.run(2)
    seen = []
    for _ in range(20):
        g.run(1)
        seen.append(min(s[0] for s in oam(g, "X0")) - min(s[0] for s in base))
    check(set(seen) == {0, 1} and all(a != b for a, b in zip(seen, seen[2:])), f"no tiembla de 2 en 2 cuadros: {seen}")
    stage(g, states, LEVEL)
    foe(g, "X", 60, o_state=2, o_timer=40)
    g.run(2)
    seen = set()
    for _ in range(8):
        g.run(1)
        seen.add(tuple(sorted(oam(g, "X1"))))
    check(len(seen) == 1, "abierta, se mueve")
    stage(g, states, LEVEL)
    put_enemy(g, kind("X"), e["cam_x", 2] - 1, 160, o_state=1, o_timer=30, o_spawn=0xFE)      # asoma 1 px por la izquierda
    widths = set()
    for _ in range(12):
        g.run(1)
        widths.add(len(oam(g, "X0")))
    check(widths == {1, 2}, f"temblando en el borde de la pantalla se ven {widths} sprites")
    stage(g, states, LEVEL)
    foe(g, "X", 60, o_state=2, o_timer=40)
    check(watch(g, ("X0", "X1"), 10) == {"X1"}, "no se ve abierta")
    g.shot("w6-almeja")

    for state, timer in ((0, 200), (1, 20), (2, 40)):
        stage(g, states, LEVEL)
        read = foe(g, "X", 90, o_state=state, o_timer=timer)
        put_shot(e, 0, 1, left(read) - 10, read("o_y") + 8)
        heard = sounds(g, 12)
        check(not e["s_type"] and bool(heard["CLINK"]) == (state < 2) and read("o_hp") == (2 if state == 2 else 3),
              f"en el estado {state}: {heard['CLINK']}, {read('o_hp')} de vida")
    for voice in (THUNDER, FIRE):
        stage(g, states, LEVEL)
        use(g, voice)
        read = foe(g, "X", 60, o_timer=200, o_hp=12)
        special(g, 60)
        check(read("o_type") and read("o_hp") == 12, f"cerrada, el especial de {VOICES[voice]} le deja {read('o_hp')}")
    stage(g, states, LEVEL)
    foe(g, "X", -5)
    g.run(2)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")
    dies(g, states, LEVEL, "X", 8, 3, o_state=2, o_timer=200)
    elements(g, states, LEVEL, "X", 8, o_state=2, o_timer=59)


def jump(g, read, **where):
    """Sigue el salto que empieza ahora: la x (desde donde sale) y la y en cada cuadro en el aire."""
    x, path = left(read), []
    while read("o_state") != 2:
        pinned(g, 1, **where)
    while read("o_state") == 2 and len(path) < 99:
        pinned(g, 1, **where)
        path.append((left(read) - x, read("o_y")))
    return path


def test_frog(g, states):
    """La rana da dos saltos cortos, croa 20 cuadros y da uno largo que se pasa derrapando; descansa 24 entre saltos."""
    e = g.e
    for dx, near in ((93, 2), (94, 0), (-98, 2), (-99, 0)):
        stage(g, states, LEVEL)
        read = foe(g, "Y", dx)
        g.run(1)
        check(read("o_state") == near, f"a dx {dx} está en el estado {read('o_state')}")

    for dx, sign in ((90, -1), (-90, 1)):
        stage(g, states, LEVEL)
        read = foe(g, "Y", dx, o_dir=int(dx < 0))
        for short in (1, 2):
            path = jump(g, read, px=left(read) - dx)
            ys = [y for _, y in path]
            check(len(path) == 19 and path[-1] == (19 * sign, 160) and min(ys) == 148, f"el corto {short} dura {len(path)} y acaba en {path[-1]}, sube a {min(ys)}")
        x = left(read)
        heard = sounds(g, 60, px=x - dx)
        check(heard["ALERT_CHARGE"] == [25], f"croa en {heard['ALERT_CHARGE']}")
        stage(g, states, LEVEL)
        read = foe(g, "Y", dx, o_aux=2)
        path = jump(g, read, px=left(read) - dx)
        ys = [y for _, y in path]
        low = max(map(len, "".join("x" if y < 146 else " " for y in ys).split()))
        check(len(path) == 36 and path[-1] == (72 * sign, 160) and min(ys) == 121 and low >= 20,
              f"el largo dura {len(path)}, acaba en {path[-1]}, sube a {min(ys)} y deja pasar {low} cuadros")
        check(read("o_aux") == 0, "no vuelve a empezar")

    stage(g, states, LEVEL)
    read = foe(g, "Y", 90)
    runs = states_of(g, read, 200, px=left(read) - 40)
    check([r for r in runs[:7]] == [[2, 19], [0, 25], [2, 19], [0, 25], [1, 20], [2, 36], [0, 25]], f"pasa por {runs}")
    for dx, turns in ((60, 1), (-60, 0)):
        stage(g, states, LEVEL)
        read = foe(g, "Y", dx, o_dir=1 - turns)
        g.run(1)
        check(read("o_dir") == turns, "no se vuelve hacia Aria")

    for fields, names in ((dict(o_timer=200), {"Y0"}), (dict(o_state=1, o_timer=40), {"Y2"}), (dict(o_aux=2), {"Y1"})):
        stage(g, states, LEVEL)
        foe(g, "Y", 90, **fields)
        if "o_aux" in fields:
            g.run(22)                                  # ya croó y está en el aire
        got = watch(g, ("Y0", "Y1", "Y2"), 8)
        check(got == names, f"con {fields} se ve {got}")
        g.shot("w6-rana-" + min(names))

    for slide, hurt in ((False, 2), (True, 0)):
        for wait in (0, 8, 16):
            stage(g, states, LEVEL)
            read = foe(g, "Y", 60, o_aux=2)
            while read("o_state") != 2:
                g.run(1)
            g.run(wait)
            if slide:
                g.run(1, "DOWN")
                g.run(2, "DOWN", "A")
                g.run(40, "DOWN")
            else:
                g.run(45)
            check(lost(g) == hurt, f"derrapando={slide} a los {wait} cuadros pierde {lost(g)}")

    for dx, cells, moves in ((72, (17, 18), 0), (73, (17, 18), -19), (-79, (12, 13), 0), (-80, (12, 13), 19)):
        for aux in (0, 1):
            stage(g, states, LEVEL, rows_with({(c, r): "." for c in cells for r in (11, 12)}))
            read = foe(g, "Y", dx, o_aux=aux)
            path = jump(g, read, px=left(read) - dx, py=148)
            check(path[-1] == (moves, 160), f"junto al foso, a dx {dx}, el corto acaba en {path[-1]}")
    stage(g, states, LEVEL, rows_with({(c, r): "." for c in range(13, 19) for r in (11, 12)}))
    read = foe(g, "Y", 68, o_aux=2)
    n = 0
    while read("o_type") == kind("Y") and n < 100:
        pinned(g, 1, px=HERE, py=100)
        n += 1
    check(read("o_type") == 0 and n < 80, f"tras el salto largo al foso sigue en {left(read) - HERE}, {read('o_y')}")
    stage(g, states, LEVEL, rows_with({(18, r): "#" for r in range(5, 11)}))
    read = foe(g, "Y", 70, o_aux=2)
    path = jump(g, read, px=HERE)
    check(len(path) == 36 and path[-1] == (-12, 160) and path[-9][0] == -12, f"contra la pared acaba en {path[-1]}")

    stage(g, states, LEVEL)
    foe(g, "Y", -5, o_timer=200)
    g.run(2)
    check(lost(g) == 2, f"al tocarla quita {lost(g)}")
    dies(g, states, LEVEL, "Y", 8, 3, o_timer=200)
    elements(g, states, LEVEL, "Y", 8, o_timer=200)


def spot(g, name):
    """La x y la y en pantalla del primer sprite de ese dibujo (el de más arriba a la izquierda)."""
    data = g.rom(f"world6.ms_{name}", 64)
    tiles = {data[i + 2] for i in range(1, 64, 4) if not any(data[j] & 0x80 for j in range(1, i + 1, 4))}
    found = [(g.e.ram[i + 3], g.e.ram[i]) for i in range(0x200, 0x300, 4) if g.e.ram[i] < 239 and g.e.ram[i + 1] in tiles]
    return min(x for x, _ in found), min(y for _, y in found)


def test_diver(g, states):
    """El buzo levanta el ancla 30 cuadros, la lanza 48 px y la recoge; luego anda 60 sin atacar. Por la espalda no ataca."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "Z", 100)
    x = left(read)
    g.run(40)
    check(x - left(read) == 20 and read("o_y") == 144, f"en 40 cuadros anda {x - left(read)} y queda en {read('o_y')}")
    check(watch(g, ("Z0", "Z1"), 40) == {"Z0", "Z1"}, "no anda")
    stage(g, states, LEVEL)
    foe(g, "Z", 30, o_dir=0)
    n = beats(g, ("Z0", "Z1"), 129)
    check(n == 8, f"en 64 px cambia de dibujo {n} veces")
    pen(g, states, LEVEL, "Z", 144, 500, (-10, 10), (20, 40))

    for dx, looks, near in ((61, 1, 1), (62, 1, 0), (-66, 0, 1), (-67, 0, 0), (40, 0, 0), (-40, 1, 0)):
        stage(g, states, LEVEL)
        read = foe(g, "Z", dx, o_dir=looks)
        g.run(1)
        check(read("o_state") == near, f"a dx {dx} y mirando a {looks} está en el estado {read('o_state')}")
    for py, near in ((123, 0), (124, 0), (125, 1), (163, 1), (164, 0)):
        stage(g, states, LEVEL)
        read = foe(g, "Z", 50)
        pinned(g, 1, py=py)
        check(read("o_state") == near, f"a {py - 144} px de su altura está en el estado {read('o_state')}")

    for dx, sign in ((50, -1), (-50, 1)):
        stage(g, states, LEVEL)
        read = foe(g, "Z", dx)
        x = left(read)
        heard = sounds(g, 1, px=HERE + 3)
        check(heard["ALERT"] == [1] and read("o_state") == 1, "no avisa")
        n = 1
        while read("o_state") == 1 and n < 99:
            check(not sounds(g, 1, px=HERE + 3)["BLADE"], "suena antes de lanzarla")
            n += 1
            if read("o_state") == 1:
                body, iron = spot(g, "Z2"), spot(g, "anchor0")
                check(not flying(g) and (iron[0] - body[0], iron[1] - body[1]) == (-8 * sign, -14), f"levantando, el ancla está en {iron[0] - body[0]}, {iron[1] - body[1]}")
                if n == 15:
                    g.shot(f"w6-buzo-levanta{sign}")
        check(n == 31 and left(read) == x, f"la levanta {n - 1} cuadros")
        path, chain, blade = [], [], []
        while read("o_state") == 2 and len(path) < 99:
            path.append(flying(g)[0])
            body, link = spot(g, "Z3"), spot(g, "chain0")
            chain.append(((link[0] - body[0]) * sign, link[1] - body[1]))
            if len(path) == 24:
                g.shot(f"w6-buzo-lanza{sign}")
            blade.append(len(sounds(g, 1, px=HERE + 3, py=20)["BLADE"]))
        check(blade == [1] + [0] * 47, f"al lanzarla suena {blade}")
        out = [(b[0] - x) * sign for b in path]
        check(len(path) == 48 and out[0] == 10 and max(out) == 58 and out.index(58) == 24, f"el ancla dura {len(path)} y va de {out[0]} a {max(out)}")
        check(all(abs(a - b) == 2 for a, b in zip(out, out[1:])) and {b[1] for b in path} == {146}, "el ancla no va a 2 px por cuadro a la altura del pecho")
        check([c for c, _ in chain] == list(range(25)) + list(range(23, 0, -1)) and {y for _, y in chain} == {4}, f"la cadena va por {chain}")
        check(not flying(g), "el ancla no vuelve a su mano")
    n = 0
    while read("o_state") == 0 and n < 99:
        pinned(g, 1, px=left(read) + 50)
        n += 1
    check(n == 61, f"descansa {n - 1} cuadros")

    stage(g, states, LEVEL)
    foe(g, "Z", 50)
    hurt = 0
    for _ in range(80):
        g.run(1)
        hurt = hurt or lost(g)
        if lost(g) and flying(g):
            break
    check(hurt == 3 and flying(g), f"el ancla quita {hurt} y queda {flying(g)}")
    for dx in (30, 60):
        stage(g, states, LEVEL)
        foe(g, "Z", dx)
        g.run(110, "DOWN")
        check(not lost(g), f"agachada a {dx} px, el ancla le quita {lost(g)}")
    stage(g, states, LEVEL, rows_with({(16, 9): "#"}))                        # un bloque en medio: el ancla lo atraviesa
    read = foe(g, "Z", 55)
    pinned(g, 30 + 22, px=HERE + 3, py=148)
    check(flying(g) and flying(g)[0][0] < HERE + 16, f"el ancla no atraviesa la pared: {flying(g)}")
    for wait in (31, 50, 70):
        stage(g, states, LEVEL)
        read = foe(g, "Z", 50, o_hp=1)
        pinned(g, wait, px=HERE + 3, py=148)
        put_shot(e, 0, 1, left(read) - 10, 160)
        while read("o_type") == kind("Z"):
            pinned(g, 1, px=HERE + 3, py=20)
        n = 0
        while flying(g) and n < 99:
            pinned(g, 1, px=HERE + 3, py=20)
            n += 1
        check(n <= 26, f"muerto a los {wait} cuadros, el ancla dura {n}")

    stage(g, states, LEVEL)
    read = foe(g, "Z", 50)
    for i in range(EBULLETS):
        put_bullet(g, i, 3, HERE + 8 * i, 20)
    pinned(g, 40, px=HERE + 3, py=148)
    check(read("o_state") == 1, f"sin hueco para el ancla pasa a {read('o_state')}")
    g.e[g.e.symbols["e_type"]] = 0
    pinned(g, 2, px=HERE + 3, py=148)
    check(read("o_state") == 2, "con hueco no la lanza")

    stage(g, states, LEVEL, WET)
    read = put_enemy(g, kind("Z"), HERE + 53, 144, hp=4, o_spawn=0xFE)
    pinned(g, 45, px=HERE + 3, py=148)
    check(read("o_state") == 2 and flying(g) and oam(g, "Z3") and oam(g, "anchor0"), "en el agua no lanza el ancla")
    g.shot("w6-buzo-agua")
    stage(g, states, LEVEL, WET)
    read, xs = put_enemy(g, kind("Z"), POOL + 96, 144, hp=4, o_spawn=0xFE), []
    for _ in range(900):
        pinned(g, 1, px=HERE + 3, py=20)
        xs.append(left(read) - POOL)
    check(min(xs) < 16 and max(xs) > 190 and read("o_y") == 144, f"por el fondo va de {min(xs)} a {max(xs)}")

    stage(g, states, LEVEL)
    foe(g, "Z", -5, o_dir=0, o_timer=200)
    g.run(2)
    check(lost(g) == 2, f"al tocarlo quita {lost(g)}")
    dies(g, states, LEVEL, "Z", 8, 4, o_dir=0)
    elements(g, states, LEVEL, "Z", 8, o_dir=0)


def pixels(g):
    """Cuántos puntos de cada color tiene la pantalla."""
    data = bytes(g.e.raw[0])
    return Counter(data[i:i + 2] for i in range(0, len(data), 2))


def test_table(g, states):
    """La caja, la vida, el daño y el elemento de cada uno: THUNDER vence a los de agua y el buzo no tiene elemento."""
    stage(g, states, LEVEL)
    names = ("box_ox", "box_oy", "box_w", "box_h", "foe_hp", "foe_elem")
    want = {"N": [3, 8, 18, 8, 3, WATER], "O": [2, 3, 28, 10, 2, WATER], "Q": [2, 1, 12, 15, 2, WATER],
            "X": [1, 5, 14, 11, 3, WATER], "Y": [2, 4, 12, 12, 3, WATER], "Z": [2, 0, 12, 32, 4, 0]}
    for letter, row in want.items():
        got = [g.level_data(n, 11)[kind(letter) - 1] for n in names]
        check(got == row, f"{letter} tiene {dict(zip(names, got))}")


def test_water(g, states):
    """El agua electrificada brilla 1 segundo de cada 3, parpadea medio antes y suelta chispas en el cable, solo entre las columnas 84 y 109."""
    e = g.e
    e.load(start_level(g, states, LEVEL))
    at, color = e.symbols, e.symbols["pal_buf"] + 11
    types = at["f_type"]
    for column in (83, 84, 90, 109, 110):
        px = column * 16 + 132
        travel(g, px)
        e["live_timer"] = 100
        for _ in range(8):
            g.clear_enemies()
            pinned(g, 1, px=px, py=20)
        check(e["cam_col"] == column, f"la cámara está en la columna {e['cam_col']}, no en la {column}")
        own, live = e[at["pal_target"] + 11], 84 <= column <= 109
        check(own != 0x38, "el color del agua ya es el de la corriente")
        seen, sparks = {}, []
        e["live_timer"] = 179
        for _ in range(180):
            g.clear_enemies()
            for i in range(6):
                e[types + i] = 0
            zap = sounds(g, 1, px=px, py=20)["ZAP"]
            t = e["live_timer"]
            seen[t] = e[color]
            new = [i for i in range(6) if e[types + i] == FX_SPARK]
            sparks += [(t, e[at["f_x"] + i] + 256 * e[at["f_xh"] + i], e[at["f_y"] + i]) for i in new]
            check(bool(zap) == (live and t == 0), f"en la columna {column}, con el reloj en {t}, el chispazo suena: {bool(zap)}")
        on = [t for t in range(180) if live and (t < 60 or t >= 150 and not t & 4)]
        wrong = [t for t in range(180) if seen[t] != (0x38 if t in on else own)]
        check(not wrong, f"en la columna {column} el color falla con el reloj en {wrong[:8]}")
        born = [(t, 104 * 16 + 4, 103) for t in on if not t % 16]      # la chispa ya ha subido 1 px
        check(sparks == born, f"en la columna {column} saltan {sparks}")
        if column == 90:
            shown = []
            for t in (20, 100):
                e["live_timer"] = t
                for _ in range(4):
                    g.clear_enemies()
                    pinned(g, 1, px=px, py=20)
                shown.append(pixels(g))
                g.shot(f"w6-agua-{t}")
            bright = max(shown[0], key=lambda c: shown[0][c] - shown[1][c])
            check(shown[0][bright] - shown[1][bright] > 200, "en pantalla el agua no cambia de color")


def crosses(path, step, what):
    """La x pasa por 1024 sin dar saltos."""
    check(min(path) < 1024 <= max(path) and all(abs(a - b) <= step for a, b in zip(path, path[1:])), f"{what} va de {min(path)} a {max(path)}")


def test_edges(g, states):
    """Las distancias y los movimientos siguen igual al pasar de una página de 256 a otra."""
    e = g.e
    for letter, lo, hi in (("X", -82, 77), ("Y", -98, 93), ("Z", -66, 61)):
        for dx, inside in ((lo, True), (lo - 1, False), (hi, True), (hi + 1, False)):
            px = 1024 - dx // 2                        # cada uno a un lado de x = 1024
            stage(g, states, LEVEL)
            travel(g, px)
            read = foe(g, letter, dx, **({"o_dir": int(dx > 0)} if letter == "Z" else {}))
            pinned(g, 1, px=px, py=148)
            check((read("o_state") != 0) == inside, f"{letter} a dx {dx} junto a x = 1024 está en el estado {read('o_state')}")

    for letter in "NZ":
        for x, looks in ((1016, 0), (1032, 1)):
            stage(g, states, LEVEL)
            travel(g, 1024)
            read, path = put_enemy(g, kind(letter), x, 160 if letter == "N" else 144, hp=4, direction=looks, o_spawn=0xFE, o_timer=250), []
            for _ in range(40):
                pinned(g, 1, px=940, py=20)
                path.append(left(read))
            crosses(path, 1, letter)
    pool = ["." * 32] * 4 + ["." * 18 + "w" * 13 + "."] * 7 + ["#" * 32] * 2
    for letter, step in (("O", 1), ("Q", 0)):
        stage(g, states, LEVEL, pool)
        travel(g, 1024)
        read, path = wet(g, letter, 1024 - 16 * step, 112), []
        for _ in range(500):
            pinned(g, 1, px=940, py=20)
            path.append((left(read), read("o_y")))
        if step:
            xs = [x for x, _ in path]
            crosses(xs, 1, letter)
            check((min(xs), max(xs)) == (928, 1104), f"junto a x = 1024, la anguila va de {min(xs)} a {max(xs)}")
        else:
            ys = [y for _, y in path]
            check((min(ys), max(ys)) == (64, 160), f"en x = 1024 la medusa va de {min(ys)} a {max(ys)}")
    for dx, x in ((40, 1040), (-40, 1008)):
        stage(g, states, LEVEL)
        travel(g, x - dx)
        read = foe(g, "X", dx)
        path = []
        for _ in range(80):
            pinned(g, 1, px=x - dx, py=20)
            path += [b[0] for b in flying(g)]
        crosses(path, 1, "la perla")
        stage(g, states, LEVEL)
        travel(g, x - dx)
        read = foe(g, "Z", dx)
        path = []
        pinned(g, 1, px=x - dx, py=148)
        for _ in range(80):
            pinned(g, 1, px=x - dx, py=20)
            path += [b[0] for b in flying(g)]
        check(len(path) == 48 and path[24] == min(path, key=lambda v: v * (1 if dx > 0 else -1)), f"el ancla va por {path}")
        crosses(path, 2, "el ancla")
        stage(g, states, LEVEL)
        travel(g, x - dx)
        read = foe(g, "Y", dx, o_aux=2)
        start = left(read)
        path = [start + a for a, _ in jump(g, read, px=x - dx)]
        crosses(path, 2, "la rana")


GROUPS = [[test_crab, test_eel, test_jelly], [test_clam, test_frog], [test_diver], [test_water, test_edges, test_table]]
