"""El Centinela pálido: cada ataque avisa, hace el daño del plan y se esquiva como dice la tabla, con CRIMSON."""
from bosses import *  # noqa: F401,F403

INHALE, BLOW, CALL, CROUCH, SLIDE, SPIKE = 3, 4, 5, 6, 7, 8
BREATH, ICICLE = 3, 4                        # EB_OWN y EB_OWN + 1
ICE_MELT = "boss3.blk_on"
CROUCHED = [4, 20, 24, 28, 5, 20, 22, 28]
SLIDING = [0, 20, 32, 28, 0, 20, 32, 28]
CALM = [INHALE, CALL, CROUCH, INHALE, CROUCH, CALL, INHALE, CROUCH]
FURY = [SPIKE, CALL, CROUCH, INHALE, SPIKE, CROUCH, CALL, INHALE]


def attack(g, states, turn, rage=0, aria=40, boss=160, voice=CRIMSON):
    """El ataque número turn de la tanda, recién empezado."""
    arena(g, states, 3, voice)
    e = g.e
    place(e, aria, boss)
    e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, turn, 2, 1
    e["hp"], e["invuln"] = 16, 0
    g.run(1)
    check(e["boss_state"] == (FURY if rage else CALM)[turn], f"el turno {turn} saca el estado {e['boss_state']}")
    return e


def breath(g, states, **more):
    return attack(g, states, 0, **more)


def call(g, states, **more):
    return attack(g, states, 1, **more)


def slide(g, states, **more):
    return attack(g, states, 2, **more)


def test_order(g, states):
    """Los turnos de las dos fases, cada ataque con su reposo detrás: 56 en calma y 32 furioso (en NORMAL), nunca menos."""
    for rage, turns in ((0, CALM), (1, FURY)):
        arena(g, states, 3)
        e = g.e
        e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, 0, 2, 1
        seen, rests = [], []
        for _ in range(2500):
            e["invuln"] = 60
            place(e, 40)
            before = e["boss_state"]
            g.run(1)
            now = e["boss_state"]
            if before == 2 and now != 2:
                seen.append(now)
            if before != 2 and now == 2:
                rests.append(e["boss_timer"])
            if len(seen) > 8:
                break
        check(seen == turns + turns[:1], f"furia {rage}: salen {seen}")
        check(set(rests) == {32 if rage else 56}, f"furia {rage}: reposos de {sorted(set(rests))}")


def test_intro(g, states):
    """Cae desde arriba, pega el golpe y descansa; es de hielo y tiene 48 de vida."""
    arena(g, states, 3)
    e = g.e
    check(e["boss_elem"] == ICE and e["boss_hp"] == 48, f"elemento {e['boss_elem']}, vida {e['boss_hp']}")
    check(e["boss_y", 2] == 128 and x_of(e) == 192, f"queda en x={x_of(e)}, y={e['boss_y', 2]}")
    check(boxes(e) == STANDING and e["boss_touch"] == 4, f"cajas {boxes(e)}, toque {e['boss_touch']}")


def test_breath(g, states):
    e = breath(g, states)
    photo(g, "aviso_aliento")
    n = lasts(g, INHALE)
    check(n == 30, f"inspira {n} cuadros")
    shots = flying(g)
    check(shots == [(CAM + 109, 160)], f"la nube sale en {[(x - CAM, y) for x, y in shots]}")
    g.run(1)
    check(flying(g)[0][0] == CAM + 106, "la nube no va a 3 px por cuadro")
    g.run(4)
    g.shot("nube")
    n = 5 + lasts(g, BLOW)
    check(n == 24 and e["boss_state"] == 2, f"sopla {n} cuadros")

    e = breath(g, states)
    lost = damage(g)
    check(lost == 3, f"la nube quita {lost}")
    e = breath(g, states, voice=FIRE)
    lost = damage(g)
    check(lost == 2, f"con FIRE, que vence al hielo, quita {lost}: la nube no es ICE")

    # de pie justo donde sale, a su derecha; y en los dos bordes
    for aria, boss, at in ((200, 100, 135), (8, 30, 21), (8, 73, 22), (240, 190, 225)):
        e = breath(g, states, aria=aria, boss=boss)
        lasts(g, INHALE, hold_hp=False)
        check(flying(g) and flying(g)[0][0] == CAM + at, f"boss en {boss}: la nube sale en {[x - CAM for x, _ in flying(g)]}")
        breath(g, states, aria=aria, boss=boss)
        check(damage(g, 100) == 3, f"Aria en {aria} no recibe la nube")


def test_breath_size(g, states):
    """La nube mide 48 x 16: da por un píxel y por uno no."""
    for dx, want in ((47, 3), (48, 0), (-9, 3), (-10, 0)):
        arena(g, states, 3)
        place(g.e, 60, 200)
        g.e["boss_state"], g.e["boss_timer"] = 2, 200
        put_bullet(g, 0, BREATH, CAM + 60 - dx, 160)
        g.run(1)
        got = g.e["max_hp"] - g.e["hp"]
        check(got == want, f"con Aria a {dx} px del borde de la nube pierde {got}")


def test_breath_jump(g, states):
    notes = []
    for aria, boss in ((40, 160), (200, 60)):
        breath(g, states, aria=aria, boss=boss)
        n = window(g)
        check(n >= 13, f"saltando la nube con Aria en {aria}: {n} cuadros de margen")
        notes.append(n)
    return f"margen {notes}"


def test_slide(g, states):
    e = slide(g, states)
    photo(g, "aviso_derrape")
    check(boxes(e) == CROUCHED, f"agachado, cajas {boxes(e)}")
    n = lasts(g, CROUCH)
    check(n == 30, f"se agacha {n} cuadros")
    g.run(1)
    check(x_of(e) == 157 and boxes(e) == SLIDING, f"derrapa en x={x_of(e)} con cajas {boxes(e)}")
    g.run(8)
    check(x_of(e) == 133, f"no va a 3 px por cuadro: x={x_of(e)}")
    g.shot("derrape")
    lasts(g, SLIDE)
    check(x_of(e) == 4 and e["boss_state"] == 2, f"a la izquierda para en x={x_of(e)}")
    g.run(1)
    check(boxes(e) == STANDING, "no vuelve a las cajas de pie")

    slide(g, states, aria=230, boss=30)
    lasts(g, CROUCH)
    lasts(g, SLIDE)
    check(x_of(e) == 208, f"a la derecha para en x={x_of(e)}")

    for aria, boss in ((40, 160), (232, 30)):
        slide(g, states, aria=aria, boss=boss)
        lost = damage(g)
        check(lost == 4, f"el derrape quita {lost} a Aria en {aria}")


def test_slide_jump(g, states):
    notes = []
    for aria, boss in ((60, 180), (190, 40)):
        slide(g, states, aria=aria, boss=boss)
        n = window(g)
        check(n >= 13, f"saltando el derrape con Aria en {aria}: {n} cuadros de margen")
        notes.append(n)
    return f"margen {notes}"


def test_postures(g, states):
    """Cada estado se ve distinto: son los avisos. Agachado tiembla; al caer y al acabar el derrape sacude la pantalla."""
    e = arena(g, states, 3) or g.e
    check(drawn(g, "boss3.ms_boss_idle"), "en reposo no se le ve de pie")
    for turn, first, then in ((0, "inhale", "blow"), (1, "call", "idle"), (2, "crouch", "slide")):
        attack(g, states, turn)
        g.run(3)
        check(drawn(g, f"boss3.ms_boss_{first}") and not drawn(g, "boss3.ms_boss_idle"), f"el turno {turn} no se ve venir")
        if first == "crouch":
            seen = set()
            for _ in range(8):
                g.run(1)
                seen.add(min(e.ram[i + 3] for i in range(0x200, 0x300, 4) if e.ram[i] < 239 and e.ram[i + 3] > 120))
            check(len(seen) == 2, "agachado no tiembla")
        lasts(g, e["boss_state"])
        g.run(3)
        check(drawn(g, f"boss3.ms_boss_{then}"), f"tras {first} no se ve {then}")
    lasts(g, SLIDE)
    check(e["shake"], "el derrape acaba sin golpe")
    e["shake"], e["boss_state"], e["boss_timer"], e["boss_y", 2] = 0, 1, 90, 100
    e["boss_vy", 2] = 0
    while e["boss_y", 2] < 128 or e["boss_timer"] == 90:
        e["invuln"] = 60
        g.run(1)
    check(e["shake"], "cae sin golpe")


def test_rage_stands_up(g, states):
    """La furia a medio derrape: cajas de pie."""
    e = slide(g, states)
    lasts(g, CROUCH)
    g.run(3)
    e["boss_state"], e["boss_timer"] = 0x80, 60
    g.run(2)
    check(boxes(e) == STANDING, f"en la furia, cajas {boxes(e)}")


def columns(e):
    return [sym(e, "boss3.ice_col", i) for i in range(sym(e, "boss3.ice_n"))]


def test_icicles(g, states):
    """Tres sombras 36 cuadros, una bajo Aria; caen donde estaban y quitan 3."""
    e = call(g, states, aria=100)
    cols = columns(e)
    check(len(cols) == 3 and cols[0] == 6, f"columnas {cols}")
    check(all(min((a - b) % 16, (b - a) % 16) >= 3 for i, a in enumerate(cols) for b in cols[:i]), f"sombras juntas: {cols}")
    photo(g, "aviso_carambanos")
    n = 0
    while not flying(g) and n < 90:
        n += 1
        g.run(1)
        if n == 10:
            sprites = [(e.ram[i + 3], e.ram[i]) for i in range(0x200, 0x300, 4) if e.ram[i] == 176 + 32 - 1]
            check(sorted(x for x, _ in sprites) == sorted(c * 16 + d for c in cols for d in (0, 8)), f"sombras en {sprites}")
    check(n == 36, f"las sombras duran {n} cuadros")
    check(sorted(flying(g)) == sorted((CAM + c * 16 + 4, 4) for c in cols), f"caen en {flying(g)}")
    g.run(1)
    check(not any(e.ram[i] == 207 for i in range(0x200, 0x300, 4)), "quedan sombras mientras caen")
    check({y for _, y in flying(g)} == {8}, "no caen a 4 px por cuadro")
    g.run(16)
    g.shot("carambanos")
    g.run(24)
    check({y for _, y in flying(g)} == {168}, f"antes de llegar: {flying(g)}")
    g.run(1)
    check(not flying(g), "no se acaban en el suelo")
    check(not sym(e, ICE_MELT), "en calma clava un bloque")

    call(g, states, aria=100)
    lost = damage(g, 90)
    check(lost == 3, f"un carámbano quita {lost}")
    call(g, states, aria=100, voice=FIRE)
    lost = damage(g, 90)
    check(lost == 2, f"con FIRE quita {lost}: no es ICE")


def test_icicles_dodge(g, states):
    """Salir de la sombra basta, y son 24 px como mucho: desde cualquier punto de la columna y con los botones."""
    for rage in (0, 1):
        for offset in (-5, -1, 2, 6, 10):
            for side in (-1, 1):
                e = call(g, states, aria=96 + offset, rage=rage)
                check(columns(e)[0] == (96 + offset + 5) // 16, f"no apunta a Aria en {96 + offset}: {columns(e)}")
                col = columns(e)[0] * 16
                out = col - 10 if side < 0 else col + 16          # justo fuera de la sombra
                check(abs(out - 96 - offset) <= 24, "la sombra pide más de 24 px")
                place(e, out)
                lost = damage(g, 90)
                check(not lost, f"fuera de la sombra (Aria en {out}, columnas {columns(e)}) pierde {lost}")
    for way, back in (("LEFT", "RIGHT"), ("RIGHT", "LEFT")):
        call(g, states, aria=99)
        lost = damage(g, 90, lambda k: (way,) if k < 16 else (back,) if k < 30 else ())
        check(not lost, f"andando hacia {way} pierde {lost}")


def test_gap(g, states):
    """Con cinco: uno sobre Aria, ninguno pegado a otro y siempre 48 px libres, no siempre en el mismo sitio."""
    gaps = set()
    for n in range(48):
        aria = n * 5 % 247
        e = call(g, states, aria=aria, rage=1)
        g.run(n % 7)
        e["boss_state"], e["boss_attack"], e["boss_timer"] = 2, 1, 1
        place(e, aria)
        g.run(1)
        cols = columns(e)
        check(len(set(cols)) == 5 and cols[0] == (aria + 5) // 16, f"Aria en {aria}: columnas {cols}")
        ordered = sorted(cols)
        check(all(b - a >= 2 for a, b in zip(ordered, ordered[1:])), f"dos juntos: {ordered}")
        free = [(a * 16 + 16 if a >= 0 else 0, b * 16) for a, b in zip([-1] + ordered, ordered + [16])]
        wide = [a for a, b in free if b - a >= 48]
        check(wide, f"sin hueco de 48 px: {ordered}")
        gaps.update(wide)
    check(len(gaps) >= 6, f"el hueco sale en {sorted(gaps)}")
    e = call(g, states, aria=100, rage=1)
    lasts(g, CALL, limit=36)
    g.run(1)
    g.shot("cinco")
    check(len(flying(g)) == 5, f"caen {len(flying(g))}")


def level_column(e, col):
    return e[0x6000 + (CAM // 16 + col) * 16 + 10]


def frozen_columns(e, ice):
    return [c for c in range(16) if level_column(e, c) == ice]


def plant(g, states, aria=40, boss=160, cols=None):
    """Una tanda furiosa entera; cols fija dónde caen."""
    e = call(g, states, aria=aria, boss=boss, rage=1)
    if cols:
        for i, c in enumerate(cols):
            e[e.symbols["boss3.ice_col"] + i] = c
    lasts(g, CALL)
    return e


def test_block(g, states):
    """En la segunda fase queda uno clavado en la fila 10: nunca dos, ni sobre Aria ni sobre el jefe."""
    e = call(g, states, rage=1)
    while e["boss_state"] == CALL:                            # lo clava cuando ya ha llegado al suelo
        e["invuln"] = 60
        g.run(1)
        check(not sym(e, ICE_MELT) or all(y >= 160 for _, y in flying(g)), "clava el bloque con los carámbanos en el aire")
    e = call(g, states, rage=1)
    decor = 100                                               # un adorno (aire que no es el bloque 0) donde va a clavar
    e[e.symbols["mt_coll"] + decor] = 0
    e[0x6000 + (CAM // 16 + 5) * 16 + 10] = decor
    for i, c in enumerate([2, 5, 7, 9, 11]):
        e[e.symbols["boss3.ice_col"] + i] = c
    lasts(g, CALL)
    check(sym(e, ICE_MELT) and sym(e, "boss3.blk_x") == 80, f"no clava en la columna 5: {sym(e, 'boss3.blk_x')}")
    ice = level_column(e, 5)
    check(ice and frozen_columns(e, ice) == [5], "no hay bloque en el mapa")
    g.run(20)
    g.shot("bloque")
    # la siguiente tanda quita el anterior
    e["boss_state"], e["boss_attack"], e["boss_timer"] = 2, 1, 1
    place(e, 40)
    g.run(1)
    for i, c in enumerate([2, 8, 10, 12, 14]):
        e[e.symbols["boss3.ice_col"] + i] = c
    lasts(g, CALL)
    check(frozen_columns(e, ice) == [8] and level_column(e, 5) == decor, f"bloques en {frozen_columns(e, ice)}")

    # ni junto a los bordes, ni encima de Aria (por un píxel), ni del jefe
    for aria, boss, cols, want in (
            (100, 160, [0, 1, 14, 15, 13], 13), (100, 160, [0, 14, 2, 5, 7], 2),
            (71, 160, [0, 5, 7, 9, 11], 7), (95, 160, [0, 5, 7, 9, 11], 7), (70, 160, [0, 5, 7, 9, 11], 5), (96, 160, [0, 5, 7, 9, 11], 5),
            (40, 49, [0, 5, 7, 9, 11], 7), (40, 95, [0, 5, 7, 9, 11], 9), (40, 48, [0, 5, 7, 9, 11], 5), (40, 96, [0, 5, 7, 9, 11], 5)):
        e = call(g, states, aria=aria, boss=boss, rage=1)
        for i, c in enumerate(cols):
            e[e.symbols["boss3.ice_col"] + i] = c
        while e["boss_timer"] > 5:
            e["invuln"] = 60
            g.run(1)
        place(e, aria, boss)
        g.run(1)
        got = frozen_columns(e, ice)
        check(got == [want], f"Aria en {aria}, jefe en {boss}, columnas {cols}: bloque en {got}")


def stop_at(g, e, aria, boss):
    """Un derrape desde boss hacia Aria con lo que haya clavado: dónde para."""
    place(e, aria, boss)
    e["boss_rage"], e["boss_state"], e["boss_attack"], e["boss_timer"] = 0, 2, 2, 1
    g.run(1)
    lasts(g, CROUCH)
    lasts(g, SLIDE)
    return x_of(e)


def test_block_stops_slide(g, states):
    e = plant(g, states, cols=[2, 6, 8, 10, 12])      # bloque en la columna 6: de 96 a 112
    ice = level_column(e, 6)
    built = e.save()
    for aria, boss, want in ((20, 190, 112), (20, 112, 112), (20, 113, 112), (20, 90, 4),
                             (230, 10, 64), (230, 64, 64), (230, 63, 64), (230, 120, 208)):
        e.load(built)
        got = stop_at(g, e, aria, boss)
        check(got == want, f"desde {boss} hacia {aria} para en {got}, no en {want}")
    e.load(built)
    e[0x6000 + (CAM // 16 + 6) * 16 + 10] = 0               # FIRE lo derrite
    got = stop_at(g, e, 20, 190)
    check(got == 4, f"derretido, todavía frena en {got}")
    # y FIRE de verdad lo derrite
    e.load(built)
    place(e, 40)
    e["boss_state"], e["boss_timer"], e["facing"] = 2, 250, 0
    use(g, FIRE)
    tap(g, 40)
    check(level_column(e, 6) != ice, "un toque de FIRE no derrite el bloque")


def meta(g, name):
    data = g.rom("boss3.ms_" + name, 130)
    parts = []
    for i in range(1, 129, 4):
        if data[i] == 0x80:
            break
        parts.append(data[i:i + 4])
    return data[0], parts


def painted(g, name, x, y, flip=False):
    """Ese metasprite está entero en pantalla, con su esquina en (x, y) de la arena y así de reflejado."""
    w, parts = meta(g, name)
    on = {(g.e.ram[i + 3], g.e.ram[i], g.e.ram[i + 1], g.e.ram[i + 2] & 0x40) for i in range(0x200, 0x300, 4)}
    want = {((x + (w - 8 - dx if flip else dx)) & 255, y + dy + 31, tile, (attr ^ (0x40 if flip else 0)) & 0x40)
            for dx, dy, tile, attr in parts}
    return want <= on


def stand(e, x, y=148):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, y, 0, 0


def skate(g, states, aria, boss, frames):
    """En reposo desde boss, con Aria quieta en aria: las x que recorre."""
    arena(g, states, 3)
    e = g.e
    stand(e, aria)
    e["boss_x", 2] = CAM + boss
    e["boss_state"], e["boss_timer"] = 2, 250
    xs = []
    for _ in range(frames):
        e["invuln"] = 60
        stand(e, aria)
        g.run(1)
        xs.append(x_of(e))
    return xs


def test_skate(g, states):
    """En reposo patina a 0,75 por cuadro hasta quedar entre 80 y 120 px, inclinándose hacia donde va."""
    for aria, boss, end, lean, flip in ((20, 190, 129, "leanf", False), (100, 110, 169, "leanb", False),
                                        (190, 40, 59, "leanf", True), (100, 60, 9, "leanb", True),
                                        (170, 200, 208, "leanb", False), (60, 14, 4, "leanb", True),
                                        (100, 189, 189, None, False), (100, 169, 169, None, False),
                                        (100, 9, 9, None, True), (100, 49, 9, "leanb", True)):
        xs = skate(g, states, aria, boss, 8)
        if lean:
            want = 6 if abs(end - boss) >= 6 else abs(end - boss)
            check(abs(xs[-1] - boss) == want, f"Aria en {aria}, desde {boss}: en 8 cuadros va a {xs[-1]}")
            g.run(1)
            check(painted(g, f"boss_{lean}", x_of(g.e) - 2, 128, flip) or want < 6, f"Aria en {aria}, desde {boss}: no se inclina ({lean})")
        xs = skate(g, states, aria, boss, 200)
        check(xs[-1] == end, f"Aria en {aria}, desde {boss}: acaba en {xs[-1]}, no en {end}")
        g.run(2)
        check(painted(g, "boss_idle", end, 128, flip), f"parado en {end} no está derecho")
    xs = skate(g, states, 20, 190, 6)
    photo(g, "patina", 0)


def test_skate_block(g, states):
    """El bloque clavado la para como una pared, por los dos lados; derretido, pasa."""
    e = plant(g, states, cols=[2, 6, 8, 10, 12])            # columna 6: de 96 a 112
    built = e.save()
    for aria, boss, end, free in ((190, 150, 112, 99), (230, 20, 64, 99), (40, 50, 64, 109)):
        for melted in (False, True):
            e.load(built)
            if melted:
                e[0x6000 + (CAM // 16 + 6) * 16 + 10] = 0
            stand(e, aria)
            e["boss_x", 2] = CAM + boss
            e["boss_state"], e["boss_timer"] = 2, 250
            for _ in range(220):
                e["invuln"] = 60
                stand(e, aria)
                g.run(1)
            want = free if melted else end
            check(x_of(e) == want, f"desde {boss}, derretido={melted}: para en {x_of(e)}, no en {want}")


def spikes(g, states, aria=100, **more):
    return attack(g, states, 0, 1, aria=aria, boss=190, **more)


def test_spikes(g, states):
    """Tres marcas de 30 cuadros, una cada 40, donde está Aria entonces; cada una saca un pico de 16 cuadros."""
    for spots in ((100, 60, 130), (4, 230, 40)):
        e = spikes(g, states, aria=spots[0])
        marks, up = [], []
        check(e["boss_state"] == SPIKE, "no son las púas")
        for t in range(140):
            k = min((t + 1) // 40, 2)                           # se va al siguiente sitio justo al caer la marca
            e["invuln"] = 60
            stand(e, spots[k] if t < 120 else 60)
            x = max(spots[min(t // 40, 2)] - 3, 0)
            marked = painted(g, "boss_mark", x, 160)
            if marked:
                marks.append(t)
            now = flying(g)
            if now:
                x = max(spots[(t - 30) // 40] - 3, 0)
                check(now == [(CAM + x, 144)], f"cuadro {t}: pico en {[(a - CAM, b) for a, b in now]}, no en {x}")
                check(painted(g, "boss_spikes", x, 144) or t % 2, f"cuadro {t}: el pico no se ve")
                up.append(t)
            check((e["boss_state"] == SPIKE) == (t < 126), f"cuadro {t}: estado {e['boss_state']}")
            g.run(1)
        check(marks == [t for s in (0, 40, 80) for t in range(s, s + 30)], f"Aria en {spots}: marcas en {marks}")
        check(up == [t for s in (30, 70, 110) for t in range(s, s + 16)], f"Aria en {spots}: picos en {up}")
    spikes(g, states)
    g.run(3)
    check(drawn(g, "boss3.ms_boss_spike") and boxes(g.e) == STANDING, "no levanta los brazos")
    g.shot("aviso_puas")
    g.run(34)
    g.shot("pua")
    for voice, want in ((CRIMSON, 3), (FIRE, 2)):
        spikes(g, states, voice=voice)
        lost = damage(g, 44)
        check(lost == want, f"voz {voice}: un pico quita {lost}")


def steps(delay, ways, walk=14):
    """Tras cada marca, delay cuadros de reacción y walk andando hacia su lado; luego suelta y patina."""
    return lambda k: (ways[min(k // 40, 2)],) if delay <= k % 40 < delay + walk and k < 120 else ()


def test_spikes_dodge(g, states):
    """Sin FIRE y sobre hielo: basta andar un poco tras cada marca, seguido o cambiando de lado, que patina."""
    notes = []
    for aria, ways in ((180, ("LEFT",) * 3), (60, ("RIGHT",) * 3), (120, ("LEFT", "RIGHT", "LEFT")), (100, ("RIGHT", "LEFT", "RIGHT"))):
        spikes(g, states, aria=aria)
        start = g.e.save()
        delay = 0
        while delay < 30:
            g.e.load(start)
            if damage(g, 140, steps(delay, ways)):
                break
            delay += 1
        notes.append(delay)
    check(min(notes) >= 9, f"márgenes {notes}")
    return f"margen {notes}"


def test_only_furious(g, states):
    """En calma no sale nunca; al enfurecerse, en las tres dificultades, es lo primero y sale 2 de cada 8."""
    for dif in (EASY, NORMAL, HARD):
        arena(g, states, 3, dif=dif)
        e = g.e

        def turns(count):
            seen = []
            for _ in range(4000):
                e["invuln"] = 60
                stand(e, 40)
                before = e["boss_state"]
                g.run(1)
                if before == 2 and e["boss_state"] not in (2, 0x80):
                    seen.append(e["boss_state"])
                if len(seen) == count:
                    break
            return seen
        check(SPIKE not in turns(9), f"dificultad {dif}: sale en calma")
        while e["boss_state"] != 2:
            e["invuln"] = 60
            g.run(1)
        e["boss_hp"], e["boss_flash"] = e["boss_rage_at"], 0
        put_shot(e, 0, 1, e["boss_x", 2] - 4, e["boss_y", 2] + 28)
        for _ in range(5):
            e["invuln"] = 60
            g.run(1)
        check(e["boss_rage"] == 1, f"dificultad {dif}: no se enfurece")
        seen = turns(8)
        check(seen[0] == SPIKE and seen.count(SPIKE) == 2, f"dificultad {dif}: furioso salen {seen}")


# cada grupo en su proceso: tests/rompe.py corta los que pasan de 20 s
GROUPS = [[test_order, test_intro, test_rage_stands_up], [test_postures], [test_breath, test_breath_size], [test_breath_jump], [test_slide], [test_slide_jump],
          [test_icicles, test_icicles_dodge], [test_gap], [test_block, test_block_stops_slide],
          [test_skate, test_skate_block], [test_spikes, test_spikes_dodge], [test_only_furious]]
