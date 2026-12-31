"""Echo: se mueve como Aria, canta la voz que vence a la suya y, en la segunda fase, gasta su especial."""
from bosses import *  # noqa: F401,F403

IDLE, AIM, SHOT, CROUCH, SLIDE, CHARGE, REST, DWARN, DASH, IWARN, WWARN, WHIRL, TWARN, BOLT, VWARN, PREHOP, HOP = range(2, 19)
SHOT_B, BIG, SHARD, WIND_B, BOLT_B, SURF = range(6)             # las balas, desde EB_OWN
EB_OWN = 3
SPECIALS = {CRIMSON: CHARGE, FIRE: DWARN, ICE: IWARN, WIND: WWARN, THUNDER: TWARN, WATER: VWARN}
CALM = [AIM, CROUCH, CHARGE, AIM, CROUCH, AIM, CHARGE, CROUCH]
FURY = ["S", AIM, CROUCH, "S", CHARGE, AIM, "S", CROUCH]
WARNING = {AIM: 24, CROUCH: 24, CHARGE: 45, DWARN: 30, IWARN: 30, WWARN: 30, TWARN: 30, VWARN: 30}
COUNTER = {CRIMSON: 0, FIRE: WATER, ICE: FIRE, WIND: ICE, THUNDER: WIND, WATER: THUNDER}
HIS = {0: (0x16, 0x30), FIRE: (0x16, 0x27), ICE: (0x11, 0x31), WIND: (0x1A, 0x2A), THUNDER: (0x18, 0x28), WATER: (0x02, 0x12)}
SLID = [0, 20, 32, 28, 2, 20, 28, 28]
DASHING = [0, 24, 32, 24, 2, 24, 28, 24]
DUCKED = [4, 16, 24, 32, 5, 18, 22, 30]
# de dónde está Aria y de dónde él
PLACES = ((40, 150), (120, 220), (200, 80))


def var(g, name, n=None, offset=0):
    at = g.e.symbols["boss9." + name] + offset
    if n is None:
        return g.e[at]
    g.e[at] = n


def clock(g, t):
    """Pone los cuadros que lleva sin cantar."""
    var(g, "sing_t", t & 255)
    var(g, "sing_t", t >> 8, 1)


def stand(e, x, y=148):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, y, 0, 0


def attack(g, states, state, elem=0, aria=40, boss=150, voice=CRIMSON):
    """Ese ataque, con su aviso recién empezado."""
    arena(g, states, 9, voice=voice)
    e = g.e
    stand(e, aria)
    e["boss_x", 2] = CAM + boss
    e["boss_state"], e["boss_timer"] = IDLE, 250
    g.run(3)
    special = state not in CALM
    e["boss_rage"], e["boss_elem"] = int(special), elem
    e["boss_attack"], e["boss_state"], e["boss_timer"] = (FURY.index("S") if special else CALM.index(state)), IDLE, 1
    clock(g, 0)
    e["hp"], e["invuln"] = e["max_hp"], 0
    stand(e, aria)
    e["boss_x", 2] = CAM + boss
    g.run(1)
    check(e["boss_state"] == state, f"sale el estado {e['boss_state']}, no {state}")
    return e


def hurts(g, frames=200, press=lambda k: (), stop=False):
    """Lo que pierde Aria con ese ataque solo: acabado, no empieza otro."""
    e, total = g.e, 0
    for k in range(frames):
        before = e["hp"]
        if e["boss_state"] == IDLE:
            e["boss_timer"] = 200
        g.run(1, *press(k))
        total += before - e["hp"]
        if total and stop:
            break
    return total


def margin(g, press, frames=160, starts=range(130), enough=8):
    """En cuántos cuadros seguidos se puede empezar a hacer press(k) y salir ilesa; con 8 ya basta."""
    e, best, run = g.e, 0, 0
    now = e.save()
    for at in starts:
        e.load(now)
        free = not hurts(g, frames, lambda k: press(k - at) if k >= at else (), stop=True)
        run = run + 1 if free else 0
        best = max(best, run)
        if best >= enough:
            break
    e.load(now)
    return best


def jump(k):
    return ("A",) if k < 30 else ()


def bul(e, kind=None):
    """Las balas en vuelo: (tipo, x en la arena, y)."""
    s = e.symbols
    out = []
    for i in range(EBULLETS):
        t = e[s["e_type"] + i]
        if t and (kind is None or t - EB_OWN == kind):
            out.append((t - EB_OWN, e[s["e_x"] + i] + 256 * e[s["e_xh"] + i] - CAM, e[s["e_y"] + i]))
    return out


def posed(g, name):
    """Esa postura entera está en pantalla, donde está él (o 1 px a la derecha, si tiembla) y vuelta hacia donde mira."""
    e, data = g.e, g.rom("boss9.ms_boss_" + name, 130)
    width, parts = data[0], []
    for i in range(1, 129, 4):
        if data[i] == 0x80:
            break
        parts.append(data[i:i + 4])
    on = {(e.ram[i + 3], e.ram[i], e.ram[i + 1], e.ram[i + 2] & 0x40) for i in range(0x200, 0x300, 4)}
    left = e["boss_dir"]
    x, y = e["boss_x", 2] - e["cam_x", 2], e["boss_y", 2] + 31
    return any({((x + sway + (dx if left else width - 8 - dx)) & 255, y + dy, tile, (attr ^ (0 if left else 0x40)) & 0x40)
                for dx, dy, tile, attr in parts} <= on for sway in ((0, 1, -e["shake"]) if not e["shake"] else range(-4, 5)))


def colors(g):
    pal = g.e.symbols["pal_buf"]
    return g.e[pal + 30], g.e[pal + 31]


def test_intro(g, states):
    arena(g, states, 9)
    e = g.e
    check(e["boss_elem"] == 0 and e["boss_hp"] == 80 and not e["boss_rage"], f"elemento {e['boss_elem']}, vida {e['boss_hp']}")
    check(e["boss_y", 2] == 128 and x_of(e) == 192, f"queda en x={x_of(e)}, y={e['boss_y', 2]}")
    check(boxes(e) == STANDING and e["boss_touch"] == 4, f"cajas {boxes(e)}, toque {e['boss_touch']}")
    g.run(2)
    pal = e.symbols["pal_buf"]
    got = [e[pal + i] for i in (0, 25, 26, 27, 29, 30, 31)]
    check(got == [0x0C, 0x0F, 0x16, 0x37, 0x0F, 0x16, 0x30], f"paleta {[hex(c) for c in got]}")
    stand(e, 80)
    e["boss_x", 2], e["boss_state"], e["boss_timer"] = CAM + 180, IDLE, 100
    g.run(2)
    check(posed(g, "idle"), "no se ve de pie")
    stand(e, 40)
    photo(g, "boss9_intro", 2)


def test_order(g, states):
    """Los turnos de las dos fases, dando la vuelta, con 60 de reposo en calma (en NORMAL); furioso, 48 y luego el siguiente encadenado."""
    for rage, turns in ((0, CALM), (1, FURY)):
        for elem in (FIRE,) if rage else (0,):
            arena(g, states, 9)
            e = g.e
            e["boss_rage"], e["boss_elem"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, elem, 0, IDLE, 1
            seen, rests, timers = [], [], []
            for _ in range(5000):
                e["invuln"] = 60
                clock(g, 0)
                stand(e, 20)
                before = e["boss_state"]
                g.run(1)
                now = e["boss_state"]
                if before == IDLE and now not in (IDLE, PREHOP):
                    seen.append(now)
                    timers.append(e["boss_timer"])
                if before in (SHOT, REST) and now == IDLE:
                    rests.append(e["boss_timer"])
                if len(seen) > 8:
                    break
            want = [SPECIALS[elem] if t == "S" else t for t in turns + turns[:1]]
            check(seen == want, f"furia {rage}: salen {seen}")
            check(timers == [WARNING[s] for s in seen] and min(timers) >= 24, f"furia {rage}: avisos de {timers}")
            check(set(rests) == ({48, 2} if rage else {60}), f"furia {rage}: reposos de {sorted(set(rests))}")


def test_hard_rest(g, states):
    """En HARD, donde cada golpe quita más, respira 8 más que la base; EASY y NORMAL, 24 más."""
    for dif, want in ((NORMAL, 60), (HARD, 44)):
        arena(g, states, 9, dif=dif)
        e = g.e
        stand(e, 20)
        e["boss_x", 2], e["boss_state"], e["boss_timer"] = CAM + 120, REST, 1
        g.run(1)
        check(e["boss_state"] == IDLE and want - 2 <= e["boss_timer"] <= want, f"dif {dif}: reposo {e['boss_timer']}")


def test_specials(g, states):
    """Furioso, el especial es el de la voz que canta; sin voz, dos cargados seguidos."""
    for elem, state in SPECIALS.items():
        arena(g, states, 9)
        e = g.e
        stand(e, 40)
        e["boss_rage"], e["boss_elem"], e["boss_attack"], e["boss_state"], e["boss_timer"] = 1, elem, 0, IDLE, 1
        e["boss_x", 2] = CAM + 150
        clock(g, 0)
        g.run(1)
        check(e["boss_state"] == state, f"{VOICES[elem]}: sale {e['boss_state']}")
    attack(g, states, CHARGE)
    e = g.e
    shots = []
    for _ in range(100):
        e["invuln"] = 60
        g.run(1)
        shots.append(len(bul(e, BIG)))
    check(sum(b > a for a, b in zip(shots, shots[1:])) == 1, "en calma salen dos cargados")
    attack(g, states, CHARGE)
    g.e["boss_rage"], g.e["boss_attack"], g.e["boss_state"], g.e["boss_timer"] = 1, 0, IDLE, 1
    g.run(1)
    shots = [0]
    for _ in range(100):
        e["invuln"] = 60
        if e["boss_state"] == IDLE:
            break
        g.run(1)
        shots.append(len(bul(e, BIG)))
    check(sum(b > a for a, b in zip(shots, shots[1:])) == 2, "sin voz y furioso no salen dos")


def test_moves(g, states):
    """Su reposo es moverse: se acerca, se aleja, salta a los lados y acaba guardando de 80 a 120 px."""
    for aria, boss in ((20, 220), (220, 20), (120, 150), (130, 100)):
        arena(g, states, 9)
        e = g.e
        stand(e, aria)
        e["boss_x", 2], e["boss_state"] = CAM + boss, IDLE
        looks, gaps, hopped, xs = set(), [], False, []
        for k in range(500):
            e["invuln"] = 60
            e["boss_timer"] = 100
            clock(g, 0)
            stand(e, aria)
            g.run(1)
            xs.append(x_of(e))
            hopped |= e["boss_y", 2] < 120
            if not k % 3:
                looks |= {n for n in ("idle", "run0", "run1", "jump") if posed(g, n)}
            if k > 300:
                gaps.append(abs(x_of(e) + 16 - aria - 5))
        check(70 <= min(gaps) and max(gaps) <= 130, f"Aria en {aria}: guarda de {min(gaps)} a {max(gaps)}")
        check(hopped, f"Aria en {aria}: no salta")
        check("jump" in looks and "idle" in looks, f"Aria en {aria}: posturas {looks}")
        check(len(set(xs[300:])) > 8, f"Aria en {aria}: se queda parado")
        if abs(boss + 16 - aria - 5) > 125 or abs(boss + 16 - aria - 5) < 75:
            check({"run0", "run1"} <= looks, f"Aria en {aria}: no corre: {looks}")


def test_cornered(g, states):
    """Contra la pared y con Aria encima, se agacha 24 cuadros y la salta sin tocarla."""
    for aria, boss in ((200, 224), (30, 0)):
        arena(g, states, 9)
        e = g.e
        stand(e, aria)
        e["boss_x", 2], e["boss_state"], e["boss_timer"] = CAM + boss, IDLE, 250
        e["hp"], e["invuln"] = e["max_hp"], 0
        clock(g, 0)
        g.run(1)
        check(e["boss_state"] == PREHOP and e["boss_timer"] == 24, f"estado {e['boss_state']}, {e['boss_timer']}")
        for _ in range(120):
            g.run(1)
            if e["boss_state"] == IDLE:
                break
        check(e["boss_state"] == IDLE and e["hp"] == e["max_hp"], f"estado {e['boss_state']}, pierde {e['max_hp'] - e['hp']}")
        over = (x_of(e) + 16 < aria) != (boss + 16 < aria)
        check(over and abs(x_of(e) + 16 - aria - 5) >= 60, f"de {boss} cae en {x_of(e)}, con Aria en {aria}")


def test_dodge(g, states):
    """Como Aria, salta los disparos que le vienen a menos de 72 px; no los que se van ni los de más lejos."""
    for side, far, heading, jumps in ((-1, 71, 0, True), (-1, 72, 0, False), (-1, 40, 1, False),
                                      (1, 71, 1, True), (1, 72, 1, False), (1, 40, 0, False)):
        arena(g, states, 9)
        e = g.e
        stand(e, 20)
        e["boss_x", 2], e["boss_state"], e["boss_timer"] = CAM + 120, IDLE, 200
        g.run(3)
        e["boss_x", 2], e["boss_timer"], e["invuln"] = CAM + 120, 200, 90
        y = e["boss_y", 2]
        stand(e, 20)
        var(g, "hop_t", 0)
        put_shot(e, 0, 1, CAM + 136 + side * far, 150)
        e["s_dir"] = heading
        g.run(1)
        up, top = e["boss_vy", 2], y
        check((up >= 0x8000) == jumps, f"disparo a {side * far} hacia {heading}: velocidad {up:#x}")
        if not jumps:
            continue
        for _ in range(40):
            e["invuln"] = 90
            stand(e, 20)
            g.run(1)
            top = min(top, e["boss_y", 2])
        check(y - top >= 40, f"solo sube {y - top} px")


def test_dodge_late(g, states):
    """También salta en el respiro de después de un ataque y recién disparado."""
    for state in (REST, SHOT):
        arena(g, states, 9)
        e = g.e
        stand(e, 20)
        e["boss_x", 2], e["boss_state"], e["boss_timer"] = CAM + 120, IDLE, 200
        g.run(3)
        e["boss_x", 2], e["boss_state"], e["boss_timer"], e["invuln"] = CAM + 120, state, 16, 90
        put_shot(e, 0, 1, CAM + 96, 150)
        e["s_dir"] = 0
        g.run(1)
        check(e["boss_state"] == IDLE and e["boss_vy", 2] >= 0x8000, f"en {state} no salta: estado {e['boss_state']}")


def test_far(g, states):
    """A quien se queda lejos le ataca antes: la cuenta va el doble de deprisa."""
    for aria, ticks in ((20, 20), (100, 10)):
        arena(g, states, 9)
        e = g.e
        stand(e, aria)
        e["boss_x", 2], e["boss_state"], e["boss_timer"] = CAM + 200, IDLE, 200
        g.run(3)
        e["boss_x", 2], e["boss_timer"] = CAM + (200 if aria == 20 else 190), 100
        var(g, "hop_t", 0)
        stand(e, aria)
        g.run(10)
        check(100 - e["boss_timer"] == ticks, f"Aria en {aria}: descuenta {100 - e['boss_timer']}")


def test_wall_hop(g, states):
    """Pegada a una pared, el saltito que la echaría contra ella va hacia el otro lado."""
    for boss, aria, sign in ((208, 129, -1), (0, 101, 1)):
        arena(g, states, 9)
        e = g.e
        stand(e, aria)
        e["boss_x", 2], e["boss_state"], e["boss_timer"] = CAM + boss, IDLE, 200
        var(g, "hop_t", 39)
        clock(g, 0)
        for _ in range(12):
            stand(e, aria)
            e["invuln"] = 90
            g.run(1)
        check((x_of(e) - boss) * sign >= 5, f"desde {boss}: queda en {x_of(e)}")


def test_sing(g, states):
    """Cada 300 cuadros canta la voz que vence a la de Aria, avisando 40 con su color y una nota."""
    for voice, elem in COUNTER.items():
        arena(g, states, 9, voice=voice)
        e = g.e
        stand(e, 30)
        first = 0 if elem else FIRE
        e["boss_elem"] = first
        clock(g, 250)
        seen = []
        for n in range(251, 302):
            e["invuln"], e["boss_state"], e["boss_timer"] = 60, IDLE, 200
            stand(e, 30)
            g.run(1)
            seen.append((n, e["boss_elem"], colors(g), bool(drawn(g, "boss9.ms_echo_note0"))))
        check(all(el == first for n, el, _, _ in seen if n < 300) and e["boss_elem"] == elem, f"{VOICES[voice]}: canta {e['boss_elem']}")
        early = {c for n, _, c, _ in seen if n < 259}
        late = {c for n, _, c, _ in seen if 262 <= n < 299}
        check(early == {HIS[first]}, f"{VOICES[voice]}: antes del aviso, {early}")
        check(HIS[first] in late and len(late) == 2, f"{VOICES[voice]}: en el aviso, {late}")
        check(all(note for n, _, _, note in seen if 262 <= n < 299) and not any(note for n, _, _, note in seen if n < 259),
              f"{VOICES[voice]}: la nota")
        g.run(2)
        check(colors(g) == HIS[elem], f"{VOICES[voice]}: se queda de {colors(g)}")
        photo(g, f"boss9_voz{voice}", 0)
    arena(g, states, 9)
    g.e["suit"] = BREEZE - 5
    g.e["invuln"] = 60
    clock(g, 259)
    g.run(3)
    check(var(g, "next_el") == 0, "con un traje elige una voz")


def test_power(g, states):
    """La voz que ha cantado cuenta: la que la vence quita el doble, y la misma, nada."""
    for elem in (0, FIRE, ICE):
        double = next((v for v, loser in BEATS.items() if loser == elem), None)
        for voice, lose in ((CRIMSON, 1), (double, 2), (elem, 0)) if elem else ((CRIMSON, 1),):
            arena(g, states, 9)
            e = g.e
            stand(e, 20)
            e["boss_x", 2], e["boss_state"], e["boss_timer"], e["boss_elem"] = CAM + 130, IDLE, 250, elem
            clock(g, 0)
            use(g, voice)
            g.run(2)
            hp = e["boss_hp"]
            put_shot(e, 0, 1, CAM + x_of(e) - 8, 150)
            e["invuln"] = 60
            g.run(4)
            check(hp - e["boss_hp"] == lose, f"elemento {elem} con {VOICES[voice]}: pierde {hp - e['boss_hp']}")


def test_boxes(g, states):
    for state, want, look in ((AIM, STANDING, "shoot"), (SHOT, STANDING, "shoot"), (CROUCH, DUCKED, "crouch"), (SLIDE, SLID, "slide"),
                              (CHARGE, STANDING, "shoot"), (DWARN, DUCKED, "crouch"), (DASH, DASHING, "slide"), (IWARN, STANDING, "sing"),
                              (WWARN, STANDING, "sing"), (TWARN, STANDING, "sing"), (VWARN, STANDING, "sing"), (PREHOP, DUCKED, "crouch")):
        arena(g, states, 9)
        e = g.e
        stand(e, 20)
        e["boss_x", 2], e["boss_state"], e["boss_timer"] = CAM + 150, state, 20
        e["invuln"] = 60
        clock(g, 0)
        g.run(3)
        check(boxes(e) == want, f"estado {state}: cajas {boxes(e)}")
        check(posed(g, look), f"estado {state}: no se ve boss_{look}")
        stand(e, 20)
        photo(g, f"boss9_{state}", 0)


def test_low(g, states):
    """Derrapando o agachado le pasan por encima los tiros."""
    for state, y, hit in ((CROUCH, 134, 0), (CROUCH, 148, 1), (IWARN, 134, 1)):
        arena(g, states, 9)
        e = g.e
        stand(e, 20)
        e["boss_x", 2], e["boss_state"], e["boss_timer"] = CAM + 130, state, 25
        e["invuln"] = 60
        clock(g, 0)
        g.run(2)
        hp = e["boss_hp"]
        put_shot(e, 0, 1, CAM + x_of(e) - 8, y)
        g.run(4)
        check((e["boss_hp"] < hp) == hit, f"estado {state}, disparo en y={y}: vida {hp} -> {e['boss_hp']}")


def dodged(g, states, state, elem, press, what, places=PLACES, least=8, starts=range(130)):
    """Quieta quita 4; haciendo eso, hay al menos 8 cuadros seguidos en los que empezar."""
    for aria, boss in places:
        attack(g, states, state, elem, aria, boss)
        got = hurts(g)
        check(got == 4, f"{what} desde {aria}, {boss}: quita {got}")
        attack(g, states, state, elem, aria, boss)
        away = press(aria, boss) if press else jump
        free = margin(g, away, starts=starts)
        check(free >= least, f"{what} desde {aria}, {boss}: {free} cuadros de margen")


def test_muzzle(g, states):
    """El tiro sale de su mano, justo delante de él, mire hacia donde mire."""
    for aria, boss, hand in ((40, 150, -11), (200, 60, 35)):
        e = attack(g, states, AIM, aria=aria, boss=boss)
        for _ in range(40):
            e["invuln"] = 60
            g.run(1)
            if bul(e, SHOT_B):
                break
        x = [x for _, x, _ in bul(e, SHOT_B)]
        check(x and abs(x[0] - boss - hand) <= 3, f"(x - boss = {[v - boss for v in x]}) mirando desde {boss} sale en {x}")


def test_once(g, states):
    """Un doble que la furia cortó a medias no se queda para el siguiente cargado."""
    e = attack(g, states, CHARGE)
    var(g, "twice", 1)
    e["boss_attack"], e["boss_state"], e["boss_timer"] = CALM.index(CHARGE), IDLE, 1
    g.run(1)
    fired, before = 0, False
    for _ in range(200):
        e["invuln"] = 60
        if e["boss_state"] == IDLE:
            e["boss_timer"] = 200
        g.run(1)
        now = bool(bul(e, BIG))
        fired, before = fired + (now and not before), now
    check(fired == 1, f"salen {fired} cargados")


def test_shot(g, states):
    """El disparo al pecho: se salta o se pasa agachada."""
    dodged(g, states, AIM, 0, None, "disparo")
    for aria, boss in PLACES:
        attack(g, states, AIM, aria=aria, boss=boss)
        check(hurts(g, press=lambda k: ("DOWN",)) == 0, "agachada le da")


def test_slide(g, states):
    dodged(g, states, CROUCH, 0, None, "derrape", PLACES)


def test_charge(g, states):
    dodged(g, states, CHARGE, 0, None, "cargado")
    attack(g, states, CHARGE)
    check(hurts(g, press=lambda k: ("DOWN",)) == 4, "el cargado se pasa agachada")


def test_two(g, states):
    """Sin voz y furioso: dos cargados, dos saltos."""
    for aria, boss in PLACES:
        attack(g, states, CHARGE, aria=aria, boss=boss)
        e = g.e
        e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = 1, 0, IDLE, 1
        g.run(1)
        check(e["boss_state"] == CHARGE, f"sale {e['boss_state']}")
        got = hurts(g, 240)
        check(got == 4, f"quieta pierde {got}: el primero y, sin parpadeo, el segundo")
        now, found = e.save(), 0
        for first in range(45, 80, 5):
            free = 0
            for second in range(first + 40, first + 100, 2):
                e.load(now)
                if not hurts(g, 200, lambda k: ("A",) if first <= k < first + 20 or second <= k < second + 20 else (), stop=True):
                    free += 2
                    if free >= 8:
                        break
            found = max(found, free)
            if found >= 8:
                break
        check(found >= 8, f"desde {aria}: el segundo salto tiene {found} cuadros")


def test_dash(g, states):
    dodged(g, states, DWARN, FIRE, None, "embestida")


def test_shards(g, states):
    """Tres esquirlas: sobre Aria y a 48 px; andando se libra, y el suelo se hiela un segundo."""
    def walk(aria, boss):
        side = "LEFT" if aria > 60 else "RIGHT"
        return lambda k: (side,) if k < 28 else ()
    dodged(g, states, IWARN, ICE, walk, "esquirlas", starts=range(50))
    e = attack(g, states, IWARN, ICE, 120, 210)
    ice = e.symbols["world9.BLOCK_ice"]
    frozen, spots, first = [], set(), None
    for n in range(220):
        e["invuln"] = 60
        if e["boss_state"] == IDLE:
            e["boss_timer"] = 200
        g.run(1)
        spots |= {x for _, x, y in bul(e, SHARD)}
        here = [c for c in range(16) if e[0x6000 + (CAM // 16 + c) * 16 + 11] == ice]
        if here:
            frozen.append(n)
            first = first or here
    check(spots == {73, 121, 169}, f"caen en {sorted(spots)}")
    check(first and 2 <= len(first) <= 3 and 56 <= len(frozen) <= 64, f"hielo en {first}, {len(frozen)} cuadros")
    attack(g, states, IWARN, ICE, 120, 210)
    stand(g.e, 20)
    g.run(90)
    photo(g, "boss9_hielo", 0)


def test_whirl(g, states):
    """El torbellino lo rodea y avanza: alejándose se libra; quieta y a su alcance, quita 4."""
    for aria, boss in PLACES:
        attack(g, states, WWARN, WIND, aria, boss)
        side = "LEFT" if aria < boss else "RIGHT"
        check(hurts(g, press=lambda k: (side,)) == 0, f"alejándose desde {aria} le da")
    attack(g, states, WWARN, WIND, 70, 150)
    check(margin(g, jump) >= 8 or margin(g, lambda k: ("LEFT",)) >= 8, "no se esquiva")
    check(hurts(g) == 4, "quieta no le da")
    e = attack(g, states, WWARN, WIND, 20, 200)
    path = []
    for _ in range(140):
        e["invuln"] = 60
        g.run(1)
        for _, x, y in bul(e, WIND_B):
            path.append((x, x_of(e), y))
    check(path and 98 <= len(path) <= 100 and all(x == boss - 4 for x, boss, _ in path), f"{len(path)} cuadros, no lo rodea")
    check(90 <= path[0][0] - path[-1][0] <= 100, f"avanza {path[0][0] - path[-1][0]}")


def test_bolts(g, states):
    """Tres rayos marcados en el suelo 30 cuadros: entre dos marcas no dan."""
    def step(aria, boss):
        side = "LEFT" if aria > 60 else "RIGHT"
        return lambda k: (side,) if k < 13 else ()
    dodged(g, states, TWARN, THUNDER, step, "rayos", least=8, starts=range(28))
    e = attack(g, states, TWARN, THUNDER, 120, 210)
    marks = [var(g, "marks", offset=i) for i in range(3)]
    check(marks == [81, 121, 161], f"marcas en {marks}")
    seen, struck = set(), None
    for n in range(80):
        e["invuln"] = 60
        g.run(1)
        if drawn(g, "boss9.ms_echo_mark0"):
            seen.add(n)
        if bul(e, BOLT_B) and struck is None:
            struck = n
            check(sorted(x for _, x, _ in bul(e, BOLT_B)) == marks, f"caen en {bul(e, BOLT_B)}")
            g.shot("boss9_rayos")
    check(struck and 28 <= struck <= 31 and len(seen) >= 10, f"caen a los {struck}, marcas {len(seen)} cuadros")
    check(not bul(e, BOLT_B), "los rayos no se apagan")


def test_wave(g, states):
    """La ola sale de la pared que tiene detrás y cruza la arena: se salta."""
    dodged(g, states, VWARN, WATER, None, "ola")
    for aria, boss, start in ((40, 150, 240), (200, 80, 0)):
        e = attack(g, states, VWARN, WATER, aria, boss)
        path = []
        for _ in range(160):
            e["invuln"] = 60
            if e["boss_state"] == IDLE:
                e["boss_timer"] = 200
            g.run(1)
            path += [(x, y) for _, x, y in bul(e, SURF)]
        check(path and abs(path[0][0] - start) <= 3 and abs(path[-1][0] - path[0][0]) >= 225 and {y for _, y in path} == {160},
              f"de {path[:1]} a {path[-1:]}")


def test_rage(g, states):
    """A media vida se enfurece y empieza los turnos con el especial; vencido, cae."""
    arena(g, states, 9)
    e = g.e
    stand(e, 20)
    e["boss_x", 2], e["boss_state"], e["boss_timer"], e["boss_hp"], e["boss_attack"] = CAM + 130, IDLE, 250, 25, 5
    clock(g, 0)
    put_shot(e, 0, 1, CAM + 122, 150)
    for _ in range(200):
        e["invuln"] = 60
        g.run(1)
        if e["boss_rage"] and e["boss_state"] == IDLE:
            break
    check(e["boss_rage"] and e["boss_attack"] == 0, f"furia {e['boss_rage']}, turno {e['boss_attack']}")
    e["boss_hp"], e["boss_timer"] = 1, 250
    put_shot(e, 0, 1, CAM + x_of(e) - 8, 150)
    g.run(20)
    check(e["boss_state"] == B_DYING, f"estado {e['boss_state']}")


def test_words(g, states):
    """La primera vez que cae, LEVEL CLEAR dice que la voz propia de Aria ha vuelto; repitiendo, no; y el tablero destapa el décimo."""
    for reach, want in ((8, True), (9, False)):
        arena(g, states, 9)
        e = g.e
        e["reach"] = reach
        e["boss_hp"], e["boss_state"], e["boss_timer"], e["boss_x", 2] = 1, IDLE, 250, CAM + 130
        put_shot(e, 0, 1, CAM + 122, 150)
        for _ in range(900):
            e["invuln"] = 60
            g.run(1)
            if e["state"] == VICTORY:
                break
        check(e["state"] == VICTORY, "no llega a LEVEL CLEAR")
        g.run(60)
        lines = " ".join(read_screen(g))
        check((T("ARIA'S OWN VOICE") in lines) == want, f"reach {reach}: {lines!r}")
        g.shot(f"boss9_clear{reach}")


GROUPS = [[test_intro, test_order, test_hard_rest, test_specials, test_moves, test_cornered, test_muzzle, test_once, test_dodge, test_dodge_late, test_far, test_wall_hop, test_sing, test_power, test_boxes, test_low],
          [test_shot, test_slide, test_charge], [test_two, test_dash], [test_shards, test_whirl, test_bolts],
          [test_wave, test_rage, test_words]]
