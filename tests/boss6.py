"""La Centinela Azul: arpón, burbujas, embestida a nado y corriente, con CRIMSON."""
from bosses import *  # noqa: F401,F403

IDLE, AIM, THROW, SWELL, BLOW, FOAM, SWIM, ARMS, GEYSER = range(2, 11)
HIGH, LOW = 131, 160
PIER = 116                                    # py de Aria encima de un muelle
CROUCHED = [4, 20, 24, 28, 5, 24, 22, 24]
SWIMMING = [0, 22, 32, 20, 0, 24, 32, 16]
PEEK = [4, 4, 24, 44, 8, 6, 16, 14]           # asomando la cabeza: se le pega entera, pero solo la cabeza hace daño
PERCHED = 96                                  # boss_y encima de un muelle
CALM = [AIM, SWELL, FOAM, AIM, FOAM, SWELL, AIM, FOAM]
FURY = [ARMS, FOAM, SWELL, AIM, ARMS, FOAM, SWELL, AIM]
CLOSE = [ARMS, SWELL, FOAM, AIM, ARMS, SWELL, FOAM, AIM]      # furiosa y con Aria cerca


def var(e, name):
    return e[e.symbols["boss6." + name]]


def poke(e, name, value, i=0):
    e[e.symbols["boss6." + name] + i] = value


def stand(e, x, y=148):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, y, 0, 0


def attack(g, states, turn, rage=0, aria=20, boss=192, y=148):
    """El ataque número turn de la tanda, recién empezado."""
    arena(g, states, 6)
    e = g.e
    stand(e, aria, y)
    e["boss_x", 2] = CAM + boss
    g.run(3)
    e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, turn, IDLE, 1
    e["hp"], e["invuln"] = e["max_hp"], 0
    stand(e, aria, y)
    e["boss_x", 2] = CAM + boss                 # ha nadado mientras tanto
    poke(e, "hop", 0)
    e["boss_attack"] = active_row(e, rage, CALM, FURY, CLOSE).index((FURY if rage else CALM)[turn])
    g.run(1)
    check(e["boss_state"] == (FURY if rage else CALM)[turn], f"el turno {turn} saca el estado {e['boss_state']}")
    return e


def bullets(g):
    return sorted((x - CAM, y) for x, y in flying(g))


def calm_down(e):
    """Sin ataques mientras se mira otra cosa."""
    e["invuln"] = 60


def meta(g, name):
    data = g.rom("boss6.ms_" + name, 130)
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


def places(g, name):
    """Las x (mínimas por fila) en que hay un trozo suelto de 8x16: {(x, y de la arena)}."""
    tiles = {p[2] for p in meta(g, name)[1]}
    top = meta(g, name)[1][0][2]
    return {(g.e.ram[i + 3], g.e.ram[i] - 31) for i in range(0x200, 0x300, 4)
            if g.e.ram[i] < 239 and g.e.ram[i + 1] == top and top in tiles}


def test_order(g, states):
    """Los turnos de las dos fases, dando la vuelta, con 32 de reposo en calma y 24 furiosa."""
    for rage, turns, x in ((0, CALM, 192), (1, FURY, 192), (1, CLOSE, 40)):
        arena(g, states, 6)
        e = g.e
        e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, 0, IDLE, 1
        seen, rests = [], []
        for _ in range(3000):
            calm_down(e)
            stand(e, 20)
            before = e["boss_state"]
            if before == IDLE and e["boss_timer"] == 1:
                e["boss_x", 2] = CAM + x
            g.run(1)
            now = e["boss_state"]
            if before == IDLE and now != IDLE:
                seen.append(now)
            if before != IDLE and now == IDLE:
                rests.append(e["boss_timer"])
            if len(seen) > 8:
                break
        check(seen == turns + turns[:1], f"furia {rage}: salen {seen}")
        check(set(rests) == {24 if rage else 32}, f"furia {rage}: reposos de {sorted(set(rests))}")


def test_intro(g, states):
    arena(g, states, 6)
    e = g.e
    check(e["boss_elem"] == WATER and e["boss_hp"] == 48, f"elemento {e['boss_elem']}, vida {e['boss_hp']}")
    check(e["boss_y", 2] == 128 and x_of(e) == 192, f"queda en x={x_of(e)}, y={e['boss_y', 2]}")
    check(boxes(e) == PEEK and e["boss_touch"] == 4, f"cajas {boxes(e)}, toque {e['boss_touch']}")
    e["boss_y", 2], e["boss_vy", 2], e["boss_state"], e["boss_timer"], e["shake"] = 100, 0, 1, 90, 0
    while e["boss_timer"] == 90:
        g.run(1)
    check(e["boss_y", 2] == 128 and e["shake"], "cae sin golpe")
    n = 1 + lasts(g, 1)
    check(n == 90 and e["boss_state"] == IDLE and e["boss_timer"] == 32, f"entra en {n} cuadros")


def test_height(g, states):
    for y, want in ((131, HIGH), (132, LOW), (PIER, HIGH), (148, LOW)):
        e = attack(g, states, 0, aria=80, y=y)
        check(e["py", 2] == y, f"Aria en py={e['py', 2]}, no {y}")
        check(var(e, "harpoon_y") == want, f"con py={y} apunta a {var(e, 'harpoon_y')}")
        stand(e, 80, PIER if want == LOW else 148)
        g.run(5)
        check(var(e, "harpoon_y") == want, "la altura cambia después")


def test_harpoon(g, states):
    for aria, boss, hand, dx, left in ((20, 192, 180, -4, 1), (200, 16, 44, 4, 0)):
        for y, high in ((148, LOW), (PIER, HIGH)):
            e = attack(g, states, 0, aria=80 if y == PIER else aria, boss=boss, y=y)
            check(e["boss_dir"] == left, f"mira a {e['boss_dir']}")
            n = 0
            while e["boss_state"] == AIM:
                calm_down(e)
                check(not bullets(g), "sale antes de tiempo")
                g.run(1)
                n += 1
            check(n == 30 and e["boss_state"] == THROW, f"apunta {n} cuadros")
            check(bullets(g) == [(hand + dx, high)], f"sale en {bullets(g)}")
            g.run(1)
            check(bullets(g) == [(hand + 2 * dx, high)], f"no va a 4 px por cuadro: {bullets(g)}")
            n = 1
            while e["boss_state"] == THROW:
                calm_down(e)
                check(x_of(e) == boss, "se mueve al lanzar")
                g.run(1)
                n += 1
            check(n == 24 and e["boss_state"] == IDLE, f"lanza en {n} cuadros")
    attack(g, states, 0)
    lost = damage(g, 90)
    check(lost == 3, f"quita {lost}")


def dodge(g, states, high, y, buttons=()):
    """Lo que pierde Aria, plantada en (80, y), contra el arpón de esa altura."""
    e = attack(g, states, 0, aria=80, y=y)
    e[e.symbols["boss6.harpoon_y"]] = HIGH if high else LOW
    return damage(g, 80, lambda k: buttons)


def test_harpoon_dodge(g, states):
    for high, y, want in ((True, PIER, 3), (True, 148, 0), (False, PIER, 0), (False, 148, 3)):
        for buttons in ((), ("DOWN",)):
            lost = dodge(g, states, high, y, buttons)
            check(lost == want, f"arpón alto={high}, py={y}, {buttons}: pierde {lost}")
    for y, hy, want in ((148, 139, 3), (148, 138, 0), (PIER, 137, 3), (PIER, 138, 0)):     # su caja: 4 px, desde y+6
        e = attack(g, states, 0, aria=80, y=y)
        e[e.symbols["boss6.harpoon_y"]] = hy
        lost = damage(g, 80)
        check(lost == want, f"arpón en y={hy}, Aria en py={y}: pierde {lost}")
    notes = []
    for y in (PIER, 148):
        e = attack(g, states, 0, aria=80, y=y)
        n = window(g, 100)
        check(n >= 11, f"desde py={y} hay {n} cuadros de margen")
        notes.append(n)
    return f"margen {notes}"


def test_bubbles(g, states):
    for x, first in ((4, 1), (40, 37), (58, 55), (59, 0), (114, 55), (200, 29)):
        for boss in (192, 16):
            left = x < boss + 11                       # la mitad de su caja
            e = attack(g, states, 1, aria=x, boss=boss)
            stand(e, x)
            check(var(e, "bubble_x") == first, f"Aria en {x}: bubble_x {var(e, 'bubble_x')}")
            check(e["boss_dir"] == left, f"mira a {e['boss_dir']}")
            n = 0
            while e["boss_state"] == SWELL:
                calm_down(e)
                g.run(1)
                n += 1
            check(n == 24 and e["boss_state"] == BLOW and not bullets(g), f"se hincha {n}")
            want = [first + 56 * i for i in range(4)]
            if left:
                want.reverse()
            born, k = [], 0
            while e["boss_state"] == BLOW:
                calm_down(e)
                stand(e, 230, 40)                       # arriba, donde no gasta ninguna
                before = {b[0] for b in bullets(g)}
                g.run(1)
                k += 1
                born += [(k, b[0], b[1]) for b in bullets(g) if b[0] not in before]
            check(k == 72 and e["boss_state"] == IDLE, f"sopla {k} cuadros")
            check(born == [(1 + 20 * i, want[i], 159) for i in range(4)], f"Aria en {x}, jefa en {boss}: {born}")


def one_bubble(g, states):
    """La primera burbuja recién salida (la de x=205), con Aria apartada."""
    e = attack(g, states, 1, aria=40)
    stand(e, 120)
    lasts(g, SWELL)
    calm_down(e)
    g.run(1)
    check(bullets(g) == [(205, 159)], f"sale {bullets(g)}")
    return e


def test_bubble_life(g, states):
    e = one_bubble(g, states)
    ys, n = [159], 1
    while any(x == 205 for x, _ in bullets(g)):
        calm_down(e)
        stand(e, 120)
        e["boss_state"], e["boss_timer"] = IDLE, 200
        g.run(1)
        n += 1
        ys += [y for x, y in bullets(g) if x == 205]
    check(all(ys[i] - ys[i + 4] == 3 for i in range(len(ys) - 4)), f"sube: {ys[:12]}")
    check(n == 150, f"dura {n} cuadros desde que sale hasta que se va")
    attack(g, states, 1, aria=40)
    lost = damage(g, 130)
    check(lost == 3, f"quieta pierde {lost}")


def test_bubble_pops(g, states):
    e = one_bubble(g, states)
    hp = e["boss_hp"]
    e["boss_x", 2] = CAM + 20                      # que no pare el disparo
    put_shot(e, 0, 1, CAM + 198, 162)
    g.run(3)
    check(not bullets(g) and e["boss_hp"] == hp, f"quedan {bullets(g)}, vida {e['boss_hp']}")
    e = attack(g, states, 1, aria=40)
    stand(e, 120)
    lasts(g, SWELL)
    for _ in range(70):
        calm_down(e)
        g.run(1)
    under = [y for x, y in bullets(g) if x == 149]       # debajo del muelle de la derecha
    check(under and under[0] < 135, f"el muelle la para: {bullets(g)}")


def test_foam(g, states):
    for x, first, boss in ((40, 37, 192), (200, 29, 16)):
        e = attack(g, states, 1, aria=x, boss=boss)
        left = e["boss_dir"]
        stand(e, 120)
        g.run(1)
        seen = set()
        while e["boss_state"] in (SWELL, BLOW):
            calm_down(e)
            want = set()
            for i in range(4):
                k = 3 - i if left else i
                pending = e["boss_state"] == SWELL or e["boss_timer"] >= 72 - 20 * k
                if pending and not (e["frame"] // 4 + i) & 1:
                    want.add((first + 56 * i + 4, LOW))
            now = places(g, "foam0")
            top = {(a, b) for a, b in now if b == LOW}
            check(top == want, f"espuma en {sorted(top)}, no {sorted(want)} (estado {e['boss_state']}, {e['boss_timer']})")
            seen |= top
            g.run(1)
        check(seen == {(first + 56 * i + 4, LOW) for i in range(4)}, f"se vio {sorted(seen)}")


def test_swim(g, states):
    for boss, end, step in ((192, 16, -4), (16, 192, 4)):
        for aria in (0, 100, 230):
            e = attack(g, states, 2, aria=aria, boss=boss)
            check(e["boss_dir"] == (step < 0), f"mira a {e['boss_dir']}")
            n = 0
            while e["boss_state"] == FOAM:
                calm_down(e)
                check(x_of(e) == boss and boxes(e) == CROUCHED, f"encogida en {x_of(e)}, {boxes(e)}")
                g.run(1)
                n += 1
            check(n == 30 and e["boss_state"] == SWIM, f"encogida {n} cuadros")
            xs = [x_of(e)]
            while e["boss_state"] == SWIM:
                calm_down(e)
                check(boxes(e) == SWIMMING, f"nadando, cajas {boxes(e)}")
                g.run(1)
                xs.append(x_of(e))
            check(xs == list(range(boss, end + step, step)) and len(xs) == 45, f"nada {len(xs) - 1} cuadros: {xs}")
            check(e["boss_state"] == IDLE and boxes(e) == PEEK, f"al llegar, estado {e['boss_state']}, cajas {boxes(e)}")
    for boss, left in ((104, 1), (103, 0)):
        e = attack(g, states, 2, boss=boss)
        check(e["boss_dir"] == left, f"desde {boss} mira a {e['boss_dir']}")


def test_swim_dodge(g, states):
    for aria, y, want in ((120, 148, 4), (40, 148, 4), (80, PIER, 0), (160, PIER, 0)):
        attack(g, states, 2, aria=aria, y=y)
        lost = damage(g, 90)
        check(lost == want, f"en ({aria}, {y}) pierde {lost}")
    attack(g, states, 2, aria=120)
    n = window(g, 100)
    check(n >= 8, f"saltando hay {n} cuadros de margen")
    return f"margen {n}"


def test_current(g, states):
    arena(g, states, 6)
    e = g.e
    for _ in range(900):
        calm_down(e)
        stand(e, 120) if e["boss_state"] == IDLE else None
        g.run(1)
        check(e["push", 2] == 0, f"en calma empuja {e['push', 2]}")
    for turn in (0, 1, 2, 3):
        want = 0x10000 - 128 if turn % 2 == 0 else 128
        e = attack(g, states, turn, 1, aria=120)
        g.run(1)
        check(e["push", 2] == want, f"turno {turn}: empuja {e['push', 2]}")
        stand(e, 80, PIER)
        g.run(2)
        check(e["push", 2] == 0, f"en el muelle empuja {e['push', 2]}")
        stand(e, 120)
        g.run(1)                                      # el empujón se aplica al cuadro siguiente
        x = e["px", 2]
        for _ in range(20):
            calm_down(e)
            g.run(1)
        check(e["px", 2] - x == (-10 if turn % 2 == 0 else 10), f"se mueve {e['px', 2] - x}")
    e["boss_state"], e["boss_timer"] = 0x80, 60
    stand(e, 120)
    g.run(2)
    check(e["push", 2] == 0 and var(e, "tide") == 0, f"en la furia empuja {e['push', 2]}")


def test_flow(g, states):
    e = attack(g, states, 0)
    g.run(2)
    check(not places(g, "flow0"), "rayas sin corriente")
    for turn, step, flip in ((1, 2, True), (0, -2, False)):
        e = attack(g, states, turn, 1, aria=120)
        seen = []
        for _ in range(140):
            calm_down(e)
            e["boss_state"], e["boss_timer"] = IDLE, 200
            g.run(1)
            f = (e["frame"] * 2) & 255
            want = set()
            for base, y in ((0, 154), (128, 164)):
                x = (f + base) & 255
                x = x if step > 0 else x ^ 255
                if x < 232:
                    want.add((x, y))
            top = {(a, b) for a, b in places(g, "flow0") if b in (154, 164)}
            check(top == want, f"rayas en {sorted(top)}, no {sorted(want)}")
            seen.append(dict((b, a) for a, b in top))
            check(all(painted(g, "flow0", a, b, flip) for a, b in top), "mal reflejadas")
        moves = {a[y] - b[y] for b, a in zip(seen, seen[1:]) for y in (154, 164) if y in a and y in b}
        check(step in moves and all((m - step) % 256 == 0 for m in moves), f"se mueven {moves}")


def test_postures(g, states):
    arena(g, states, 6)
    e = g.e
    check(painted(g, "boss_peek", x_of(e), 130), "en reposo no asoma la cabeza mirando a la izquierda")
    stand(e, 230)
    e["boss_x", 2] = CAM + 100
    e["boss_state"], e["boss_timer"] = IDLE, 200
    g.run(3)
    check(painted(g, "boss_peek", x_of(e), 130, True), "no se refleja al mirar a la derecha")
    for aria, boss, flip, hand in ((20, 192, False, 180), (200, 16, True, 44)):
        for y, pose, high in ((148, "boss_aim", LOW), (PIER, "boss_lift", HIGH)):
            x = 80 if y == PIER else aria
            e = attack(g, states, 0, aria=x, boss=boss, y=y)
            g.run(3)
            check(painted(g, pose, boss, 128, flip), f"no se ve {pose}")
            check(painted(g, "harpoon0", hand, high, flip), f"sin arpón en la mano ({hand}, {high})")
            photo(g, f"apunta_{high}_{int(flip)}", 0)
            lasts(g, AIM)
            g.run(3)
            check(painted(g, pose, boss, 128, flip), f"al lanzar no sigue {pose}")
        e = attack(g, states, 1, aria=aria, boss=boss)
        g.run(3)
        check(painted(g, "boss_swell", boss, 128, flip), "no se hincha")
        g.shot(f"espuma_{int(flip)}")
        lasts(g, SWELL)
        g.run(3)
        check(painted(g, "boss_swell", boss, 128, flip), "al soplar no sigue hinchada")
        stand(e, 120)
        for _ in range(45):
            calm_down(e)
            g.run(1)
        g.shot(f"burbujas_{int(flip)}")
    for boss, flip, back in ((192, False, 32), (16, True, -8)):
        e = attack(g, states, 2, boss=boss)
        sides = set()
        for _ in range(16):
            calm_down(e)
            g.run(1)
            x = boss - 8 if not e["frame"] & 4 else boss + 32
            check(painted(g, "boss_crouch", boss, 144, not e["boss_dir"]), "no se encoge")
            check(painted(g, "foam0", x, 144), f"sin espuma en {x}")
            sides.add(x)
        check(sides == {boss - 8, boss + 32}, f"espuma en {sides}")
        g.shot(f"encogida_{int(flip)}")
        lasts(g, FOAM)
        strokes = set()
        for _ in range(16):
            calm_down(e)
            g.run(1)
            name = f"boss_swim{e['frame'] >> 2 & 1}"
            check(painted(g, name, x_of(e) - 4, 144, flip), f"no se ve {name} en {x_of(e) - 4}")
            strokes.add(name)
        check(len(strokes) == 2, "no bracea")
        g.shot(f"nada_{int(flip)}")
    e = attack(g, states, 2)
    e["boss_state"], e["boss_timer"] = 0x80, 60
    g.run(3)
    check(painted(g, "boss_idle", 192, 128), "en la furia no está de pie")


def shot_after(g, states, pose, x, y):
    """Vida que quita un disparo que acaba la trama en (x, y) de la arena, con la jefa en x=100 en esa postura."""
    e = attack(g, states, 0)
    stand(e, 20)
    e["boss_state"], e["boss_timer"], e["boss_dir"] = pose, 200, 1
    e["boss_x", 2] = CAM + (104 if pose == SWIM else 100)
    e["boss_y", 2] = 90                             # lejos del suelo, que también para los disparos
    poke(e, "hop", 2)                               # quieta: encima de un muelle
    put_shot(e, 0, 1, CAM + x, y)
    hp = e["boss_hp"]
    g.run(1)
    return hp - e["boss_hp"]


def test_hit_boxes(g, states):
    e = attack(g, states, 0)
    put_shot(e, 0, 1, CAM + 20, 40)
    g.run(1)
    v = e[e.symbols["s_x"]] - ((CAM + 20) & 255)
    check(0 < v < 8, f"el disparo avanza {v}")
    for pose, box in ((IDLE, STANDING), (FOAM, CROUCHED), (SWIM, SWIMMING)):
        x, y, w, h = box[:4]
        left, top, mid_y = 100 + x, 90 + y, 90 + y + h // 2
        mid_x = left + w // 2
        for sx, sy, hit in ((mid_x, top - 10, 0), (mid_x, top - 9, 1), (mid_x, top + h - 1, 1), (mid_x, top + h, 0),
                            (left - 8, mid_y, 0), (left - 7, mid_y, 1), (left + w - 1, mid_y, 1), (left + w, mid_y, 0)):
            lost = shot_after(g, states, pose, sx - v, sy)
            check((lost > 0) == hit, f"postura {pose}: disparo en ({sx}, {sy}) quita {lost}")


def touch_after(g, states, pose, x, y):
    """(lo que pierde, su py) con Aria puesta en (x, y) y la jefa en x=120 al acabar la trama."""
    e = attack(g, states, 0)
    e["boss_state"], e["boss_timer"], e["boss_dir"] = pose, 200, 1
    e["boss_x", 2] = CAM + (128 if pose == SWIM else 120)
    poke(e, "hop", 2)
    stand(e, 20)
    g.run(1)                                        # las cajas cambian al acabar su turno
    stand(e, x, y)
    e["hp"], e["invuln"] = e["max_hp"], 0
    g.run(1)
    return e["max_hp"] - e["hp"], e["py", 2]


def test_touch_boxes(g, states):
    for pose, box in ((IDLE, STANDING), (FOAM, CROUCHED), (SWIM, SWIMMING)):
        x, y, w, h = box[4:]
        left, top = (124 if pose == SWIM else 120) + x, 128 + y     # el motor toca antes de moverla
        for ax, hit in ((left - 10, 0), (left - 9, 1), (left + w - 1, 1), (left + w, 0)):
            lost = touch_after(g, states, pose, ax, 148)[0]
            check(lost == 4 * hit, f"postura {pose}: Aria en x={ax} pierde {lost}")
        seen = set()
        for ay in range(top - 31, top - 24):              # por arriba: cae un poco en la trama
            lost, py = touch_after(g, states, pose, left + 4, ay)
            check(lost == (4 if py + 28 > top else 0), f"postura {pose}: Aria en py={py} pierde {lost}")
            seen.add(py + 28 - top)
        check({0, 1} <= seen, f"postura {pose}: no se prueba el borde {sorted(seen)}")


def test_rage_midway(g, states):
    e = attack(g, states, 2)
    lasts(g, FOAM)
    for _ in range(20):
        calm_down(e)
        g.run(1)
    check(x_of(e) == 112, f"nada por {x_of(e)}")
    e["boss_hp"] = e["boss_rage_at"]
    put_shot(e, 0, 1, e["boss_x", 2] - 4, 156)
    for _ in range(3):
        calm_down(e)
        g.run(1)
    check(e["boss_state"] == 0x80 and e["boss_rage"] == 1, f"no se enfurece: {e['boss_state']}")
    where = x_of(e)
    while e["boss_state"] == 0x80:
        calm_down(e)
        g.run(1)
    check(e["boss_state"] == IDLE and abs(x_of(e) - where) <= 1, f"vuelve al estado {e['boss_state']} en {x_of(e)}")
    e["boss_attack"] = 1
    for _ in range(24):
        calm_down(e)
        stand(e, 8)                                   # lejos: la fila de siempre
        g.run(1)
    where = x_of(e)                                   # ha nadado durante el reposo
    check(e["boss_state"] == FOAM and e["boss_dir"] == (where >= 104), f"estado {e['boss_state']}")
    lasts(g, FOAM)
    lasts(g, SWIM)
    check(e["boss_state"] == IDLE and x_of(e) == (16 if where >= 104 else 192), f"acaba en {x_of(e)}")


def test_edges(g, states):
    for aria in (0, 230):
        for boss in (192, 16):
            left = aria < boss
            e = attack(g, states, 0, aria=aria, boss=boss)
            left = e["px", 2] - CAM < boss + 11
            check(var(e, "harpoon_y") == LOW and e["boss_dir"] == left, f"Aria en {aria}: apunta mal")
            stand(e, 120, 40)
            lasts(g, AIM)
            want = boss - 16 if left else boss + 32
            check(bullets(g) == [(want, LOW)], f"Aria en {aria}, jefa en {boss}: arpón en {bullets(g)}")
            e = attack(g, states, 1, aria=aria, boss=boss)
            stand_x = e["px", 2] - CAM
            first = max(stand_x - 3, 0) % 56
            check(var(e, "bubble_x") == first, f"Aria en {aria}: bubble_x {var(e, 'bubble_x')}")
            lasts(g, SWELL)
            xs = set()
            for _ in range(72):
                calm_down(e)
                stand(e, 230, 40)
                g.run(1)
                xs |= {x for x, _ in bullets(g)}
            check(xs == {first + 56 * i for i in range(4)}, f"burbujas en {sorted(xs)}")
            e = attack(g, states, 2, aria=aria, boss=boss)
            lasts(g, FOAM)
            lasts(g, SWIM)
            check(x_of(e) == (16 if boss == 192 else 192), f"Aria en {aria}: nada hasta {x_of(e)}")


def resting(g, states, aria=40, boss=110, jump=False, way=0):
    """Un reposo largo recién empezado desde boss; jump: el que toca saltar a un muelle."""
    arena(g, states, 6)
    e = g.e
    stand(e, aria)
    e["boss_x", 2] = CAM + boss
    poke(e, "way", way)
    poke(e, "hop", int(jump))
    poke(e, "pier", 152 if aria < 123 else 72)
    e["boss_state"], e["boss_timer"] = IDLE, 250
    return e


def test_paddle(g, states):
    """En reposo nada de lado a lado, 1 px por cuadro, asomando solo la cabeza."""
    e = resting(g, states, aria=100, boss=180)
    xs, sides = [], set()
    for _ in range(240):
        calm_down(e)
        stand(e, 100, 40)
        g.run(1)
        xs.append(x_of(e))
        check(e["boss_y", 2] == 128 and boxes(e) == PEEK, f"nadando en y={e['boss_y', 2]}, cajas {boxes(e)}")
    check(xs[:12] == list(range(181, 193)) and xs[12:15] == [191, 190, 189], f"no da la vuelta a la derecha: {xs[:15]}")
    check(min(xs) == 16 and max(xs) == 192 and all(abs(a - b) == 1 for a, b in zip(xs, xs[1:])), f"nada {min(xs)} a {max(xs)}")
    e = resting(g, states, boss=100)
    for _ in range(20):
        calm_down(e)
        stand(e, 40)
        g.run(1)
        x = x_of(e)
        check(painted(g, "boss_peek", x, 130), f"sin cabeza en {x}")
        check(not painted(g, "boss_idle", x, 128), "se le ve el cuerpo")
        wake = (x + (24 if e["frame"] & 8 else 0)) & 255
        sides.add(e["frame"] >> 3 & 1)
        check(painted(g, "foam0", wake, 136), f"sin estela en {wake}")
    check(sides == {0, 1}, "la estela no cambia de lado")
    g.shot("asoma")
    hp = e["boss_hp"]
    stand(e, 20)
    g.run(1)
    e["boss_x", 2] = CAM + 100
    put_shot(e, 0, 1, CAM + 98, 156)
    g.run(3)
    check(e["boss_hp"] < hp, "bajo el agua no se le puede pegar")


def test_peek_touch(g, states):
    """Nadando solo hace daño la cabeza: por debajo se pasa."""
    for x, y, want in ((108, 148, 0), (108, 121, 4), (108, 100, 0), (99, 130, 4), (98, 130, 0), (124, 130, 0), (123, 130, 4)):
        e = resting(g, states, aria=x, boss=100)
        g.run(1)
        e["boss_x", 2] = CAM + 100
        stand(e, x, y)
        e["hp"], e["invuln"] = e["max_hp"], 0
        g.run(1)
        lost = e["max_hp"] - e["hp"]
        check(lost == want, f"Aria en ({x}, {y}) pierde {lost}")


def test_perch(g, states):
    """Una de cada dos veces salta al muelle que Aria tiene más lejos, espera allí y vuelve al agua para atacar."""
    arena(g, states, 6)
    e = g.e
    kinds, last = [], None
    for _ in range(1500):
        calm_down(e)
        stand(e, 20)
        before = e["boss_state"]
        g.run(1)
        if before != IDLE and e["boss_state"] == IDLE:
            kinds.append(False)
        if e["boss_state"] == IDLE and var(e, "hop") == 2:
            kinds[-1] = True
        if len(kinds) == 6 and e["boss_state"] != IDLE:
            break
    check(kinds in ([True, False] * 3, [False, True] * 3), f"saltos en los reposos: {kinds}")
    for aria, pier in ((20, 152), (230, 72)):                      # el salto de verdad, sin poner nada a mano
        arena(g, states, 6)
        for _ in range(600):
            calm_down(e)
            stand(e, aria)
            g.run(1)
            if e["boss_state"] == IDLE and var(e, "hop") == 2:
                break
        check((x_of(e), e["boss_y", 2]) == (pier, PERCHED), f"Aria en {aria}: salta a ({x_of(e)}, {e['boss_y', 2]})")
    for aria, pier in ((20, 152), (122, 152), (123, 72), (230, 72)):
        for boss in (16, 100, 192):
            e = resting(g, states, aria=aria, boss=boss, jump=True)
            e["boss_timer"], e["boss_attack"] = 32, 0
            ys, perched = [], 0
            while e["boss_state"] == IDLE and len(ys) < 200:
                calm_down(e)
                stand(e, aria, 40)
                g.run(1)
                ys.append(e["boss_y", 2])
                if var(e, "hop") == 2:
                    perched += 1
                    check((x_of(e), e["boss_y", 2]) == (pier, PERCHED), f"desde {boss} queda en ({x_of(e)}, {e['boss_y', 2]})")
            check(perched == 32, f"desde {boss}, Aria en {aria}: en el muelle {perched} cuadros")
            check(min(ys) >= 76 and ys[-1] == 128 and x_of(e) == pier, f"acaba en ({x_of(e)}, {ys[-1]})")
            check(all(abs(a - b) <= 4 for a, b in zip(ys, ys[1:])), f"salta a tirones: {ys}")
            check(e["boss_state"] == AIM, f"no ataca al volver: {e['boss_state']}")
    e = resting(g, states, aria=20, boss=100, jump=True)
    for _ in range(8):
        calm_down(e)
        g.run(1)
    g.run(1)
    check(painted(g, "boss_idle", x_of(e), e["boss_y", 2], True) or painted(g, "boss_idle", x_of(e), e["boss_y", 2] + 4, True), "no salta de cuerpo entero")
    check(boxes(e) == PEEK, f"saltando, cajas {boxes(e)}")
    for _ in range(40):
        calm_down(e)
        stand(e, 20)
        g.run(1)
    check(var(e, "hop") == 2 and boxes(e) == STANDING, f"en el muelle, cajas {boxes(e)}")
    check(painted(g, "boss_idle", 152, PERCHED), "no está de pie en el muelle")
    g.shot("muelle")
    hp = e["boss_hp"]
    put_shot(e, 0, 1, CAM + 140, 120)
    g.run(4)
    check(e["boss_hp"] < hp, "en el muelle no se le puede pegar")
    e["boss_state"], e["boss_timer"] = 0x80, 60
    for _ in range(30):
        calm_down(e)
        g.run(1)
    check(e["boss_y", 2] == 128 and var(e, "hop") == 0, f"la furia la deja en y={e['boss_y', 2]}")


def geysers(g, states, aria=60, y=148, **more):
    return attack(g, states, 0, 1, aria=aria, y=y, **more)


def test_geysers(g, states):
    """36 cuadros de burbujas en dos sitios y dos columnas de 16 x 96 durante 30: donde está Aria y a 72 hacia el lado ancho."""
    for aria, first, second in ((60, 57, 129), (122, 119, 191), (123, 120, 48), (200, 197, 125), (4, 1, 73), (236, 233, 161)):
        e = geysers(g, states, aria=aria, boss=16)
        check(e["boss_state"] == ARMS, "no son los géiseres")
        check([var(e, "geyser_x"), e[e.symbols["boss6.geyser_x"] + 1]] == [first, second], f"Aria en {aria}: en {var(e, 'geyser_x')}, {e[e.symbols['boss6.geyser_x'] + 1]}")
        n, seen = 0, set()
        while e["boss_state"] == ARMS:
            calm_down(e)
            stand(e, 120, 40)
            g.run(1)
            n += 1
            seen |= places(g, "foam0")
        check(n == 36, f"Aria en {aria}: avisa {n}")
        for x in (first, second):
            ys = {b for a, b in seen if a == x + 4}
            check(len(ys) >= 24 and min(ys) == 129 and max(ys) == 160, f"burbujas en {x}: {sorted(ys)}")
        check(not places(g, "geyser0"), "hay columna durante el aviso")
        n = 0
        while e["boss_state"] == GEYSER:
            calm_down(e)
            stand(e, 120, 40)
            if n in (3, 8):
                name = "geyser1" if (e["frame"] - 1) & 4 else "geyser0"
                for x in (first, second):
                    check(all(painted(g, name, x, y) or painted(g, f"geyser{int(name[-1]) ^ 1}", x, y) for y in range(80, 176, 16)), f"sin columna en {x}")
            g.run(1)
            n += 1
        check(n == 30, f"las columnas duran {n}")
    e = geysers(g, states)
    g.run(5)
    check(painted(g, "boss_arms", 192, 128), "no hunde los brazos")
    g.shot("aviso_geiseres")
    g.run(40)
    g.shot("geiseres")


def column_hit(g, states, x, y, col=60):
    """Lo que quita una columna en col a Aria plantada en (x, y)."""
    e = geysers(g, states, aria=col)
    lasts(g, ARMS)
    stand(e, x, y)
    e["hp"], e["invuln"] = e["max_hp"], 0
    g.run(1)
    return e["max_hp"] - e["hp"], e["px", 2] - CAM, e["py", 2]


def test_geyser_box(g, states):
    for x in (46, 47, 48, 49, 72, 73, 74, 75, 118, 119, 120, 146, 147, 148):
        lost, ax, _ = column_hit(g, states, x, 148)
        hit = any(ax < c + 16 and ax + 10 > c for c in (57, 129))
        check(lost == 3 * hit, f"Aria en x={ax}: pierde {lost}")
    for y in range(44, 60):
        lost, _, py = column_hit(g, states, 60, y)
        check(lost == 3 * (py + 28 > 80), f"Aria en py={py}: pierde {lost}")
    lost = column_hit(g, states, 60, PIER)[0]
    check(lost == 3, "en el muelle no llega")


def test_geyser_dodge(g, states):
    """Se sale de la burbuja andando, en el agua (con la corriente) o en el muelle."""
    notes = []
    for aria, y in ((40, 148), (130, 148), (200, 148), (80, PIER), (168, PIER)):
        for way in ("LEFT", "RIGHT"):
            geysers(g, states, aria=aria, y=y, boss=192 if aria < 120 else 16)
            e = g.e
            start, col = e.save(), var(e, "geyser_x")

            def away(k):                        # anda hacia ese lado hasta dejar la columna 4 px atrás
                x = e["px", 2] - CAM
                return (way,) if k >= delay and (x > col - 14 if way == "LEFT" else x < col + 20) else ()
            delay = 0
            while delay < 40:
                e.load(start)
                if damage(g, 70, away):
                    break
                delay += 1
            notes.append(delay)
    check(min(notes) >= 9, f"márgenes {notes}")
    return f"margen {notes}"


def test_only_furious(g, states):
    """En calma no sale nunca; al enfurecerse, en las tres dificultades, es lo primero y sale 2 de cada 8."""
    for dif in (EASY, NORMAL, HARD):
        arena(g, states, 6, dif=dif)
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
        check(ARMS not in turns(9), f"dificultad {dif}: sale en calma")
        while e["boss_state"] != 2:
            e["invuln"] = 60
            g.run(1)
        poke(e, "hop", 0)                              # quieta y a ras del agua para acertarle
        e["boss_y", 2], e["boss_timer"] = 128, 200
        e["boss_hp"], e["boss_flash"] = e["boss_rage_at"], 0
        put_shot(e, 0, 1, e["boss_x", 2] - 4, e["boss_y", 2] + 28)
        for _ in range(5):
            e["invuln"] = 60
            g.run(1)
        check(e["boss_rage"] == 1, f"dificultad {dif}: no se enfurece")
        seen = turns(8)
        check(seen[0] == ARMS and seen.count(ARMS) == 2, f"dificultad {dif}: furioso salen {seen}")


# cada grupo en su proceso: tests/rompe.py corta los que pasan de 20 s
GROUPS = [[test_order, test_intro, test_height, test_harpoon], [test_harpoon_dodge],
          [test_bubbles, test_bubble_life, test_bubble_pops, test_foam], [test_swim, test_swim_dodge],
          [test_current, test_flow, test_postures], [test_hit_boxes, test_touch_boxes, test_rage_midway, test_edges],
          [test_paddle, test_peek_touch, test_perch], [test_geysers, test_geyser_box], [test_geyser_dodge], [test_only_furious]]
