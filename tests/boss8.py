"""The Metronome: elemento a compás, péndulo, ruedas, campanada y, en la segunda fase, las agujas."""
from board import arena_screen, text
from bosses import *  # noqa: F401,F403
from foes import oam

IDLE, SHADOW, PEND, SPIN, WHEELS, RAISE, SLAM, HANDS = range(2, 10)
EB_OWN = 3
BOB, WHEEL, RING = range(3)
CALM = [SHADOW, SPIN, RAISE, SPIN, SHADOW, RAISE, SPIN, RAISE]
FURY = [HANDS, SHADOW, SPIN, RAISE, HANDS, RAISE, SHADOW, SPIN]
VOICE_OF = {FIRE: WATER, ICE: FIRE, WIND: ICE, THUNDER: WIND, WATER: THUNDER}      # la voz que vence a cada elemento
COLORS = {FIRE: (0x16, 0x27), ICE: (0x2C, 0x30), WIND: (0x1A, 0x3A), THUNDER: (0x18, 0x38), WATER: (0x12, 0x31)}
DIM, LIT = [0x07, 0x07, 0x17], [0x28, 0x28, 0x38]


def clock(g, bar, frame):
    """Pone el reloj en ese cuadro: el que sigue es el siguiente."""
    e, t = g.e, g.e["mus_tempo"]
    e["mus_bar"], e["mus_frame"], e["mus_beat"], e["mus_tick"] = bar, frame, frame // t, t - frame % t


def stand(e, x, y=148):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, y, 0, 0


def seen(e, bar):
    e[e.symbols["boss8.seen_bar"]] = bar


def start(g, states, state, rage=0, aria=40, bar=0, dif=NORMAL):
    """Ese ataque, con su compás recién empezado."""
    arena(g, states, 8, dif=dif)
    e, turns = g.e, FURY if rage else CALM
    e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, turns.index(state), IDLE, 0
    clock(g, bar, 16 * e["mus_tempo"] - 1)
    seen(e, bar)
    stand(e, aria)
    g.run(1)
    check(e["boss_state"] == state and e["mus_frame"] == 0, f"sale el estado {e['boss_state']} en el cuadro {e['mus_frame']}, no {state}")
    return e


def bul(e, kind=None):
    """Las balas en vuelo: (tipo, x en la arena, y)."""
    s, out = e.symbols, []
    for i in range(EBULLETS):
        t = e[s["e_type"] + i]
        if t and (kind is None or t - EB_OWN == kind):
            out.append((t - EB_OWN, e[s["e_x"] + i] + 256 * e[s["e_xh"] + i] - CAM, e[s["e_y"] + i]))
    return out


def colors(e):
    pal = e.symbols["pal_buf"]
    return e[pal + 30], e[pal + 31]


def dial(e):
    pal = e.symbols["pal_buf"]
    return [e[pal + i] for i in (1, 2, 3)], [e[pal + i] for i in (9, 10, 11)]


def posed(g, name):
    """Esa postura entera está en pantalla, donde está él (o 1 px a la derecha, si tiembla)."""
    e, data = g.e, g.rom("boss8.ms_boss_" + name, 130)
    width, parts = data[0], []
    for i in range(1, 129, 4):
        if data[i] == 0x80:
            break
        parts.append(data[i:i + 4])
    on = {(e.ram[i + 3], e.ram[i], e.ram[i + 1], e.ram[i + 2] & 0x40) for i in range(0x200, 0x300, 4)}
    left = e["boss_dir"]
    x, y = e["boss_x", 2] - e["cam_x", 2], e["boss_y", 2] + 31
    return any({((x + sway + (dx if left else width - 8 - dx)) & 255, y + dy, tile, (attr ^ (0 if left else 0x40)) & 0x40)
                for dx, dy, tile, attr in parts} <= on for sway in (0, 1, -1, 2, -2))


def finish(g, aria=40, limit=900):
    for _ in range(limit):
        if g.e["boss_state"] == IDLE:
            return
        g.e["invuln"] = 60
        stand(g.e, aria)
        g.run(1)
    raise AssertionError(f"el ataque no acaba: estado {g.e['boss_state']}")


def test_intro(g, states):
    arena(g, states, 8)
    e = g.e
    check(e["boss_hp"] == 64 and not e["boss_rage"] and e["boss_elem"] == FIRE, f"vida {e['boss_hp']}, elemento {e['boss_elem']}")
    check(x_of(e) == 200 and e["boss_y", 2] == 128 and e["boss_touch"] == 4, f"queda en x={x_of(e)}, y={e['boss_y', 2]}")
    check(boxes(e) == STANDING, f"cajas {boxes(e)}")
    g.run(2)
    pal = e.symbols["pal_buf"]
    check([e[pal + i] for i in (0, 25, 26, 27)] == [0x0C, 0x0F, 0x17, 0x28], f"fondo y metal: {[e[pal + i] for i in (0, 25, 26, 27)]}")
    check(colors(e) == COLORS[FIRE] and dial(e) == (DIM, DIM), f"colores {colors(e)}, esfera {dial(e)}")
    stand(e, 40)
    photo(g, "boss8_intro", 2)
    e["boss_state"] = B_INTRO                           # al entrar se dibuja quieto, no lo que caiga de la tabla
    g.run(2)
    check(posed(g, "idle"), "al entrar no se ve entero")


def test_order(g, states):
    """Los turnos de las dos fases, dando la vuelta: todos empiezan al empezar un compás, tras 30 cuadros de reposo (24 furioso) como poco."""
    for rage, turns in ((0, CALM), (1, FURY)):
        arena(g, states, 8)
        e = g.e
        e["boss_rage"], e["boss_attack"], e["boss_state"], e["boss_timer"] = rage, 0, IDLE, 1
        got, rests, rest = [], [], None
        for _ in range(9000):
            e["invuln"] = 60
            stand(e, 20)
            before = e["boss_state"]
            g.run(1)
            now = e["boss_state"]
            if before == IDLE and now != IDLE:
                got.append(now)
                check(e["mus_frame"] == 0, f"empieza en el cuadro {e['mus_frame']}")
                if rest is not None:
                    rests.append(rest)
            if now == IDLE:
                rest = 1 if before != IDLE else (rest or 0) + 1
            check(x_of(e) == 200, f"se mueve a {x_of(e)}")
            if len(got) > 8:
                break
        check(got == turns + turns[:1], f"furia {rage}: salen {got}")
        check(min(rests) >= (24 if rage else 30) and max(rests) <= (24 if rage else 30) + 96, f"furia {rage}: reposos de {rests}")


def test_rest_time(g, states):
    """El reposo mínimo tras un ataque: 30 cuadros, y 24 furioso."""
    for rage, want in ((0, 30), (1, 24)):
        e = start(g, states, RAISE, rage)
        finish(g)
        check(e["boss_timer"] == want, f"furia {rage}: reposa {e['boss_timer']}")


def test_rest(g, states):
    """En reposo no se queda quieto: el péndulo va de un lado al otro con los tiempos del compás."""
    arena(g, states, 8)
    e = g.e
    e["boss_state"], e["boss_timer"] = IDLE, 250
    clock(g, 0, 95)
    looks = []
    for _ in range(96):
        e["invuln"] = 60
        g.run(1)
        looks.append(next((n for n in ("idle", "tick", "tock") if posed(g, n)), "?"))
    changes = [looks[0]] + [b for a, b in zip(looks, looks[1:]) if a != b]
    check(changes[:4] == ["idle", "tick", "idle", "tock"], f"se ve {changes}")


def test_element(g, states):
    """Cambia cada 4 compases siguiendo la rueda, y la voz que vence al de turno le quita el doble."""
    for bar, want in ((0, FIRE), (3, FIRE), (4, ICE), (8, WIND), (12, THUNDER), (16, WATER), (20, FIRE), (44, ICE)):
        arena(g, states, 8)
        e = g.e
        e["boss_state"], e["boss_timer"] = IDLE, 250
        clock(g, bar, 10)
        g.run(3)
        check(e["boss_elem"] == want and colors(e) == COLORS[want], f"compás {bar}: elemento {e['boss_elem']}, colores {colors(e)}")
    for element, weak in VOICE_OF.items():
        for voice, hurt in ((CRIMSON, 1), (weak, 2), (element, 0)):
            arena(g, states, 8)
            e = g.e
            e["boss_state"], e["boss_timer"] = IDLE, 250
            clock(g, (element - 1) * 4, 2)
            use(g, voice)
            stand(e, 120)
            e["invuln"] = 60
            g.run(2)
            hp = e["boss_hp"]
            put_shot(e, 0, 1, CAM + 192, 150)
            e[e.symbols["s_time"]] = 0
            g.run(4)
            check(hp - e["boss_hp"] == hurt, f"elemento {element} con {VOICES[voice]}: quita {hp - e['boss_hp']}")


def test_bell(g, states):
    """La campana suena una vez, 48 cuadros antes del cambio, y desde ahí parpadea el color que viene."""
    arena(g, states, 8)
    e = g.e
    e["boss_state"], e["boss_timer"] = IDLE, 250
    clock(g, 3, 0)
    seen(e, 3)
    g.run(1)
    rings, shown = [], []
    for n in range(2, 96):
        e["invuln"] = 60
        e["boss_timer"] = 250
        e["sfx_on"] = e[e.symbols["sfx_on"] + 1] = 0
        g.run(1)
        if e["sfx_on"] or e[e.symbols["sfx_on"] + 1]:
            rings.append(e["mus_frame"])
        shown.append((e["mus_frame"], colors(e)))
        check(e["boss_elem"] == FIRE, "cambia antes de tiempo")
    check(rings == [48], f"suena en los cuadros {rings}")
    check({c for f, c in shown if f < 48} == {COLORS[FIRE]}, "parpadea antes de la campana")
    late = [c for f, c in shown if f > 50]
    check(set(late) == {COLORS[FIRE], COLORS[ICE]} and sum(a != b for a, b in zip(late, late[1:])) >= 4, f"no parpadea: {set(late)}")
    g.run(3)
    check(e["boss_elem"] == ICE and colors(e) == COLORS[ICE], "no cambia")


def test_pendulum(g, states):
    """La sombra cruza un compás antes; el péndulo pasa a 20 px del suelo: de pie da, agachada no."""
    e = start(g, states, SHADOW)
    xs = []
    while e["boss_state"] == SHADOW and len(xs) < 200:
        e["invuln"] = 60
        g.run(1)
        xs.append(e[e.symbols["boss8.sh_x"]])
        check(e["boss_state"] != SHADOW or not bul(e), "el péndulo sale con la sombra")
    check(len(xs) == 96 and xs[0] == 245 and xs[82] == 0, f"la sombra dura {len(xs)} y va de {xs[:2]}")
    check(e["boss_state"] == PEND, f"tras la sombra, {e['boss_state']}")
    g.run(1)
    _, x, y = bul(e, BOB)[0]
    g.run(10)
    check(x - bul(e, BOB)[0][1] == 30 and y == 142, f"va a {x - bul(e, BOB)[0][1]} px cada 10 cuadros, en y={y}")
    stand(e, 40)
    e["invuln"], e["hp"] = 0, e["max_hp"]
    now = e.save()
    check(damage(g, 90) == 5, "de pie no le da")
    e.load(now)
    check(damage(g, 90, lambda k: ("DOWN",)) == 0, "agachada le da")
    e.load(now)
    g.run(30)
    photo(g, "boss8_pendulo", 0)
    finish(g)


def test_wheels(g, states):
    """Giran 30 cuadros en el sitio; salen dos, a 64 cuadros, rebotan en la pared y se apagan al volver a él. Se saltan."""
    e = start(g, states, SPIN)
    n = lasts(g, SPIN)
    check(n == 30 and e["boss_state"] == WHEELS, f"giran {n} cuadros y sigue {e['boss_state']}")
    check(len(bul(e, WHEEL)) == 1, "no sale la primera")
    for _ in range(63):
        e["invuln"] = 60
        stand(e, 120)
        g.run(1)
    check(len(bul(e, WHEEL)) == 1, "la segunda se adelanta")
    g.run(2)
    check(len(bul(e, WHEEL)) == 2, "no sale la segunda")
    photo(g, "boss8_ruedas", 0)
    left, turned, back = 999, False, 0
    for _ in range(400):
        e["invuln"] = 60
        stand(e, 120)
        before = bul(e, WHEEL)
        g.run(1)
        for _, x, y in bul(e, WHEEL):
            left = min(left, x)
            check(y == 160, f"rueda en y={y}")
        turned |= any(b[1] > a[1] for a, b in zip(before, bul(e, WHEEL)))
        back = max([back] + [b[1] for a, b in zip(before, bul(e, WHEEL)) if b[1] > a[1]])
        if not bul(e, WHEEL):
            break
    check(back >= 188, f"se apagan antes de volver a él: en {back}")
    check(turned and 0 <= left < 8 and not bul(e, WHEEL), f"no rebotan y vuelven: llegan a {left}")
    check(e["boss_state"] == IDLE, "no acaba")
    e = start(g, states, SPIN, aria=60)
    g.run(30)
    e["invuln"] = 0
    check(damage(g, 100) == 4, "quieta no le da")
    e = start(g, states, SPIN, aria=60)
    g.run(30)
    e["invuln"] = 0
    wide = window(g, 110)
    check(wide >= 15, f"hay {wide} cuadros para saltar la rueda")


def test_slam(g, states):
    """El mazo en alto 36 cuadros y una onda a cada lado, que se saltan."""
    e = start(g, states, RAISE)
    check(posed(g, "raise") or g.run(2) or posed(g, "raise"), "no levanta el mazo")
    n = lasts(g, RAISE)
    check(e["boss_state"] == SLAM and n in (34, 36), f"en alto {n}, sigue {e['boss_state']}")
    xs = sorted(x for _, x, _ in bul(e, RING))
    g.run(8)
    now = sorted(x for _, x, _ in bul(e, RING))
    check(len(xs) == 2 and xs[0] - now[0] == 20 and now[1] - xs[1] == 20, f"ondas de {xs} a {now}")
    g.run(12)                                           # pasado el temblor
    check(posed(g, "slam"), "no golpea")
    photo(g, "boss8_ondas", 0)
    finish(g)
    e = start(g, states, RAISE, aria=60)
    g.run(36)
    e["invuln"] = 0
    check(damage(g, 60) == 4, "quieta no le da")
    e = start(g, states, RAISE, aria=60)
    g.run(36)
    e["invuln"] = 0
    wide = window(g, 80)
    check(wide >= 22, f"hay {wide} cuadros para saltar la onda")


def half_of(e):
    return 0 if x_of(e, "px") + 5 < 128 else 1


def test_hands(g, states):
    """Cuatro compases: se enciende la mitad de Aria, y cada compás la aguja barre la encendida el anterior, alternando."""
    for aria, first in ((40, 0), (180, 1)):
        e = start(g, states, HANDS, rage=1, aria=aria)
        check(dial(e) != (DIM, DIM) or not g.run(1), "no se enciende")
        check(dial(e) == ((LIT, DIM) if first == 0 else (DIM, LIT)), f"Aria en {aria}: se enciende {dial(e)}")
        finish(g)
    e = start(g, states, HANDS, rage=1)
    swept, lit, hurt = [], [], []
    for turn in range(5):
        for n in range(96):
            if n == 20:
                lit.append(dial(e))
            stand(e, 40)
            e["invuln"], e["hp"] = 0, e["max_hp"]
            g.run(1)
            if lost(g):
                hurt.append((e["mus_bar"], e["mus_frame"], lost(g)))
    check(lit == [(LIT, DIM), (DIM, LIT), (LIT, DIM), (DIM, LIT), (DIM, DIM)], f"se encienden {lit}")
    check([(b, f) for b, f, _ in hurt] == [(b, f) for b in (2, 4) for f in range(40, 52)] and {d for *_, d in hurt} == {6}, f"a la izquierda le da en {hurt}")
    check(e["boss_state"] == IDLE and dial(e) == (DIM, DIM), "no se apaga")
    # pasándose de lado al empezar cada compás no le da ninguna, y saltando dentro sí
    e = start(g, states, HANDS, rage=1)
    e["invuln"] = 0
    total, x = 0, 40
    for n in range(96 * 5):
        half = e[e.symbols["boss8.half"]]
        if half in (0, 1):
            x = 180 if half == 0 else 60
        stand(e, x)
        e["invuln"] = 0
        e["hp"] = e["max_hp"]
        g.run(1)
        total += lost(g)
    check(total == 0, f"cambiando de lado le quita {total}")
    e = start(g, states, HANDS, rage=1)
    g.run(96)
    while e["mus_frame"] != 39:
        stand(e, 40, 110)
        g.run(1)
    check(oam(g, "M0") == [] and posed(g, "point"), "no apunta")
    photo(g, "boss8_aguja", 0)
    e["invuln"], e["hp"] = 0, e["max_hp"]
    stand(e, 40, 100)
    g.run(1)
    check(lost(g) == 6, "en el aire no le da")


def test_rage(g, states):
    """Con media vida cambia de fase: se apaga la esfera y el compás pasa a durar 80 cuadros."""
    arena(g, states, 8)
    e = g.e
    e["boss_state"], e["boss_timer"], e["boss_hp"] = IDLE, 250, 33
    clock(g, 0, 5)
    stand(e, 120)
    e["invuln"] = 60
    put_shot(e, 0, 1, CAM + 192, 150)
    e[e.symbols["s_time"]] = 0
    for _ in range(400):
        e["invuln"] = 60
        stand(e, 40)
        g.run(1)
        if e["boss_rage"] and e["mus_tempo"] == 5 and e["boss_state"] < 0x80:
            break
    check(e["boss_rage"] == 1 and e["mus_tempo"] == 5, f"furia {e['boss_rage']}, tempo {e['mus_tempo']}")
    lengths, last, n = [], e["mus_bar"], 0
    while len(lengths) < 3:
        e["invuln"] = 60
        g.run(1)
        n += 1
        if e["mus_bar"] != last:
            lengths.append(n)
            last, n = e["mus_bar"], 0
    check(lengths[1:] == [80, 80], f"compases de {lengths}")


def test_rage_midattack(g, states):
    """Si cambia de fase entre las dos ruedas, la segunda ya no sale."""
    e = start(g, states, SPIN)
    g.run(40)
    check(e["boss_state"] == WHEELS and len(bul(e, WHEEL)) == 1, "no ha salido la primera")
    e["boss_hp"] = 33
    put_shot(e, 0, 1, CAM + 192, 150)
    e[e.symbols["s_time"]] = 0
    for n in range(150):
        e["invuln"] = 60
        stand(e, 40)
        g.run(1)
        if e["boss_rage"]:
            check(not bul(e, WHEEL), f"sale una rueda a los {n} cuadros, en el estado {e['boss_state']}")
    check(e["boss_rage"] == 1, "no ha cambiado de fase")


def test_rage_dial(g, states):
    """Un cambio de fase con media esfera encendida la apaga."""
    e = start(g, states, HANDS, rage=1)
    g.run(2)
    check(dial(e) != (DIM, DIM), "no se enciende")
    e["boss_state"], e["boss_timer"] = 0x80, 60
    g.run(3)
    check(dial(e) == (DIM, DIM), f"sigue encendida: {dial(e)}")


def test_fast_hands(g, states):
    """Con el compás de 80 cuadros las agujas golpean en los mismos cuadros y se cambia de lado a tiempo."""
    e = start(g, states, HANDS, rage=1)
    e["mus_tempo"], e["mus_tick"] = 5, 5
    hurt = []
    for _ in range(80 * 3):
        stand(e, 40)
        e["invuln"], e["hp"] = 0, e["max_hp"]
        g.run(1)
        if lost(g):
            hurt.append((e["mus_bar"], e["mus_frame"]))
    check(hurt == [(2, f) for f in range(40, 52)], f"a la izquierda le da en {hurt}")


def test_death_and_prize(g, states):
    """Cae, y el LEVEL CLEAR dice la primera vez que el disparo carga antes: 40 cuadros."""
    arena(g, states, 8)
    e = g.e
    e["boss_state"], e["boss_timer"], e["boss_hp"], e["boss_rage"] = IDLE, 250, 1, 1
    stand(e, 120)
    e["invuln"] = 60
    put_shot(e, 0, 1, CAM + 192, 150)
    e[e.symbols["s_time"]] = 0
    g.run(4)
    check(e["boss_hp"] == 0, "no muere")
    for world, reach, told in ((7, 7, True), (7, 8, False)):
        arena_screen(g, states, world, reach, e.symbols["SCR_VICTORY"])
        lines = text(g)
        check(T("LEVEL CLEAR") in lines and (T("FASTER CHARGE") in lines) == told, f"con reach {reach}: {[line for line in lines if line]}")
        check(T("TWO MORE LIFE CELLS") not in lines, "dice la vida")
        if told:
            g.shot("clear_charge")


GROUPS = [[test_intro, test_order], [test_rest, test_rest_time, test_element], [test_bell, test_pendulum], [test_wheels],
          [test_slam], [test_hands], [test_rage, test_death_and_prize], [test_rage_midattack, test_rage_dial, test_fast_hands]]
