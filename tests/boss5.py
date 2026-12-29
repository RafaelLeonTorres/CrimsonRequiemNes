"""La Centinela de Ámbar: cada ataque avisa, hace el daño del plan y se esquiva como dice la tabla, con CRIMSON."""
from bosses import *  # noqa: F401,F403

IDLE, SKY, STRIKE, AIM, SHOT, HUM, FLOOR, GAP = range(2, 10)
B_SHOCK = 3                                  # EB_OWN
CROUCHED = [4, 12, 24, 36, 5, 16, 22, 32]
LIT = [0x08, 0x28, 0x38]
CALM = [SKY, AIM, HUM, SKY, AIM, HUM, AIM, SKY]
FURY = [HUM, SKY, AIM, HUM, SKY, HUM, AIM, SKY]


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


def attack(g, states, turn, rage=0, aria=20, boss=160, voice=CRIMSON):
    """El ataque número turn de la tanda, recién empezado."""
    arena(g, states, 5, voice)
    e = g.e
    place(e, aria, boss)
    e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, turn, IDLE, 1
    e["hp"], e["invuln"] = 16, 0
    g.run(1)
    check(e["boss_state"] == (FURY if rage else CALM)[turn], f"el turno {turn} saca el estado {e['boss_state']}")
    return e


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
    """Los turnos de las dos fases, cada ataque con su reposo detrás: 48 en calma y 24 furiosa."""
    for rage, turns in ((0, CALM), (1, FURY)):
        arena(g, states, 5)
        e = g.e
        e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, 0, IDLE, 1
        seen, rests = [], []
        for _ in range(3000):
            e["invuln"] = 60
            place(e, 20)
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
    arena(g, states, 5)
    e = g.e
    check(e["boss_elem"] == THUNDER and e["boss_hp"] == 48, f"elemento {e['boss_elem']}, vida {e['boss_hp']}")
    check(e["boss_y", 2] == 128 and x_of(e) == 192, f"queda en x={x_of(e)}, y={e['boss_y', 2]}")
    check(boxes(e) == STANDING and e["boss_touch"] == 4, f"cajas {boxes(e)}, toque {e['boss_touch']}")
    e["boss_y", 2], e["boss_vy", 2], e["boss_state"], e["boss_timer"], e["shake"] = 100, 0, 1, 90, 0
    while e["boss_timer"] == 90:
        g.run(1)
    check(e["boss_y", 2] == 128 and e["shake"], "cae sin golpe")


def test_walk(g, states):
    arena(g, states, 5)
    e = g.e
    start = e.save()
    for aria, boss, end in ((40, 200, 149), (40, 60, 117), (200, 160, 101), (220, 20, 89), (150, 195, 200), (40, 20, 8)):
        e.load(start)
        place(e, aria, boss)
        e["boss_state"], e["boss_timer"] = IDLE, 200
        xs = [boss]
        for _ in range(190):
            e["invuln"] = 60
            place(e, aria)
            g.run(1)
            xs.append(x_of(e))
        check(xs[-1] == end, f"Aria en {aria}, desde {boss}: acaba en {xs[-1]}, no en {end}")
        moved = abs(xs[10] - xs[0])
        check(moved == min(5, abs(end - boss)), f"en 10 cuadros anda {moved}")


def test_sky(g, states):
    notes = []
    for aria, boss, cols in ((20, 160, 0), (70, 160, 1), (118, 30, 0), (166, 30, 1), (214, 30, 0),
                             (20, 60, 1), (214, 148, 1), (20, 110, 0), (214, 100, 0), (70, 20, 1),
                             (42, 160, 0), (43, 160, 1)):
        e = attack(g, states, 0, aria=aria, boss=boss)
        check(sym(e, "boss5.cols") == cols, f"Aria en {aria}, jefa en {boss}: cols {sym(e, 'boss5.cols')}")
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
        check(n == 12 and e["boss_state"] == IDLE and lit(e) == 0, f"rayo de {n} cuadros, suelo {lit(e)}")
        notes.append(n)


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
    for aria, button, boss in ((19, "RIGHT", 160), (67, "LEFT", 160), (67, "RIGHT", 160), (163, "LEFT", 30), (211, "LEFT", 30)):
        attack(g, states, 0, aria=aria, boss=boss)
        lost = damage(g, 60, lambda k: (button,) if 13 <= k < 34 else ())
        check(lost == 0, f"desde {aria} hacia {button} pierde {lost}")
    for aria, want in ((20, [0, 96, 192]), (70, [48, 144])):
        e = attack(g, states, 0, aria=aria)
        check(not sprites(g, "boss5.ms_boss_ray"), "rayo antes de tiempo")
        lasts(g, SKY)
        g.run(3)
        g.shot(f"rayo_{aria}")
        xs = sorted({x for x, _ in sprites(g, "boss5.ms_boss_ray")})
        check(xs == [x + 20 for x in want], f"rayos en {xs}")


def test_shock(g, states):
    for aria, boss, dx in ((20, 160, -4), (214, 30, 4)):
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
        check(n == 24 and e["boss_state"] == IDLE, f"disparo {n} cuadros")
    for crouch, want in ((False, 3), (True, 0)):
        attack(g, states, 1)
        lost = damage(g, 80, lambda k: ("DOWN",) if crouch else ())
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
    check(n == 24 and e["boss_state"] == IDLE, f"descarga de {n} cuadros, estado {e['boss_state']}")
    g.run(2)
    check(lit(e) == 0 and boxes(e) == STANDING, f"después: suelo {lit(e)}, cajas {boxes(e)}")
    attack(g, states, 2)
    lost = damage(g, 110)
    check(lost == 3, f"quieta pierde {lost}")
    attack(g, states, 2)
    n = window(g, 100)
    check(n >= 11, f"saltando el suelo hay {n} cuadros de margen")
    return f"margen {n}"


def test_two_floors(g, states):
    e = attack(g, states, 0, 1)
    lasts(g, HUM)
    spans = []
    for state in (FLOOR, GAP, FLOOR):
        check(e["boss_state"] == state, f"estado {e['boss_state']}, no {state}")
        g.run(1)
        check(lit(e) == (0 if state == GAP else 3), f"estado {state}: suelo {lit(e)}")
        spans.append(1 + lasts(g, state))
    check(spans == [24, 22, 24] and e["boss_state"] == IDLE, f"dura {spans}")
    attack(g, states, 0, 1)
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


def test_postures(g, states):
    """Cada estado se ve distinto: son los avisos."""
    arena(g, states, 5)
    e = g.e
    check(shows(g, "idle"), "en reposo no se la ve de pie")
    for turn, first, then in ((0, "sky", "sky"), (1, "aim", "aim"), (2, "hum", "hum")):
        e = attack(g, states, turn)
        g.run(3)
        check(shows(g, first), f"el turno {turn} no se ve venir")
        lasts(g, e["boss_state"])
        g.run(3)
        check(shows(g, then), f"tras {first} no se ve {then}")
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
    lasts(g, FLOOR)
    g.run(2)
    check(not sprites(g, "boss5.ms_glint0"), "chispas con el suelo apagado")
    for aria, boss, dx in ((20, 160, -8), (214, 30, 24)):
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


# cada grupo en su proceso: tests/rompe.py corta los que pasan de 20 s
GROUPS = [[test_order, test_intro, test_rage_lights], [test_walk, test_sky], [test_strike, test_shock],
          [test_floor], [test_two_floors], [test_postures]]
