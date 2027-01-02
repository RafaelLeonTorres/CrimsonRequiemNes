"""The Heart: la rueda de voces, anillo, cuerdas, latido, furia y cinco voces, y la tercera fase invisible."""
from bosses import *  # noqa: F401,F403

INTRO, REST, RING, STRINGS, PULSE, FIVE = 1, 2, 3, 4, 5, 6
EB_OWN = 3
NOTE, WAVE = range(2)
CALM = [RING, STRINGS, PULSE]
FURY = [FIVE, STRINGS, PULSE, RING, STRINGS, PULSE]
VOICE = [[6, 22, 38], [12, 44, 60], [10, 26, 42], [7, 40, 56], [2, 18, 34]]


def var(e, name, i=0):
    return e[e.symbols["boss14." + name] + i]


def poke(e, name, value):
    e[e.symbols["boss14." + name]] = value


def bul(e, kind=None):
    s, out = e.symbols, []
    for i in range(EBULLETS):
        t = e[s["e_type"] + i]
        if t and (kind is None or t - EB_OWN == kind):
            out.append((t - EB_OWN, e[s["e_x"] + i] + 256 * e[s["e_xh"] + i] - CAM, e[s["e_y"] + i]))
    return out


def block(g, col, row):
    e = g.e
    return e[e.symbols["level_ram"] + (CAM // 16 + col) * 16 + row]


def arena_map(g):
    return [block(g, c, r) for c in range(16) for r in range(13)]


def column(g, c):
    return [block(g, c, r) for r in range(2, 11)]


def stand(e, x):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, 148, 0, 0


def start(g, states, dif=NORMAL, aria=40, rage=0):
    arena(g, states, 14, dif=dif)
    e = g.e
    stand(e, aria)
    e["boss_state"], e["boss_timer"], e["boss_rage"] = REST, 200, rage
    poke(e, "turn_t", 0)
    return e


def attack(g, states, kind, aria=40, rage=0):
    e = start(g, states, aria=aria, rage=rage)
    turns = FURY if rage else CALM
    e["boss_attack"], e["boss_timer"] = turns.index(kind), 1
    safe(g, 2, aria)                  # entra y, al cuadro siguiente, apunta
    check(e["boss_state"] == kind, f"sale el estado {e['boss_state']}")
    return e


def safe(g, frames, aria=None):
    for _ in range(frames):
        g.e["invuln"] = 60
        if aria is not None:
            stand(g.e, aria)
        g.run(1)


def until(g, cond, limit=400, aria=None):
    for n in range(limit):
        if cond():
            return n
        safe(g, 1, aria)
    raise AssertionError("no llega")


def hops(g, frames=100):
    """En cuántos cuadros seguidos vale un salto corto (debajo del corazón, uno largo da contra él)."""
    e, best, run = g.e, 0, 0
    now = e.save()
    for at in range(frames - 40):
        e.load(now)
        run = run + 1 if not damage(g, frames, lambda k: ("A",) if at <= k < at + 8 else ()) else 0
        best = max(best, run)
    e.load(now)
    return best


def gap_x(e, gap=None):
    """La x de Aria que queda en el centro del hueco."""
    return var(e, "left") + 9 + 18 * (var(e, "gap") if gap is None else gap) - 5


def test_intro(g, states):
    arena(g, states, 14)
    e = g.e
    check([e[e.symbols["pal_buf"] + 5 + i] for i in range(3)] == [0x07, 0x17, 0x27], "el fondo no es oscuro")
    check(e["boss_hp"] == 48 and e["boss_elem"] == FIRE and e["boss_state"] == REST and not e["white"],
          f"vida {e['boss_hp']}, elemento {e['boss_elem']}")
    check((x_of(e), e["boss_y", 2]) == (112, 88), f"en {x_of(e)}, {e['boss_y', 2]}")
    check(boxes(e) == [2, 4, 28, 44, 6, 10, 20, 32], f"cajas {boxes(e)}")
    check([e[e.symbols["pal_buf"] + i] for i in (25, 26, 27, 29, 30, 31)] == [15, 6, 22] + VOICE[0], "paletas")
    check(block(g, 2, 5) != block(g, 1, 5) and block(g, 0, 11) == block(g, 9, 11), "las cuerdas y el suelo")
    check(drawn(g, "boss14.ms_heart") or drawn(g, "boss14.ms_throb"), "no se ve")
    start(g, states, aria=40)
    safe(g, 20, 40)
    photo(g, "boss14_quieto", 0)


def test_entry(g, states):
    arena(g, states, 14)
    e = g.e
    e["boss_state"], e["boss_timer"] = INTRO, 90
    ys = set()
    n = 0
    while e["boss_state"] == INTRO and n < 200:
        safe(g, 1, 40)
        ys.add(e["boss_y", 2])
        n += 1
    check(e["boss_state"] == REST and n == 90 and ys == {88} and e["boss_timer"] == 60, f"{n} cuadros, {ys}")


def test_beat(g, states):
    """Late cada 60 cuadros y cambia de voz cada cuatro latidos, con la rueda, avisando 24."""
    e = start(g, states)
    seen, flash, throbs = [], 0, 0
    for n in range(1, 1300):
        e["invuln"], e["boss_timer"] = 60, 200
        g.run(1)
        if len(seen) == 0 or e["boss_elem"] != seen[-1][1]:
            seen.append((n, e["boss_elem"]))
        if len(seen) == 1:
            flash += e[e.symbols["pal_buf"] + 29] == 0x30
            throbs += var(e, "beat_t") == 0
    check([s[1] for s in seen[:6]] == [1, 2, 3, 4, 5, 1], f"la rueda: {seen}")
    check([b[0] - a[0] for a, b in zip(seen[1:], seen[2:])] == [240] * (len(seen) - 2), f"cada: {seen}")
    check(12 <= flash <= 14 and throbs >= 3, f"destello {flash}, latidos {throbs}")
    for k in range(5):
        e = start(g, states)
        e["boss_elem"] = (k - 1) % 5 + 1
        poke(e, "turn_t", 239)
        safe(g, 3, 40)
        check(e["boss_elem"] == k + 1 and [e[e.symbols["pal_buf"] + i] for i in (29, 30, 31)] == VOICE[k], f"color de {k}")


def test_height(g, states):
    """Desde el suelo no se le da; saltando, sí."""
    for jump, hits in ((False, False), (True, True)):
        e = start(g, states, aria=60)
        hp = e["boss_hp"]
        for n in range(200):
            e["invuln"], e["boss_timer"] = 60, 200
            e["px", 2], e["facing"] = CAM + 60, 0
            press = (["B"] if n % 40 < 30 else []) + (["A"] if jump and 12 <= n % 40 < 36 else [])
            g.run(1, *press)
        check((e["boss_hp"] < hp) == hits, f"saltando={jump}: {hp} -> {e['boss_hp']}")


def test_order(g, states):
    for rage, turns in ((0, CALM), (1, FURY)):
        e = start(g, states, rage=rage)
        e["boss_attack"], e["boss_timer"] = 0, 1
        seen, rests, last, quiet = [], [], REST, 0
        for _ in range(4000):
            e["invuln"] = 60
            stand(e, 30)
            g.run(1)
            now = e["boss_state"]
            if now != last:
                if last == REST:
                    seen.append(now)
                    rests.append(quiet)
                quiet = 0
            quiet += now == REST
            if now in (RING, FIVE) and last == REST:
                check(len(bul(e)) <= 8, "")
            last = now
            if len(seen) > len(turns):
                break
        check(seen == turns + turns[:1], f"furia {rage}: {seen}")
        check(min(rests[1:]) == (30 if rage else 60), f"reposos {rests}")


def test_ring_waits(g, states):
    """Con una bala viva, el anillo espera: o sale entero o no sale."""
    e = attack(g, states, PULSE, aria=40)
    until(g, lambda: bul(e), aria=40)
    e["boss_state"], e["boss_attack"], e["boss_timer"] = REST, 0, 1
    safe(g, 5, 40)
    check(bul(e) and e["boss_state"] == REST, "el anillo sale con balas vivas")
    until(g, lambda: e["boss_state"] == RING, aria=40)
    safe(g, 1, 40)
    check(len(bul(e, NOTE)) == 8, f"salen {len(bul(e, NOTE))}")


def test_ring(g, states):
    for aria in (0, 40, 115, 180, 229):
        e = attack(g, states, RING, aria=aria)
        x = gap_x(e)
        check(14 <= abs(x - aria) <= 64 and 0 <= x <= 229, f"hueco en {x} con Aria en {aria}")
        safe(g, 30, aria)
        ring = bul(e, NOTE)
        check(len(ring) == 8, f"salen {len(ring)}")
        check(all(118 <= n[2] + 8 <= 144 or 60 <= n[2] for n in ring) and max(n[1] for n in ring) - min(n[1] for n in ring) == 60, f"círculo {ring}")
        safe(g, 48, aria)
        check(max(n[2] for n in bul(e, NOTE)) + 12 <= 148, "el círculo le da a quien está de pie")
        xs = sorted(n[1] for n in bul(e, NOTE))
        step = [b - a for a, b in zip(xs, xs[1:])]
        check(all(abs(s - 18) <= 1 or abs(s - 36) <= 1 for s in step) and sum(s > 27 for s in step) == (var(e, "gap") not in (0, 8)),
              f"en su sitio: {xs}, hueco {var(e, 'gap')}")
        until(g, lambda: not bul(e), aria=aria)
        until(g, lambda: e["boss_state"] == REST, aria=aria)


def test_ring_gap(g, states):
    """En el hueco no le da; fuera, sí."""
    for aria in (20, 110, 210):
        e = attack(g, states, RING, aria=aria)
        x = gap_x(e)
        for dx in (-7, 0, 7):
            now = e.save()
            stand(e, max(x + dx, 0))
            e["invuln"] = 0
            check(not damage(g, 125), f"en el hueco ({x + dx}) le da")
            e.load(now)
        hit = 0
        for other in (x - 18, x + 18):
            if 0 <= other <= 229:
                now = e.save()
                stand(e, other)
                e["invuln"] = 0
                hit += damage(g, 125) == 4
                e.load(now)
        check(hit, "al lado del hueco no le da")
    e = attack(g, states, RING, aria=110)
    safe(g, 20, 110)
    check(drawn(g, "boss14.ms_spark") or (safe(g, 4, 110), drawn(g, "boss14.ms_spark"))[1], "el hueco no brilla")
    photo(g, "boss14_anillo", 16)
    safe(g, 66, 110)
    photo(g, "boss14_caen", 0)


def test_five(g, states):
    """Dos anillos, el segundo hueco al lado del primero; del uno al otro se llega."""
    for aria in (10, 110, 220):
        e = attack(g, states, FIVE, aria=aria, rage=1)
        a, b = var(e, "gap"), var(e, "gap2")
        check(abs(a - b) == 1, f"huecos {a} y {b}")
        xa, xb = max(gap_x(e, a), 0), max(gap_x(e, b), 0)
        e["invuln"] = 0
        lost = 0
        for k in range(250):
            to = xa if k < 118 else xb
            x = x_of(e, "px")
            before = e["hp"]
            g.run(1, *(["LEFT"] if x > to + 1 else ["RIGHT"] if x < to - 1 else []))
            lost += before - e["hp"]
        check(not lost and e["boss_state"] != FIVE, f"de {xa} a {xb} desde {aria} pierde {lost}")
    e = attack(g, states, FIVE, aria=110, rage=1)
    safe(g, 130, 110)
    check(len(bul(e, NOTE)) == 8 and var(e, "gap_now") == var(e, "gap2"), "no sale el segundo")
    photo(g, "boss14_cinco", 10)


def test_strings(g, states):
    for aria in (0, 40, 120, 222):
        start(g, states, aria=aria)
        clean = arena_map(g)
        e = attack(g, states, STRINGS, aria=aria)
        cols = [var(e, "scol", i) for i in range(3)]
        under = (aria + 5) // 16
        check(cols == [under % 5, under % 5 + 5, under % 5 + 10] and under in cols, f"cuerdas {cols} con Aria en {under}")
        seen = set()
        for _ in range(33):
            safe(g, 1, aria)
            seen.add(tuple(column(g, cols[0])))
        check(len(seen) >= 2 and column(g, (cols[0] + 1) % 15) == [clean[((cols[0] + 1) % 15) * 13 + r] for r in range(2, 11)], "no vibran")
        e["invuln"] = 0
        check(not damage(g, 1), "vibrando ya hacen daño")
        safe(g, 6, aria)
        check(all(len(set(column(g, c))) == 1 for c in cols), "no se tensan")
        now = e.save()
        stand(e, aria)
        e["invuln"] = 0
        check(damage(g, 20) == 4, f"quieta en {aria} no le da")
        e.load(now)
        free = (cols[0] + 2) * 16 + 3 if cols[0] + 2 < 15 else 3
        stand(e, free)
        e["invuln"] = 0
        check(not damage(g, 20), f"entre cuerdas ({free}) le da")
        until(g, lambda: e["boss_state"] == REST, aria=free)
        check(arena_map(g) == clean, "quedan bloques cambiados")
    e = attack(g, states, STRINGS, aria=40)
    safe(g, 20, 40)
    photo(g, "boss14_vibran", 0)
    safe(g, 21, 40)
    photo(g, "boss14_tensas", 0)


def test_strings_edge(g, states):
    """El daño empieza a 8 px del centro de la cuerda, ni uno más."""
    e = attack(g, states, STRINGS, aria=40)
    c = var(e, "scol")
    safe(g, 44, 120)
    for x, hit in ((c * 16 + 3 - 9, False), (c * 16 + 3 - 8, True), (c * 16 + 3 + 8, True), (c * 16 + 3 + 9, False)):
        if x >= 0:
            now = e.save()
            stand(e, x)
            e["invuln"] = 0
            check(bool(damage(g, 2)) == hit, f"en {x} (cuerda {c})")
            e.load(now)


def test_strings_move(g, states):
    """Furiosas, se corren 32 px mientras están tensas y antes se ve adónde."""
    for aria, way in ((8, 1), (72, -1)):
        start(g, states, aria=aria, rage=1)
        clean = arena_map(g)
        e = attack(g, states, STRINGS, aria=aria, rage=1)
        cols = [var(e, "scol", i) for i in range(3)]
        safe(g, 8, aria)
        check(drawn(g, "boss14.ms_spark") or (safe(g, 4, aria), drawn(g, "boss14.ms_spark"))[1], "no se ve adónde van")
        if aria == 72:
            photo(g, "boss14_destino", 0)
        until(g, lambda: var(e, "t") >= 56, aria=aria)
        check([var(e, "scol", i) for i in range(3)] == [c + 2 * way for c in cols], f"de {cols} a {[var(e, 'scol', i) for i in range(3)]}")
        until(g, lambda: e["boss_state"] == REST, aria=aria)
        check(arena_map(g) == clean, "quedan bloques cambiados")


def test_pulse(g, states):
    for aria in (8, 118, 220):
        e = attack(g, states, PULSE, aria=aria)
        safe(g, 28, aria)
        check(not bul(e) and drawn(g, "boss14.ms_shrunk"), "no se encoge")
        if aria == 8:
            photo(g, "boss14_encogido", 0)
        until(g, lambda: bul(e, WAVE), aria=aria)
        waves = sorted(bul(e, WAVE))
        check(len(waves) == 2 and all(w[2] == 162 for w in waves), f"ondas {waves}")
        check(all(w[1] + 8 < aria or w[1] > aria + 10 for w in waves), f"nace dentro de Aria: {waves} con {aria}")
        check((waves[1][1] - waves[0][1] > 100) == (aria == 118), f"ondas {waves} con {aria}")
        now = e.save()
        e["invuln"] = 0
        check(damage(g, 70) == 4, "quieta no le da")
        e.load(now)
        e["invuln"] = 0
        check(hops(g) >= 4, f"no hay margen para saltar en {aria}")
        if aria == 8:
            photo(g, "boss14_ondas", 14)


def test_white(g, states):
    """A media vida, en las tres dificultades: Aria canta con las cinco voces y llegan las Cinco voces."""
    for dif, hp, at in ((NORMAL, 48, 24), (EASY, 36, 18), (HARD, 48, 36)):
        e = start(g, states, dif=dif, aria=60)
        check(e["boss_hp"] == hp and not e["white"], f"vida {e['boss_hp']}")
        e["boss_hp"] = at + 1
        for n in range(300):
            e["invuln"], e["boss_timer"] = 60, 200
            e["px", 2], e["facing"] = CAM + 60, 0
            g.run(1, *((["B"] if n % 40 < 30 else []) + (["A"] if 12 <= n % 40 < 36 else [])))
            if e["boss_rage"]:
                break
        check(e["boss_rage"] == 1 and e["boss_hp"] <= at, f"dificultad {dif}: no se enfurece")
        until(g, lambda: e["boss_state"] == FIVE, aria=60)
        check(e["white"] == 1 and e[e.symbols["pal_buf"] + 18] == 0x30, "Aria no está blanca")
    safe(g, 30, 60)
    photo(g, "boss14_blanca", 0)
    arena(g, states, 14)
    for _ in range(2500):
        g.e["invuln"] = 60
        g.run(1)
        check(g.e["boss_state"] != FIVE and not g.e["white"], "en calma sale lo de la furia")


def test_interrupted(g, states):
    """Al cambiar de fase o caer con las cuerdas puestas, el mapa vuelve a su sitio."""
    for state in (128, 129):
        start(g, states)
        clean = arena_map(g)
        e = attack(g, states, STRINGS, aria=40)
        safe(g, 44, 120)
        check(arena_map(g) != clean, "no hay cuerdas")
        e["boss_state"], e["boss_timer"] = state, 60 if state == 128 else 180
        safe(g, 10, 120)
        check(arena_map(g) == clean, f"estado {state}: quedan cuerdas")
        check(e["boss_y", 2] == 88, "se mueve")


def spark_xs(g, top=0, bottom=239):
    tile = g.rom("boss14.ms_spark", 4)[3]
    return [g.e.ram[i + 3] for i in range(0x200, 0x300, 4) if top <= g.e.ram[i] < bottom and g.e.ram[i + 1] == tile]


def test_drawing(g, states):
    """Cada latido se hincha 8 cuadros, y el segundo hueco brilla antes de que salga su anillo."""
    e = start(g, states)
    for beat, name in ((0, "throb"), (20, "heart")):
        poke(e, "beat_t", beat)
        safe(g, 3, 40)
        check(drawn(g, f"boss14.ms_{name}") and not drawn(g, f"boss14.ms_{'heart' if beat == 0 else 'throb'}"), f"latido {beat}: no es {name}")
    e = attack(g, states, FIVE, aria=110, rage=1)
    safe(g, 98, 110)
    x = gap_x(e, var(e, "gap2"))
    seen = []
    for _ in range(8):
        safe(g, 1, 110)
        seen += spark_xs(g)
    check(seen and all(abs(s - (x + 1)) <= 2 for s in seen), f"el segundo hueco en {x}: brilla en {seen}")


def test_lengths(g, states):
    """Lo que dura cada ataque."""
    for kind, frames in ((RING, 124), (STRINGS, 60), (PULSE, 100)):
        e = attack(g, states, kind, aria=40)
        n = until(g, lambda: e["boss_state"] == REST, aria=40) + 2
        check(abs(n - frames) <= 1, f"el ataque {kind} dura {n}")


# ------------------------------------------------------------------ tercera fase

SPOTS = [16, 64, 112, 160, 208]
BEATS = {CRIMSON: 0, 1: 2, 2: 3, 3: 4, 4: 5, 5: 1}      # voz -> elemento al que vence
STONE = [0x07, 0x17, 0x27]
NAMES = ("heart", "throb", "shrunk", "cracked")


def pal(e, at, n=3):
    return [e[e.symbols["pal_buf"] + at + i] for i in range(n)]


def shoot(g, n):
    g.e["facing"] = 0
    g.run(1, *((["B"] if n % 16 < 6 else []) + (["A"] if 4 <= n % 48 < 30 else [])))


def third(g, states, dif=NORMAL, aria=60):
    """Vacía la barra de un disparo: acaba de empezar el cambio de fase."""
    e = start(g, states, dif=dif, aria=aria)
    e["boss_hp"], e["white"], e["voice"], e["hp"] = 1, 1, FIRE, 5
    for n in range(300):
        e["invuln"], e["boss_timer"] = 60, 200
        e["px", 2] = CAM + aria
        shoot(g, n)
        if e["boss_state"] >= 128:
            safe(g, 1, aria)            # el banco lo ve al cuadro siguiente
            return e
    raise AssertionError("no se vacía la barra")


def cycle(g, states, state, dif=NORMAL, aria=40):
    e = third(g, states, dif=dif, aria=aria)
    until(g, lambda: e["boss_state"] == state, 900, aria=aria)
    return e


def aim(g):
    """Aria a la izquierda del corazón que se ve (o a su derecha, mirándolo), sin ataques que estorben."""
    e = g.e
    x = e["boss_x", 2] - CAM
    side = x - 56 if x >= 64 else x + 72
    poke(e, "attacked", 1)
    poke(e, "atk", 0)
    return side, 0 if x >= 64 else 1


def volley(g, frames, keep=True):
    """Salta y dispara al corazón esos cuadros; con keep, sin que se le acabe el rato. Devuelve lo que le quita."""
    e = g.e
    before = e["boss_hp"]
    for n in range(frames):
        side, facing = aim(g)
        if keep:
            e["boss_timer"] = 150
        e["invuln"], e["px", 2], e["facing"] = 60, CAM + side, facing
        g.run(1, *((["B"] if n % 16 < 6 else []) + (["A"] if 4 <= n % 48 < 30 else [])))
        if e["boss_state"] != B_SHOWN:
            break
    return before - e["boss_hp"]


B_FADE, B_GONE, B_WARN, B_SHOWN = 7, 8, 9, 10
B_RAGE, B_DYING = 128, 129


def test_phase_change(g, states):
    """Con la barra vacía no cae: se raja, se apaga sin hacer daño, se van white y el corazón, y la barra se llena."""
    for dif, hp in ((NORMAL, 48), (EASY, 36), (HARD, 48)):
        e = third(g, states, dif=dif)
        check((e["boss_state"], e["boss_hp"], e["boss_part"], e["white"], e["boss_rage"], e["boss_more"]) == (B_RAGE, hp, 1, 0, 2, 0),
              f"dif {dif}: estado {e['boss_state']}, vida {e['boss_hp']}, {e['boss_part']}, {e['white']}, {e['boss_rage']}")
        check(e[e.symbols["pal_buf"] + 18] != 0x30, "Aria sigue blanca")
        check(e["hp"] == e["max_hp"], f"vida de Aria {e['hp']}")
    e = third(g, states)
    g.run(3)
    photo(g, "heart_rajado", 0)
    check(drawn(g, "boss14.ms_cracked"), "no se raja")
    n = 3
    seen = set()
    while e["boss_state"] == B_RAGE:
        stand(e, 118)
        e["py", 2] = 100                  # dentro del corazón
        e["invuln"] = 0
        g.run(1)
        n += 1
        seen.add(tuple(pal(e, 25)))
    check(e["hp"] == e["max_hp"], "hace daño mientras cambia")
    check(55 <= n <= 62 and (0x0F, 0x00, 0x10) in seen, f"dura {n}, sp2 {seen}")
    until(g, lambda: e["boss_state"] == B_FADE, 90, aria=60)
    check(pal(e, 25) == [0x0F, 0x06, 0x16], f"no vuelve a encenderse: {pal(e, 25)}")


def test_invisible(g, states):
    """Se desvanece 24 cuadros parpadeando y no está 150: ni sprites ni cajas."""
    e = cycle(g, states, B_FADE)
    shown = []
    n = 0
    while e["boss_state"] == B_FADE:
        safe(g, 1, 40)
        shown.append(drawn(g, "boss14.ms_heart") or drawn(g, "boss14.ms_throb"))
        n += 1
    check(n == 24 and any(shown) and not all(shown), f"se desvanece en {n}: {shown}")
    gone = lasts(g, B_GONE)
    check(gone == 102, f"invisible {gone}")
    check(lasts(g, B_WARN) == 48, "el aviso no dura 48")
    for voice in BEATS:
        e = cycle(g, states, B_GONE)
        e["voice"] = voice
        life = e["boss_hp"]
        for elem in range(1, 6):
            e["boss_elem"], e["boss_timer"] = elem, 100
            for k in range(50):
                e["invuln"], e["facing"], e["px", 2] = 60, 0, CAM + 60
                shoot(g, k)
                check(not any(drawn(g, f"boss14.ms_{m}") for m in NAMES), "se ve")
        check(e["boss_hp"] == life, f"voz {voice}: se le da sin estar")
    e = cycle(g, states, B_GONE)
    poke(e, "attacked", 1)
    e["hp"] = e["max_hp"]
    for x in (16, 60, 112, 160, 200):
        stand(e, x)
        e["invuln"], e["boss_timer"] = 0, 100
        g.run(3)
    check(e["hp"] == e["max_hp"], "toca sin estar")


def test_gone_attacks(g, states):
    """Invisible ataca una vez, cuerdas y latido por turnos, y el latido sale de los muros."""
    e = third(g, states)
    seen = []
    for _ in range(4):
        until(g, lambda: e["boss_state"] == B_GONE, 900, aria=40)
        attacks, xs, warned = [], [], False
        while e["boss_state"] in (B_GONE, B_WARN):
            a = var(e, "atk")
            if a and a != RING and (not attacks or attacks[-1] != a):
                attacks.append(a)
            warned |= a == PULSE and var(e, "t") < 24 and any(x < 40 for x in spark_xs(g))
            xs += [x for k, x, y in bul(e, WAVE) if var(e, "t") <= 31]
            safe(g, 1, 40)                # fuera del centro: aun así, desde los muros
        check(len(attacks) == 1, f"ataques invisibles: {attacks}")
        seen += attacks
        if attacks[0] == PULSE:
            check(warned and xs and all(x < 40 or x > 190 for x in xs), f"latido sin aviso o no desde los muros: {warned}, {xs}")
            photo(g, "heart_invisible", 0)
    check(set(seen) == {STRINGS, PULSE} and all(a != b for a, b in zip(seen, seen[1:])), f"no varía: {seen}")


def test_warning(g, states):
    """Destellos de su color donde va a salir, a más de 48 px, nunca el sitio ni el color de antes."""
    e = third(g, states)
    elem, spot, got = e["boss_elem"], None, set()
    for turn in range(14):
        aria = (24, 72, 120, 168, 216)[turn % 5] + turn % 3
        until(g, lambda: e["boss_state"] == B_WARN, 900, aria=aria)
        x = SPOTS[var(e, "spot")]
        check(abs(x + 16 - (aria + 5)) > 48, f"sale en {x} con Aria en {aria}")
        check(x != spot and e["boss_elem"] != elem and 1 <= e["boss_elem"] <= 5, f"repite: {x} {e['boss_elem']}")
        elem, spot = e["boss_elem"], x
        got.add((x, elem))
        check(pal(e, 29) == VOICE[elem - 1], f"color {pal(e, 29)} para {elem}")
        sparks = []
        for _ in range(8):
            safe(g, 1, aria)
            sparks += spark_xs(g, bottom=140)     # los del suelo son de los ataques
        check(sparks and all(x <= s <= x + 26 for s in sparks), f"destellos en {sparks}, no en {x}")
        if turn < 2:
            photo(g, f"heart_aviso{turn}", 2)
        until(g, lambda: e["boss_state"] == B_SHOWN, aria=aria)
        check(e["boss_x", 2] == CAM + x, f"aparece en {e['boss_x', 2] - CAM}, no en {x}")
        safe(g, 2, aria)
        if turn < 5:
            photo(g, f"heart_aparece{turn}", 2)
        e["boss_timer"] = 1
    check(len({x for x, _ in got}) == 5 and len({v for _, v in got}) == 5, f"sitios y colores: {sorted(got)}")


def test_shown(g, states):
    """Está 180 cuadros (EASY 200, HARD 120) y a mitad ataca: anillo si estando invisible echó cuerdas, cuerdas si latió."""
    for dif, frames in ((NORMAL, 180), (EASY, 200), (HARD, 120)):
        e = third(g, states, dif=dif)
        mids = []
        for turn in range(2):
            gone = []
            until(g, lambda: e["boss_state"] == B_GONE, 900, aria=40)
            while e["boss_state"] != B_SHOWN:
                safe(g, 1, 40)
                gone += [var(e, "atk")] if var(e, "atk") in (STRINGS, PULSE) else []
            n, mid = 1, None
            while e["boss_state"] == B_SHOWN:
                safe(g, 1, 40)
                n += 1
                if mid is None and var(e, "atk"):
                    mid = (var(e, "atk"), n)
            check(abs(n - frames) <= 2, f"dif {dif}: visible {n}")
            check(mid and abs(mid[1] - frames // 2) <= 3, f"dif {dif}: ataque a mitad {mid}")
            check(mid[0] == (RING if gone[-1] == STRINGS else STRINGS), f"dif {dif}: tras {gone[-1]} echa {mid[0]}")
            mids.append(mid[0])
            if mid[0] == RING:
                until(g, lambda: any(y > 130 for _, x, y in bul(e, NOTE)), 200, aria=40)     # caen aunque ya no esté
                until(g, lambda: var(e, "atk") != RING, 200, aria=40)
        check(set(mids) == {RING, STRINGS}, f"a mitad: {mids}")


def test_one_at_a_time(g, states):
    """Con balas en el aire no empieza el siguiente ataque."""
    for state in (B_GONE, B_SHOWN):
        e = cycle(g, states, state)
        poke(e, "atk", 0)
        poke(e, "attacked", 0)
        for _ in range(80):
            put_bullet(g, 7, 1, CAM + 200, 60)
            e["boss_timer"] = 40
            safe(g, 1, 40)
            check(not var(e, "atk"), f"estado {state}: ataca con balas en el aire")


def test_voices(g, states):
    """Las seis voces contra cada color: solo la que lo vence quita vida; las demás rebotan y lo dicen una vez."""
    e = cycle(g, states, B_SHOWN)
    base = e.save()
    for voice, wins in BEATS.items():
        for elem in range(1, 6):
            e.load(base)
            e["voice"], e["boss_elem"], e["energy"] = voice, elem, 0
            lost = volley(g, 70)
            check(bool(lost) == (elem == wins), f"voz {voice} contra {elem}: quita {lost}")
            check((var(e, "told") == 0) == (elem == wins), f"voz {voice} contra {elem}: aviso {var(e, 'told')}")
    e.load(base)
    e["voice"], e["boss_elem"], e["energy"], e["hint_t"] = CRIMSON, 1, 0, 0
    volley(g, 70)
    check(e["hint_n"] == 6 and e["hint_t"], "no avisa")
    photo(g, "heart_voz_mala", 0)
    e["hint_t"] = 0
    volley(g, 80)
    check(not e["hint_t"] and e["boss_hp"] == 48, "avisa dos veces")


def beat_it(g, e):
    """La voz que vence al color de ahora."""
    e["voice"] = next(v for v, w in BEATS.items() if w == e["boss_elem"])
    e["energy"] = 0


def test_cap(g, states):
    """Cada aparición aguanta 10 (en EASY, 8): cae a la quinta."""
    for dif, cap, times in ((NORMAL, 10, 5), (EASY, 8, 5), (HARD, 10, 5)):
        e = third(g, states, dif=dif)
        for k in range(times):
            until(g, lambda: e["boss_state"] == B_SHOWN, 900, aria=40)
            beat_it(g, e)
            life = e["boss_hp"]
            lost = volley(g, 320)
            if k < times - 1:
                check(lost == cap and e["boss_hp"] == life - cap, f"dif {dif}, aparición {k}: quita {lost}")
                if not k and dif == NORMAL:
                    blink = set()
                    for _ in range(8):
                        volley(g, 1)
                        blink.add(e["boss_flash"] & 2)
                    check(blink == {0, 2}, "no parpadea al llegar al tope")
                e["boss_timer"] = 1
                safe(g, 2, 40)
        check(e["boss_state"] == B_DYING, f"dif {dif}: tras {times} apariciones, estado {e['boss_state']}, vida {e['boss_hp']}")
        if dif == NORMAL:
            photo(g, "heart_cae", 40)
            check(not bul(e), "quedan balas")


def die(g):
    e = g.e
    e["hp"], e["invuln"] = 1, 0
    put_bullet(g, 7, 1, e["px", 2], e["py", 2] + 4)
    g.run(10)
    check(e["dead_timer"], "no muere")
    for _ in range(600):
        g.run(1)
        if e["state"] == GAMEOVER or e["state"] == PLAY and not e["dead_timer"] and e["hp"] == e["max_hp"]:
            return
    raise AssertionError("Aria no reapareció")


def back(g):
    travel(g, CAM + 200)
    travel(g, CAM + 40)
    until(g, lambda: g.e["boss_state"] == INTRO, 400, aria=40)


def second(g, states, dif=NORMAL):
    """La segunda fase ya empezada: un disparo la baja de la mitad y Aria se vuelve blanca."""
    e = start(g, states, dif=dif)
    e["boss_hp"] = e["boss_rage_at"]
    for n in range(300):
        e["invuln"] = 60
        shoot(g, n)
        if e["boss_rage"]:
            break
    check(e["boss_rage"] == 1, f"no llega a la segunda fase: {e['boss_rage']}")
    until(g, lambda: e["white"] == 1, 600, aria=40)
    return e


def test_die_second(g, states):
    """Morir en la segunda fase: en EASY y NORMAL se reanuda en ella; en HARD, desde la primera."""
    notes = []
    for dif in (EASY, NORMAL, HARD):
        e = second(g, states, dif)
        life, tempo = e["boss_rage_at"] - 1, e["mus_tempo"]
        die(g)
        back(g)
        until(g, lambda: e["boss_state"] == REST, 200, aria=40)
        got = (e["boss_hp"], e["boss_rage"], e["boss_more"], e["boss_part"])
        want = (48, 0, 1, 0) if dif == HARD else (life, 1, 1, 0)
        check(got == want, f"dificultad {dif}: {got}, y no {want}")
        check(dif == HARD or e["mus_tempo"] == tempo, f"tempo {e['mus_tempo']} (era {tempo})")
        notes.append(f"{got[0]}")
    return "vida al volver: " + ", ".join(notes)


def test_die(g, states):
    """Morir: delante del portal final, abierto, y en NORMAL el combate se reanuda en la fase alcanzada, con el mapa entero."""
    for kind in (0, STRINGS, PULSE, RING):               # 0: en la primera fase
        e = start(g, states)
        clean, tempo = arena_map(g), e["mus_tempo"]
        e["checkpoint"], e["sealed"], e[e.symbols["sealed"] + 1] = 3, 255, 1
        if kind:
            e = third(g, states)
            e["checkpoint"], e["sealed"], e[e.symbols["sealed"] + 1] = 3, 255, 1
            until(g, lambda: var(e, "atk") == kind, 1500, aria=40)
            safe(g, 40, 40)
        lives = e["lives"]
        die(g)
        phase = 2 if kind else 0
        check((e["boss_part"], e["boss_state"], e["at_door"], e["lives"]) == (phase, 0, 0, lives - 1), f"parte {e['boss_part']}, puerta {e['at_door']}")
        check((e["px", 2], e["py", 2]) == (e.symbols["FINAL_X"], e.symbols["FINAL_Y"]), f"reaparece en {e['px', 2]}, {e['py', 2]}")
        check((e["sealed"], e[e.symbols["sealed"] + 1]) == (255, 1), "se pierde lo sellado")
        g.run(60, "RIGHT")
        check(e["px", 2] > e.symbols["FINAL_X"] + 48, f"el portal final está cerrado (x {e['px', 2]})")
        back(g)
        check(arena_map(g) == clean and not bul(e), f"{kind}: quedan restos")
        back_in = (48, 2, 0, 1, 0) if kind else (48, 0, 1, 0, 0)
        if not kind:
            until(g, lambda: e["boss_state"] == REST, 200, aria=40)
        else:
            until(g, lambda: e["boss_state"] == B_GONE, 300, aria=40)
        got = (e["boss_hp"], e["boss_rage"], e["boss_more"], e["boss_weak"], e["white"])
        check(got == back_in and e["boss_part"] == bool(kind), f"{kind}: {got}, parte {e['boss_part']}")
        check(pal(e, 5) == STONE and e["mus_tempo"] == tempo - (2 if kind else 0), f"fondo {pal(e, 5)}, tempo {e['mus_tempo']} (era {tempo})")


def test_forget(g, states):
    """GAME OVER y continuar u otra partida: desde la primera fase."""
    for button in ("START", "SELECT"):
        e = third(g, states)
        e["lives"] = 1
        until(g, lambda: e["boss_state"] == B_GONE, aria=40)
        die(g)
        check(e["state"] == GAMEOVER, f"estado {e['state']}")
        g.run(120)
        if button == "START":
            e.press("START", 10)
        else:
            e.press("SELECT", 120)
            e.press("A", 45)
        wait_play(g)
        check(not e["boss_part"] and not e["at_door"], f"{button}: se acuerda")
        check((e["px", 2] == e.symbols["FINAL_X"]) == (button == "START"), f"{button}: sale en {e['px', 2]}")
        back(g)
        until(g, lambda: e["boss_state"] == REST, aria=40)
        check((e["boss_hp"], e["boss_rage"], e["boss_weak"], e["boss_more"]) == (48, 0, 0, 1), f"{button}: {e['boss_hp']}")


def test_menu(g, states):
    """El menú de Start en cada estado: no corre ningún reloj, y la paleta y el corazón vuelven igual."""
    e = third(g, states)
    first = True
    for state, atk in ((B_RAGE, 0), (B_FADE, 0), (B_GONE, STRINGS), (B_WARN, 0), (B_SHOWN, 0), (B_GONE, PULSE), (B_SHOWN, RING)):
        until(g, lambda: e["boss_state"] == state and (not atk or var(e, "atk") == atk), 2000, aria=40)
        safe(g, 3, 40)
        clock = lambda: (e["boss_state"], e["boss_timer"], var(e, "atk"), var(e, "t"), e["boss_x", 2], arena_map(g))  # noqa: E731
        colors = lambda: (pal(e, 5), pal(e, 25), pal(e, 29))  # noqa: E731
        e.press("START", 40)
        was, look = clock(), colors()
        if state == B_SHOWN and first:
            first = False
            photo(g, "heart_menu", 0)
        e.press("DOWN", 8)
        e.press("DOWN", 30)
        check(clock() == was, f"estado {state}: con el menú abierto corre")
        e.press("START", 12)
        e["invuln"] = 60
        check(colors() == look and look[0] == STONE, f"estado {state}: paleta {colors()}, era {look}")
        check(e["boss_state"] in (state, state + 1, B_FADE) or state >= B_RAGE, f"estado {state} -> {e['boss_state']}")
    until(g, lambda: e["boss_state"] == B_SHOWN, aria=40)
    safe(g, 2, 40)
    photo(g, "heart_tras_menu", 4)
