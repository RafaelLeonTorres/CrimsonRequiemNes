"""La Centinela de Jade: vuela en ochos, y cada ataque avisa, hace el daño del plan y se esquiva sin voces."""
from bosses import *  # noqa: F401,F403

IDLE, RISE, MARK, DIVE, STUCK, DOWN, CENTER, OPEN, SUCK, WIND_UP, BLADE = range(2, 13)
TWIST = 13                                  # no es un estado: los tornados van aparte
B_FEATHER, B_SLANT, B_MOON, B_TWIST = 3, 4, 5, 6      # EB_OWN en adelante
TOP = 65480                                 # y = -56
FLYING = [4, 0, 24, 56, 8, 4, 16, 36]
PINNED = [4, 8, 24, 40, 5, 12, 22, 36]
CALM = [RISE, CENTER, WIND_UP, RISE, CENTER, RISE, WIND_UP, RISE]
FURY = [TWIST, RISE, CENTER, WIND_UP, TWIST, RISE, WIND_UP, CENTER]
CHEST, LOW = 146, 160                       # las dos alturas de la cuchilla


def var(e, name):
    return sym(e, f"boss4.{name}")


def attack(g, states, turn, rage=0, aria=40, boss=112, voice=CRIMSON, dif=NORMAL):
    """El ataque número turn de la tanda, recién empezado, con ella volando a la altura del ocho."""
    arena(g, states, 4, voice, dif)
    e = g.e
    place(e, aria, boss)
    e["boss_y", 2] = 40
    e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, turn, IDLE, 1
    e["hp"], e["invuln"] = 16, 0
    g.run(1)
    want = (FURY if rage else CALM)[turn]
    check(e["boss_state"] == (IDLE if want == TWIST else want), f"el turno {turn} saca el estado {e['boss_state']}")
    return e


def dive(g, states, **more):
    return attack(g, states, 0, **more)


def suck(g, states, **more):
    return attack(g, states, 1, **more)


def moon(g, states, **more):
    return attack(g, states, 2, **more)


def twist(g, states, aria=112, **more):
    return attack(g, states, 0, 1, aria=aria, **more)


def bullets(g, kind=None):
    """(tipo, x en la arena, y) de cada bala enemiga."""
    e = g.e
    return [(sym(e, "e_type", i), sym(e, "e_x", i) + 256 * sym(e, "e_xh", i) - CAM, sym(e, "e_y", i))
            for i in range(8) if sym(e, "e_type", i) and kind in (None, sym(e, "e_type", i))]


def calm_down(e, frames=250):
    """Ella en el reposo, sin atacar."""
    e["boss_state"], e["boss_timer"] = IDLE, frames


def sprites(g, name, pieces=1):
    """(x, y) en pantalla de los sprites que usan los primeros dibujos de ese metasprite."""
    data = g.rom(f"boss4.{name}", 1 + 4 * pieces)
    tiles = set(data[3:4 * pieces:4])
    return sorted((g.e.ram[i + 3], g.e.ram[i]) for i in range(0x200, 0x300, 4)
                  if g.e.ram[i] < 239 and g.e.ram[i + 1] in tiles)


def pose(g, name):
    """Todos los dibujos de esa postura (32x48) están en pantalla."""
    data, tiles = g.rom(f"boss4.ms_boss_{name}", 100), set()
    for i in range(0, 96, 4):
        if data[i + 1] == 0x80:
            break
        tiles.add(data[i + 3])
    on = {g.e.ram[i + 1] for i in range(0x200, 0x300, 4) if g.e.ram[i] < 239}
    return tiles <= on


def test_order(g, states):
    """Los turnos de las dos fases en las tres dificultades: 56 de vuelo en calma, 32 furiosa; los tornados, solo furiosa."""
    for dif in (EASY, NORMAL, HARD):
        for rage, turns in ((0, CALM), (1, FURY)):
            arena(g, states, 4, dif=dif)
            e = g.e
            e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, 0, IDLE, 1
            seen, rests, twisted = [], [], 0
            for _ in range(4000):
                e["invuln"] = 60
                place(e, 40)
                before, warn = e["boss_state"], var(e, "warn")
                g.run(1)
                now = e["boss_state"]
                if before == IDLE and now != IDLE:
                    seen.append(now)
                elif var(e, "warn") > warn:
                    seen.append(TWIST)
                    rests.append(e["boss_timer"])
                if before != IDLE and now == IDLE:
                    rests.append(e["boss_timer"])
                twisted += len(bullets(g, B_TWIST))
                if len(seen) > 8:
                    break
            check(seen == turns + turns[:1], f"dificultad {dif}, furia {rage}: salen {seen}")
            check(set(rests) == {32 if rage else 56}, f"dificultad {dif}, furia {rage}: reposos de {sorted(set(rests))}")
            check(bool(twisted) == bool(rage), f"dificultad {dif}, furia {rage}: {twisted} cuadros con tornado")


def test_rage(g, states):
    """Entra en la segunda fase a media vida (en HARD, a tres cuartos), y entonces salen los tornados."""
    for dif, life, at in ((EASY, 36, 18), (NORMAL, 48, 24), (HARD, 48, 36)):
        arena(g, states, 4, CRIMSON, dif)
        e = g.e
        check(e["boss_hp"] == life, f"dificultad {dif}: vida {e['boss_hp']}")
        for hp, rage in ((at + 2, 0), (at + 1, 1)):
            arena(g, states, 4, CRIMSON, dif)
            calm_down(e)
            e["boss_hp"] = hp
            put_shot(e, 0, 1, e["boss_x", 2] + 8, (e["boss_y", 2] + 20) & 255)
            g.run(3)
            check(e["boss_rage"] == rage, f"dificultad {dif}, con {hp}: furia {e['boss_rage']}")
        check(e["boss_state"] == 0x80, f"no hay cambio de fase: {e['boss_state']}")
        y = e["boss_y", 2]
        g.run(20)
        check(e["boss_y", 2] == y and boxes(e) == FLYING, f"en el cambio de fase baja de {y} a {e['boss_y', 2]}")
        for _ in range(60):
            g.run(1)
            if e["boss_state"] == IDLE:
                break
        e["invuln"] = 90
        g.run(26)
        check(var(e, "warn"), f"dificultad {dif}: furiosa no prepara los tornados")


def test_intro(g, states):
    arena(g, states, 4)
    e = g.e
    check(e["boss_elem"] == WIND and e["boss_hp"] == 48, f"elemento {e['boss_elem']}, vida {e['boss_hp']}")
    check(e["boss_y", 2] == 40 and x_of(e) == 200, f"queda en x={x_of(e)}, y={e['boss_y', 2]}")
    check(boxes(e) == FLYING and e["boss_touch"] == 4, f"cajas {boxes(e)}, toque {e['boss_touch']}")
    # la entrada, desde el principio
    e.load(start_level(g, states, 4, checkpoint=3))
    for i in range(64):
        e[e.symbols["spawn_state"] + i] = 3
    travel(g, CAM + 128)
    travel(g, CAM + 40)
    ys = []
    for _ in range(400):
        e["invuln"] = 60
        g.run(1)
        if e["boss_state"] == 1:
            y = e["boss_y", 2]
            ys.append(y - 65536 if y > 32767 else y)
            check(x_of(e) == 200, f"entra por x={x_of(e)}")
        elif ys:
            break
    check(ys[0] < -16 and ys[-1] == 40 and all(b - a in (0, 1) for a, b in zip(ys, ys[1:])),
          f"no baja desde arriba: {ys[:4]} ... {ys[-4:]}")


def test_flight(g, states):
    """Un ocho cada 256 cuadros, entre x 24 y 200 e y 24 y 56; mira a Aria y aletea."""
    arena(g, states, 4)
    e = g.e
    calm_down(e)
    path = []
    for k in range(512):
        e["invuln"], e["boss_timer"] = 60, 250
        g.run(1)
        path.append((x_of(e), e["boss_y", 2]))
    xs, ys = [p[0] for p in path], [p[1] for p in path]
    check((min(xs), max(xs), min(ys), max(ys)) == (24, 200, 24, 56), f"vuela entre {min(xs), max(xs), min(ys), max(ys)}")
    check(path[:256] == path[256:] and path[:128] != path[128:256], "no repite cada 256 cuadros")
    check(all(abs(a[0] - b[0]) <= 3 and abs(a[1] - b[1]) <= 3 for a, b in zip(path, path[1:])), "salta")
    cross = [k for k in range(256) if abs(path[k][0] - 112) <= 1 and abs(path[k][1] - 40) <= 2]
    check(cross and max(cross) - min(cross) > 100, f"no cruza dos veces por el centro: {cross}")
    # arriba a la derecha y abajo a la derecha: dos lazos
    check({(x > 112, y > 40) for x, y in path if x != 112 and y != 40} == {(False, False), (False, True), (True, False), (True, True)},
          "no hace un ocho")
    for aria, facing in ((0, 1), (228, 0)):
        place(e, aria)
        e["boss_timer"] = 250
        g.run(2)
        check(e["boss_dir"] == facing, f"con Aria en {aria} mira {e['boss_dir']}")
    seen = []
    for _ in range(48):
        e["invuln"], e["boss_timer"] = 60, 250
        g.run(1)
        seen.append("0" if pose(g, "fly0") else "1" if pose(g, "fly1") else "?")
    text = "".join(seen)
    check("?" not in text and 5 <= sum(a != b for a, b in zip(text, text[1:])) <= 7, f"no aletea: {text}")
    g.shot("jade_vuelo")


def test_dive(g, states):
    e = dive(g, states, aria=100, boss=160)
    n = lasts(g, RISE)
    check(n == 24 and e["boss_y", 2] == TOP and x_of(e) == 89, f"sube {n} cuadros a y={e['boss_y', 2]}, x={x_of(e)}")
    check(e["boss_state"] == MARK and boxes(e) == FLYING, f"arriba: estado {e['boss_state']}, cajas {boxes(e)}")
    place(e, 40)
    photo(g, "jade_picado", 4)
    n = lasts(g, MARK)
    check(n == 30 and x_of(e) == 89, f"espera {n} cuadros y queda en x={x_of(e)}")
    ys = [e["boss_y", 2]]
    while e["boss_state"] == DIVE:
        e["invuln"] = 60
        g.run(1)
        ys.append(e["boss_y", 2])
    check(len(ys) == 32 and ys[1] - ys[0] == 6 and ys[-2] - ys[-3] == 6, f"baja en {len(ys) - 1} cuadros: {ys[:3]}")
    check(e["boss_state"] == STUCK and ys[-1] == 128 and boxes(e) == PINNED and e["shake"] == 12,
          f"clavada en y={ys[-1]}, cajas {boxes(e)}, temblor {e['shake']}")
    g.run(3)
    check(pose(g, "stuck"), "clavada no se ve")
    g.shot("jade_clavada")
    n = 3 + lasts(g, STUCK)
    check(n == 40 and e["boss_state"] == IDLE, f"clavada {n} cuadros")
    # vuelve a subir: primero en vertical, y en menos de un segundo está otra vez en su ocho
    e["boss_timer"] = 200
    path = [(x_of(e), e["boss_y", 2])]
    for _ in range(90):
        e["invuln"] = 60
        g.run(1)
        path.append((x_of(e), e["boss_y", 2]))
    check(all(x == path[0][0] for x, y in path if y > 66) and all(y <= 56 for _, y in path[60:]), f"vuelta: {path[::10]}")

    dive(g, states, aria=100)
    lost = damage(g, 100)
    check(lost == 4, f"quieta pierde {lost}")
    for button in ("LEFT", "RIGHT"):
        dive(g, states, aria=100)
        lasts(g, RISE)
        lost = damage(g, 60, lambda k: (button,) if k < 30 else ())
        check(lost == 0, f"corriendo {button} desde la marca pierde {lost}")
    for aria, x in ((2, 0), (11, 0), (13, 2), (228, 208), (218, 207)):
        dive(g, states, aria=aria, boss=100)
        lasts(g, RISE)
        check(x_of(e) == x, f"con Aria en {aria} cae en x={x_of(e)}, no en {x}")


def test_shot_down(g, states):
    """Un especial de ICE la derriba al subir y al bajar, aunque haya otro toque en el aire; los demás golpes, no."""
    for state, after in ((RISE, 8), (DIVE, 16)):
        # 3 es el especial y 1 el toque; el último número es el hueco de un toque que vuela lejos de ella
        for voice, kind, down, other in ((ICE, 3, True, None), (ICE, 3, True, 0), (ICE, 3, True, 2), (ICE, 1, False, None), (FIRE, 3, False, None)):
            e = dive(g, states, aria=100, voice=voice)
            if state == DIVE:
                lasts(g, RISE)
                lasts(g, MARK)
            g.run(after)
            put_shot(e, 1, kind, e["boss_x", 2] + 8, (e["boss_y", 2] + 20) & 255)
            if other is not None:
                put_shot(e, other, 1, CAM + 20, 40)
            hp = e["boss_hp"]
            frames = 0
            while frames < 4 and e["boss_state"] != DOWN:
                e["invuln"] = 60
                g.run(1)
                frames += 1
            check((e["boss_state"] == DOWN) == down, f"estado {state}, voz {voice} disparo {kind}: queda en {e['boss_state']}")
            if not down:
                continue
            check(frames == 2, f"la derriba al cabo de {frames} cuadros")
            check(e["boss_hp"] < hp and boxes(e) == FLYING, f"derribada con vida {e['boss_hp']} y cajas {boxes(e)}")
            y = e["boss_y", 2]
            g.run(4)
            check(e["boss_y", 2] > y or y == 128, "derribada no cae")
            e["shake"] = 0
            lasts(g, DOWN)
            check(e["boss_state"] == STUCK and e["boss_y", 2] == 128 and e["shake"] == 12, f"no se clava: {e['boss_state']}")
            n = lasts(g, STUCK)
            check(n == 80, f"derribada, clavada {n} cuadros")


def to_suck(g):
    lasts(g, CENTER)
    lasts(g, OPEN)
    check(g.e["boss_state"] == SUCK, f"no aspira: {g.e['boss_state']}")


def test_suck(g, states):
    """Va al centro, abre las alas 30 cuadros y aspira 90 a 0,75 px por cuadro; con ICE no la mueve."""
    for boss in (24, 200):
        e = suck(g, states, boss=boss)
        lasts(g, CENTER)
        check(x_of(e) == 112 and e["boss_y", 2] == 40 and e["boss_state"] == OPEN, f"al centro: x={x_of(e)}, y={e['boss_y', 2]}")
    g.run(3)
    check(pose(g, "suck"), "no abre las alas")
    g.shot("jade_alas")
    start = e["px", 2]
    n = 3 + lasts(g, OPEN)
    check(n == 30 and e["px", 2] == start and e["boss_state"] == SUCK, f"avisa {n} cuadros")
    for aria, way in ((40, 1), (200, -1)):
        for voice, buttons, want in ((CRIMSON, (), 67), (CRIMSON, ("A",), 67), (ICE, (), 0), (ICE, ("A",), 0), (WIND, (), 67)):
            e = suck(g, states, aria=aria, voice=voice)
            to_suck(g)
            x, n = e["px", 2], 0
            while e["boss_state"] == SUCK:
                e["invuln"] = 60
                g.run(1, *(buttons if n < 20 else ()))
                n += 1
            g.run(1)
            moved = (e["px", 2] - x) * way
            check(n == 90 and abs(moved - want) <= 1, f"desde {aria}, voz {voice} {buttons}: aspira {n} y la mueve {moved}")
    e = suck(g, states, aria=60)
    to_suck(g)
    x = e["px", 2]
    for _ in range(40):
        e["invuln"] = 60
        g.run(1, "LEFT")
    check(x - e["px", 2] >= 15, f"corriendo hacia fuera solo se aleja {x - e['px', 2]}")
    for aria in (112, 134):                  # en el centro no se pasa al otro lado
        e = suck(g, states, aria=aria)
        to_suck(g)
        xs = []
        for _ in range(60):
            e["invuln"] = 60
            g.run(1)
            xs.append(e["px", 2] - CAM + 5)
        check(125 <= xs[-1] <= 131 and len(set(xs[-10:])) == 1, f"desde {aria} acaba en {xs[-3:]}")


def test_suck_looks(g, states):
    e = suck(g, states, aria=40)
    to_suck(g)
    g.run(2)
    shots, seen = [], set()
    for k in range(16):
        e["invuln"] = 60
        g.run(1)
        shots.append(sorted(sprites(g, "ms_wind0")))
        seen.add("suck" if pose(g, "suck") else "fly0" if pose(g, "fly0") else "?")
    check(seen == {"suck", "fly0"}, f"al aspirar se ve {seen}")
    xs = [{x for x, _ in s} for s in shots[:2]]
    left = {(x + 4) % 256 for x in xs[0] if x < 120} & xs[1]
    right = {(x - 4) % 256 for x in xs[0] if x > 136} & xs[1]
    check(left and right, f"las rayas no entran desde los dos bordes: {xs}")
    g.shot("jade_succion")
    lasts(g, SUCK)
    g.run(3)
    check(not sprites(g, "ms_wind0"), "rayas después de aspirar")


def test_blast(g, states):
    """Al acabar, seis plumas en abanico a 2 px por cuadro que quitan 3, con huecos de 40 px lejos del centro."""
    e = suck(g, states, aria=40)
    to_suck(g)
    lasts(g, SUCK)
    check(e["boss_state"] == IDLE, f"tras aspirar, {e['boss_state']}")
    shots = bullets(g)
    check(sorted(t for t, _, _ in shots) == [B_FEATHER] * 2 + [B_SLANT] * 4, f"salen {shots}")
    now = e.save()
    live = [i for i in range(8) if sym(e, "e_type", i)]
    start = {i: (sym(e, "e_x", i), sym(e, "e_y", i)) for i in live}
    floor, speeds = {}, []
    for k in range(1, 90):
        e["invuln"] = 60
        g.run(1)
        for i in live:
            if not sym(e, "e_type", i):
                continue
            x, y = sym(e, "e_x", i), sym(e, "e_y", i)
            if k == 40:
                speeds.append(((x - start[i][0]) ** 2 + (y - start[i][1]) ** 2) ** .5 / 40)
            if i not in floor and y >= 150:          # a la altura de Aria
                floor[i] = x + (4 if sym(e, "e_type", i) == B_FEATHER else 8)
    check(len(speeds) == 6 and all(1.9 <= v <= 2.1 for v in speeds), f"van a {speeds}")
    xs = sorted(floor.values())
    check(len(xs) == 6 and all(abs(a + b - 256) <= 2 for a, b in zip(xs, reversed(xs))), f"abanico torcido: {xs}")
    check(all(b - a - 6 >= 40 for a, b in zip(xs, xs[1:]) if not a < 128 < b), f"huecos de {[b - a for a, b in zip(xs, xs[1:])]}")
    e.load(now)
    g.run(20)
    g.shot("jade_plumas")

    safe, hurts = [], set()
    for x in range(0, 230):
        e.load(now)
        place(e, x)
        e["hp"], e["invuln"] = 16, 0
        lost = damage(g, 80)
        hurts.add(lost)
        if not lost:
            safe.append(x + 5 - 128)
    check(hurts == {0, 3}, f"quitan {hurts}")
    check(not [x for x in safe if abs(x) <= 13], f"el centro es seguro: {safe}")
    for side in (-1, 1):
        run = [x * side for x in safe if 0 < x * side < 70]
        check(len(run) >= 16, f"lado {side}: solo {len(run)} sitios seguros junto al centro: {sorted(run)}")
    # desde el centro, donde la deja la succión, se sale andando a un hueco
    notes = []
    for button in ("LEFT", "RIGHT"):
        free = []
        for n in range(4, 60, 2):
            e.load(now)
            place(e, 123)
            e["hp"], e["invuln"] = 16, 0
            if not damage(g, 80, lambda k: (button,) if k < n else ()):
                free.append(n)
        check(len(free) >= 4, f"andando {button} desde el centro, a salvo con {free} cuadros")
        notes.append(2 * len(free))
    return f"margen {notes}"


def moon_out(g, e):
    """Hasta que sale la cuchilla."""
    n = lasts(g, WIND_UP)
    check(e["boss_state"] == BLADE and len(bullets(g, B_MOON)) == 1, f"no la lanza: {e['boss_state']}")
    return n


def test_moon(g, states):
    """Ala atrás 24 cuadros, del borde más lejano, a 3 px, ida y vuelta por la misma altura, alta y baja por turnos."""
    arena(g, states, 4)
    e = g.e
    for turn, (aria, height, name) in enumerate(((40, CHEST, "hi"), (180, LOW, "lo"), (40, CHEST, "hi"))):
        if turn:
            e["boss_attack"], e["boss_state"], e["boss_timer"] = 2, IDLE, 1
            place(e, aria)
            e["invuln"] = 60
            g.run(1)
            check(e["boss_state"] == WIND_UP, f"sale {e['boss_state']}")
        else:
            e = moon(g, states, aria=aria)
        side = 224 if aria < 118 else 0
        check(var(e, "blade_y") == height and var(e, "blade_x") == side, f"vez {turn}: {var(e, 'blade_y')} desde {var(e, 'blade_x')}")
        seen = []
        for _ in range(8):
            e["invuln"] = 60
            g.run(1)
            seen.append(tuple(sprites(g, "ms_moon0")))
        check(pose(g, name) and not pose(g, "lo" if name == "hi" else "hi"), f"vez {turn}: no echa el ala {name}")
        check(() in seen and any(s and s[0] == (side, height + 31) for s in seen), f"el aviso en el borde: {seen}")
        g.shot(f"jade_ala_{name}")
        n = 8 + moon_out(g, e)
        check(n == 24, f"avisa {n} cuadros")
        check(bullets(g)[0][1:] in ((side, height), (side - 3 if side else 3, height)), f"sale en {bullets(g)}")
        xs = [bullets(g)[0][1]]
        heights = set()
        while e["boss_state"] == BLADE and len(xs) < 300:
            e["invuln"] = 60
            g.run(1)
            if bullets(g, B_MOON):
                xs.append(bullets(g)[0][1])
                heights.add(bullets(g)[0][2])
            if len(xs) == 30:
                g.shot(f"jade_media_luna_{name}")
        steps = {abs(b - a) for a, b in zip(xs, xs[1:])}
        far = min(xs) if side else max(xs)
        check(heights == {height} and steps == {3}, f"a {heights}, pasos {steps}")
        check((far <= 3 if side else far >= 224) and abs(xs[-1] - side) <= 3, f"ida y vuelta: de {xs[0]} a {far} y a {xs[-1]}")
        check(148 <= len(xs) <= 152 and e["boss_state"] == IDLE and not bullets(g), f"dura {len(xs)}, queda {e['boss_state']}")


def test_moon_dodge(g, states):
    notes = []
    for turn, height in ((0, CHEST), (1, LOW)):
        for aria in (6, 60, 118, 175, 222):
            e = moon(g, states, aria=aria)
            if turn:
                var_set = e.symbols["boss4.blade_low"]
                e["boss_attack"], e["boss_state"], e["boss_timer"] = 2, IDLE, 1
                e[var_set] = 0
                g.run(1)
                e["boss_attack"], e["boss_state"], e["boss_timer"] = 2, IDLE, 1
                g.run(1)
            check(var(e, "blade_y") == height, f"altura {var(e, 'blade_y')}")
            e["hp"], e["invuln"] = 16, 0
            start = e.save()
            lost = damage(g, 200)
            check(lost in (3, 6), f"de pie en {aria}, a {height}: pierde {lost}")
            e.load(start)
            lost = damage(g, 200, lambda k: ("DOWN",))
            check((lost == 0) == (height == CHEST), f"agachada en {aria}, a {height}: pierde {lost}")
        if height == LOW:
            # un salto en la ida y otro en la vuelta: el margen de cada uno
            e.load(start)
            place(e, 60)
            moon_out(g, e)
            margins = passes(g)
            check(min(margins) >= 8, f"saltando la baja, margen {margins}")
            notes = margins
    return f"margen {notes}"


def passes(g):
    """El margen de salto de cada pasada de la cuchilla baja: en cuántos cuadros seguidos se puede saltar."""
    e, out = g.e, []
    for back in (0, 1):
        while var(e, "blade_back") != back or abs(bullets(g, B_MOON)[0][1] - (e["px", 2] - CAM)) > 90:
            e["invuln"] = 60
            g.run(1)
        e["invuln"], e["hp"] = 0, 16
        start = e.save()
        best = run = 0
        for at in range(40):
            e.load(start)
            free = not damage(g, 60, lambda k: ("A",) if at <= k < at + 30 else ())
            run = run + 1 if free else 0
            best = max(best, run)
        out.append(best)
        e.load(start)
        for _ in range(40):
            e["invuln"] = 60
            g.run(1)
    return out


def test_twisters(g, states):
    """Solo furiosa: aviso de 30 cuadros en los dos bordes, a 1 px hacia el centro y se deshacen a 40 px."""
    e = twist(g, states, aria=40)
    check(var(e, "warn") == 30 and e["boss_timer"] == 32 and not bullets(g), f"aviso {var(e, 'warn')}")
    seen = []
    for _ in range(8):
        e["invuln"] = 60
        g.run(1)
        seen.append(tuple(x for x, _ in sprites(g, "ms_boss_mark")))
    marks = {x for s in seen for x in s}
    check(() in seen and {0, 224} <= marks and marks <= {0, 8, 224, 232}, f"marcas en el suelo: {seen}")
    g.shot("jade_aviso_tornado")
    n = 8
    while not bullets(g, B_TWIST) and n < 60:
        e["invuln"] = 60
        g.run(1)
        n += 1
    check(n == 30, f"salen a los {n} cuadros")
    path = []
    for k in range(120):
        e["invuln"] = 60
        g.run(1)
        now = sorted((x, y) for _, x, y in bullets(g, B_TWIST))
        if not now:
            break
        path.append(now)
        if k == 40:
            g.shot("jade_tornados")
    check(all(y == 144 for p in path for _, y in p), "no van a ras de suelo")
    left, right = [p[0][0] for p in path], [p[1][0] for p in path]
    check(left[0] <= 2 and left[0] + right[0] == 224 and all(b - a == 1 for a, b in zip(left, left[1:])) and
          all(a - b == 1 for a, b in zip(right, right[1:])), f"avanzan {left[:4]} y {right[:4]}")
    gap = right[-1] - (left[-1] + 16)
    check(40 <= gap <= 43 and len(path) <= 84, f"se deshacen a {gap} px, tras {len(path)} cuadros")
    # puede picar mientras siguen ahí
    e = twist(g, states, aria=112)
    both = False
    for _ in range(120):
        e["invuln"] = 60
        g.run(1)
        both = both or e["boss_state"] in (RISE, MARK, DIVE) and bool(bullets(g, B_TWIST))
    check(both, "no pica con los tornados en la arena")


def test_twister_dodge(g, states):
    for aria, want in ((6, 3), (60, 3), (112, 0), (170, 3), (220, 3)):
        e = twist(g, states, aria=aria)
        e["boss_timer"] = 250
        lost = damage(g, 140)
        check(lost == want, f"quieta en {aria}: pierde {lost}")
    e = twist(g, states, aria=60)                           # van a ras de suelo: agacharse no sirve
    e["boss_timer"] = 250
    lost = damage(g, 140, lambda k: ("DOWN",))
    check(lost == 3, f"agachada pierde {lost}")
    e = twist(g, states, aria=80)
    e["boss_timer"] = 250
    e["px", 2], e["py", 2] = CAM + 80, 100                  # encima de una plataforma
    lost = damage(g, 140)
    check(lost == 0 and e["py", 2] == 100, f"en la plataforma pierde {lost} en y={e['py', 2]}")
    notes = []
    for aria in (20, 60, 200):
        e = twist(g, states, aria=aria)
        e["boss_timer"] = 250
        g.run(20)
        n = window(g, 110)
        check(n >= 8, f"en {aria}, saltando hay {n} cuadros de margen")
        notes.append(n)
    return f"margen {notes}"


def test_rage_falls(g, states):
    """Vencida en el aire, cae."""
    arena(g, states, 4)
    e = g.e
    calm_down(e)
    e["boss_hp"] = 1
    put_shot(e, 0, 1, e["boss_x", 2] + 8, (e["boss_y", 2] + 20) & 255)
    g.run(3)
    check(e["boss_state"] == 0x81, f"no cae: {e['boss_state']}")
    g.run(80)
    check(e["boss_y", 2] == 128, f"se queda en y={e['boss_y', 2]}")


# cada grupo en su proceso: tests/rompe.py corta los que pasan de 20 s
GROUPS = [[test_order], [test_rage, test_intro, test_rage_falls], [test_flight, test_dive], [test_shot_down],
          [test_suck, test_suck_looks], [test_blast], [test_moon], [test_moon_dodge], [test_twisters, test_twister_dodge]]
