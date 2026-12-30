"""El Herrero: mazazo, escoria, prensa y suelo al rojo, con CRIMSON."""
from bosses import *  # noqa: F401,F403

IDLE, RAISE, SLAM, STOKE, TOSS, PULL, DROP, RAIN = range(2, 10)
EB_SLAG = 4
CALM = [RAISE, STOKE, PULL, RAISE, PULL, STOKE, RAISE, PULL]
FURY = [RAIN, RAISE, STOKE, PULL, RAIN, STOKE, RAISE, PULL]
BOXES = [4, 8, 24, 40, 5, 12, 22, 36]
SIDES = [0, 1, 2, 3, 4, 10, 11, 12, 13, 14]
CENTER = [5, 6, 7, 8, 9]
# las tres columnas de la escoria para cada columna de Aria
SLAG = [[0, 9, 4], [1, 9, 5], [2, 10, 6], [3, 11, 6], [4, 0, 9], [5, 1, 9], [6, 2, 10], [6, 3, 11],
        [9, 4, 12], [9, 5, 13], [10, 6, 14], [11, 6, 3], [12, 9, 4], [13, 9, 5], [14, 10, 6]]


def var(e, name, i=0):
    return e[e.symbols["boss7." + name] + i]


def poke(e, name, value):
    e[e.symbols["boss7." + name]] = value


def block(e, col, row):
    return e[0x6000 + (176 + col) * 16 + row]


def kind(e, name):
    return e.symbols["world7.BLOCK_" + name]


def stand(e, x, y=148):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, y, 0, 0


def attack(g, states, turn, rage=0, aria=80, boss=180, voice=CRIMSON):
    """El ataque número turn de la tanda, recién empezado."""
    arena(g, states, 7, voice)
    e = g.e
    stand(e, aria)
    e["boss_x", 2] = CAM + boss
    g.run(3)
    e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, turn, IDLE, 1
    e["hp"], e["invuln"] = e["max_hp"], 0
    stand(e, aria)
    g.run(1)
    check(e["boss_state"] == (FURY if rage else CALM)[turn], f"el turno {turn} saca el estado {e['boss_state']}")
    return e


def idle(e):
    """Sin ataques ni golpes mientras se mira otra cosa."""
    e["boss_state"], e["boss_timer"], e["invuln"] = IDLE, 200, 60


def bullets(g):
    return sorted((x - CAM, y) for x, y in flying(g))


def meta(g, name):
    data = g.rom("boss7.ms_" + name, 130)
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


def column(e, row_top, shaken=False):
    """Las dos columnas de la prensa (filas 1 a 10) con la cabeza en row_top."""
    out = []
    for side in "lr":
        t, b = ("tl", "bl") if side == "l" else ("tr", "br")
        low = kind(e, "shake_" + side) if shaken else kind(e, "press_" + b)
        out.append([kind(e, "rod_" + side) if y < row_top else kind(e, "press_" + t) if y == row_top
                    else low if y == row_top + 1 else kind(e, "shaft_" + side) for y in range(1, 11)])
    return out


def press_now(e):
    return [[block(e, col, y) for y in range(1, 11)] for col in (7, 8)]


def test_order(g, states):
    """Los turnos de las dos fases, dando la vuelta, con 48 de reposo en calma y 24 furioso."""
    for rage, turns in ((0, CALM), (1, FURY)):
        arena(g, states, 7)
        e = g.e
        e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, 0, IDLE, 1
        seen, rests = [], []
        for _ in range(3000):
            e["invuln"] = 60
            stand(e, 20)
            before = e["boss_state"]
            g.run(1)
            now = e["boss_state"]
            if before == IDLE and now != IDLE:
                seen.append(now)
            if before != IDLE and now == IDLE:
                rests.append(e["boss_timer"])
            if len(seen) > 8:
                break
        check(seen == turns + turns[:1], f"furia {rage}: salen {seen}")
        check(set(rests) == {24 if rage else 48}, f"furia {rage}: reposos de {sorted(set(rests))}")


def test_intro(g, states):
    arena(g, states, 7)
    e = g.e
    check(e["boss_elem"] == FIRE and e["boss_hp"] == 48, f"elemento {e['boss_elem']}, vida {e['boss_hp']}")
    check(e["boss_y", 2] == 128 and x_of(e) == 192, f"queda en x={x_of(e)}, y={e['boss_y', 2]}")
    check(boxes(e) == BOXES and e["boss_touch"] == 4, f"cajas {boxes(e)}, toque {e['boss_touch']}")
    check(var(e, "press_row") == 1 and var(e, "press_move") == 0 and press_now(e) == column(e, 1), "la prensa no está arriba")
    e["boss_y", 2], e["boss_vy", 2], e["boss_state"], e["boss_timer"], e["shake"] = 100, 0, 1, 90, 0
    while e["boss_timer"] == 90:
        g.run(1)
    check(e["boss_y", 2] == 128 and e["shake"], "cae sin golpe")
    n = 1 + lasts(g, 1)
    check(n == 90 and e["boss_state"] == IDLE and e["boss_timer"] == 48, f"entra en {n} cuadros")


def test_walk(g, states):
    arena(g, states, 7)
    e = g.e
    start = e.save()
    for aria, boss, end in ((20, 192, 148), (160, 170, 200), (103, 180, 180), (71, 180, 180),
                            (104, 180, 181), (70, 180, 179), (225, 160, 148)):
        e.load(start)
        stand(e, aria)
        e["boss_x", 2] = CAM + boss
        e["boss_state"], e["boss_timer"] = IDLE, 200
        xs = [boss]
        for _ in range(150):
            e["invuln"] = 60
            stand(e, aria)
            g.run(1)
            xs.append(x_of(e))
        check(xs[-1] == end, f"Aria en {aria}, desde {boss}: acaba en {xs[-1]}, no en {end}")
        moved = abs(xs[10] - xs[0])
        check(moved == min(5, abs(end - boss)), f"en 10 cuadros anda {moved}")


def test_hammer(g, states):
    for aria, boss in ((80, 180), (225, 148)):
        e = attack(g, states, 0, aria=aria, boss=boss)
        boss = x_of(e)
        e["shake"] = 0
        n = 0
        while e["boss_state"] == RAISE:
            e["invuln"] = 60
            check(not bullets(g), "ondas antes de tiempo")
            g.run(1)
            n += 1
        check(n == 36 and e["boss_state"] == SLAM and e["shake"] == 12, f"alza {n} cuadros, temblor {e['shake']}")
        born = bullets(g)
        check(born == [(boss - 11, 160), (boss + 26, 160)], f"jefe en {boss}: ondas en {born}")
        for _ in range(4):
            e["invuln"] = 60
            g.run(1)
        check(bullets(g) == [(boss - 21, 160), (boss + 36, 160)], f"no van a 2,5 por cuadro: {bullets(g)}")
        n = 4 + lasts(g, SLAM)
        check(n == 24 and e["boss_state"] == IDLE, f"abajo {n} cuadros")
        attack(g, states, 0, aria=aria, boss=boss)
        lost = damage(g, 100)
        check(lost == 3, f"Aria en {aria}: la onda quita {lost}")
    notes = []
    for aria, boss in ((80, 180), (225, 148)):
        attack(g, states, 0, aria=aria, boss=boss)
        n = window(g, 100)
        check(n >= 20, f"Aria en {aria}: saltando hay {n} cuadros de margen")
        notes.append(n)
    return f"margen {notes}"


def to_toss(g, states, col, boss):
    """Hasta que el horno elige columnas, con Aria en la columna col."""
    aria = max(col * 16 + 3, 4)
    e = attack(g, states, 1, aria=aria, boss=boss)
    n = 0
    while e["boss_state"] == STOKE:
        e["invuln"] = 60
        stand(e, aria)
        g.run(1)
        n += 1
    check(n == 30 and e["boss_state"] == TOSS, f"en el horno {n} cuadros")
    return e


def test_slag_columns(g, states):
    for col in range(15):
        e = to_toss(g, states, col, 180)
        got = [var(e, "slag_col", i) for i in range(3)]
        check(got == SLAG[col], f"Aria en la columna {col}: {got}")
        check(len(set(got)) == 3 and not {7, 8} & set(got) and max(got) <= 14, f"columnas {got}")


def balls(e):
    s = e.symbols
    return {i for i in range(8) if e[s["e_type"] + i] == EB_SLAG}


def embers(e):
    return [c for c in range(15) if block(e, c, 10) == kind(e, "flame_top")]


def throw(g, states, col, boss):
    """Las tres bolas: (cuadro en que sale, x, y), (cuadro en que cae, columna de la brasa)."""
    e = to_toss(g, states, col, boss)
    stand(e, 120, 20)
    born, fell, alive, lit, k = [], [], {}, set(), 0
    start_x = x_of(e)
    while k < 110:
        k += 1
        idle(e) if e["boss_state"] == IDLE else None
        e["invuln"] = 60
        stand(e, 120, 20)                       # en el aire, donde no estorba
        g.run(1)
        now = balls(e)
        for i in now - set(alive):
            alive[i] = k
            born.append((k, e[e.symbols["e_x"] + i] - (CAM & 255), e[e.symbols["e_y"] + i]))
        for c in set(embers(e)) - lit:
            lit.add(c)
            fell.append((k, c))
        for i in set(alive) - now:
            check(k - alive[i] in (63, 64), f"vuela {k - alive[i]} cuadros")
            del alive[i]
    return start_x, born, fell


def test_slag(g, states):
    for boss in (148, 200):
        for col in (0, 7, 14):
            x, born, fell = throw(g, states, col, boss)
            check([b[0] for b in born] == [1, 11, 21], f"salen en {born}")
            check(all(abs(b[1] - (x + 8)) <= 4 and 128 <= b[2] < 136 for b in born), f"jefe en {x}: nacen en {born}")
            check([f[1] for f in fell] == SLAG[col], f"jefe en {boss}, columna {col}: caen en {fell}")
    e = attack(g, states, 1, aria=80, boss=180)
    lost = damage(g, 130)
    check(lost == 3, f"la bola quita {lost}")


def one_ember(g, states, voice=CRIMSON):
    """Una brasa en la columna 2, con Aria lejos y el jefe quieto."""
    e = to_toss(g, states, 2, 180)
    use(g, voice)
    air = block(e, 2, 10)
    while 2 not in embers(e):
        stand(e, 120, 20)
        e["invuln"] = 60
        g.run(1)
    idle(e)
    return e, air


def test_ember(g, states):
    e, air = one_ember(g, states)
    n = 0
    while block(e, 2, 10) == kind(e, "flame_top"):
        idle(e)
        stand(e, 120, 20)
        g.run(1)
        n += 1
    check(117 <= n <= 120 and block(e, 2, 10) == air, f"dura {n}, luego queda {block(e, 2, 10)}")
    for voice, want in ((CRIMSON, 2), (WATER, 1)):       # el motor: la llama a WATER le quita la mitad
        e, _ = one_ember(g, states, voice)
        stand(e, 35)
        e["hp"], e["invuln"] = e["max_hp"], 0
        lost = damage(g, 20)
        check(lost == want, f"voz {voice}: la brasa quita {lost}")


def test_slag_dodge(g, states):
    """Entre las brasas hay dónde quedarse: quieta ahí no la toca ni una bola en vuelo ni una brasa."""
    spots = []
    for col in range(15):
        e = to_toss(g, states, col, 200)
        start = e.save()
        for x in range(4, 184, 2):
            e.load(start)
            stand(e, x)
            e["hp"], e["invuln"] = e["max_hp"], 0
            for _ in range(215):                  # las tres bolas y lo que duran sus brasas
                if e["boss_state"] == IDLE:
                    e["boss_timer"] = 200
                g.run(1)
                if e["hp"] < e["max_hp"]:
                    break
            if e["hp"] == e["max_hp"]:
                spots.append(x)
                break
        check(len(spots) == col + 1, f"Aria en la columna {col}: no hay sitio libre")
    return f"sitios {spots}"


def test_drop_water(g, states):
    e, air = one_ember(g, states, WATER)
    stand(e, 4)
    for k in range(40):
        idle(e)
        g.run(1, *(("B",) if k == 2 else ()))
        if block(e, 2, 10) == air:
            break
    check(block(e, 2, 10) == air, "la gota no apaga la brasa")


def test_press(g, states):
    e = attack(g, states, 2, aria=20)
    n, shakes = 0, set()
    while e["boss_state"] == PULL:
        shaken = var(e, "press_shake")
        check(press_now(e) == column(e, 1, shaken), f"temblando: {press_now(e)}")
        check(n == 0 or shaken == (e["boss_timer"] // 4) & 1, f"temblor {shaken} con {e['boss_timer']}")
        shakes.add(shaken)
        e["invuln"] = 60
        g.run(1)
        n += 1
    check(n == 40 and shakes == {0, 1} and e["boss_state"] == DROP, f"tira {n} cuadros, {shakes}")
    for k in range(72):
        row = 1 + (k + 1) // 2 if k <= 15 else 9 if k < 39 else max(1, 9 - (k - 35) // 4)
        check(var(e, "press_row") == row, f"cuadro {k}: fila {var(e, 'press_row')}, no {row}")
        check(press_now(e) == column(e, row), f"cuadro {k}, fila {row}: {press_now(e)}")
        check(e["boss_state"] == (DROP if k < 40 else IDLE), f"cuadro {k}: estado {e['boss_state']}")
        if k == 15:
            check(e["shake"] == 12, f"al llegar tiembla {e['shake']}")
        e["invuln"] = 60
        g.run(1)
    check(var(e, "press_move") == 0, "no se para arriba")
    attack(g, states, 2, aria=119)
    lost = damage(g, 130)
    check(lost == 8, f"la prensa quita {lost}")


def press_at(g, states, x, y, move=2):
    """Lo que quita la prensa quieta en la fila 5 (su py tras la trama)."""
    arena(g, states, 7)
    e = g.e
    idle(e)
    stand(e, x, y)
    poke(e, "press_row", 5)
    poke(e, "press_move", move)
    poke(e, "press_t", 200)
    e["hp"], e["invuln"] = e["max_hp"], 0
    g.run(1)
    return e["max_hp"] - e["hp"], e["py", 2]


def test_press_box(g, states):
    for x, hit in ((104, 0), (105, 1), (141, 1), (142, 0)):
        lost = press_at(g, states, x, 80)[0]
        check(lost == 8 * hit, f"Aria en x={x}: pierde {lost}")
    for edge in (range(48, 56), range(108, 116)):
        seen = set()
        for y in edge:
            lost, py = press_at(g, states, 123, y)
            hit = py < 112 and py + 28 > 80
            check(lost == 8 * hit, f"Aria en py={py}: pierde {lost}")
            seen.add(hit)
        check(seen == {True, False}, "no se prueba el borde")
    lost = press_at(g, states, 123, 80, move=0)[0]
    check(lost == 0, f"parada arriba quita {lost}")
    arena(g, states, 7)
    idle(g.e)
    stand(g.e, 119)
    lost = damage(g, 60, lambda k: ("A",) if k < 40 else ())
    check(lost == 0, f"saltando debajo pierde {lost}")


def test_press_dodge(g, states):
    notes = []
    for side in ("LEFT", "RIGHT"):
        attack(g, states, 2, aria=119)
        e = g.e
        start = e.save()
        delay = 0
        while delay < 60:
            e.load(start)
            if damage(g, 130, lambda k: (side,) if delay <= k < delay + 24 else ()):
                break
            delay += 1
        check(delay >= 15, f"hacia {side} sobran {delay} cuadros")
        notes.append(delay)
    return f"margen {notes}"


def heated(t):
    return "warm" if 0 <= t < 48 else "hot" if 48 <= t < 144 else "grill"


def furious(g, states, aria):
    """Furioso y quieto, justo antes del primer cuadro de calor."""
    arena(g, states, 7)
    e = g.e
    idle(e)
    stand(e, aria)
    e["boss_rage"] = 1
    return e


def test_heat(g, states):
    arena(g, states, 7)
    e = g.e
    before = [block(e, c, 11) for c in range(15)]
    check([before[c] for c in SIDES] == [kind(e, "grill")] * 10, f"suelo {before}")
    for _ in range(600):
        e["invuln"] = 60
        g.run(1)
        check([block(e, c, 11) for c in range(15)] == before, "en calma el suelo cambia")
    for aria, first in ((20, [0, 1, 2, 3, 4]), (200, [10, 11, 12, 13, 14])):
        e = furious(g, states, aria)
        other = [c for c in SIDES if c not in first]
        for k in range(360 if aria == 20 else 60):
            idle(e)
            stand(e, aria)
            g.run(1)
            aria_now = [block(e, c, 11) for c in first + other]
            want = [kind(e, heated(k % 300 - i)) for i in range(5)]
            want += [kind(e, heated((k - 150) % 300 - i if k >= 150 else -1)) for i in range(5)]
            check(aria_now == want, f"Aria en {aria}, cuadro {k}: {aria_now}, no {want}")
            check([block(e, c, 11) for c in CENTER] == [before[c] for c in CENTER], "cambia el centro")
    for voice, want in ((CRIMSON, 2), (WATER, 0)):
        e = furious(g, states, 35)
        use(g, voice)
        for _ in range(60):
            idle(e)
            stand(e, 120)
            g.run(1)
        stand(e, 35)
        e["hp"], e["invuln"] = e["max_hp"], 0
        lost = damage(g, 20)
        check(lost == want, f"voz {voice}: el suelo al rojo quita {lost}")


def test_heat_escape(g, states):
    for aria, side in ((4, "RIGHT"), (230, "LEFT")):
        e = furious(g, states, aria)
        e["boss_y", 2] = 20                     # para que no estorbe el paso
        e["hp"], e["invuln"] = e["max_hp"], 0
        lost = 0
        for k in range(140):
            e["boss_state"], e["boss_timer"] = IDLE, 200
            before = e["hp"]
            g.run(1, *((side,) if k < 64 else ()))
            lost += before - e["hp"]
        x = e["px", 2] - CAM
        check(lost == 0 and 76 <= x <= 154, f"desde {aria}: pierde {lost}, acaba en {x}")


def die(g):
    e = g.e
    e["boss_hp"], e["boss_flash"] = 1, 0
    put_shot(e, 0, 1, e["boss_x", 2] - 4, 156)
    for k in range(5):
        e["invuln"] = 60
        g.run(1)
        if e["boss_state"] == 0x81:
            break
    check(e["boss_state"] == 0x81, f"no muere: {e['boss_state']}")


def test_floor_cools(g, states):
    for aria, hot in ((20, SIDES[:5]), (200, SIDES[5:])):
        e = furious(g, states, aria)
        floor = [block(e, c, 11) for c in range(15)]
        for _ in range(70):
            idle(e)
            stand(e, aria)
            g.run(1)
        check([block(e, c, 11) for c in hot] == [kind(e, "hot")] * 5, "no está al rojo")
        die(g)
        for _ in range(10):
            g.run(1)
        check([block(e, c, 11) for c in range(15)] == floor, f"queda {[block(e, c, 11) for c in range(15)]}")
    e = attack(g, states, 2, aria=20)
    lasts(g, PULL)
    for _ in range(7):
        e["invuln"] = 60
        g.run(1)
    check(var(e, "press_row") == 5, f"cae por la fila {var(e, 'press_row')}")
    die(g)
    for _ in range(90):
        g.run(1)
    check(var(e, "press_row") == 1 and var(e, "press_move") == 0 and press_now(e) == column(e, 1),
          f"la prensa acaba en la fila {var(e, 'press_row')}: {press_now(e)}")


def test_rage_press(g, states):
    """La furia lo pilla tirando de la cadena con la prensa temblando."""
    e = attack(g, states, 2, aria=20)
    while not var(e, "press_shake"):
        e["invuln"] = 60
        g.run(1)
    check(press_now(e) == column(e, 1, True), "no tiembla")
    e["boss_hp"] = e["boss_rage_at"]
    put_shot(e, 0, 1, e["boss_x", 2] - 4, 156)
    for _ in range(3):
        e["invuln"] = 60
        g.run(1)
    check(e["boss_state"] == 0x80 and e["boss_rage"] == 1, f"no se enfurece: {e['boss_state']}")
    check(var(e, "press_shake") == 0 and press_now(e) == column(e, 1), f"queda torcida: {press_now(e)}")


def shade(g):
    """La sombra: True si se ve entera en su sitio, False si no hay ni un trozo."""
    tiles = {p[2] for p in meta(g, "shade0")[1]}
    some = any(g.e.ram[i] == 176 + 31 and g.e.ram[i + 1] in tiles for i in range(0x200, 0x300, 4))
    full = painted(g, "shade0", 112, 176)
    check(some == full, "sombra a medias")
    return full


def test_postures(g, states):
    arena(g, states, 7)
    e = g.e
    check(painted(g, "boss_idle", 192, 128), "en reposo no está mirando a la izquierda")
    for aria, boss, flip, dx in ((80, 180, False, -8), (225, 148, True, 0)):
        e = attack(g, states, 0, aria=aria, boss=boss)
        boss = x_of(e)
        g.run(3)
        check(painted(g, "boss_raise", boss, 128, flip), "no alza el mazo")
        g.shot(f"mazo_arriba_{int(flip)}")
        lasts(g, RAISE)
        g.run(14)
        check(painted(g, "boss_slam", boss + dx, 128, flip), f"el mazo no baja en {boss + dx}")
        check(not shade(g), "sombra sin prensa")
        g.shot(f"mazo_abajo_{int(flip)}")
        e = attack(g, states, 1, aria=aria, boss=boss)
        g.run(3)
        check(painted(g, "boss_stoke", boss, 128, flip), "no atiza")
        g.shot(f"horno_{int(flip)}")
        lasts(g, STOKE)
        g.run(3)
        check(painted(g, "boss_toss", boss, 128, flip), "no lanza")
        for _ in range(25):
            e["invuln"] = 60
            g.run(1)
        g.shot(f"escoria_{int(flip)}")
        e = attack(g, states, 2, aria=aria, boss=boss)
        seen = set()
        for _ in range(16):
            e["invuln"] = 60
            g.run(1)
            check(painted(g, "boss_pull", boss, 128, flip), "no tira de la cadena")
            on = shade(g)
            check(on == bool(e["frame"] & 4), f"sombra {on} en el cuadro {e['frame']}")
            seen.add(on)
            if on:
                photo(g, f"tira_{int(flip)}", 0)
        check(seen == {True, False}, "la sombra no parpadea")
        lasts(g, PULL)
        seen = set()
        for k in range(60):
            e["invuln"] = 60
            g.run(1)
            falling = var(e, "press_move") == 1
            on = shade(g)
            check(on == (falling and bool(e["frame"] & 4)), f"cuadro {k}: sombra {on}")
            check(k >= 38 or e["shake"] or painted(g, "boss_pull", boss, 128, flip), "al caer la prensa no sigue tirando")
            seen.add(on)
            if k in (6, 24, 46):
                photo(g, f"prensa_{k}_{int(flip)}", 2)
        check(seen == {True, False}, "sin sombra al caer")
    for state in (0x80, 0x81):
        e = attack(g, states, 0)
        e["boss_state"], e["boss_timer"] = state, 60
        g.run(3)
        check(painted(g, "boss_idle", x_of(e), 128), "con el motor al mando no está de pie")


def test_edges(g, states):
    for aria in (0, 230):
        e = attack(g, states, 0, aria=aria, boss=170)
        boss = x_of(e)
        e["invuln"] = 60
        stand(e, 120, 20)
        lasts(g, RAISE)
        check(bullets(g) == [(boss - 11, 160), (boss + 26, 160)], f"Aria en {aria}: ondas en {bullets(g)}")
        e = attack(g, states, 1, aria=aria, boss=170)
        lasts(g, STOKE)
        got = [var(e, "slag_col", i) for i in range(3)]
        check(got == SLAG[0 if aria == 0 else 14], f"Aria en {aria}: columnas {got}")
        e = attack(g, states, 2, aria=aria, boss=170)
        n = lasts(g, PULL)
        check(n == 40 and var(e, "press_move") == 1, f"Aria en {aria}: tira {n}")
        lost = damage(g, 80)
        check(lost == 0, f"Aria en {aria}: la prensa le quita {lost}")
    e = furious(g, states, 4)
    g.run(1)
    check(var(e, "heat_side") == 1, "desde x=4 no empieza a la izquierda")


def rain(g, states, aria=80, prev=0, **more):
    """La lluvia recién empezada; prev es el hueco anterior."""
    arena(g, states, 7)
    e = g.e
    stand(e, aria)
    e["boss_x", 2] = CAM + more.get("boss", 192)
    use(g, more.get("voice", CRIMSON))
    poke(e, "gap", prev)
    if "seed" in more:
        e["rng_seed"] = more["seed"]
    e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = 1, 0, IDLE, 1
    e["hp"], e["invuln"] = e["max_hp"], 0
    g.run(1)
    check(e["boss_state"] == RAIN, f"sale el estado {e['boss_state']}")
    return e


def cols(e):
    return [var(e, "drip_col", i) for i in range(4)]


def good_wave(e, aria, prev):
    """El hueco: 48 px sin gotas, distinto sitio, nunca entero en lo rojo; y una gota sobre Aria."""
    gap, drops = var(e, "gap"), cols(e)
    col = min((aria + 5) // 16, 14)
    check(3 <= gap <= 9 and abs(gap - prev) >= 2, f"Aria en {aria}: hueco {gap} tras {prev}")
    check(set(range(gap, gap + 3)) & set(CENTER), f"hueco {gap} entero en lo rojo")
    check(not set(drops) & set(range(gap, gap + 3)), f"gotas {drops} en el hueco {gap}")
    check(len(set(drops)) == 4 and max(drops) <= 14 and drops[0] == col, f"Aria en {aria}: gotas {drops}")
    check(all(abs(a - b) >= 2 for a in drops for b in drops if a != b and not {a, b} & set() and (min(a, b) >= gap + 3 or max(a, b) < gap)), f"gotas pegadas {drops}")
    near = min(max(g - col, col - g - 2) for g in range(3, 10) if abs(g - prev) >= 2 and not g <= col <= g + 2)
    check(max(gap - col, col - gap - 2) == near, f"Aria en la columna {col}: el hueco {gap} no es el más cercano")
    return gap


def test_gap(g, states):
    """Siempre hay 48 px libres, nunca dos veces seguidas en el mismo sitio, y una gota va a por Aria."""
    seen, dances = set(), set()
    for aria in range(0, 236, 9):
        for prev in (0, 3, 5, 7, 9):
            e = rain(g, states, aria=aria, prev=prev, seed=1 + (aria * 7 + prev * 31) % 255)
            seen.add(good_wave(e, aria, prev))
            a = (aria + 5) // 16
            at = [(c - var(e, "gap") - 3) % 15 for c in cols(e)]     # su sitio entre las 12 columnas sin hueco
            dances.add(tuple((i - at[0]) % 12 for i in at))
    check(seen == set(range(3, 10)), f"huecos {sorted(seen)}")
    check(len(dances) >= 6, f"las gotas caen casi siempre igual: {sorted(dances)}")


def test_rain(g, states):
    """Dos tandas de cuatro: la sombra 40 cuadros antes, 48 entre una y otra."""
    e = rain(g, states, aria=40)
    check(e["shake"], "no golpea el suelo")
    first, gap = cols(e), var(e, "gap")
    waves = {}
    for t in range(140):
        e["invuln"] = 60
        spot = 40 if t < 40 else (gap if t <= 80 else var(e, "gap")) * 16 + 19     # siempre fuera de las gotas
        stand(e, spot)
        drops = cols(e)
        shaded = [c for c in drops if painted(g, "drip_shade", c * 16, 160)]
        want = t < 40 or 48 <= t < 88
        if t > 13 and t not in (48, 88):        # con temblor la pantalla va corrida
            check((sorted(shaded) == sorted(drops)) == want, f"cuadro {t}: sombras {shaded}")
        now = bullets(g)
        for x, y in now:
            waves.setdefault(t, []).append((x, y))
        if t == 20:
            g.shot("sombras")
        if t == 60:
            g.shot("lluvia")
            check(all(painted(g, "drip0", x, y) for x, y in now), "las gotas no se ven")
        check((e["boss_state"] == RAIN) == (t < 126), f"cuadro {t}: estado {e['boss_state']}")
        if e["boss_state"] == RAIN:
            check(painted(g, "boss_slam", x_of(e) - 8, 128) or t <= 13, f"cuadro {t}: no golpea")
        if t == 48:
            second = cols(e)
            good_wave(e, spot, gap)
        g.run(1)
    check(sorted(waves) == list(range(40, 76)) + list(range(88, 124)), f"caen en los cuadros {sorted(waves)}")
    for start, drops in ((40, first), (88, second)):
        check(sorted(waves[start]) == sorted((c * 16, 20) for c in drops), f"tanda {start}: nacen en {waves[start]}")
        check(sorted(waves[start + 35]) == sorted((c * 16, 160) for c in drops), f"tanda {start}: acaban en {waves[start + 35]}")
    for voice, want in ((CRIMSON, 3), (WATER, 2)):
        e = rain(g, states, aria=40, voice=voice)
        poke(e, "heat_side", 2)                       # el suelo al rojo, al otro lado: que solo dé la gota
        lost = damage(g, 84)
        check(lost == want, f"voz {voice}: la gota quita {lost}")


def walk_to_gap(g, start, delay):
    """Lo que pierde Aria yendo al hueco delay cuadros después de cada sombra (la segunda, ya sin gotas en el aire)."""
    e = g.e
    e.load(start)
    lost, target = 0, None
    for t in range(130):
        if t == delay or t == 76 + delay:
            target = min(max(var(e, "gap") * 16 + 19, 83), 148)      # la parte del hueco que no está al rojo
        x = e["px", 2] - CAM
        buttons = () if target is None or abs(x - target) <= 3 else ("LEFT",) if x > target else ("RIGHT",)
        before = e["hp"]
        g.run(1, *buttons)
        lost += before - e["hp"]
    return lost


def test_rain_dodge(g, states):
    """Se va andando al hueco, desde cualquier columna, también cruzando el suelo ya caliente."""
    notes = []
    for col in range(15):
        rain(g, states, aria=max(col * 16 + 3, 4))
        g.e["boss_y", 2] = 40                               # que no estorbe
        poke(g.e, "heat_t", 144)
        start = g.e.save()
        delay = 0
        while delay < 16 and not walk_to_gap(g, start, delay):
            delay += 1
        notes.append(delay)
    check(min(notes) >= 9, f"márgenes {notes}")
    return f"margen {notes}"


def test_only_furious(g, states):
    """En calma no sale nunca; al enfurecerse, en las tres dificultades, es lo primero y sale 2 de cada 8."""
    for dif in (EASY, NORMAL, HARD):
        arena(g, states, 7, dif=dif)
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
        check(RAIN not in turns(9), f"dificultad {dif}: sale en calma")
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
        check(seen[0] == RAIN and seen.count(RAIN) == 2, f"dificultad {dif}: furioso salen {seen}")


# cada grupo en su proceso: tests/rompe.py corta los que pasan de 20 s
GROUPS = [[test_order, test_intro, test_walk, test_edges], [test_hammer], [test_slag_columns, test_drop_water],
          [test_slag, test_ember], [test_slag_dodge], [test_press, test_press_box, test_rage_press],
          [test_press_dodge], [test_heat, test_heat_escape], [test_floor_cools, test_postures],
          [test_gap, test_rain], [test_rain_dodge], [test_only_furious]]
