"""Los enemigos del nivel 7, la cadena de moldes y el brillo de la lava."""
from foes import *  # noqa: F401,F403

LEVEL = 7
SFX = ("FLAME", "SLAM", "ALERT", "ALERT_FALL", "STEAM", "DROP", "EXPLODE")


def block(g, name):
    return g.e.symbols["world7.BLOCK_" + name]


def cell(g, c, r):
    """El bloque de esa columna del nivel."""
    return g.e[0x6000 + c * 16 + r]


def lay(g, name, cells):
    """Pone ese bloque del nivel en esas celdas (columna, fila) del escenario."""
    for c, r in cells:
        g.e[0x6000 + (STAGE + c) * 16 + r] = block(g, name)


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


def hurt(g, snap, px, py, voice=CRIMSON):
    """Lo que pierde Aria en un cuadro puesta en ese punto, desde ese estado."""
    e = g.e
    e.load(snap)
    use(g, voice)
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2], e["invuln"], e["hp"] = px, py, 0, 0, 0, e["max_hp"]
    g.run(1)
    return lost(g)


def reach(g, snap, fixed, span, axis="px"):
    """Los valores de span de ese eje en los que Aria recibe daño: (primero, último, cuántos)."""
    hit = [v for v in span if hurt(g, snap, *((v, fixed) if axis == "px" else (fixed, v)))]
    return (hit[0], hit[-1], len(hit)) if hit else None


def touches(g, states, letter, dmg):
    """Lo que quita al tocarlo."""
    stage(g, states, LEVEL)
    foe(g, letter, -2)
    g.run(2)
    check(lost(g) == dmg, f"al tocar {letter} quita {lost(g)}")


# ---------------------------------------------------------- W

def slag(g, states, hp=1, voice=CRIMSON, charged=False, dx=60):
    """Un disparo (o el especial) a un andante; devuelve (vive, bloque de la celda de sus pies, su columna)."""
    stage(g, states, LEVEL)
    read = foe(g, "W", dx, o_hp=hp)
    use(g, voice)
    col = None
    if charged:
        g.e["charge"] = g.e["charge_full"]
        g.e["buttons"] = 0x40
        g.run(1, "B")
    else:
        put_shot(g.e, 0, 1, left(read) - 10, read("o_y") + 12)
    for _ in range(40):
        col = (left(read) + 8) // 16
        g.run(1)
        if read("o_type") != kind("W"):
            break
    return read("o_type") == kind("W"), cell(g, col, 10), col


def test_table(g, states):
    """La caja, la vida y el elemento de cada uno: la prensa y el cucharón no tienen elemento."""
    stage(g, states, LEVEL)
    names = ("box_ox", "box_oy", "box_w", "box_h", "foe_hp", "foe_elem")
    want = {"W": [3, 1, 10, 31, 3, FIRE], "N": [3, 3, 10, 10, 1, FIRE], "O": [0, 0, 32, 32, 0, 0],
            "Q": [1, 5, 14, 27, 4, 0], "X": [2, 5, 12, 27, 5, FIRE], "Y": [2, 2, 12, 12, 2, FIRE]}
    for letter, row in want.items():
        got = [g.level_data(n, 11)[kind(letter) - 1] for n in names]
        check(got == row, f"{letter} tiene {dict(zip(names, got))}")


def test_slag(g, states):
    """El andante anda a medio píxel, muere con 3 y deja una llama de unos 40 cuadros salvo que lo venza WATER."""
    stage(g, states, LEVEL)
    read = foe(g, "W", 60)
    x = left(read)
    g.run(40)
    check(x - left(read) == 20 and read("o_y") == 144, f"en 40 cuadros anda {x - left(read)} y queda en {read('o_y')}")
    check(watch(g, ("W0", "W1"), 20) == {"W0", "W1"}, "no anda")
    g.shot("w7-andante")
    stage(g, states, LEVEL)
    foe(g, "W", 80)
    n = beats(g, ("W0", "W1"), 81)
    check(n == 5, f"en 40 px cambia de dibujo {n} veces")
    pen(g, states, LEVEL, "W", 144, 500, (-4, -2), (34, 36))
    touches(g, states, "W", 2)
    dies(g, states, LEVEL, "W", 12, 3)
    elements(g, states, LEVEL, "W", 12)

    for dx in (60, 65):
        alive, got, col = slag(g, states, dx=dx)
        row = [cell(g, c, 10) for c in (col - 1, col + 1)]
        check(not alive and got == block(g, "flame_top") and block(g, "flame_top") not in row, f"no deja la llama en la columna {col}: {got}, {row}")
    pinned(g, 4)
    g.shot("w7-llama")
    n = 4
    while cell(g, col, 10) == block(g, "flame_top") and n < 90:
        g.run(1)
        n += 1
    check(36 <= n <= 41 and cell(g, col, 10) != block(g, "flame_top"), f"la llama dura {n}")
    for voice, lose in ((CRIMSON, 2), (WATER, 1)):
        _, _, col = slag(g, states)
        got = hurt(g, g.e.save(), col * 16 + 3, 148, voice)
        check(got == lose, f"la llama quita {got} con {VOICES[voice]}")
    for voice, charged in ((ICE, False), (THUNDER, False), (WIND, False), (CRIMSON, True)):
        alive, got, _ = slag(g, states, voice=voice, charged=charged)
        check(not alive and got == block(g, "flame_top"), f"muerto con {VOICES[voice]} (especial={charged}): vive={alive}, {got}")
    for voice, charged, hp, dead in ((WATER, False, 1, True), (WATER, True, 1, True), (ICE, True, 1, False), (CRIMSON, False, 2, False),
                                     (FIRE, False, 1, False)):
        alive, got, _ = slag(g, states, hp, voice, charged)
        check(alive != dead and got != block(g, "flame_top"), f"con {VOICES[voice]} (especial={charged}, vida {hp}): vive={alive}, {got}")


# ---------------------------------------------------------- N

def ember(g, states, column=10):
    """Una brasa sobre lava en esa columna del escenario; devuelve read."""
    stage(g, states, LEVEL, rows_with({(column, 11): "~"}))
    return put_enemy(g, kind("N"), (STAGE + column) * 16, 160, hp=1, o_spawn=0xFE, o_elem=FIRE)


def seen(g):
    return {n for n in ("bubble0", "bubble1", "N0", "N1") if drawn(g, f"world7.ms_{n}")}


def test_ember(g, states):
    """La brasa: 26 cuadros escondida, 24 de burbuja, 40 en el aire subiendo 48 px; las impares, 45 después."""
    starts = []
    for column in (10, 11, 9, 12):
        read = ember(g, states, column)
        track = []
        for _ in range(230):
            pinned(g, 1)
            track.append((read("o_state"), read("o_y")))
        runs = []
        for state, _ in track:
            if not runs or runs[-1][0] != state:
                runs.append([state, 0])
            runs[-1][1] += 1
        starts.append(runs[0][1])
        check([r[0] for r in runs[:5]] == [0, 1, 2, 0, 1] and [r[1] for r in runs[1:5]] == [24, 40, 26, 24], f"en la columna {column}: {runs}")
        air = [y for s, y in track[:runs[0][1] + 64] if s == 2]
        check(min(air) == 112 and air[0] == 160 and 155 <= air[-1] <= 160, f"sube de {air[0]} a {min(air)} y cae a {air[-1]}")
    check(starts[1] - starts[0] == 45 and starts[2] == starts[1] and starts[3] == starts[0], f"las burbujas empiezan en {starts}")

    read = ember(g, states)
    shown, heard = [], sounds(g, 92)
    check(heard["FLAME"] == [26], f"suena al saltar en {heard['FLAME']}")
    read = ember(g, states)
    for _ in range(91):
        pinned(g, 1)
        shown.append((read("o_state"), frozenset(seen(g))))
    bubble = [s for st, s in shown if st == 1]
    check(bubble[1:13] == [{"bubble1"}] * 12 and bubble[14:] == [{"bubble0"}] * 10, f"la burbuja: {bubble}")
    check(all(not s for st, s in shown[68:] if st == 0), "escondida se ve")
    read = ember(g, states)
    pinned(g, 30)
    check(watch(g, ("N0", "N1"), 16) == {"N0", "N1"}, "en el aire no cambia de dibujo")
    g.shot("w7-brasa")
    n = beats(g, ("N0", "N1"), 17)
    check(n == 4, f"en 16 cuadros cambia {n} veces")

    for wait, hit in ((70, False), (10, True), (35, True)):                    # escondida, burbuja (ya se le da), en el aire
        read = ember(g, states)
        pinned(g, 1 + wait)
        x = left(read)
        put_shot(g.e, 0, 1, x - 10, read("o_y") + 4 if read("o_y") < 200 else 164)
        g.run(3)
        check((read("o_type") != kind("N")) == hit, f"a los {wait} cuadros, disparo: {read('o_type')}")
    for wait, lose in ((10, 2), (45, 2), (75, 0)):
        read = ember(g, states)
        pinned(g, wait)
        snap = g.e.save()
        got = max(hurt(g, snap, left(read), py) for py in (90, 120, 148))
        check(got == lose, f"a los {wait} cuadros quita {got}")
    for voice, dead in ((FIRE, False), (WATER, True), (ICE, True)):
        read = ember(g, states)
        use(g, voice)
        pinned(g, 35)
        put_shot(g.e, 0, 1, left(read) - 10, read("o_y") - 2)
        g.run(3)
        check((read("o_type") != kind("N")) == dead, f"con {VOICES[voice]}: {read('o_type')}")

    read = ember(g, states)
    g.e[0x6000 + (STAGE + 10) * 16 + 11] = cell(g, STAGE + 9, 11)            # ya es suelo, como una roca
    states_ = set()
    for _ in range(200):
        pinned(g, 1)
        states_.add(read("o_state"))
    check(states_ == {0} and not seen(g), f"sobre roca sale: {states_}")
    g.e[0x6000 + (STAGE + 10) * 16 + 11] = blocks_for(g, ["~"])["~"]
    n = 0
    while read("o_state") != 1 and n < 99:
        pinned(g, 1)
        n += 1
    check(n <= 26, f"con lava otra vez tarda {n}")


# ---------------------------------------------------------- O

def rows_of(top, floor):
    """Techo hasta la fila top-1 y suelo desde floor."""
    return ["#" * 32] * top + ["." * 32] * (floor - top) + ["#" * 32] * (13 - floor)


def press_at(t, drop):
    """(filas que ha bajado, si está torcida) en su tiempo local."""
    if t < 96:
        return 0, t >= 72 and t & 4 > 0
    if t < 124:
        return min((t - 96) // 2 + 1, drop), False
    return max(drop - (t - 124) // 4 - 1, 0), False


def column_of(g, side, top, floor, d, shaken):
    """Los bloques que tiene que haber entre el techo y el suelo."""
    low = block(g, ("shake_" if shaken else "press_b") + side)
    return ([block(g, "rod_" + side)] * d + [block(g, "press_t" + side), low] + [block(g, "shaft_" + side)] * (floor - top - d - 2))


def press(g, states, column=8, top=2, floor=11, letter=None, **fields):
    stage(g, states, LEVEL, rows_of(top, floor))
    letter = top + (floor - top) // 2 if letter is None else letter
    return put_enemy(g, kind("O"), (STAGE + column) * 16, letter * 16 + 4, o_spawn=0xFE, **fields)


def set_clock(g, value):
    g.e[g.e.symbols["world7.press_clock"]] = value


def down(g, states, **kw):
    """Una prensa de turno 0 abajo del todo; devuelve (read, estado guardado)."""
    read = press(g, states, **kw)
    pinned(g, 1, py=20)
    set_clock(g, 118)
    pinned(g, 3, py=20)
    return read, g.e.save()


def test_press(g, states):
    """La prensa: barra, cabeza, pie y guías en sus dos columnas en cada paso del reloj, según su turno."""
    at = g.e.symbols
    for column, base, top, floor, letter in ((8, 0, 2, 11, 6), (12, 48, 3, 11, 3), (16, 96, 1, 9, 8), (23, 0, 2, 12, 5)):   # la 23 cruza una página
        read = press(g, states, column, top, floor, letter)
        pinned(g, 1, py=20)
        c, drop, wrong = STAGE + column, floor - top - 2, []
        for _ in range(300):
            pinned(g, 1, py=20)
            t = (g.e[at["world7.press_clock"]] - 1 - base) % 144
            d, shaken = press_at(t, drop)
            for side, col in (("l", c), ("r", c + 1)):
                want = column_of(g, side, top, floor, d, shaken)
                got = [cell(g, col, r) for r in range(top, floor)]
                if got != want:
                    wrong.append((t, side, got, want))
        check(not wrong, f"columna {column}, de {top} a {floor}: {len(wrong)} mal, el primero {wrong[:1]}")
        around = {cell(g, col, r) for col in (c - 1, c + 2) for r in range(top, floor)} | {cell(g, c, top - 1), cell(g, c, floor)}
        check(all(b not in {block(g, n) for n in ("rod_l", "shaft_l", "press_tl", "press_bl", "rod_r", "shaft_r")} for b in around),
              "pinta fuera de sus dos columnas")

    read = press(g, states)
    pinned(g, 1, py=20)
    set_clock(g, 10)                              # quieta y sin temblar
    pinned(g, 30, py=20)
    rest = g.e.image()
    x = (STAGE + 8) * 16 - g.e["cam_x", 2]

    def head(img, i, k):
        """Los 16x32 de esa mitad bajada k filas: el marcador ocupa 32 px y la prensa cuelga de la fila 2."""
        return img.crop((x + i + 2, 66 + 16 * k, x + i + 14, 94 + 16 * k)).tobytes()

    half = [head(rest, i, 0) for i in (0, 16)]
    set_clock(g, 96)
    levels = []
    for _ in range(16):
        pinned(g, 1, py=20)
        img = g.e.image()
        levels.append(tuple(next((k for k in range(8) if head(img, i, k) == half[i // 16]), None) for i in (0, 16)))
        if levels[-1][0] == 4:
            g.shot("w7-prensa")
    same = [a == b and a is not None for a, b in levels]
    check(all(x_ or y_ for x_, y_ in zip(same, same[1:])) and {a for a, _ in levels} >= set(range(1, 8)), f"en pantalla las mitades bajan así: {levels}")


def test_press_sound(g, states):
    """Suena una vez por ciclo al llegar abajo, solo con Aria a menos de 120 px."""
    x = (STAGE + 8) * 16
    for px, near in ((x + 3, True), (x + 3 + 119, True), (x + 3 + 120, False), (x + 3 - 120, True), (x + 3 - 121, False)):
        press(g, states)
        pinned(g, 1, py=20)
        set_clock(g, 100)
        n = len(sounds(g, 144, px=px, py=20)["SLAM"])
        check(n == near, f"con Aria en {px - x} suena {n} veces")
    press(g, states)
    pinned(g, 1, py=20)
    set_clock(g, 96)
    heard = sounds(g, 144, py=20)["SLAM"]
    check(heard == [13], f"con 7 filas, llega y suena en {heard}")


def test_press_hurt(g, states):
    """Arriba no hace nada; en movimiento quita 8 en 28x32, y los disparos la cruzan."""
    x = (STAGE + 8) * 16
    for direction in (0, 1):
        read, snap = down(g, states, direction=direction)
        got = reach(g, snap, 148, range(x - 20, x + 45))
        check(got == (x - 7, x + 29, 37), f"abajo, mirando {direction}, toca de {got[0] - x} a {got[1] - x}")
    check(hurt(g, snap, x + 10, 148) == 8, "no quita 8")
    for clock in (0, 40, 73, 77, 90):
        press(g, states)
        pinned(g, 1, py=20)
        set_clock(g, clock)
        pinned(g, 2, py=20)
        got = reach(g, g.e.save(), x + 10, range(20, 70, 3), "py")
        check(got is None, f"quieta (reloj {clock}) hace daño en {got}")
    for clock in (97, 141):                     # el primer paso al caer y el último al subir
        press(g, states)
        pinned(g, 1, py=20)
        set_clock(g, clock - 2)
        pinned(g, 2, py=20)
        check(cell(g, STAGE + 8, 2) == block(g, "rod_l") and hurt(g, g.e.save(), x + 10, 50) == 8, f"con una fila (reloj {clock}) no daña")
    press(g, states)                            # con una fila bajada (de y 48 a 80), sin suelo que la estorbe
    pinned(g, 1, py=20)
    set_clock(g, 95)
    pinned(g, 2, py=20)
    got = reach(g, g.e.save(), x + 10, range(10, 100), "py")
    check(got == (21, 79, 59), f"a lo alto toca {got}")
    read, snap = down(g, states)
    g.e.load(snap)
    put_shot(g.e, 0, 1, x - 10, 130)
    pinned(g, 8, py=20)
    s = g.e.symbols
    check(g.e[s["s_type"]] and g.e[s["s_x"]] + 256 * g.e[s["s_xh"]] > x + 16 and read("o_type") == kind("O"), "los disparos no la cruzan")


def test_press_run(g, states):
    """En el mapa, Aria pasa corriendo las tres prensas si sale cuando la primera acaba de subir."""
    e = g.e
    start_level(g, states, LEVEL)
    types, clock = e.symbols["o_type"], e.symbols["world7.press_clock"]

    def only():
        for i in range(MAX_OBJ):
            if e[types + i] != kind("O"):
                e[types + i] = 0
        for i in range(EBULLETS):
            e[e.symbols["e_type"] + i] = 0

    cur, start = e["px", 2], 768 + 33
    while cur != start:
        cur = min(cur + 4, start)
        e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2], e["invuln"] = cur, 20, 0, 0, 60
        only()
        g.run(1)
    for _ in range(90):
        e["px", 2], e["invuln"] = start, 60
        only()
        g.run(1)
    base, found = e.save(), []
    for t, safe in ((10, True), (40, True), (70, True), (90, False)):
        e.load(base)
        while e[clock] != t:
            e["px", 2], e["invuln"] = start, 60
            only()
            g.run(1)
        e["invuln"], e["hp"], n = 0, e["max_hp"], 0
        while e["px", 2] < 768 + 208 and n < 200 and not lost(g):
            only()
            g.run(1, "RIGHT")
            n += 1
            for i in range(MAX_OBJ):
                if e[types + i] == kind("O"):
                    found.append((e[e.symbols["o_x"] + i] + 256 * e[e.symbols["o_xh"] + i] - 768, e[e.symbols["o_base"] + i]))
        check((not lost(g) and e["px", 2] >= 768 + 208) == safe, f"saliendo con el reloj en {t}: llega a {e['px', 2] - 768} y pierde {lost(g)}")
    check({f for f in found if f[0] < 200} == {(48, 0), (112, 48), (176, 96)}, f"las prensas del mapa: {set(found)}")


# ---------------------------------------------------------- Q

def ladle(g, states, column=15, row=5, rail=(8, 24), rows=None, **fields):
    """Un cucharón colgado de un raíl; devuelve read."""
    stage(g, states, LEVEL, rows)
    lay(g, "rail", [(c, row) for c in range(*rail)])
    return put_enemy(g, kind("Q"), (STAGE + column) * 16, row * 16, hp=4, o_spawn=0xFE, **fields)


def tilt(g, states, **kw):
    """Con Aria debajo y ya inclinado."""
    read = ladle(g, states, **kw)
    pinned(g, 1)
    check(read("o_state") == 1, "no se inclina")
    return read


def test_ladle(g, states):
    """El cucharón corre por el raíl a 1 px, avisa 30 cuadros y vuelca tres goterones."""
    at = g.e.symbols
    for step, end in ((1, 26), (-1, 6)):                      # con Aria siempre delante, cruza una página a cada lado
        read = ladle(g, states, 15, rail=(6, 27), direction=int(step < 0))
        xs = []
        for _ in range(190):
            pinned(g, 1, px=left(read) + 60 * step, py=20)
            xs.append(left(read) - STAGE * 16)
        run = list(range(15 * 16 + step, end * 16 + step, step))
        check(xs == run + [end * 16] * (190 - len(run)), f"no corre a 1 px hasta el final del raíl: {xs[:4]}, {xs[-4:]}")
    for dx, near in ((2, True), (3, False), (-3, True), (-4, False)):
        read = ladle(g, states, 12, rail=(0, 0))
        pinned(g, 1, px=left(read) + 3 + dx)
        check((read("o_state") == 1) == near, f"a {dx} px: estado {read('o_state')}")

    read = ladle(g, states)
    heard = sounds(g, 60)
    check(heard["ALERT_FALL"] == [1] and heard["DROP"] == [32, 40, 48] and heard["STEAM"] == [52], f"sonidos: {heard}")
    read = tilt(g, states)
    check(watch(g, ("Q0", "Q1"), 10) == {"Q1"}, "inclinado no se ve Q1")
    g.shot("w7-cucharon")
    read = tilt(g, states)
    log = []
    for i in range(2, 80):
        pinned(g, 1, py=20)
        log.append((i, read("o_state"), len(flying(g))))
    check([i for i, s, _ in log if s == 2][::23] == [31, 54], f"inclinado 30 y volcando 24: {[i for i, s, _ in log if s == 2]}")
    check([log[k][0] for k in range(1, len(log)) if log[k][2] > log[k - 1][2]] == [32, 40, 48], f"los goterones: {log}")
    for direction, side in ((0, 3), (1, -3)):
        read = ladle(g, states, rail=(0, 0), direction=direction)
        pinned(g, 1)
        drop = []
        for _ in range(51):
            g.e[at["o_dir"]] = direction
            pinned(g, 1, px=(STAGE + 9) * 16, py=20)
            drop += [(x - left(read), y - read("o_y")) for x, y in flying(g)[:1]]
        check({x for x, _ in drop} == {side} and [y for _, y in drop[:4]] == [22, 24, 26, 29], f"el goterón sale en {drop[:4]}")
        check(drop[19][1] == 85 and drop[20][1] < 85 and cell(g, STAGE + 15, 11) == block(g, "hot"), f"no llega cuando el suelo se enciende: {drop[18:]}")
    read = tilt(g, states)
    pinned(g, 42, py=20)
    check(watch(g, ("Q0", "Q1"), 4) == {"Q1"}, "volcando no se ve Q1")
    read = tilt(g, states)
    n = 0
    while g.e["hp"] == g.e["max_hp"] and n < 99:
        g.e["invuln"] = 0
        g.run(1)
        n += 1
    check(lost(g) == 3, f"el goterón quita {lost(g)}")
    for button in ("RIGHT", "LEFT"):
        read = tilt(g, states)
        g.e["invuln"] = 0
        g.run(70, button)
        check(not lost(g), f"echando a andar hacia {button} pierde {lost(g)}")

    read = ladle(g, states, rail=(0, 0))
    pinned(g, 1)
    n = 1
    while read("o_state") and n < 99:
        pinned(g, 1)
        n += 1
    check(n == 55, f"inclinarse y volcar: {n}")
    rest = 0
    while not read("o_state") and rest < 99:
        pinned(g, 1)
        rest += 1
    check(rest == 50, f"descansa {rest}")
    read = tilt(g, states)
    pinned(g, 54)
    x = left(read)
    pinned(g, 20, px=x + 80, py=20)
    check(left(read) - x == 20 and not read("o_state"), f"descansando corre {left(read) - x}")
    stage(g, states, LEVEL)
    foe(g, "Q", -2)
    g.run(2)
    check(lost(g) == 2, f"al tocarlo quita {lost(g)}")
    dies(g, states, LEVEL, "Q", 12, 4)
    elements(g, states, LEVEL, "Q", 12)


def poured(g, states, column=15, rows=None, **fields):
    """Vuelca con Aria apartada; devuelve (cuadro en que aparece el bloque al rojo tras el primer goterón, {columnas}, filas, cuánto dura)."""
    read = tilt_at(g, states, column, rows, **fields)
    hot, first, found, lasts = block(g, "hot"), None, None, 0
    for i in range(2, 160):
        pinned(g, 1, px=(STAGE + 13) * 16, py=20)
        if first is None and flying(g):
            first = i
        now = {(c - STAGE, r) for c in range(STAGE + 10, STAGE + 24) for r in range(13) if cell(g, c, r) == hot}
        if now:
            found = found or (i - first, now)
            lasts += 1
    check(first, "no salen goterones")
    return (found[0], found[1], lasts) if found else None


def tilt_at(g, states, column, rows, **fields):
    read = ladle(g, states, column, rows=rows, rail=(0, 0), **fields)
    pinned(g, 1, px=left(read) + 3)
    check(read("o_state") == 1, "no se inclina")
    return read


def bullet(g, states, name, w, h, dmg):
    """La caja y el daño de una bala propia, quieta en el aire; es de fuego."""
    stage(g, states, LEVEL)
    bx, by = (STAGE + 15) * 16, 80
    put_bullet(g, 0, g.e.symbols["EB_OWN"] + (name == "SPIT"), bx, by)
    snap = g.e.save()
    span, tall = reach(g, snap, by, range(bx - 30, bx + 30)), reach(g, snap, bx, range(by - 50, by + 30), "py")
    check(span[2] == w + 10 - 1 and tall[2] == h + 28 - 1, f"la bala {name} toca {span[2]} x {tall[2]}")
    check(hurt(g, snap, bx, by) == dmg and hurt(g, snap, bx, by, WATER) < dmg, f"la bala {name} no quita {dmg} de fuego")


def test_ladle_floor(g, states):
    """El suelo bajo la colada se pone al rojo un segundo: quita 2, nada con WATER; con lava antes, no."""
    for direction, offset in ((0, 11), (1, 5)):
        read = ladle(g, states, rail=(0, 0), direction=direction)
        for x in (STAGE * 16 + 15 * 16 - offset, STAGE * 16 + 15 * 16 - offset - 1):
            read = ladle(g, states, rail=(0, 0), direction=direction)
            g.e[g.e.symbols["o_x"]], g.e[g.e.symbols["o_xh"]] = x & 255, x >> 8
            pinned(g, 1, px=x + 3)
            g.e[g.e.symbols["o_dir"]] = direction
            for _ in range(70):
                pinned(g, 1, px=(STAGE + 9) * 16, py=20)
                g.e[g.e.symbols["o_dir"]] = direction
                got = [c for c in range(STAGE + 12, STAGE + 19) if cell(g, c, 11) == block(g, "hot")]
                if got:
                    break
            want = [(x + offset) // 16]
            check(got == want, f"mirando {direction} desde {x}: al rojo {got}, no {want}")
    got = poured(g, states)
    check(got and got[0] == 20 and got[1] == {(15, 11)} and 57 <= got[2] <= 61, f"suelo: {got}")
    # en la columna 19: con lava bajo Aria (15), moriría al montar el escenario
    for rows, want in ((rows_with({(19, 9): "#"}), {(19, 9)}), (rows_with({(19, 11): "~"}), None), (rows_with({(19, 8): "~"}), None)):
        got = poured(g, states, 19, rows=rows)
        check((got and got[1]) == want, f"con {want}: {got}")
    g.shot("w7-rojo")
    for voice, lose in ((CRIMSON, 2), (WATER, 0)):
        tilt_at(g, states, 15, None)
        pinned(g, 56, px=(STAGE + 9) * 16, py=20)
        check(cell(g, STAGE + 15, 11) == block(g, "hot"), "no está al rojo")
        for i in range(20):
            got = hurt(g, g.e.save(), (STAGE + 15) * 16 + 3, 148, voice) if i == 19 else pinned(g, 1, px=(STAGE + 9) * 16, py=20)
        check(got == lose, f"al rojo quita {got} con {VOICES[voice]}")

    bullet(g, states, "POUR", 14, 12, 3)


# ---------------------------------------------------------- X

def boiler(g, states, dx=90, **fields):
    stage(g, states, LEVEL)
    return foe(g, "X", dx, **fields)


def hiss(g, states, dx=90, **fields):
    """Con dos golpes ya, el tercero: devuelve read con la caldera recién silbando."""
    read = boiler(g, states, dx, o_aux=2, **fields)
    put_shot(g.e, 0, 1, left(read) - 10, read("o_y") + 14)
    for _ in range(12):
        if read("o_state"):
            break
        pinned(g, 1)
    check(read("o_state") == 1, "no silba")
    return read


def test_boiler(g, states):
    """La caldera anda a 0,375 px, silba al tercer golpe 60 cuadros y revienta."""
    read = boiler(g, states, 60)
    x = left(read)
    g.run(64)
    check(x - left(read) == 24 and read("o_y") == 144, f"en 64 cuadros anda {x - left(read)}")
    check(watch(g, ("X0", "X1", "X2"), 40) == {"X0", "X1"}, "no anda con X0 y X1")
    pen(g, states, LEVEL, "X", 144, 700, (-3, -1), (33, 35))
    touches(g, states, "X", 2)
    dies(g, states, LEVEL, "X", 14, 5)
    elements(g, states, LEVEL, "X", 14)

    read = boiler(g, states, o_hp=20)
    for n in (1, 2, 3):
        shoot(g, read, 14)
        check((read("o_state"), read("o_hp")) == (n // 3, 20 - n), f"golpe {n}: {read('o_state')}, {read('o_hp')}")
    read = boiler(g, states, o_hp=20)
    use(g, FIRE)
    for n in range(4):
        shoot(g, read, 14)
    use(g, CRIMSON)
    shoot(g, read, 14)
    shoot(g, read, 14)
    check(not read("o_state") and read("o_hp") == 18, f"los de FIRE cuentan: {read('o_state')}, {read('o_hp')}")

    read = hiss(g, states)
    seen_, n = [], 0
    while read("o_type") == kind("X") and n < 99:
        pinned(g, 1)
        seen_.append(tuple(bool(oam(g, name)) for name in ("X2", "X0", "X1")))
        n += 1
        if n == 2:
            g.shot("w7-caldera")
    check(n == 60, f"silba {n} cuadros")
    flips = [i for i in range(1, 56) if seen_[i] != seen_[i - 1]]
    check({s for s in seen_[:56]} == {(True, False, False), (False, True, False)} and {b - a for a, b in zip(flips, flips[1:])} == {4},
          f"parpadea cambiando en {flips}")
    booms = [g.e[g.e.symbols["f_type"] + i] == FX_BOOM for i in range(6)]
    at = [(g.e[g.e.symbols["f_x"] + i], g.e[g.e.symbols["f_y"] + i]) for i in range(6) if booms[i]]
    check(sum(booms) == 3 and len(set(at)) == 3 and g.e["shake"] > 0, f"al reventar: {at}, tiembla {g.e['shake']}")
    pinned(g, 4)
    g.shot("w7-reventon")
    read = boiler(g, states, o_aux=2)
    x = left(read)
    put_shot(g.e, 0, 1, x - 10, read("o_y") + 14)
    heard = sounds(g, 80)
    check(len(heard["STEAM"]) == 1 and len(heard["EXPLODE"]) == 1 and heard["EXPLODE"][0] - heard["STEAM"][0] == 60, f"sonidos: {heard}")

    read = hiss(g, states)
    pinned(g, 30)
    shoot(g, read, 14)
    pinned(g, 17)
    check(read("o_type") == kind("X"), "antes de tiempo")
    pinned(g, 2)
    check(read("o_type") != kind("X"), "otro golpe alarga el silbido")
    read = hiss(g, states, o_hp=3)
    shoot(g, read, 14)
    shoot(g, read, 14)
    check(read("o_type") != kind("X") and sounds(g, 60)["EXPLODE"] == [] and not g.e["shake"], "silbando no se la mata sin que reviente")

    read = hiss(g, states)
    use(g, WATER)
    hp = read("o_hp")
    shoot(g, read, 14)
    check(read("o_hp") == hp - 2 and not read("o_state"), f"WATER la deja con {read('o_hp')} de {hp}, estado {read('o_state')}")
    pinned(g, 90)
    check(read("o_type") == kind("X"), "apagada revienta")
    read = boiler(g, states, o_hp=20, o_aux=2)
    use(g, WATER)
    shoot(g, read, 14)
    use(g, CRIMSON)
    for n, state in ((1, 0), (2, 0), (3, 1)):
        shoot(g, read, 14)
        check(read("o_state") == state, f"tras WATER, golpe {n}: estado {read('o_state')}")


def test_blast(g, states):
    """El reventón quita 4 a menos de 40 px de su centro, a lo ancho y a lo alto."""
    for direction in (0, 1):
        read = hiss(g, states)
        g.e[g.e.symbols["o_dir"]] = direction
        g.e[g.e.symbols["o_y"]] = 80                  # silbando no cae: así sobra sitio debajo
        pinned(g, 59, px=left(read) - 90, py=20)
        x, y, snap = left(read), read("o_y"), g.e.save()
        check(read("o_type") == kind("X"), "ya ha reventado")
        got = reach(g, snap, y + 4, range(x - 56, x + 64))
        check(got == (x - 41, x + 47, 89), f"mirando {direction}, a lo ancho: de {got[0] - x} a {got[1] - x}")
        got = reach(g, snap, x + 3, range(y - 70, y + 70), "py")
        check(got == (y - 51, y + 55, 107), f"a lo alto: de {got[0] - y} a {got[1] - y}")
    check(hurt(g, snap, x + 30, y) == 4, "no quita 4")
    check(hurt(g, snap, x + 30, y, WATER) < 4, "no es de fuego")
    g.e.load(snap)
    pinned(g, 1, px=x - 90, py=20)
    at = g.e.symbols
    clouds = {((g.e[at["f_x"] + k] - x + 128) % 256 - 128, g.e[at["f_y"] + k] - y) for k, f in enumerate(fx(g)) if f == FX_BOOM}
    check(clouds == {(0, 4), (-24, 16), (24, 16)}, f"estalla en {clouds}")


# ---------------------------------------------------------- Y

def newt(g, states, rows, column, row, direction, **fields):
    stage(g, states, LEVEL, rows)
    return put_enemy(g, kind("Y"), (STAGE + column) * 16, row * 16 + 2, o_spawn=0xFE, direction=direction, **{"o_elem": FIRE, **fields})


def crawl(g, read, frames):
    """Las esquinas por las que pasa: (x desde el borde del escenario, y) cada vez que cambia de rumbo, y cuándo."""
    pts, prev = [], None
    for i in range(frames):
        pinned(g, 1, py=20)
        now = (read("o_aux"), read("o_dir"))
        if now != prev:
            pts.append((left(read) - STAGE * 16, read("o_y"), i))
            prev = now
    return pts


ROOF = {(c, 4): "#" for c in range(9, 15)}


def ceiling(wall=8):
    return rows_with({**ROOF, **{(8, r): "#" for r in range(4, wall)}})


def test_newt(g, states):
    """La salamandra va a medio píxel por el techo, da la vuelta en el borde y sube y baja por las paredes."""
    want = [(176, 80), (224, 80), (144, 80), (144, 112), (144, 80), (224, 80)]
    for rows, direction, first, bottom in ((ceiling(), 0, want, 112), (ceiling(11), 0, want, 160)):
        read = newt(g, states, rows, 11, 5, direction)
        got = [p[:2] for p in crawl(g, read, 900)][:6]
        expect = [(x, bottom if y == 112 else y) for x, y in first]
        check(got == expect, f"techo con pared: {got}, no {expect}")
    read = newt(g, states, ceiling(), 11, 5, 1)
    got = [p[:2] for p in crawl(g, read, 400)]
    check(got == [(176, 80), (144, 80), (144, 112), (144, 80), (224, 80)], f"hacia la pared: {got}")
    read = newt(g, states, ceiling(), 11, 5, 0)
    pts = crawl(g, read, 98)
    check(pts[1][0] - pts[0][0] == 48 and 95 <= pts[1][2] <= 98, f"medio píxel: {pts}")
    side = rows_with({(12, r): "#" for r in range(4, 8)})
    for column, direction in ((11, 0), (11, 1), (13, 0), (13, 1)):
        read = newt(g, states, side, column, 6, direction)
        got = [p[:2] for p in crawl(g, read, 340)]
        x = column * 16
        check(got == [(x, 96), (x, 112), (x, 64), (x, 112), (x, 64)], f"pared sin techo, columna {column}: {got}")
    for rows, column, row, direction, names, gape in ((ceiling(), 11, 5, 0, ("Y0", "Y1"), "Y2"), (side, 11, 6, 0, ("Y3", "Y4"), "Y5")):
        read = newt(g, states, rows, column, row, direction)
        every = ("Y0", "Y1", "Y2", "Y3", "Y4", "Y5")
        got = set()
        for _ in range(30):
            pinned(g, 1, py=20)
            got |= {n for n in every if oam(g, n)}
        check(got == set(names), f"andando se ve {got}")
        g.shot(f"w7-salamandra-{names[0]}")
        read = newt(g, states, rows, column, row, direction, o_state=1, o_timer=24, o_aux=1 if gape == "Y2" else 2)
        pinned(g, 2, py=20)
        got = {n for n in every if oam(g, n)}
        check(got == {gape}, f"con la boca abierta se ve {got}")
        g.shot(f"w7-salamandra-{gape}")
    touches(g, states, "Y", 2)
    dies(g, states, LEVEL, "Y", 8, 2, y=130, o_aux=1, o_timer=200)
    elements(g, states, LEVEL, "Y", 8, y=130, o_aux=1, o_timer=200)


def test_spit(g, states):
    """Con Aria debajo abre la boca 24 cuadros, escupe hacia abajo y descansa 60."""
    x = (STAGE + 11) * 16
    for dx, py, yes in ((15, 148, True), (16, 148, False), (-16, 148, True), (-17, 148, False), (0, 80, True), (0, 79, False)):
        read = newt(g, states, ceiling(), 11, 5, 0)
        pinned(g, 1, px=x + 3 + dx, py=py)
        check((read("o_state") == 1) == yes, f"con Aria a {dx}, {py}: estado {read('o_state')}")
    where = dict(px=(STAGE + 12) * 16, py=148)
    read = newt(g, states, ceiling(), 11, 5, 0)
    heard = sounds(g, 30, **where)
    check(heard["ALERT"] == [1] and heard["DROP"] == [25], f"sonidos: {heard}")
    read = newt(g, states, ceiling(), 11, 5, 0)
    log = []
    for i in range(1, 110):
        pinned(g, 1, px=left(read) + 3, py=148)                 # siempre debajo
        log.append((i, read("o_state"), len(flying(g)), left(read)))
    open_ = [i for i, s, _, _ in log if s]
    check(open_[:24] == list(range(1, 25)) and open_[24] == 85, f"boca abierta 24 y descanso 60: {open_[:30]}")
    check([i for i, _, n, _ in log if n][0] == 25 and max(n for _, _, n, _ in log) == 1, "no escupe una bala al cerrar la boca")
    check(log[23][3] == log[0][3] and log[80][3] - log[25][3] in (27, 28), "con la boca abierta se mueve, o descansando no anda")
    for direction, side in ((0, 9), (1, -1)):
        read = newt(g, states, ceiling(), 11, 5, direction)
        pinned(g, 24, px=left(read) + 3, py=148)
        at_x, drop = left(read), []
        for _ in range(11):
            pinned(g, 1, px=(STAGE + 20) * 16, py=148)
            drop += [(bx - at_x, by - read("o_y")) for bx, by in flying(g)]
        check({bx for bx, _ in drop} == {side} and [by for _, by in drop] == [9, 10, 11, 13, 14, 16, 18, 20, 22, 24, 27], f"la bala sale y cae por {drop}")
    stage(g, states, LEVEL)
    bullet(g, states, "SPIT", 6, 8, 2)


# ---------------------------------------------------------- moldes y lava

def foundry(g, states):
    """En el mapa, ante los moldes, sin andantes y con el molde a cero; devuelve (estado, ir a una cam_col, andantes)."""
    e, at = g.e, g.e.symbols

    def walkers():
        return [(e[at["o_x"] + i] + 256 * e[at["o_xh"] + i], e[at["o_y"] + i], e[at["o_dir"] + i], i)
                for i in range(MAX_OBJ) if e[at["o_type"] + i] == kind("W")]

    def clear():
        for i in range(MAX_OBJ):
            e[at["o_type"] + i] = 0

    def go(col):
        px = e["px", 2]
        for _ in range(900):
            if e["cam_col"] == col:
                break
            px += 4 if e["cam_col"] < col else -4
            e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2], e["invuln"] = px, 20, 0, 0, 60
            clear()
            g.run(1)
        check(e["cam_col"] == col, f"la cámara no llega a {col}")
        for _ in range(3):
            air(e["px", 2])
        clear()
        e[at["world7.mold_t"]] = 0

    def air(px):
        e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2], e["invuln"] = px, 20, 0, 0, 60
        g.run(1)

    if ("foundry",) not in states:
        states["foundry",] = start_level(g, states, LEVEL)
    e.load(states["foundry",])
    go(112)
    return e.save(), go, walkers, lambda: air(e["px", 2])


def test_molds(g, states):
    """Cada 180 cuadros sale un andante del molde, con chispas antes, hasta 2 vivos; sin quemador, ninguno."""
    e, at = g.e, g.e.symbols
    snap, go, walkers, step = foundry(g, states)
    e[at["o_dir"]] = 0                                       # que no salga bien por lo que dejó otro en su hueco
    sparks, born, prev = [], [], [0] * 6
    for i in range(1, 741):
        step()
        now = fx(g)
        sparks += [(i, e[at["f_x"] + k], e[at["f_y"] + k]) for k in range(6) if now[k] == FX_SPARK and prev[k] != FX_SPARK]
        prev = now
        for w in walkers():
            if w[3] not in [b[1] for b in born]:
                born.append((i, w[3], w[:3]))
        if i == 700:
            e[at["o_type"] + born[0][1]] = 0
            born = born[1:]
            born.insert(0, (0, -1, None))
    check([b[0] for b in born[1:]] == [360, 720], f"nacen en {[b[0] for b in born]}: {born}")
    x, y, direction = born[1][2]
    check(1902 <= x <= 1904 and y == 128 and direction == 1, f"nace en {x}, {y}, mirando {direction}")
    got = [(t, sx) for t, sx, _ in sparks if t <= 180]
    check([t for t, _ in got] == [152, 160, 168, 176] and all(sx == 1908 & 255 for _, sx in got) and all(126 <= sy <= 128 for _, _, sy in sparks), f"chispas: {sparks[:8]}")
    e.load(snap)
    for _ in range(179):
        step()
    check(not walkers(), "sale antes de 180")
    step()
    check(len(walkers()) == 1, "no sale a los 180")
    x = walkers()[0][0]
    for _ in range(20):
        step()
    check(walkers()[0][0] == x - 10, "no anda a la izquierda")
    g.shot("w7-molde")

    for col, casts in ((103, False), (104, True), (119, True), (120, False)):
        e.load(snap)
        go(col)
        for _ in range(200):
            step()
        check(bool(walkers()) == casts, f"con la cámara en {col}: {walkers()}")

    e.load(snap)
    burner = 121 * 16 + 8
    check(e[0x6000 + burner] == block(g, "flame"), "no hay quemador")
    use(g, WATER)
    put_shot(e, 0, 1, 121 * 16 - 12, 8 * 16 + 4)
    for _ in range(10):
        step()
    check(e[0x6000 + burner] != block(g, "flame"), "la gota de WATER no lo apaga")
    for _ in range(400):
        step()
    check(not walkers() and FX_SPARK not in fx(g), f"apagado sale {walkers()}")


def test_glow(g, states):
    """El color de la lava alterna cada 16 cuadros entre el suyo y $28."""
    stage(g, states, LEVEL, rows_with({(c, 11): "~" for c in range(8, 14)}))
    at = g.e.symbols
    own = g.e[at["pal_target"] + 3]
    colors, frames = [], []
    for _ in range(96):
        pinned(g, 1)
        colors.append(g.e[at["pal_buf"] + 3])
        frames.append(g.e.image().crop((0, 208, 96, 224)).tobytes())
    flips = [i for i in range(1, 96) if colors[i] != colors[i - 1]]
    check(set(colors) == {own, 0x28} and {b - a for a, b in zip(flips, flips[1:])} == {16}, f"{own:02x}: {set(colors)}, cambia en {flips}")
    check(len(set(frames)) >= 2 and frames[flips[0] + 3] != frames[flips[1] + 3] and frames[flips[0] + 3] == frames[flips[2] + 3],
          "en pantalla no brilla")


GROUPS = [[test_table, test_slag, test_ember, test_glow, test_molds],
          [test_press, test_press_sound, test_press_hurt, test_press_run],
          [test_ladle, test_ladle_floor],
          [test_boiler, test_blast, test_newt, test_spit]]
