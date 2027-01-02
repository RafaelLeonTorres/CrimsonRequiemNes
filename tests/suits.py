"""Los trajes, el corazón, los botes de vida y el menú."""
from game import *  # noqa: F401,F403

ROOM = BANK_ROOM + 1                      # su mundo es su banco, contando desde 1
ORIGIN = (STAGE + 15) * 16 + 3            # la x de Aria en el centro del escenario
FLAT = ["." * 32] * 11 + ["#" * 32] * 2
LEVEL_NAMES = {3: LEAP, 5: TIDE, 7: WING}
BIT = {BREEZE: 1, LEAP: 2, TIDE: 4, WING: 8}


def s16(e, name):
    v = e[name, 2]
    return v - 65536 if v > 32767 else v


def rows_with(cells):
    rows = [list(r) for r in FLAT]
    for (c, r), ch in cells.items():
        rows[r][c] = ch
    return ["".join(r) for r in rows]


def pool(water="w", top=4, extra=None):
    """Agua de la fila top a la 10, en todo el ancho."""
    cells = {(c, r): water for c in range(32) for r in range(top, 11)}
    cells.update(extra or {})
    return rows_with(cells)


def run(g, seq):
    """[(botones, cuadros)] -> lo más alto que sube Aria sobre el suelo."""
    peak = s16(g.e, "py")
    for buttons, n in seq:
        for _ in range(n):
            g.run(1, *buttons.split())
            peak = min(peak, s16(g.e, "py"))
    return FLOOR - peak


def jump(second=22, hold_up=False):
    a = "UP A" if hold_up else "A"
    return [("", 1), (a, second), ("", 1), (a, 60)]


def place(g, x=ORIGIN, y=FLOOR, grounded=1):
    e = g.e
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2], e["grounded"] = x, y, 0, 0, grounded
    if not grounded:
        e["coyote"] = 0


def ledge(g, states, suit, height):
    """¿Se puede acabar de pie en una repisa height bloques más alta, a la derecha?"""
    top = 11 - height
    rows = rows_with({(c, top): "=" for c in range(16, 32)})
    presses = {BREEZE: [[("", 1), ("A", t), ("", 1), ("A", d), ("RIGHT A", 60), ("", 30)] for t in range(14, 30, 2) for d in (0, 6)],
               LEAP: [[("", 1), ("UP A", t), ("UP A RIGHT", 60), ("", 40)] for t in (2, 14, 22, 30, 36)]}[suit]
    for seq in presses:
        stage(g, states, 1, rows, voice=suit)
        run(g, seq)
        if g.e["grounded"] and s16(g.e, "py") == FLOOR - height * 16:
            return True
    return False


def gap(g, states, voice, width):
    """¿Se cruza corriendo un foso de width bloques?"""
    rows = ["." * 32] * 11 + ["#" * 20 + "." * width + "#" * (12 - width)] * 2
    stage(g, states, 1, rows, voice=voice)
    start, e = g.e.save(), g.e
    seconds = range(6, 40, 3) if voice == BREEZE else (0,)
    for first in range(24, 48):
        for second in seconds:
            e.load(start)
            for i in range(140):
                g.run(1, "RIGHT", *(["A"] if i >= first and not (second and i == first + second) else []))
                if e["dead_timer"] or (e["grounded"] and i > first + 8):
                    break
            if not e["dead_timer"] and e["grounded"] and (e["px", 2] - 3) // 16 >= STAGE + 19 + width:
                return True
    return False


def test_breeze_height(g, states):
    stage(g, states, 1, voice=CRIMSON)
    plain = run(g, jump())
    check(48 <= plain < 64, f"el salto normal sube {plain}")
    check(ledge(g, states, BREEZE, 5), "no llega a una repisa 5 bloques más alta")
    check(not ledge(g, states, BREEZE, 6), "llega a una repisa de 6")
    stage(g, states, 1, voice=BREEZE)
    high = run(g, jump())
    check(80 <= high < 96, f"sube {high}")
    return f"normal {plain} px, BREEZE {high} px"


def test_breeze_hands(g, states):
    """Como lo pulsa una persona: con un toque corto o largo y soltando más o menos, sube siempre lo mismo."""
    good = []
    for first in (4, 8, 12, 18, 22):
        for pause in (2, 6, 10, 13):
            stage(g, states, 1, voice=BREEZE)
            good.append(80 <= run(g, [("", 1), ("A", first), ("", pause), ("A", 30), ("", 30)]) < 96)
    check(sum(good) >= 19, f"solo sale {sum(good)} de {len(good)} veces")
    return f"{sum(good)} de {len(good)}"


def test_breeze_gap(g, states):
    # apurando los 6 cuadros del borde, el salto corriendo normal cruza 6
    check(gap(g, states, CRIMSON, 6) and not gap(g, states, CRIMSON, 7), "el salto corriendo normal ya no cruza justo 6")
    check(gap(g, states, BREEZE, 6), "con BREEZE no cruza 6")
    check(not gap(g, states, BREEZE, 7), "con BREEZE cruza 7")


def test_breeze_rules(g, states):
    e = g.e
    stage(g, states, 1, voice=BREEZE)
    run(g, [("", 1), ("A", 20), ("", 1)])
    g.run(1, "A")
    check(s16(e, "pvy") <= -0x3F0 and e["pvx", 2] == 0, f"impulso {s16(e, 'pvy')}")
    check(e["jumpbuf"] == 0, "la A del impulso deja un salto guardado")
    check(e["energy"] == 16, "gasta barra")
    g.run(1, "A")
    check(drawn(g, "ms_gale"), "no se ve la ráfaga")
    before = s16(e, "pvy")
    g.run(1, "RIGHT")
    check(s16(e, "pvy") == before + 0x38, "soltar A recorta el impulso")
    top = 0
    for _ in range(12):
        g.run(1, "RIGHT")
        top = max(top, s16(e, "pvx"))
    check(top == 0x100, f"corre a {top}")
    g.run(1, "RIGHT", "A")
    check(s16(e, "pvy") > -0x300, "segundo impulso en el mismo salto")
    for _ in range(80):
        g.run(1)
    check(e["grounded"] and not e["lifted"], "no lo recupera al pisar suelo")
    run(g, [("A", 20), ("", 1), ("A", 1)])
    check(s16(e, "pvy") <= -0x3F0, "no impulsa en el salto siguiente")

    for fall, works in ((0x200, True), (0x410, False)):      # recién empezada la caída vale; después, la A queda para el suelo como siempre
        stage(g, states, 1, voice=BREEZE)
        run(g, [("", 1), ("A", 22), ("", 1)])
        while s16(e, "pvy") < fall:
            g.run(1)
        g.run(1, "A")
        check((s16(e, "pvy") < 0) == works and bool(e["jumpbuf"]) != works, f"cayendo a {fall:#x}: {s16(e, 'pvy')}")
        if works:
            top = 0
            for _ in range(20):
                g.run(1, "RIGHT", "A")
                top = max(top, s16(e, "pvx"))
            check(top == 0x40, f"tras un impulso tardío corre a {top}")

    stage(g, states, 1, rows_with({(c, 11): "." for c in range(16, 32)}), voice=BREEZE)
    for _ in range(40):                       # al salir del borde, la A de los 6 cuadros es un salto normal
        g.run(1, "RIGHT")
        if not e["grounded"]:
            break
    g.run(2, "RIGHT")
    g.run(1, "RIGHT", "A")
    check(s16(e, "pvy") < -0x400 and not e["lifted"], "con coyote no salta normal")

    stage(g, states, 1, pool(), voice=BREEZE)
    place(g, y=100, grounded=0)
    g.run(8)
    check(e["wet"], "no está en el agua")
    e["pvy", 2] = 0
    g.run(1, "A")
    check(not e["lifted"], "impulsa dentro del agua")

    stage(g, states, 1, voice=BREEZE)
    run(g, [("", 1), ("A", 20), ("", 1)])
    e["hurt_timer"] = 20
    g.run(1, "A")
    check(not e["lifted"], "impulsa mientras la hieren")


def test_leap(g, states):
    e = g.e
    check(ledge(g, states, LEAP, 9), "no llega a 9 bloques")
    check(not ledge(g, states, LEAP, 10), "llega a 10")
    stage(g, states, 1, voice=LEAP)
    for energy in (16, 0):                    # con A basta, y es gratis
        stage(g, states, 1, voice=LEAP)
        e["energy"] = energy
        run(g, [("", 1), ("A", 1)])
        check(e["energy"] == energy and s16(e, "pvy") < -0x7C0 and e["jumpbuf"] == 0, f"barra {e['energy']}, pvy {s16(e, 'pvy')}, guardado {e['jumpbuf']}")
        high = run(g, [("A", 60)])
        check(144 <= high < 160, f"con {energy} de barra sube {high}")
    stage(g, states, 1, voice=LEAP)
    short = run(g, [("", 1), ("A", 6), ("", 60)])
    check(24 < short < 96, f"soltando pronto sube {short}")
    check(e["grounded"], "no acaba en el suelo")


def test_leap_then_breeze(g, states):
    """Cambiar a BREEZE en pleno salto de LEAP no suma los dos."""
    peaks = []
    for change in (False, True):
        stage(g, states, 1, FLAT, voice=LEAP)
        e = g.e
        g.run(1)
        peak = run(g, [("UP A", 34)])
        if change:
            e["suit"] = 1
        peaks.append(max(peak, run(g, [("", 1), ("A", 60)])))
    check(peaks[1] <= peaks[0], f"suben {peaks}")
    return f"{peaks[0]} px"


def test_leap_ceilings(g, states):
    """A 8 px por cuadro: ni atraviesa techos ni se queda dentro, en ninguno."""
    e, at = g.e, g.e.symbols
    for row in range(2, 8):
        for ch, stop in (("#", True), ("=", False)):
            stage(g, states, 1, rows_with({(c, row): ch for c in range(32)}), voice=LEAP)
            place(g)                          # el escenario la deja caer desde arriba: vuelve al suelo
            g.run(4)
            top = 999
            for i in range(90):
                g.run(1, *(["UP", "A", "RIGHT"] if i else []))
                y = s16(e, "py")
                top = min(top, y)
                if stop:
                    check(y >= (row + 1) * 16, f"techo en la fila {row}: py={y}")
            check(stop or top < row * 16 - 28, f"la plataforma de la fila {row} la frena: {top}")
            check(e["grounded"], f"fila {row} {ch}: no vuelve al suelo")
    stage(g, states, 1, rows_with({(c, r): "#" for c in (17, 18) for r in range(0, 9)}), voice=LEAP)
    for i in range(90):                       # contra un saliente, en diagonal
        g.run(1, *(["UP", "A", "RIGHT"] if i else []))
        x, y = e["px", 2], s16(e, "py")
        check(not (x + 9 >= (STAGE + 17) * 16 and y < 9 * 16), f"se mete en la pared: {x},{y}")
    return "techos de las filas 2 a 7"


def test_tide_swim(g, states):
    e = g.e
    wanted = {"": (0, 0), "RIGHT": (384, 0), "LEFT": (-384, 0), "UP": (0, -384), "DOWN": (0, 384),
              "UP RIGHT": (384, -384), "UP LEFT": (-384, -384), "DOWN RIGHT": (384, 384), "DOWN LEFT": (-384, 384)}
    stage(g, states, 1, pool(top=2), voice=TIDE)
    place(g, y=90, grounded=0)
    g.run(20)
    check(e["wet"], "no está en el agua")
    start = e.save()
    for buttons, speed in wanted.items():
        e.load(start)
        g.run(14, *buttons.split())
        check((s16(e, "pvx"), s16(e, "pvy")) == speed, f"{buttons!r}: {s16(e, 'pvx')}, {s16(e, 'pvy')}")
    e.load(start)
    at = e["px", 2], s16(e, "py")
    g.run(120)
    check((e["px", 2], s16(e, "py")) == at, f"no flota quieta: {at} -> {e['px', 2]}, {s16(e, 'py')}")
    check(e["energy"] == 16, "gasta barra")
    seen = False
    for _ in range(100):
        g.run(1)
        seen |= drawn(g, "ms_bubble")
    check(seen, "sin burbujas")
    e["hurt_timer"] = 30
    y = s16(e, "py")
    g.run(20, "UP")
    check(s16(e, "py") > y, "herida, nada igual")


def test_tide_streams(g, states):
    e = g.e
    for water, way in (("s", 1), ("z", -1)):
        for voice, moves in ((CRIMSON, way), (TIDE, 0)):
            stage(g, states, 1, pool(water), voice=voice)
            g.run(5)
            x = e["px", 2]
            g.run(30)
            got = (e["px", 2] > x) - (e["px", 2] < x)
            check(got == moves, f"corriente {water}, {voice}: {got}")


def test_tide_exit(g, states):
    e = g.e
    stage(g, states, 1, pool(top=6), voice=TIDE)
    place(g, y=FLOOR - 30, grounded=0)
    g.run(10)
    ys = []
    for _ in range(150):                      # hacia arriba: se queda en la superficie, sin salir ni rebotar
        g.run(1, "UP")
        ys.append(s16(e, "py"))
    check(e["wet"] and max(ys[-60:]) == min(ys[-60:]), f"en la superficie: {sorted(set(ys[-60:]))}")
    surface = 6 * 16
    check(surface - 8 <= ys[-1] + 8 <= surface + 8, f"se queda en y={ys[-1]}")
    g.run(20, "DOWN")
    check(s16(e, "py") > ys[-1] + 16, "se queda enganchada en la superficie")
    g.run(60, "UP")
    g.run(1, "UP", "A")
    check(s16(e, "pvy") < -0x380, "A no la impulsa fuera")
    top = min((g.run(1, "A"), s16(e, "py"))[1] for _ in range(40))
    check(top + 28 < surface, f"los pies no salen del agua: {top + 28}")
    check(top + 28 > surface - 48, f"sale demasiado: {top + 28}")
    stage(g, states, 1, pool(top=6, extra={(c, 5): "#" for c in range(17, 32)}), voice=TIDE)
    place(g, y=FLOOR - 30, grounded=0)        # y se puede subir a una orilla un bloque por encima
    g.run(10)
    g.run(60, "UP")
    g.run(1, "UP", "A")
    g.run(70, "A", "RIGHT")
    check(e["grounded"] and s16(e, "py") == 5 * 16 - 28, f"no sale a la orilla: {s16(e, 'py')}")
    stage(g, states, 1, voice=TIDE)           # en seco es como cualquiera
    check(48 <= run(g, [("", 1), ("A", 60)]) < 64, "fuera del agua salta distinto")
    run(g, [("", 60)])
    run(g, [("A", 10), ("UP", 20)])
    check(s16(e, "pvy") > 0, "nada fuera del agua")


def test_tide_live(g, states):
    e = g.e
    stage(g, states, 1, pool("e", top=2), voice=TIDE)
    place(g, y=90, grounded=0)
    e["live_timer"] = 0
    g.run(10)
    check(lost(g) == 2, f"el agua electrificada le quita {lost(g)}")


def test_wing(g, states):
    e = g.e
    stage(g, states, 1, voice=WING)
    run(g, [("", 1), ("A", 60)])
    check(e["grounded"] and e["energy"] == 16, "la A del salto ya vuela")
    wanted = {"": (0, 0), "RIGHT": (384, 0), "LEFT": (-384, 0), "UP": (0, -384), "DOWN": (0, 384),
              "UP RIGHT": (384, -384), "UP LEFT": (-384, -384), "DOWN RIGHT": (384, 384), "DOWN LEFT": (-384, 384)}
    stage(g, states, 1, voice=WING)
    place(g, y=60, grounded=0)
    g.run(1, "A")
    check(e["flying"] and e["energy"] == 15 and e["jumpbuf"] == 0, f"vuelo {e['flying']}, barra {e['energy']}")
    start = e.save()
    for buttons, speed in wanted.items():
        e.load(start)
        g.run(6, "A", *buttons.split())
        check((s16(e, "pvx"), s16(e, "pvy")) == speed, f"{buttons!r}: {s16(e, 'pvx')}, {s16(e, 'pvy')}")
    e.load(start)
    y = s16(e, "py")
    seen = set()
    for _ in range(30):
        g.run(1, "A")
        seen |= {n for n in ("ms_wing0", "ms_wing1") if drawn(g, n)}
    check(s16(e, "py") == y, "sin cruceta no se queda quieta")
    check(len(seen) == 2, f"las alas no aletean: {seen}")

    e.load(start)                             # un punto al empezar y otro cada 12 cuadros
    frames, spent = 1, []
    while e["flying"] and frames < 300:
        before = e["energy"]
        g.run(1, "A")
        frames += 1
        if e["energy"] != before:
            spent.append(frames)
    check(e["energy"] == 0 and frames == 193, f"vuela {frames - 1} cuadros y le queda {e['energy']}")
    check(all(b - a == 12 for a, b in zip(spent, spent[1:])) and len(spent) == 15, f"gasta en {spent}")
    g.run(20, "A")
    check(s16(e, "pvy") > 0, "sin barra no cae")

    e.load(start)
    g.run(10, "A", "UP")
    g.run(1, "UP")
    check(not e["flying"], "soltar A no corta el vuelo")
    check(s16(e, "pvy") > -0x140, "al soltar sigue subiendo")
    g.run(20)
    left = e["energy"]
    g.run(1, "A")
    check(e["flying"] and e["energy"] == left - 1, "no lo reanuda")

    e.load(start)                             # tope arriba
    low = 999
    for _ in range(150):
        g.run(1, "A", "UP")
        low = min(low, s16(e, "py"))
    check(4 <= low <= 6, f"sube hasta y={low}")

    e.load(start)                             # al aterrizar no queda un salto guardado
    for _ in range(90):
        g.run(1, "A", "DOWN")
    g.run(10, "A")
    check(e["grounded"] and not e["flying"] and s16(e, "py") == FLOOR, "no aterriza")

    e.load(start)
    e["hurt_timer"] = 20
    y = s16(e, "py")
    g.run(10, "A")
    check(not e["flying"] and s16(e, "py") > y, "vuela herida")
    stage(g, states, 1, pool(), voice=WING)
    place(g, y=100, grounded=0)
    g.run(8)
    e["pvy", 2] = 0
    g.run(1, "A")
    check(not e["flying"] and e["energy"] == 16, "vuela en el agua")
    return f"{frames - 1} cuadros con la barra llena"


def test_explorer(g, states):
    """El explorador de los niveles sabe usar cada traje: llega con él y no sin él."""
    e = g.e
    high = rows_with({(c, 3): "=" for c in range(18, 32)})                      # 8 bloques
    pit = ["." * 32] * 11 + ["#" * 17 + "." * 10 + "#" * 5] * 2                 # 10 bloques de foso
    water = pool(top=2, extra={(c, r): "#" for c in range(18, 22) for r in range(5, 11)})
    ledge5 = rows_with({(c, 6): "=" for c in range(17, 32)})
    cases = ((BREEZE, ledge5, lambda: e["grounded"] and s16(e, "py") == 6 * 16 - 28),
             (LEAP, high, lambda: e["grounded"] and s16(e, "py") == 3 * 16 - 28),
             (TIDE, water, lambda: e["px", 2] > (STAGE + 23) * 16),
             (WING, pit, lambda: e["grounded"] and e["px", 2] >= (STAGE + 27) * 16))
    for suit, rows, goal in cases:
        stage(g, states, 1, rows)
        if suit == TIDE:
            place(g, y=120, grounded=0)
            g.run(8)
        start = e.save()
        area = ((STAGE + 10) * 16, (STAGE + 31) * 16)
        check(search(g, start, goal, (suit,), area)[0], f"con {SUIT_NAMES[suit]} no encuentra el camino")
        if suit != TIDE:
            check(not search(g, start, goal, (CRIMSON,), area)[0], f"sin {SUIT_NAMES[suit]} también llega")


def hud_line(g):
    return read_screen(g)[2]


def menu_rows(g):
    """El texto de las filas de la ventana. Va con el nivel, así que no cae en la rejilla de la pantalla."""
    img = g.e.image()
    left, top, pixels = (256 - img.width) // 2, (240 - img.height) // 2, img.load()
    shift = -(g.e["cam_x", 2] & 7)

    def white(x, y):
        return 0 <= x < img.width and 0 <= y < img.height and min(pixels[x, y]) > 200
    return ["".join(GLYPHS.get(tuple(tuple(white(col * 8 + x + shift - left, (4 + row) * 8 + y - top) for x in range(8)) for y in range(8)), " ")
                    for col in range(33)) for row in range(20)]


def open_menu(g):
    g.e.press("START", 14)
    check(g.e["state"] == MENU and g.e["menu_step"] == 6, "el menú no se abre")


def close_menu(g, button="START"):
    g.e.press(button, 14)
    check(g.e["state"] == PLAY, "el menú no se cierra")


def room(g, states, dif=NORMAL):
    """En la sala, que da las seis voces: quieta, sin nadie y sin trajes escondidos."""
    e, key = g.e, f"suits_room{dif}"
    if key not in states:
        e.load(start_level(g, states, ROOM, dif=dif))
        for i in range(64):
            e[e.symbols["spawn_state"] + i] = 3
        hold(g, 40)
        states[key] = e.save()
    e.load(states[key])


def test_colors(g, states):
    e = g.e
    room(g, states)
    e["suits"] = 15
    colors = []
    open_menu(g)
    for _ in range(6):
        e.press("DOWN", 3)
    for suit, color in ((BREEZE, 0x24), (LEAP, 0x18), (TIDE, 0x1C), (WING, 0x33)):
        check(e["suit"] == suit - BREEZE + 1 and e["voice"] == CRIMSON, f"menú: {e['suit']}, {e['voice']}")
        check(e["pal_buf"] is not None and e[e.symbols["pal_buf"] + 18] == color, f"color de {SUIT_NAMES[suit]}")
        colors.append(color)
        g.shot(f"menu_{SUIT_NAMES[suit]}")
        e.press("DOWN", 3)
    for _ in range(5):
        e.press("UP", 3)
    check((e["voice"], e["suit"]) == (WATER, 0) and e[e.symbols["pal_buf"] + 18] == 0x12, "una voz no quita el traje")
    close_menu(g)


def test_hud_names(g, states):
    e = g.e
    stage(g, states, 1)
    for suit, name in SUIT_NAMES.items():
        use(g, suit)
        e["hud_dirty"] = 16
        g.run(4)
        check(T(name) in hud_line(g), f"el marcador no dice {name}: {hud_line(g)!r}")
    use(g, CRIMSON)
    e["hud_dirty"] = 16
    g.run(4)
    check(not hud_line(g).strip(), f"con una sola voz la línea va vacía: {hud_line(g)!r}")


def test_looks(g, states):
    """Las fotos de cada traje haciendo lo suyo, puesto desde el menú para que tenga su color."""
    e = g.e
    for n, suit in enumerate((BREEZE, LEAP, TIDE, WING)):
        stage(g, states, 1, pool(top=4) if suit == TIDE else None)
        e["suits"] = 15
        if suit == TIDE:
            place(g, y=110, grounded=0)
            g.run(10)
        open_menu(g)
        for _ in range(n + 1):
            e.press("DOWN", 3)
        close_menu(g)
        g.run(160)
        check(e["suit"] == suit - BREEZE + 1, "no se lo pone")
        if suit == BREEZE:
            run(g, [("A", 20), ("", 1), ("A", 9)])
        elif suit == LEAP:
            run(g, [("UP A", 22)])
        elif suit == TIDE:
            run(g, [("RIGHT UP", 6)])
            for _ in range(100):
                g.run(1)
                if e["bub_t"] == 20:
                    break
        else:
            run(g, [("A", 14), ("", 1), ("A UP RIGHT", 16)])
        g.shot(f"suit_{SUIT_NAMES[suit]}")


def pick(g, kind):
    """Pone el objeto donde está Aria y deja que lo coja."""
    e = g.e
    put_enemy(g, kind, e["px", 2] - 2, s16(e, "py") + 10, slot=0)
    g.run(2)
    check(not g.objects(kind), "no lo coge")


def test_heart(g, states):
    e = g.e
    for dif, name in ((NORMAL, "NORMAL"), (EASY, "EASY"), (HARD, "HARD")):
        stage(g, states, 1, dif=dif)
        lives, e["energy"] = e["lives"], 3
        pick(g, HEALTH)
        check(e["lives"] == lives + (dif != HARD), f"{name} llena: {e['lives']} vidas")
        check(e["hp"] == e["max_hp"] and e["energy"] == 16, f"{name}: vida o barra")
        stage(g, states, 1, dif=dif)
        lives, e["hp"] = e["lives"], e["max_hp"] - 1
        pick(g, HEALTH)
        check(e["lives"] == lives and e["hp"] == e["max_hp"], f"{name}: le faltaba un punto y da vida")
    stage(g, states, 1)
    e["lives"] = 9
    pick(g, HEALTH)
    check(e["lives"] == 9, "pasa de 9 vidas")
    stage(g, states, 1)
    g.die()                                   # vuelve a salir cada vez: si aún diera vidas, no se acabarían nunca
    g.run(30)
    lives, e["energy"] = e["lives"], 3
    pick(g, HEALTH)
    check(e["lives"] == lives and e["energy"] == 16, f"tras morir da vidas: de {lives} a {e['lives']}")


def test_tank_pickup(g, states):
    e = g.e
    stage(g, states, 1)
    for n in range(1, 12):
        put_enemy(g, TANK, e["px", 2] - 2, s16(e, "py") + 10)
        if n == 1:
            g.run(1)
        g.run(2)
        check(not g.objects(TANK), "no lo coge")
        check(e["tanks"] == min(n, 4), f"botes {e['tanks']} tras {n}")
    stage(g, states, 1)
    put_enemy(g, TANK, e["px", 2] + 40, 160)
    g.run(3)
    check(drawn(g, "ms_tank"), "no se ve el bote")
    put_enemy(g, SUIT, e["px", 2] + 64, 160, slot=1)
    g.run(3)
    check(drawn(g, "ms_hound"), "no se ve el sabueso")
    g.shot("items_tank_hound")


def spawn_item(g, kind, col, row=10):
    """Un objeto del mapa, en el primer hueco de la lista."""
    e = g.e
    for name, value in (("spawn_type", kind), ("spawn_col", col), ("spawn_row", row), ("spawn_state", 0)):
        e[e.symbols[name]] = value
    e["spawn_end"], e["spawn_cursor"] = 1, 0
    g.run(3)


def test_suit_pickup(g, states):
    e = g.e
    for level, suit in ((1, LEAP), (3, LEAP), (5, TIDE), (7, WING), (ROOM, LEAP)):
        if level == ROOM:
            room(g, states)
        else:
            stage(g, states, 1)
            e["world"] = level - 1
        e["suits"], e["energy"], e["voice"] = 1, 2, CRIMSON
        pick(g, SUIT)
        n = suit - BREEZE + 1
        check((e["suit"], e["suits"], e["energy"], e["voice"]) == (n, 1 | BIT[suit], 16, CRIMSON), f"nivel {level}: {e['suit']}, {e['suits']}")
        check(e["hint_t"] > 140, "sin aviso")
    stage(g, states, 1)                       # si ya se tiene, no aparece
    e["world"] = 4
    e["suits"] = 1 | BIT[TIDE]
    spawn_item(g, SUIT, STAGE + 18)
    check(not g.objects(SUIT), "aparece un traje que ya se tiene")
    e["suits"] = 1
    spawn_item(g, SUIT, STAGE + 18)
    check(g.objects(SUIT), "no aparece el que no se tiene")
    stage(g, states, 1)
    spawn_item(g, TANK, STAGE + 18)
    check(g.objects(TANK), "el bote del mapa no aparece")


def test_death_keeps(g, states):
    e = g.e
    stage(g, states, 1)
    e["tanks"], e["suit"], e["suits"] = 4, 2, 3
    g.die()
    g.run(40)
    check((e["tanks"], e["suit"], e["suits"], e["voice"]) == (4, 2, 3, CRIMSON), "se pierden al morir")
    check(e[e.symbols["pal_buf"] + 18] == 0x18, "pierde el color")
    new_game(g, states)
    check((e["tanks"], e["suit"], e["suits"]) == (0, 0, 1), "una partida nueva no empieza de cero")


def test_menu_order(g, states):
    e = g.e
    room(g, states)
    e["suits"], e["tanks"] = 1 | BIT[TIDE], 3
    open_menu(g)
    check(e["menu_sel"] == 0, "la flecha no está en lo que lleva")
    window = menu_rows(g)
    for row, text in ((1, "CRIMSON"), (2, "FIRE"), (6, "WATER"), (8, "BREEZE"), (9, "-------"), (10, "TIDE"), (11, "-------")):
        check(T(text) in window[row], f"fila {row}: {window[row]!r}")
    check("x3" in window[13], f"fila 13: {window[13]!r}")
    g.shot("menu_room")
    seen = []
    for _ in range(9):
        e.press("DOWN", 3)
        seen.append((e["menu_sel"], e["voice"], e["suit"]))
    check(seen == [(1, 1, 0), (2, 2, 0), (3, 3, 0), (4, 4, 0), (5, 5, 0), (6, 0, 1), (8, 0, 3), (10, 0, 0), (0, 0, 0)], f"abajo: {seen}")
    seen = []
    for _ in range(4):
        e.press("UP", 3)
        seen.append(e["menu_sel"])
    check(seen == [10, 8, 6, 5], f"arriba: {seen}")
    close_menu(g, "A")
    check(e["voice"] == WATER and not e["hint_t"], "A no cierra con la voz puesta")
    use(g, TIDE)
    open_menu(g)
    check(e["menu_sel"] == 8, f"con TIDE puesto, la flecha en {e['menu_sel']}")
    close_menu(g)
    check(not e["hint_t"], "avisa sin haber cambiado de traje")
    stage(g, states, 1)                       # sin voces ni botes: CRIMSON, BREEZE y el bote
    open_menu(g)
    seen = []
    for _ in range(3):
        e.press("DOWN", 3)
        seen.append(e["menu_sel"])
    check(seen == [6, 10, 0], f"nivel 1: {seen}")
    check("x0" in menu_rows(g)[13], f"sin botes: {menu_rows(g)[13]!r}")


def test_menu_tank(g, states):
    e = g.e
    room(g, states)
    e["tanks"], e["hp"] = 2, 5
    open_menu(g)
    e.press("UP", 3)
    check(e["menu_sel"] == 10 and (e["voice"], e["suit"]) == (CRIMSON, 0), "pasar por el bote cambia algo")
    top = e["max_hp"]
    g.run(1, "A")
    check(e["filling"] and e["tanks"] == 1, "no usa el bote")
    changes, last = [], 5
    for i in range(1, 80):
        g.run(1, *(["START"] if i % 4 < 2 else ["DOWN"]))        # no atiende botones
        if e["hp"] != last:
            check(e["hp"] == last + 1, "sube más de 1")
            changes.append(i)
            last = e["hp"]
        if not e["filling"]:
            break
    check(last == top and e["state"] == MENU and e["menu_sel"] == 10, f"llena hasta {last}, en {e['menu_sel']}")
    check(all(b - a == 3 for a, b in zip(changes, changes[1:])), f"cada {changes}")
    g.run(3)
    check("x1" in menu_rows(g)[13], f"no baja el número: {menu_rows(g)[13]!r}")
    e.press("A", 4)                           # con la vida llena no se gasta
    check(e["tanks"] == 1 and not e["filling"] and e["state"] == MENU, "gasta con la vida llena")
    close_menu(g)
    use(g, FIRE)                              # bajando hasta el bote se pasa por otras voces y trajes: vuelve a la suya
    e["suits"] = 15
    open_menu(g)
    for _ in range(12):
        if e["menu_sel"] == 10:
            break
        e.press("DOWN", 4)
    check(e["menu_sel"] == 10 and (e["voice"], e["suit"]) == (FIRE, 0), "en el bote no recupera la voz que llevaba")
    e.press("DOWN", 4)
    check(e["menu_sel"] == 0 and e["voice"] == CRIMSON, "tras el bote no sigue la primera")
    close_menu(g)
    e["suits"] = 1
    e["tanks"], e["hp"] = 0, 5
    open_menu(g)
    e.press("UP", 3)
    e.press("A", 20)
    check(e["hp"] == 5 and e["tanks"] == 0 and not e["filling"], "usa un bote que no tiene")
    close_menu(g)
    e["tanks"] = 9
    open_menu(g)
    check("x9" in menu_rows(g)[13], "no dice x9")


def test_hints(g, states):
    e = g.e
    room(g, states)
    e["suits"] = 15
    texts = ("A IN THE AIR - WIND LIFT", "HOLD A - HIGH JUMP", "SWIM ANY WAY IN WATER", "HOLD A IN THE AIR - FLY")
    texts = [T(t) for t in texts]
    for n, text in enumerate(texts):
        room(g, states)
        e["suits"] = 15
        open_menu(g)
        for _ in range(6 + n):
            e.press("DOWN", 3)
        e.press("START", 0)
        for _ in range(20):
            g.run(1)
            if e["state"] == PLAY:
                break
        check(e["hint_t"] == 150, f"aviso de {e['hint_t']}")
        g.run(8)
        check(text in hud_line(g), f"no avisa: {hud_line(g)!r}")
        g.shot(f"hint_{n}")
        g.run(135)
        check(text in hud_line(g), "el aviso dura poco")
        g.run(20)
        line = hud_line(g)
        check(text not in line and T(SUIT_NAMES[BREEZE + n]) in line and line[18] == " ", f"no vuelve: {line!r}")
    stage(g, states, 1)                       # y al recogerlo
    e["world"] = 6
    pick(g, SUIT)
    g.run(10)
    check(texts[3] in hud_line(g), f"al recogerlo: {hud_line(g)!r}")


def picture(g):
    e = g.e
    shown = e["ppumask"]
    e["ppumask"] = 0x0A
    g.run(2)
    data = bytes(e.raw[0])
    e["ppumask"] = shown
    g.run(1)
    return data


def test_menu_clean(g, states):
    """Con todo lo que se puede tener, el menú no deja restos ni pierde cuadros."""
    e = g.e
    for level, xs in ((ROOM, (80, 330, 1000)), (1, (90, 1300))):
        start = start_level(g, states, level)
        for x in xs:
            e.load(start)
            travel(g, x)
            e["hint_t"] = 1                 # el consejo del principio se cierra solo antes de mirar
            hold(g, 3)
            e["suits"], e["tanks"], e["pal_dirty"] = 15, 9, 1
            g.run(2)
            before, lag = picture(g), e["lag_count"]
            open_menu(g)
            for _ in range(12):
                e.press("DOWN", 3)
            for _ in range(12):
                e.press("UP", 3)
            close_menu(g)
            check(e["lag_count"] == lag, f"nivel {level}, x={x}: pierde {e['lag_count'] - lag} cuadros")
            check(e["suit"] == 0 and picture(g) == before, f"nivel {level}, x={x}: deja restos")


def fly_above(g):
    """Con WING puesto, 40 px por encima de la pantalla."""
    place(g, y=-40 & 0xFFFF, grounded=0)


def test_above_the_screen(g, states):
    """Por encima de la pantalla, lo que es sólido en la fila 0 sigue siendo pared: no se sube al techo de una arena."""
    e = g.e
    edge = (STAGE + 20) * 16
    stage(g, states, 1, rows_with({(c, 0): "#" for c in range(20, 32)}), voice=WING)
    fly_above(g)
    for _ in range(80):
        g.run(1, "RIGHT", "A")
        check(s16(e, "py") >= 0 or e["px", 2] + 10 <= edge, f"pasa sobre el techo: x={e['px', 2]} y={s16(e, 'py')}")
    for _ in range(120):
        g.run(1)
    check(e["grounded"] and s16(e, "py") == FLOOR, f"no vuelve al suelo: y={s16(e, 'py')}")


def test_beacon_above_the_screen(g, states):
    e = g.e
    stage(g, states, 1, voice=WING)
    put_enemy(g, BEACON, ORIGIN + 40, 144, 1)
    e["checkpoint"] = 0
    fly_above(g)
    for _ in range(50):
        g.run(1, "RIGHT", "A")
    check(e["px", 2] > ORIGIN + 60 and s16(e, "py") < -28, f"no la ha pasado por arriba: {e['px', 2]}, {s16(e, 'py')}")
    check(e["checkpoint"] == 1, "se queda sin la baliza")


def test_hit_in_a_tunnel(g, states):
    """Un golpe agachada bajo un techo de un bloque no la mete en el suelo."""
    e = g.e
    stage(g, states, 1, rows_with({(c, 9): "#" for c in range(32)}))
    place(g)
    g.run(8, "DOWN")
    check(e["duck"] and s16(e, "py") == FLOOR, "no está agachada en el túnel")
    e["pvy", 2], e["hurt_timer"], e["grounded"] = 0xFE00, 24, 0
    for i in range(30):
        g.run(1)
        check(s16(e, "py") == FLOOR, f"cuadro {i}: y={s16(e, 'py')}")


def test_poses(g, states):
    """Aria tiene cuadro propio al planear y dos al nadar."""
    stage(g, states, 5, voice=WIND)
    hold(g, 24, "A")
    for _ in range(20):
        hold(g, 1, "A")
        if g.e["pvy", 2] < 0x8000 and not g.e["grounded"]:
            break
    hold(g, 4, "A")
    check(g.e["p_frame"] == 28, f"planeando: {g.e['p_frame']}")
    stage(g, states, 5, ["." * 32] * 4 + ["w" * 32] * 7 + ["#" * 32] * 2)
    use(g, TIDE)
    seen = set()
    for i in range(48):
        hold(g, 1, "UP" if i < 24 else "RIGHT")
        if not g.e["grounded"]:
            seen.add(g.e["p_frame"])
    check({29, 30} <= seen, f"nadando: {seen}")


GROUPS = [(test_breeze_hands, test_breeze_height, test_breeze_gap, test_looks, test_poses), (test_explorer,), (test_breeze_rules, test_leap, test_leap_then_breeze, test_leap_ceilings),
          (test_tide_swim, test_tide_streams, test_tide_exit, test_tide_live, test_wing),
          (test_colors, test_hud_names, test_heart, test_tank_pickup, test_suit_pickup, test_death_keeps),
          (test_menu_order, test_menu_tank, test_hints, test_menu_clean),
          (test_above_the_screen, test_beacon_above_the_screen, test_hit_in_a_tunnel)]
