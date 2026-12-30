"""Los enemigos del nivel 10, sus teclas, los canales que calla cada baliza y la arena."""
from foes import *  # noqa: F401,F403

LEVEL = 10
EB_OWN = 3
BEAT = 6                          # cuadros por paso de la canción del nivel


def w10(g, name):
    return g.e.symbols["world10." + name]


def clock(g, bar=0, beat=0):
    """El siguiente cuadro abre ese paso de ese compás."""
    e = g.e
    total = (bar * 16 + beat - 1) % 4096
    e["mus_bar"], e["mus_beat"], e["mus_tick"] = total // 16, total % 16, 1


def shards(g):
    """Las balas en vuelo: (x, y, tipo, cuadros que le quedan)."""
    s = g.e.symbols
    return [(g.e[s["e_x"] + i] + 256 * g.e[s["e_xh"] + i], g.e[s["e_y"] + i], g.e[s["e_type"] + i], g.e[s["e_time"] + i])
            for i in range(EBULLETS) if g.e[s["e_type"] + i]]


def ms(g, name):
    return drawn(g, "world10.ms_" + name)


def clear(g):
    for i in range(EBULLETS):
        g.e[g.e.symbols["e_type"] + i] = 0


def test_table(g, states):
    """La caja, la vida, el elemento y el daño al tocar: la guardia quita 3, el tubo nada y los demás 2."""
    stage(g, states, LEVEL)
    names = ("box_ox", "box_oy", "box_w", "box_h", "foe_hp", "foe_elem")
    want = {"E": [4, 2, 16, 30, 3, 0], "N": [2, 4, 12, 12, 1, FIRE], "O": [0, 0, 16, 32, 0, 0],
            "Q": [1, 1, 22, 15, 4, 0], "X": [2, 2, 12, 12, 3, 0], "Y": [2, 2, 12, 30, 2, 0]}
    for letter, row in want.items():
        got = [g.level_data(n, 11)[kind(letter) - 1] for n in names]
        check(got == row, f"{letter} tiene {dict(zip(names, got))}")
    for letter, dmg in (("E", 3), ("N", 2), ("O", 0), ("Q", 2), ("X", 2), ("Y", 2)):
        stage(g, states, LEVEL)
        clock(g, 1, 8)
        foe(g, letter, -2)
        g.run(2)
        check(lost(g) == dmg, f"al tocar {letter} quita {lost(g)}")


# ---------------------------------------------------------- E

def test_guard(g, states):
    """La guardia anda con su escudo, lo de frente rebota, un especial se lo rompe y muere con 3. No cambia de elemento."""
    stage(g, states, LEVEL)
    read = foe(g, "E", 70)
    x = left(read)
    check(watch(g, ("E_body0", "E_body1"), 40) == {"E_body0", "E_body1"}, "no anda")
    check(10 <= x - left(read) <= 20 and ms(g, "E_shield") and read("o_elem") == 0, f"anda {x - left(read)}")
    g.shot("w10-guardia")
    shoot(g, read, 16)
    check(read("o_hp") == 3, "el escudo no para el disparo de frente")
    g.run(20)
    use(g, CRIMSON)
    put_shot(g.e, 0, 3, left(read) - 12, read("o_y") + 12)          # el cargado
    g.run(10)
    check(read("o_state") == 1, "el especial no le rompe el escudo")
    g.run(30)
    check(not ms(g, "E_shield"), "sigue con escudo")
    g.shot("w10-guardia-sin")
    n = hits_to_kill(g, read, "E", 16)
    check(n <= 3 and read("o_type") != kind("E"), f"aguanta {n}")


# ---------------------------------------------------------- N

def note(g, states, dx=60, bar=0, rows=None):
    """Una nota sobre una línea (fila 9) del escenario."""
    stage(g, states, LEVEL, rows or rows_with({(c, 9): "=" for c in range(16, 26)}))
    clock(g, bar, 0)
    return put_enemy(g, kind("N"), g.e["px", 2] + dx, 128, hp=1, o_spawn=0xFE)


def test_note(g, states):
    """La nota va a 1,5 px por su línea, da la vuelta donde se acaba y se anima."""
    read = note(g, states, 100)
    e = g.e
    pinned(g, 1)
    x = left(read)
    pinned(g, 20)
    check(x - left(read) == 30 and read("o_y") == 128, f"en 20 cuadros anda {x - left(read)} y queda en {read('o_y')}")
    check(watch(g, ("N0", "N1"), 30) == {"N0", "N1"}, "no se anima")
    g.shot("w10-nota")
    seen = set()
    for _ in range(300):
        e["invuln"] = 60
        g.run(1)
        seen.add((left(read) // 16 - STAGE, read("o_dir")))
    cols = [c for c, _ in seen]
    check(min(cols) in (15, 16) and max(cols) in (24, 25) and {d for _, d in seen} == {0, 1} and read("o_y") == 128,
          f"recorre las columnas {min(cols)} a {max(cols)}")


def colors(g):
    return [g.e[g.e.symbols["pal_buf"] + i] for i in (29, 30, 31)]


def test_note_color(g, states):
    """Cada cuatro compases todas pasan a la vez de FIRE (naranjas) a WIND (verdes) y vuelta; cada una sufre por lo suyo."""
    stage(g, states, LEVEL, rows_with({(c, 9): "=" for c in range(10, 26)}))
    e = g.e
    clock(g, 3, 15)
    a = put_enemy(g, kind("N"), e["px", 2] + 60, 128, hp=1, o_spawn=0xFE)
    b = put_enemy(g, kind("N"), e["px", 2] - 70, 128, hp=1, o_spawn=0xFE, slot=1)
    pinned(g, 3)
    check((a("o_elem"), b("o_elem")) == (FIRE, FIRE) and colors(g) == [0x0F, 0x16, 0x27], f"compás 3: {a('o_elem')}, {colors(g)}")
    pinned(g, BEAT + 1)
    check((a("o_elem"), b("o_elem")) == (WIND, WIND) and colors(g) == [0x0F, 0x1A, 0x3A], f"compás 4: {a('o_elem')}, {colors(g)}")
    pinned(g, 2)
    g.shot("w10-nota-verde")
    clock(g, 7, 15)
    pinned(g, 3)
    check(a("o_elem") == WIND, "se acaba antes de tiempo")
    pinned(g, BEAT + 1)
    check((a("o_elem"), b("o_elem")) == (FIRE, FIRE) and colors(g) == [0x0F, 0x16, 0x27], "en el 8 no vuelven al fuego")
    for bar, double, own in ((0, WATER, FIRE), (4, ICE, WIND)):
        for voice, rest in ((CRIMSON, 5), (double, 4), (own, 6)):
            read = note(g, states, 80, bar)
            e[e.symbols["o_hp"]] = 6
            use(g, voice)
            pinned(g, 2)
            put_shot(e, 0, 1, left(read) - 10, read("o_y") + 8)
            pinned(g, 8)
            check(read("o_hp") == rest, f"compás {bar} con {VOICES[voice]}: {read('o_hp')} de 6")


# ---------------------------------------------------------- O

def tube(g, states, dx=0, bar=0, beat=0):
    stage(g, states, LEVEL)
    clock(g, bar, beat)
    return put_enemy(g, kind("O"), g.e["px", 2] - 3 + dx, 144, hp=0, o_spawn=0xFE)


def climb(g, frames=47):
    top = g.e["py", 2]
    for _ in range(frames):
        g.run(1)
        top = min(top, g.e["py", 2])
    return top


def test_tube(g, states):
    """Sopla media parte del compás y sube a Aria; calla la otra media, avisa temblando y no se rompe ni hace daño."""
    e = g.e
    read = tube(g, states)
    top = climb(g)
    check(read("o_state") == 1 and 70 <= top <= 90 and lost(g) == 0, f"sube hasta {top}")
    read = tube(g, states, beat=8)
    check(climb(g) == FLOOR and read("o_state") == 0, "sube callado")
    for dx, up in ((14, True), (-13, True), (15, False), (-14, False)):
        read = tube(g, states, dx)
        check((climb(g, 24) < FLOOR) == up, f"a {dx} px del centro sube={climb(g, 1)}")
    for py, up in ((60, True), (50, False)):               # el alcance: 96 px desde su pie
        read = tube(g, states)
        g.run(1)
        e["py", 2], e["pvy", 2] = py, 0
        g.run(3)
        check((e["pvy", 2] > 0x8000) == up, f"a py={py} sube={e['pvy', 2]:04x}")
    read = tube(g, states, 60)
    g.run(8)
    check(ms(g, "O0") and ms(g, "draft0"), "soplando no se ven los soplos")
    ys = set()
    for _ in range(8):
        g.run(1)
        ys |= {y for _, y, _ in [(s[0], e.ram[i], s) for i in range(0x200, 0x300, 4) for s in [(e.ram[i + 3], e.ram[i + 1])]
                                 if e.ram[i] < 239 and e.ram[i + 1] == g.rom("world10.ms_draft0", 4)[3]]}
    check(len(ys) > 6, f"los soplos no suben: {ys}")
    tile = g.rom("world10.ms_draft0", 4)[3]
    pair = sorted(e.ram[i] for i in range(0x200, 0x300, 4) if e.ram[i] < 239 and e.ram[i + 1] == tile)
    check(len(pair) == 2 and pair[1] - pair[0] >= 32, f"los dos soplos van en {pair}")
    g.shot("w10-tubo")
    read = tube(g, states, 60, beat=9)
    g.run(3)
    check(ms(g, "O0") and not ms(g, "draft0"), "callado sigue soplando")
    still = set()
    for _ in range(12):
        g.run(1)
        still |= {x for x, _, _ in oam(g, "O0")}
    clock(g, 0, 14)
    shaking = set()
    for _ in range(10):
        g.run(1)
        shaking |= {x for x, _, _ in oam(g, "O0")}
    check(len(still) == 2 and len(shaking) == 4, f"no tiembla antes de soplar: {still} {shaking}")
    shoot(g, read, 16)
    check(read("o_type") == kind("O") and g.level_data("foe_hp", 11)[kind("O") - 1] == 0, "se rompe")


# ---------------------------------------------------------- Q

def bellows(g, states, dx=50, beat=8, voice=CRIMSON):
    stage(g, states, LEVEL, voice=voice)
    clock(g, 0, beat)
    return foe(g, "Q", dx)


def shoved(g, frames=20):
    x = g.e["px", 2]
    g.run(frames)
    return x - g.e["px", 2]


def test_bellows(g, states):
    """Descansa 3 pasos, se hincha 5 y sopla 8: empuja a 1,25 px a quien tiene delante. Con ICE, en el suelo, no."""
    e = g.e
    read = bellows(g, states, beat=0)
    states_seen = []
    for _ in range(96):
        e["invuln"], e["px", 2] = 60, (STAGE + 15) * 16 + 3
        g.run(1)
        states_seen.append(read("o_state"))
    check([states_seen.count(s) for s in (0, 1, 2)] == [18, 30, 48] and states_seen[20] == 1, f"ritmo {[states_seen.count(s) for s in (0, 1, 2)]}")
    read = bellows(g, states, beat=0)
    g.run(2)
    check(ms(g, "Q0") and shoved(g, 10) == 0, "empuja descansando")
    clock(g, 0, 3)
    g.run(2)
    check(ms(g, "Q1") and not ms(g, "Q0") and shoved(g, 20) == 0, "no se hincha, o ya empuja")
    g.shot("w10-fuelle-hinchado")
    read = bellows(g, states)
    g.run(1)
    got = shoved(g, 12)
    check(got == 15 and ms(g, "Q0") and ms(g, "draft0"), f"en 12 cuadros la mueve {got}")
    g.shot("w10-fuelle")
    for dx, moves in ((70, True), (71, False)):
        read = bellows(g, states, dx)
        g.run(1)
        check((shoved(g, 4) > 0) == moves, f"a {dx} px empuja={not moves}")
    read = bellows(g, states, -80)
    g.run(1)
    check(read("o_dir") == 0 and shoved(g, 4) == -5, "a su izquierda no sopla hacia ella")
    for dx, moves in ((-83, True), (-84, False)):
        read = bellows(g, states, dx)
        g.run(1)
        check((shoved(g, 4) < 0) == moves, f"a {dx} px empuja={not moves}")
    read = bellows(g, states, -90)
    g.run(1)
    check(shoved(g, 4) == 0, "llega demasiado lejos hacia la derecha")
    read = bellows(g, states, voice=ICE)
    g.run(1)
    check(shoved(g) == 0, "con ICE la mueve")
    read = bellows(g, states)
    g.run(1)
    e["py", 2], e["pvy", 2] = 100, 0
    g.run(1)                                  # queda el empujón del cuadro anterior
    x = e["px", 2]
    g.run(3)
    check(e["px", 2] == x, "empuja por encima de él")
    read = bellows(g, states)
    g.run(1)
    read = bellows(g, states)
    e[e.symbols["o_dir"]] = 0
    g.run(1)
    check(shoved(g) == 0, "sopla por la espalda")
    dies(g, states, LEVEL, "Q", 8, 4)


# ---------------------------------------------------------- X

def baton(g, states, dx=60, beat=12):
    stage(g, states, LEVEL)
    clock(g, 0, beat)
    return foe(g, "X", dx)


def test_baton(g, states):
    """Flota; en el cuarto tiempo señala 30 cuadros y lanza una esquirla recta al pecho a 2,5 px, que agachada se evita."""
    e = g.e
    read = baton(g, states, beat=0)
    ys, pics = set(), set()
    for _ in range(48):
        pinned(g, 1)
        ys.add(read("o_y"))
        pics |= {n for n in ("X0", "X1", "X2") if ms(g, n)}
    check(ys == {read("o_base") - 10, read("o_base") - 8, read("o_base") - 6} and pics == {"X0", "X1"}, f"flota en {ys} con {pics}")
    g.shot("w10-batuta")
    read = baton(g, states)
    n = during(g, read, 1)
    check(n == 30, f"avisa {n}")
    s = shards(g)
    check(len(s) == 1 and s[0][2] == EB_OWN, f"balas {s}")
    x = s[0][0]
    g.run(8)
    check(x - shards(g)[0][0] == 20, f"en 8 cuadros vuela {x - shards(g)[0][0]}")
    read = baton(g, states)
    g.run(5)
    check(ms(g, "X2") and read("o_state") == 1, "no señala")
    g.shot("w10-batuta-senala")
    g.run(27)
    g.shot("w10-esquirla")
    check(ms(g, "splint0"), "no se ve la esquirla")
    g.run(50)
    check(lost(g) == 2, f"la esquirla quita {lost(g)}")
    read = baton(g, states)
    g.run(80, "DOWN")
    check(lost(g) == 0, "le da agachada")
    for dx, fires in ((93, True), (94, False), (-98, True), (-99, False)):
        read = baton(g, states, dx)
        g.run(3)
        check((read("o_state") == 1) == fires, f"a {dx} px señala={read('o_state')}")
        if fires:
            g.run(31)
            v = shards(g)
            x = v[0][0]
            g.run(4)
            check((shards(g)[0][0] < x) == (dx > 0), f"a {dx} px tira hacia el otro lado")
    read = baton(g, states, beat=4)
    g.run(3 * BEAT)
    check(read("o_state") == 0, "señala antes del cuarto tiempo")
    read = baton(g, states)
    pinned(g, 96)
    check(read("o_state") == 0, "repite en el mismo compás")
    pinned(g, 4)
    check(read("o_state") == 1, "no repite al compás siguiente")
    dies(g, states, LEVEL, "X", 6, 3, y=150, o_base=160)


# ---------------------------------------------------------- Y

def choir(g, states, n, dx=(70, 40, 100), bar=2):
    stage(g, states, LEVEL)
    clock(g, bar, 0)
    return [foe(g, "Y", dx[i], slot=i) for i in range(n)]


def move(g, center):
    """Deja el centro del primer enemigo en esa x de la pantalla."""
    s = g.e.symbols
    x = g.e["cam_x", 2] + center - 8
    g.e[s["o_x"]], g.e[s["o_xh"]] = x & 255, x >> 8


def test_choir(g, states):
    """Toman aire 30 cuadros y cantan una sola onda al pecho, a 2,5 px; se evita agachada. Solo cada dos compases."""
    e = g.e
    singers = choir(g, states, 1)
    read = singers[0]
    g.run(3)
    check(read("o_state") == 1 and ms(g, "Y1"), "no toma aire")
    g.shot("w10-corista-aire")
    singers = choir(g, states, 1)
    n = during(g, singers[0], 1)
    check(n == 30, f"toma aire {n}")
    s = shards(g)
    check(len(s) == 1 and s[0][2] == EB_OWN + 1 and singers[0]("o_state") == 2, f"balas {s}")
    x = s[0][0]
    g.run(8)
    check(x - shards(g)[0][0] == 20 and ms(g, "Y2") and ms(g, "chant0"), "la onda o el canto")
    g.shot("w10-corista-canta")
    g.run(20)
    check(singers[0]("o_state") == 0 and ms(g, "Y0"), "no calla")
    choir(g, states, 3, dx=(40, 60, 80))
    g.run(90)
    check(lost(g) == 2, f"la onda quita {lost(g)}")
    choir(g, states, 3, dx=(40, 60, 80))
    g.run(100, "DOWN")
    check(lost(g) == 0, "le da agachada")
    singers = choir(g, states, 1, bar=3)
    g.run(20)
    check(singers[0]("o_state") == 0, "canta en el compás impar")
    for center, sings in ((0, True), (255, True), (-1, False), (256, False)):
        singers = choir(g, states, 1)
        move(g, center)
        g.run(3)
        check((singers[0]("o_state") == 1) == sings, f"con el centro en x={center} de la pantalla: {singers[0]('o_state')}")
    singers = choir(g, states, 1)
    g.run(3)
    move(g, -20)                                            # sale de la pantalla mientras toma aire
    g.run(40)
    check(not shards(g) and singers[0]("o_state") == 0, "canta desde fuera de la pantalla")
    dies(g, states, LEVEL, "Y", 12, 2)
    read = choir(g, states, 1, dx=(-60,))[0]
    g.run(3)
    check(read("o_dir") == 0, "no se vuelve hacia Aria")


def wave(g, states, n, between=None, dx=(100, 70, 40)):
    """Canta un coro de n; devuelve las ondas y lo que recorre la primera."""
    singers = choir(g, states, n, dx)
    pinned(g, 5, py=40)
    if between:
        between(singers)
    for _ in range(40):
        pinned(g, 1, py=40)
        if shards(g):
            break
    s = shards(g)
    if not s:
        return s, 0
    first = last = s[0][0]
    for _ in range(90):
        pinned(g, 1, py=40)
        if not shards(g):
            break
        last = shards(g)[0][0]
    return s, first - last


def test_choir_count(g, states):
    """Con uno la onda llega a 48 px, con dos a 96 y con tres cruza la pantalla; el muerto y el congelado no cuentan."""
    e = g.e
    at = e.symbols

    def kill(singers):
        e[at["o_type"] + 0] = 0

    def freeze(singers):
        e[at["o_ice"] + 0] = 200
    for n, lo, hi in ((1, 40, 50), (2, 87, 98), (3, 150, 300)):
        s, far = wave(g, states, n)
        check(len(s) == 1 and lo <= far <= hi, f"con {n}: {len(s)} ondas y llega a {far}")
    for name, what in (("muerto", kill), ("congelado", freeze)):
        s, far = wave(g, states, 3, what)
        check(len(s) == 1 and 87 <= far <= 98, f"con tres y uno {name}: llega a {far}")
    s, _ = wave(g, states, 1, freeze)
    check(not s, "canta congelado")
    singers = choir(g, states, 2)
    pinned(g, 3)
    e[at["o_ice"]] = 100
    pinned(g, 40)
    check(singers[0]("o_state") == 1, "congelado cambia de estado")
    e[at["o_ice"]] = 0
    pinned(g, 2)
    check(singers[0]("o_state") == 0, "se queda tomando aire al descongelarse")
    # canta el que está a la altura de Aria, aunque haya otro más cerca arriba
    for slot_high in (0, 1):
        stage(g, states, LEVEL, rows_with({(c, 7): "=" for c in range(16, 26)}))
        clock(g, 2, 0)
        foe(g, "Y", 40, y=80, slot=slot_high)
        low = foe(g, "Y", 90, slot=1 - slot_high)
        for _ in range(40):
            pinned(g, 1)
            if shards(g):
                break
        x, y = shards(g)[0][:2]
        check(y == 148 and abs(x - left(low)) < 16, f"la onda sale en ({x - left(low)}, {y})")
    # con dos por encima de Aria, canta el más bajo
    for slot_far in (0, 1):
        stage(g, states, LEVEL)
        clock(g, 2, 0)
        foe(g, "Y", 40, y=40, slot=slot_far)
        foe(g, "Y", 90, y=100, slot=1 - slot_far)
        for _ in range(40):
            pinned(g, 1)
            if shards(g):
                break
        y = shards(g)[0][1]
        check(y > 100, f"con dos arriba canta el de más lejos: onda en y={y}")


# ---------------------------------------------------------- las teclas

def under(g):
    e = g.e
    col = (e["px", 2] + 5) // 16
    return e[0x6000 + col * 16 + 11], col


def test_keys(g, states):
    """En el tramo 1 cada tecla se hunde al pisarla y suelta su nota; fuera de él, no."""
    e = g.e
    e.load(start_level(g, states, LEVEL))
    travel(g, 256 + 24)
    e["py", 2] = FLOOR
    g.e["mus_on"] = 0
    keys, down = w10(g, "BLOCK_keys"), w10(g, "BLOCK_keyd")
    heard = set()
    hold(g, 2)
    block, col = under(g)
    check(block == down and e[w10(g, "tone_t")] > 40, f"no se hunde: {block}")
    y = e[w10(g, "tone_y")]
    g.shot("w10-tecla")
    check(ms(g, "keynote0"), "no sale la nota")
    held = set()
    for _ in range(40):
        hold(g, 1)
        held.add(under(g)[0])
    check(held == {down} and e[w10(g, "tone_y")] < y and e[w10(g, "tone_y")] <= 100, "no se queda hundida, o la nota no sube")
    hold(g, 20)
    check(e[w10(g, "tone_t")] == 0, "quieta repite la nota")
    for _ in range(50):
        e["sfx_on"] = 0
        hold(g, 1, "RIGHT")
        if e["sfx_on"]:
            ptr = e[e.symbols["sfx_ptr"]] | e[e.symbols["sfx_ptr"] + 1] << 8
            heard.add(ptr >> 2)
    check(len(heard) >= 3 and e[0x6000 + col * 16 + 11] == keys, f"{len(heard)} notas y la primera tecla no vuelve")
    e.load(start_level(g, states, LEVEL))
    travel(g, 40)
    e["py", 2] = FLOOR
    hold(g, 10)
    check(under(g)[0] == keys and e[w10(g, "tone_t")] == 0, "se hunde en el tramo 0")


def test_draft(g, states):
    """La toma del tramo 0 sube a Aria entre las columnas 6 y 7, también con ICE; fuera de ellas, no."""
    e = g.e
    for voice, px, up in ((CRIMSON, 91, True), (ICE, 110, True), (CRIMSON, 122, True), (CRIMSON, 90, False), (CRIMSON, 123, False)):
        e.load(start_level(g, states, LEVEL))
        travel(g, px)
        use(g, voice)
        e["py", 2], e["pvy", 2], e["pvx", 2] = FLOOR, 0, 0
        top = climb(g, 60)
        check(top < 65 if up else top == FLOOR, f"con {VOICES[voice]} en x={px} sube hasta {top}")
    e.load(start_level(g, states, LEVEL))
    travel(g, 107)
    e["py", 2], e["pvy", 2], e["pvx", 2] = FLOOR, 0, 0
    ys = []
    for _ in range(400):
        e["invuln"] = 60
        g.run(1)
        ys.append(e["py", 2])
    check(min(ys) > 32 and len(set(ys[100:])) > 4, f"en la toma llega a py={min(ys)} o se queda quieta: {sorted(set(ys[100:]))}")


# ---------------------------------------------------------- la música

def playing(g, frames=200):
    """Qué canales llegan a tener volumen en esos cuadros."""
    on = set()
    for _ in range(frames):
        g.e["invuln"] = 60
        g.run(1)
        on |= {i for i in range(4) if g.e[g.e.symbols["mus_vol"] + i]}
    return on


def test_mute(g, states):
    """Cada baliza calla un canal: arpegio, batería y melodía; queda el bajo. Al reaparecer sigue igual, los efectos se oyen."""
    e = g.e
    want = [{0, 1, 2, 3}, {0, 2, 3}, {0, 2}, {2}]
    for part, channels in enumerate(want):
        e.load(start_level(g, states, LEVEL, checkpoint=part))
        hold(g, 1)
        got = playing(g)
        check(got == channels, f"baliza {part}: suenan {got}")
        g.die()
        check(e["checkpoint"] == part and playing(g) == channels, f"al reaparecer en la {part} cambia")
    check(e["mus_mute"] == 0b1011, "en la antesala no queda solo el bajo")
    tap(g)
    check(e[e.symbols["sfx_on"]] == 1 and e["mus_vol"] == 0, "en el canal mudo no suena el disparo")
    e["lives"] = 1
    g.die()
    got = playing(g, 120) if e["mus_on"] and not e["mus_paused"] else set()   # parada la música, la máscara da igual
    check(e["state"] != PLAY and (e["mus_mute"] == 0 or not got), f"en GAME OVER sigue callada: {e['mus_mute']}, {got}")
    e.load(start_level(g, states, LEVEL, checkpoint=0))
    e["checkpoint"] = 2                                    # al tocar una baliza se calla sin reiniciar la canción
    bar = e["mus_bar"]
    g.run(2)
    check(e["mus_mute"] == 0b1010 and e["mus_bar"] >= bar, f"máscara {e['mus_mute']}")
    g.run(1, "START")
    g.run(20)
    check(e["state"] == MENU, "no abre el menú")
    g.run(1, "START")
    g.run(20)
    check(e["state"] == PLAY and e["mus_mute"] == 0b1010, "tras el menú no sigue igual")
    arena(g, states, LEVEL)
    check(e["mus_mute"] == 0 and playing(g, 300) == {0, 1, 2, 3}, "en el combate no suena entera")
    e.load(start_level(g, states, 7, checkpoint=3))
    check(e["mus_mute"] == 0 and {0, 1, 2} <= playing(g), "calla en otro nivel")
    e.load(states["title"])
    e["checkpoint"], e["world"] = 3, 9
    g.run(2)
    check(e["mus_mute"] == 0, "calla fuera de la partida")


# ---------------------------------------------------------- la arena

def test_arena_map(g, states):
    """El tramo 11, tal como lo cuenta el jefe."""
    e = g.e
    e.load(start_level(g, states, LEVEL, checkpoint=3))
    coll = e.symbols["mt_coll"]
    got = [[e[coll + e[0x6000 + (176 + c) * 16 + r]] for c in range(16)] for r in range(13)]
    for r in range(13):
        for c in range(16):
            tip = r == {1: 2, 4: 4, 7: 6, 10: 4, 13: 2}.get(c if c in (1, 4, 7, 10, 13) else c - 1)
            want = 1 if r >= 11 or c == 15 else 2 if tip or r == 4 and 6 <= c <= 9 else 0
            check(got[r][c] == want, f"arena, columna {c}, fila {r}: {got[r][c]}")
    tiles = {w10(g, "BLOCK_" + n): n for n in ("sky", "keys", "tip_l", "tip_r", "mouth_l", "mouth_r", "lip_l", "lip_r")}
    name = lambda c, r: tiles.get(e[0x6000 + (176 + c) * 16 + r])  # noqa: E731
    for c, top in ((1, 2), (4, 4), (7, 6), (10, 4), (13, 2)):
        check((name(c, top), name(c + 1, top)) == ("tip_l", "tip_r") and name(c, top - 1) == "sky", f"la punta del tubo {c}")
        check([name(c, 8), name(c + 1, 8), name(c, 9), name(c + 1, 9)] == ["mouth_l", "mouth_r", "lip_l", "lip_r"], f"la boca del tubo {c}")
        check(all(name(c, r) != "sky" and name(c + 1, r) != "sky" for r in range(top, 11)), f"el tubo {c} no baja al suelo")
    check(all(name(c, 11) == "keys" for c in range(16)), "el suelo no es de teclas")


def test_tube_lands(g, states):
    """Cada tubo del mapa sube a Aria y la suelta sin que se haga daño."""
    e = g.e
    for chunk, col in ((3, 5), (3, 12), (4, 14)):
        e.load(start_level(g, states, LEVEL))
        for x in [*range(64, chunk * 256 + col * 16 + 3, 4), chunk * 256 + col * 16 + 3]:
            pinned(g, 1, px=x, py=20)                       # travel() borraría los tubos
        e["py", 2], e["pvy", 2], e["invuln"] = FLOOR, 0, 0
        hp, top = e["hp"], FLOOR
        for _ in range(400):
            for i in range(MAX_OBJ):
                if e[e.symbols["o_type"] + i] not in (0, kind("O")):
                    e[e.symbols["o_type"] + i] = 0
            g.run(1)
            top = min(top, e["py", 2])
        check(32 < top < FLOOR - 48 and e["hp"] == hp, f"tubo del tramo {chunk}: sube hasta {top} y queda con {e['hp']} de {hp}")


def test_tips(g, states):
    """En la punta de un tubo dorado, ancho o fino, se está de pie; su cuerpo sigue siendo aire."""
    e = g.e
    coll = e.symbols["mt_coll"]
    for chunk, col, row in ((2, 0, 3), (3, 10, 6)):
        e.load(start_level(g, states, LEVEL))
        travel(g, chunk * 256 + col * 16 + 4)
        e["py", 2] = row * 16 - 28 - 20
        for _ in range(40):
            e["invuln"] = 60
            g.run(1)
        under_feet = chunk * 16 + col
        check(e["py", 2] == row * 16 - 28 and e["grounded"], f"tramo {chunk}: no se queda en la punta, py={e['py', 2]}")
        check(e[coll + e[0x6000 + under_feet * 16 + row + 1]] == 0, f"tramo {chunk}: el cuerpo del tubo no es aire")


GROUPS = [[test_table, test_guard, test_note, test_note_color, test_tube], [test_bellows, test_baton, test_choir, test_choir_count],
          [test_keys, test_draft, test_mute, test_tips, test_tube_lands, test_arena_map]]
