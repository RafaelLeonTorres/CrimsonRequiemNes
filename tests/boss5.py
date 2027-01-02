"""La Centinela de Ámbar: cae como un rayo de varilla en varilla, y cada ataque avisa, hace su daño y se esquiva sin voces."""
from bosses import *  # noqa: F401,F403

IDLE, SKY, STRIKE, AIM, SHOT, HUM, FLOOR, GAP, ORB, FADE, GLINT = range(2, 13)
B_SHOCK, B_SPARK = 3, 4                      # EB_OWN y EB_OWN + 1
CROUCHED = [4, 12, 24, 36, 5, 16, 22, 32]
LIT = [0x08, 0x28, 0x38]
CALM = [SKY, AIM, HUM, SKY, AIM, HUM, AIM, SKY]
FURY = [ORB, SKY, AIM, HUM, ORB, AIM, SKY, HUM]
CLOSE = [ORB, AIM, SKY, HUM, ORB, SKY, AIM, HUM]      # furiosa y con Aria cerca
RODS = (8, 104, 200)                         # boss_x bajo cada varilla; su centro, 16 más allá
HIDDEN = 65536 - 64


def pal(e, i):
    return e[e.symbols["pal_buf"] + i]


def lit(e):
    """Qué paletas del suelo están encendidas, comprobando que las otras son las del nivel."""
    mask = 0
    for bit, at in ((1, 1), (2, 5)):
        now = [pal(e, at + i) for i in range(3)]
        if now == LIT:
            mask |= bit
        else:
            check(now == [e[e.symbols["pal_target"] + at + i] for i in range(3)], f"paleta {at}: {now}")
    return mask


def attack(g, states, turn, rage=0, aria=20, boss=200, voice=CRIMSON, dif=NORMAL):
    """El ataque número turn de la tanda, recién empezado, desde la varilla de x = boss."""
    arena(g, states, 5, voice, dif)
    e = g.e
    stand(e, boss)
    place(e, aria)
    e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, turn, IDLE, 1
    e["hp"], e["invuln"] = 16, 0
    e["boss_attack"] = active_row(e, rage, CALM, FURY, CLOSE).index((FURY if rage else CALM)[turn])
    g.run(1)
    check(e["boss_state"] == (FURY if rage else CALM)[turn], f"el turno {turn} saca el estado {e['boss_state']}")
    return e


def var(e, name):
    return sym(e, f"boss5.{name}")


def stand(e, boss):
    """De pie bajo esa varilla."""
    e[e.symbols["boss5.rod"]] = RODS.index(boss)
    e["boss_x", 2], e["boss_y", 2] = CAM + boss, 128


def orbs(g):
    """(x en la arena, y) de la centella."""
    e = g.e
    return [(sym(e, "e_x", i) + 256 * sym(e, "e_xh", i) - CAM, sym(e, "e_y", i))
            for i in range(8) if sym(e, "e_type", i) == B_SPARK]


def sprites(g, name):
    """(x, y) de los sprites en pantalla que usan los tiles de ese metasprite."""
    tiles = tiles_of(g, name)
    return sorted((g.e.ram[i + 3], g.e.ram[i]) for i in range(0x200, 0x300, 4) if g.e.ram[i] < 239 and g.e.ram[i + 1] in tiles)


def tiles_of(g, name):
    data, out = g.rom(name, 100), set()
    for i in range(0, 96, 4):
        if data[i + 1] == 0x80:
            break
        out.add(data[i + 3])
    return out


def shows(g, pose):
    """Todos los tiles de esa postura (32x48) están en pantalla."""
    on = {g.e.ram[i + 1] for i in range(0x200, 0x300, 4) if g.e.ram[i] < 239}
    return tiles_of(g, f"boss5.ms_boss_{pose}") <= on


def test_order(g, states):
    """Los turnos de las dos fases en las tres dificultades; 24 cuadros de pie, y la centella solo furiosa."""
    for dif in (EASY, NORMAL, HARD):
        for rage, turns, x in ((0, CALM, 200), (1, FURY, 200), (1, CLOSE, 80)):
            arena(g, states, 5, dif=dif)
            e = g.e
            e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, 0, IDLE, 1
            seen, rests, orbed = [], [], 0
            for _ in range(3000):
                e["invuln"] = 60
                place(e, 60)
                before = e["boss_state"]
                if before == IDLE and e["boss_timer"] == 1:
                    e["boss_x", 2] = CAM + x
                g.run(1)
                now = e["boss_state"]
                if before == IDLE and now != IDLE:
                    seen.append(now)
                if before == GLINT and now == IDLE:
                    rests.append(e["boss_timer"])
                orbed += len(orbs(g))
                if len(seen) > 8:
                    break
            check(seen == turns + turns[:1], f"dificultad {dif}, furia {rage}: salen {seen}")
            check(set(rests) == {24}, f"dificultad {dif}, furia {rage}: de pie {sorted(set(rests))}")
            check(bool(orbed) == bool(rage), f"dificultad {dif}, furia {rage}: {orbed} cuadros con centella")


def test_rage(g, states):
    """Entra en la segunda fase a media vida (en HARD, a tres cuartos), y entonces lanza la centella."""
    for dif, life, at in ((EASY, 36, 18), (NORMAL, 48, 24), (HARD, 48, 36)):
        arena(g, states, 5, CRIMSON, dif)
        e = g.e
        check(e["boss_hp"] == life, f"dificultad {dif}: vida {e['boss_hp']}")
        for hp, rage in ((at + 2, 0), (at + 1, 1)):
            arena(g, states, 5, CRIMSON, dif)
            stand(e, 200)
            e["boss_state"], e["boss_timer"] = IDLE, 100
            e["boss_hp"] = hp
            put_shot(e, 0, 1, CAM + 208, 148)
            g.run(3)
            check(e["boss_rage"] == rage, f"dificultad {dif}, con {hp}: furia {e['boss_rage']}")
        check(e["boss_state"] == 0x80, f"no hay cambio de fase: {e['boss_state']}")
        for _ in range(80):
            g.run(1)
            if e["boss_state"] == IDLE:
                break
        e["invuln"] = 90
        g.run(26)
        check(e["boss_state"] == ORB, f"dificultad {dif}: furiosa saca {e['boss_state']}, no la centella")


def test_intro(g, states):
    arena(g, states, 5)
    e = g.e
    check(e["boss_elem"] == THUNDER and e["boss_hp"] == 48, f"elemento {e['boss_elem']}, vida {e['boss_hp']}")
    check(e["boss_y", 2] == 128 and x_of(e) == 104, f"queda en x={x_of(e)}, y={e['boss_y', 2]}")
    check(boxes(e) == STANDING and e["boss_touch"] == 4, f"cajas {boxes(e)}, toque {e['boss_touch']}")
    # desde el principio: brilla la varilla del centro y cae un rayo, que quita 3 a quien esté debajo
    for aria, want in ((40, 0), (123, 3)):
        e.load(start_level(g, states, 5, checkpoint=3))
        for i in range(64):
            e[e.symbols["spawn_state"] + i] = 3
        travel(g, CAM + 128)
        travel(g, CAM + 40)
        place(e, aria)
        e["hp"], e["invuln"] = 16, 0
        hidden = glints = rays = 0
        for _ in range(300):
            g.run(1)
            if e["boss_state"] == 1 and e["boss_y", 2] == HIDDEN:
                hidden += 1
                glints += bool(sprites(g, "boss5.ms_flare0"))
            rays += bool(sprites(g, "boss5.ms_boss_ray"))
            if e["boss_state"] > 1:
                break
        check(hidden > 20 and glints > 8, f"antes del rayo: escondida {hidden}, brillo {glints}")
        g.run(14)
        check(16 - e["hp"] == want, f"en {aria}, el primer rayo quita {16 - e['hp']}")
        check(rays > 0, "no se ve el rayo")


def test_teleport(g, states):
    """Tras cada ataque se deshace 16 cuadros, brilla otra varilla 24 y cae: sin caja mientras no está."""
    e = attack(g, states, 1, aria=60)
    lasts(g, AIM)
    n = lasts(g, SHOT)
    check(n == 24 and e["boss_state"] == FADE, f"tras el ataque, {e['boss_state']}")
    check(e["boss_y", 2] == HIDDEN and x_of(e) == 200, f"se deshace en y={e['boss_y', 2]}")
    hp = e["boss_hp"]
    now = e.save()
    spread = []
    for _ in range(12):
        e["invuln"] = 60
        g.run(1)
        xs = [x for x, _ in sprites(g, "boss5.ms_glint0")]
        spread.append((min(xs), max(xs), len(xs)) if xs else None)
    check(spread[1] and spread[-1] and spread[-1][0] < spread[1][0] - 6 and spread[-1][1] > spread[1][1] + 6 and spread[-1][2] == 6,
          f"las chispas no se abren: {spread}")
    check(not shows(g, "idle"), "se la ve mientras son chispas")
    g.shot("ambar_chispas")
    e.load(now)
    for _ in range(30):                       # donde estaba: ni se le da ni da
        place(e, 205)
        e["hp"], e["invuln"] = 16, 0
        put_shot(e, 0, 1, CAM + 208, 148)
        g.run(1)
        check(e["hp"] == 16, f"las chispas hacen daño: {e['boss_state']}")
    check(e["boss_hp"] == hp and e["boss_state"] == GLINT, f"golpeada sin estar: {e['boss_hp']}")
    e.load(now)
    place(e, 60)
    n = lasts(g, FADE)
    check(n == 16 and e["boss_state"] == GLINT and x_of(e) != 200, f"chispas {n} cuadros, va a {x_of(e)}")
    seen = []
    for _ in range(8):
        e["invuln"] = 60
        g.run(1)
        flare = sprites(g, "boss5.ms_flare0")
        seen.append(min(flare) if flare else None)
    check(set(seen) == {None, (x_of(e) + 8, 54 + 31)}, f"brillo de la varilla: {seen}")
    g.shot("ambar_varilla")
    n = 8 + lasts(g, GLINT)
    check(n == 24 and e["boss_state"] == IDLE and e["boss_y", 2] == 128 and e["boss_timer"] == 24, f"brillo {n} cuadros")
    check(e["shake"] == 8 and e["boss_dir"] == 1, f"temblor {e['shake']}, mira {e['boss_dir']}")
    g.run(1)
    check(sprites(g, "boss5.ms_boss_ray") and shows(g, "idle"), "no cae el rayo con ella")
    g.shot("ambar_rayo")
    g.run(14)
    check(not sprites(g, "boss5.ms_boss_ray"), "el rayo no se apaga")
    # del rayo de aparición al siguiente daño posible, 36 cuadros o más
    for turn, rage in ((0, 0), (1, 0), (2, 0), (0, 1)):
        e = attack(g, states, turn, rage, aria=60)
        e["boss_state"], e["boss_timer"], e["boss_attack"] = GLINT, 1, turn
        n = 0
        while e["boss_state"] not in (STRIKE, SHOT, FLOOR, FADE) and n < 200:
            e["invuln"] = 60
            g.run(1)
            n += 1
        check(n >= 36, f"turno {turn}: daño posible {n} cuadros después del rayo")


def test_pick(g, states):
    """La varilla más lejana a Aria de las otras dos; una de cada tres, la más cercana que no la tenga debajo."""
    e = attack(g, states, 1, aria=60)
    for cur, aria, turns, want in ((200, 20, 0, 104), (200, 200, 0, 8), (104, 20, 0, 200), (104, 200, 1, 8), (8, 20, 0, 200),
                                   (8, 215, 1, 104), (200, 20, 2, 104), (200, 3, 2, 104), (104, 20, 2, 200), (104, 3, 2, 200),
                                   (8, 215, 2, 104), (8, 115, 2, 200), (200, 115, 2, 8), (8, 190, 2, 200), (8, 192, 2, 104), (8, 211, 2, 104),
                                   (200, 40, 2, 8), (200, 37, 2, 104), (200, 0, 2, 104)):
        stand(e, cur)
        place(e, aria)
        e["invuln"] = 90
        e[e.symbols["boss5.turns"]] = turns
        e["boss_state"], e["boss_timer"] = FADE, 1
        g.run(1)
        check(x_of(e) == want, f"desde {cur}, Aria en {aria}, vez {turns}: va a {x_of(e)}, no a {want}")
        check(var(e, "turns") == (turns + 1) % 3, f"la cuenta queda en {var(e, 'turns')}")


def test_ray(g, states):
    """Estar debajo del rayo quita 3; un píxel fuera, nada."""
    e = attack(g, states, 1, aria=60)
    for rod in RODS:
        centre = rod + 16
        for off, want in ((-20, 0), (-19, 3), (0, 3), (19, 3), (20, 0)):
            if centre + off < 5:             # no se puede estar ahí
                continue
            stand(e, rod)
            place(e, centre + off - 5)
            e["boss_y", 2] = HIDDEN
            e["boss_state"], e["boss_timer"] = GLINT, 1
            e["hp"], e["invuln"] = 16, 0
            g.run(2)
            check(16 - e["hp"] == want, f"varilla {rod}, a {off}: pierde {16 - e['hp']}")
    # el rayo dura 12 cuadros: meterse debajo al final también quita
    for late, want in ((10, 3), (13, 0)):
        stand(e, 104)
        place(e, 20)
        e["boss_state"], e["boss_timer"] = GLINT, 1
        e["hp"], e["invuln"] = 16, 0
        e["boss_touch"] = 0
        g.run(late)
        place(e, 115)
        g.run(1)
        check(16 - e["hp"] == want, f"a los {late} cuadros pierde {16 - e['hp']}")


def test_sky(g, states):
    for aria, cols in ((20, 0), (70, 1), (118, 0), (166, 1), (214, 0), (42, 0), (43, 1)):
        for boss in RODS:
            e = attack(g, states, 0, aria=aria, boss=boss)
            check(var(e, "cols") == cols, f"Aria en {aria}: cols {var(e, 'cols')}")
    for aria in (20, 70):
        e = attack(g, states, 0, aria=aria)
        want = 1 + (aria == 70)
        seen = []
        while e["boss_state"] == SKY:
            e["invuln"] = 60
            g.run(1)
            seen.append(lit(e))
        # los de timer 36..1: encendidas si el bit 3 está a cero
        check(seen == [0 if t & 8 else want for t in range(36, 0, -1)], f"aviso: {seen}")
        check(e["boss_state"] == STRIKE and e["shake"] == 8, f"estado {e['boss_state']}, temblor {e['shake']}")
        n = 0
        while e["boss_state"] == STRIKE:
            e["invuln"] = 60
            g.run(1)
            n += 1
            check(e["boss_state"] != STRIKE or lit(e) == want, "el rayo no enciende su suelo")
        g.run(2)
        check(n == 12 and e["boss_state"] == FADE and lit(e) == 0, f"rayo de {n} cuadros, suelo {lit(e)}")


def test_strike(g, states):
    for voice, want in ((CRIMSON, 3), (WIND, 2)):
        attack(g, states, 0, voice=voice)
        lost = damage(g, 60)
        check(lost == want, f"voz {voice}: quieta pierde {lost}")
    attack(g, states, 0)
    lost = damage(g, 60, lambda k: ("A",) if 30 <= k < 55 else ())
    check(lost == 3, f"saltando pierde {lost}")
    e = attack(g, states, 0)
    lasts(g, SKY)
    place(e, 70)
    e["invuln"] = 0
    lost = damage(g, 14)
    check(lost == 0, f"en la columna segura pierde {lost}")
    for aria, button, boss in ((19, "RIGHT", 200), (67, "LEFT", 200), (67, "RIGHT", 8), (163, "LEFT", 8), (211, "LEFT", 8),
                               (19, "RIGHT", 104), (211, "LEFT", 104)):
        attack(g, states, 0, aria=aria, boss=boss)
        lost = damage(g, 60, lambda k: (button,) if 13 <= k < 34 else ())
        check(lost == 0, f"desde {aria} hacia {button}, jefa en {boss}, pierde {lost}")
    for aria, want in ((20, [0, 96, 192]), (70, [48, 144])):
        e = attack(g, states, 0, aria=aria)
        check(not sprites(g, "boss5.ms_boss_ray"), "rayo antes de tiempo")
        lasts(g, SKY)
        g.run(3)
        g.shot(f"rayo_{aria}")
        xs = sorted({x for x, _ in sprites(g, "boss5.ms_boss_ray")})
        check(xs == [x + 20 for x in want], f"rayos en {xs}")


def test_shock(g, states):
    for aria, boss, dx in ((20, 200, -4), (214, 8, 4)):
        e = attack(g, states, 1, aria=aria, boss=boss)
        photo(g, "aviso_canon", 6)
        n = 0
        while e["boss_state"] == AIM:
            e["invuln"] = 60
            g.run(1)
            n += 1
        muzzle = x_of(e) + (-8 if dx < 0 else 24)
        check(n == 24 and flying(g) == [(CAM + muzzle + dx, 143)], f"apunta {n} cuadros, sale en {[(x - CAM, y) for x, y in flying(g)]}")
        g.run(1)
        check(flying(g)[0][0] == CAM + muzzle + 2 * dx, "no va a 4 px por cuadro")
        n = 1 + lasts(g, SHOT)
        check(n == 24 and e["boss_state"] == FADE, f"disparo {n} cuadros")
    for crouch, want in ((False, 3), (True, 0)):
        attack(g, states, 1)
        lost = damage(g, 75, lambda k: ("DOWN",) if crouch else ())
        check(lost == want, f"agachada {crouch}: pierde {lost}")


def test_floor(g, states):
    e = attack(g, states, 2)
    seen = []
    while e["boss_state"] == HUM:
        e["invuln"] = 60
        g.run(1)
        seen.append(lit(e))
        check(e["boss_state"] != HUM or boxes(e) == CROUCHED, f"zumbando, cajas {boxes(e)}")
    check(seen == [0 if t & 8 else 3 for t in range(48, 0, -1)], f"zumbido: {seen}")
    check(e["boss_state"] == FLOOR and e["shake"] == 8, f"estado {e['boss_state']}, temblor {e['shake']}")
    g.run(1)
    check(lit(e) == 3, "el suelo cargado no se ve")
    n = 1 + lasts(g, FLOOR)
    check(n == 24 and e["boss_state"] == FADE, f"descarga de {n} cuadros, estado {e['boss_state']}")
    g.run(2)
    check(lit(e) == 0 and boxes(e) == STANDING, f"después: suelo {lit(e)}, cajas {boxes(e)}")
    attack(g, states, 2)
    lost = damage(g, 85)
    check(lost == 3, f"quieta pierde {lost}")
    attack(g, states, 2)
    n = window(g, 85)
    check(n >= 11, f"saltando el suelo hay {n} cuadros de margen")
    return f"margen {n}"


def test_two_floors(g, states):
    e = attack(g, states, 3, 1)
    lasts(g, HUM)
    spans = []
    for state in (FLOOR, GAP, FLOOR):
        check(e["boss_state"] == state, f"estado {e['boss_state']}, no {state}")
        g.run(1)
        check(lit(e) == (0 if state == GAP else 3), f"estado {state}: suelo {lit(e)}")
        spans.append(1 + lasts(g, state))
    check(spans == [24, 22, 24] and e["boss_state"] == FADE, f"dura {spans}")
    attack(g, states, 3, 1)
    start = g.e.save()
    one = []
    for a in range(30, 100, 4):
        g.e.load(start)
        one.append(damage(g, 125, lambda k: ("A",) if a <= k < a + 30 else ()))
    check(min(one) == 3, f"con un salto pierde {sorted(set(one))}")
    for a in range(30, 56, 2):
        for b in range(a + 40, a + 60, 2):
            g.e.load(start)
            if not damage(g, 125, lambda k: ("A",) if a <= k < a + 30 or b <= k < b + 30 else ()):
                return f"saltos en {a} y {b}"
    check(False, "no hay dos saltos que la dejen ilesa")


def launch(g, states, aria=40, boss=200, voice=CRIMSON):
    """La centella recién soltada."""
    e = attack(g, states, 0, 1, aria=aria, boss=boss, voice=voice)
    n = lasts(g, ORB)
    check(n == 30 and len(orbs(g)) == 1, f"avisa {n} cuadros y salen {orbs(g)}")
    return e


def test_orb(g, states):
    """30 cuadros de aviso; rebota en paredes, suelo y a 80 px, a 1,5 px, 240 cuadros, y un disparo no la rompe."""
    e = attack(g, states, 0, 1, aria=40, boss=200)
    g.run(3)
    check(shows(g, "sky"), "no levanta los brazos")
    seen = []
    for _ in range(8):
        e["invuln"] = 60
        g.run(1)
        ball = sprites(g, "boss5.ms_orb0")
        seen.append(min(ball) if ball else None)
    check(None in seen and len(set(seen)) == 2, f"la centella no se forma: {seen}")
    g.shot("ambar_aviso_centella")
    for aria, boss, way in ((40, 200, -1), (214, 8, 1)):
        e = launch(g, states, aria, boss)
        check(e["boss_state"] == FADE, f"tras soltarla, {e['boss_state']}")
        path = [orbs(g)[0]]
        check(path[0][0] == boss + 8 + (way < 0) * -2 + (way > 0) * 1 and path[0][1] in (100, 101, 102), f"sale en {path}")
        while orbs(g) and len(path) < 300:
            e["invuln"], e["boss_timer"], e["boss_state"] = 60, 100, IDLE
            g.run(1)
            path += orbs(g)
            if len(path) == 40:
                g.shot("ambar_centella")
        check(len(path) == 240, f"dura {len(path)}")
        xs, ys = [x for x, _ in path], [y for _, y in path]
        check(min(xs) <= 2 if way < 0 else 224 <= max(xs) <= 226, f"hasta la pared: {min(xs)}..{max(xs)}")
        check(min(xs) >= 0 and max(xs) <= 226, f"se sale: {min(xs)}..{max(xs)}")
        check(96 <= min(ys) <= 99 and 158 <= max(ys) <= 161, f"entre el suelo y 80 px: {min(ys)}..{max(ys)}")
        for values in (xs, ys):
            steps = [abs(b - a) for a, b in zip(values, values[1:])]
            check(set(steps) <= {1, 2} and 1.45 <= sum(steps) / len(steps) <= 1.55, f"pasos {set(steps)}")
    e = launch(g, states)
    for _ in range(12):
        x, y = orbs(g)[0]
        put_shot(e, 0, 3, CAM + x - 4, y)
        e["invuln"], e["boss_timer"], e["boss_state"] = 60, 100, IDLE
        g.run(1)
    check(len(orbs(g)) == 1, "un disparo la rompe")


def test_orb_hurts(g, states):
    for voice, want in ((CRIMSON, 3), (WIND, 2)):
        e = launch(g, states, voice=voice)
        x, _ = orbs(g)[0]
        for _ in range(100):
            e["invuln"], e["boss_timer"], e["boss_state"], e["boss_touch"] = 0, 100, IDLE, 0
            place(e, orbs(g)[0][0] + 3)
            e["hp"] = 16
            g.run(1)
            if e["hp"] < 16:
                break
        check(16 - e["hp"] == want and orbs(g), f"voz {voice}: la centella quita {16 - e['hp']}")
    # se salta por encima cuando llega baja: baja hacia ella y rebota a sus pies
    e = launch(g, states, aria=60)
    e["boss_state"], e["boss_timer"], e["boss_touch"] = IDLE, 250, 0
    place(e, 60)
    put_bullet(g, var(e, "orb"), B_SPARK, CAM + 120, 100, vx=-0x180, vy=0x180)
    e["invuln"], e["hp"] = 0, 16
    n = window(g, 70)
    check(n >= 8, f"saltando la centella hay {n} cuadros de margen")
    return f"margen {n}"


def test_one_orb(g, states):
    """Con la centella en la arena no lanza otra ni carga el suelo."""
    for turn in (3, 4, 7):
        e = launch(g, states)
        e["boss_state"], e["boss_attack"], e["boss_timer"] = IDLE, turn, 1
        e["invuln"] = 90
        g.run(1)
        check(e["boss_state"] == SKY and len(orbs(g)) == 1 and var(e, "cols") == 0, f"turno {turn}: saca {e['boss_state']}")
    for turn, want in ((3, HUM), (4, ORB)):
        e = launch(g, states)
        e["boss_state"], e["boss_timer"] = IDLE, 250
        for _ in range(245):
            e["invuln"] = 90
            g.run(1)
        check(not orbs(g), "no se apaga")
        e["boss_state"], e["boss_attack"], e["boss_timer"] = IDLE, turn, 1
        g.run(1)
        check(e["boss_state"] == want, f"turno {turn} sin centella: saca {e['boss_state']}")


def test_postures(g, states):
    """Cada estado se ve distinto: son los avisos."""
    arena(g, states, 5)
    e = g.e
    check(shows(g, "idle"), "en reposo no se la ve de pie")
    g.shot("ambar_de_pie")
    for turn, pose in ((0, "sky"), (1, "aim"), (2, "hum")):
        e = attack(g, states, turn)
        g.run(3)
        check(shows(g, pose), f"el turno {turn} no se ve venir")
        g.shot(f"ambar_{pose}")
        lasts(g, e["boss_state"])
        g.run(3)
        check(shows(g, pose), f"tras {pose} no se ve igual")
    check(e["boss_state"] == FLOOR, "sin suelo")
    g.run(8)                                  # que pase el temblor
    frame = e["frame"]
    xs = sorted({x for x, _ in sprites(g, "boss5.ms_glint0")})
    check(len(xs) == 5 and [x - xs[0] for x in xs] == [0, 48, 96, 144, 192] and 8 <= xs[0] < 40, f"chispas en {xs}")
    check({y for _, y in sprites(g, "boss5.ms_glint0")} == {160 + 31}, "las chispas no están en el suelo")
    g.run(1)
    now = sorted({x for x, _ in sprites(g, "boss5.ms_glint0")})
    check((now[0] - xs[0]) % 32 == 1, f"las chispas no corren: {xs} y {now}, cuadro {frame}")
    g.shot("suelo")
    for aria, boss, dx in ((20, 200, -8), (214, 8, 24)):
        e = attack(g, states, 1, aria=aria, boss=boss)
        seen = set()
        for _ in range(8):
            g.run(1)
            flare = sprites(g, "boss5.ms_flare0")
            seen.add(min(flare) if flare else None)
        check(seen == {None, (x_of(e) + dx, 140 + 31)}, f"brillo del cañón: {seen}")


def test_rage_lights(g, states):
    """La furia la pilla con el suelo encendido: se apaga y queda de pie."""
    e = attack(g, states, 2)
    lasts(g, HUM)
    g.run(3)
    check(lit(e) == 3, "no está encendido")
    e["boss_state"], e["boss_timer"] = 0x80, 60
    g.run(2)
    check(lit(e) == 0 and boxes(e) == STANDING, f"en la furia: suelo {lit(e)}, cajas {boxes(e)}")
    # y con el rayo de aparición a medias: se va con ella
    e = attack(g, states, 1)
    e["boss_state"], e["boss_timer"] = GLINT, 1
    g.run(4)
    e["boss_state"], e["boss_timer"] = 0x80, 60
    g.run(3)
    check(not sprites(g, "boss5.ms_boss_ray"), "el rayo se queda en el cambio de fase")


# cada grupo en su proceso: tests/rompe.py corta los que pasan de 20 s
GROUPS = [[test_order], [test_rage, test_intro, test_rage_lights], [test_teleport, test_pick], [test_ray, test_sky],
          [test_strike, test_shock], [test_floor], [test_two_floors], [test_orb, test_one_orb], [test_orb_hurts], [test_postures]]
