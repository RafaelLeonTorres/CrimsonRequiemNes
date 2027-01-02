"""Los enemigos del nivel 14, las páginas que flotan y la paleta que aclara con la subida."""
from foes import *  # noqa: F401,F403
import doors

LEVEL = 14
EB_OWN = 3
BAR = 16 * 7                        # cuadros de un compás de LUX
CYCLE = 2 * BAR
HIGH = 100                          # y de la que cuelga el ángel: su caja queda por encima de Aria


def ms(g, name):
    return drawn(g, "world14.ms_" + name)


def clock(g, bar=0, beat=0):
    """El siguiente cuadro abre ese paso de ese compás."""
    e = g.e
    total = (bar * 16 + beat - 1) % 4096
    e["mus_bar"], e["mus_beat"], e["mus_tick"] = total // 16, total % 16, 1


def signed(value):
    return value - 256 if value > 127 else value


# ---------------------------------------------------------- E y X: los del nivel 10

def test_guard(g, states):
    """La guardia anda con su escudo, lo de frente rebota, un especial se lo rompe y muere con 3."""
    stage(g, states, LEVEL)
    read = foe(g, "E", 70)
    x = left(read)
    check(watch(g, ("E_body0", "E_body1"), 40) == {"E_body0", "E_body1"}, "no anda")
    check(10 <= x - left(read) <= 20 and ms(g, "E_shield") and read("o_elem") == 0, f"anda {x - left(read)}")
    shoot(g, read, 16)
    check(read("o_hp") == 3, "el escudo no para el disparo de frente")
    g.run(20)
    use(g, CRIMSON)
    put_shot(g.e, 0, 3, left(read) - 12, read("o_y") + 12)          # el cargado
    g.run(10)
    check(read("o_state") == 1, "el especial no le rompe el escudo")
    g.run(30)
    check(not ms(g, "E_shield"), "sigue con escudo")
    n = hits_to_kill(g, read, "E", 16)
    check(n <= 3 and read("o_type") != kind("E"), f"aguanta {n}")


def shards(g):
    s = g.e.symbols
    return [(g.e[s["e_x"] + i] + 256 * g.e[s["e_xh"] + i], g.e[s["e_y"] + i], g.e[s["e_type"] + i])
            for i in range(EBULLETS) if g.e[s["e_type"] + i]]


def baton(g, states, dx=60, beat=12):
    stage(g, states, LEVEL)
    clock(g, 0, beat)
    return foe(g, "X", dx)


def test_baton(g, states):
    """Flota; en el cuarto tiempo señala 30 cuadros y lanza una esquirla recta al pecho, que agachada se evita."""
    read = baton(g, states, beat=0)
    ys, pics = set(), set()
    for _ in range(56):
        pinned(g, 1)
        ys.add(read("o_y"))
        pics |= {n for n in ("X0", "X1", "X2") if ms(g, n)}
    base = read("o_base")
    check(ys == {base - 10, base - 8, base - 6} and pics == {"X0", "X1"}, f"flota en {ys} con {pics}")
    read = baton(g, states, 90)        # lejos: la primera sigue en vuelo cuando sale la segunda
    g.run(1)
    n = 0
    while not shards(g) and n < 40:
        g.run(1)
        n += 1
    s = shards(g)
    check(len(s) == 1 and s[0][2] == EB_OWN and read("o_state") == 1, f"balas {s}")
    x, y = s[0][0], s[0][1]
    g.run(8)
    check(x - shards(g)[0][0] == 20, f"en 8 cuadros vuela {x - shards(g)[0][0]}")
    n = during(g, read, 1)
    ys = sorted(e[1] for e in shards(g))
    check(len(ys) == 2 and ys[1] - ys[0] == 16 and n == 16, f"segunda esquirla: {ys} a los {n + 8}")
    read = baton(g, states)
    g.run(5)
    check(ms(g, "X2") and read("o_state") == 1, "no señala")
    g.run(27)
    check(ms(g, "splint0"), "no se ve la esquirla")
    g.run(50)
    check(lost(g) == 2, f"la esquirla quita {lost(g)}")
    read = baton(g, states)
    g.run(54, "DOWN")
    check(lost(g) == 0, "la primera le da agachada")
    g.run(40, "DOWN")
    check(lost(g) == 2, f"la segunda pasa por debajo: {lost(g)}")
    for dx, fires in ((93, True), (94, False), (-98, True), (-99, False)):
        read = baton(g, states, dx)
        g.run(3)
        check((read("o_state") == 1) == fires, f"a {dx} px señala={read('o_state')}")
    read = baton(g, states, beat=4)
    g.run(3 * 7)
    check(read("o_state") == 0, "señala antes del cuarto tiempo")


# ---------------------------------------------------------- N, ángel

def angel(g, states, dx=60, y=HIGH):
    stage(g, states, LEVEL)
    return foe(g, "N", dx, y)


def test_angel(g, states):
    """Espera plegado; abre las alas 30 cuadros y cruza en 64 hasta el otro lado, en arco hasta el pecho."""
    e = g.e
    # el borde: a 79 px de centro a centro abre, a 80 no
    for dx, opens in ((77, True), (78, False), (-82, True), (-83, False)):
        read = angel(g, states, dx)
        g.run(2)
        check((read("o_state") == 1) == opens, f"a {dx} px: estado {read('o_state')}")
    read = angel(g, states, 100)
    g.run(30)
    check(read("o_state") == 0 and ms(g, "N0") and read("o_y") == HIGH, "no espera plegado")
    read = angel(g, states)
    g.run(3)
    check(ms(g, "N1") and not ms(g, "N0"), "el aviso no abre las alas")
    read = angel(g, states)
    n = during(g, read, 1)
    check(n == 30, f"avisa {n}")
    x = left(read)
    check(ms(g, "N2") or watch(g, ("N2",), 2), "no cruza tendido")
    ys, n = [], 0
    read = angel(g, states)
    during(g, read, 1)
    start, px = left(read), e["px", 2]
    while read("o_state") == 2 and n < 100:
        e["invuln"] = 60
        g.run(1)
        ys.append(read("o_y"))
        n += 1
    check(n == 64, f"vuela {n} cuadros")
    gone, gap = start - left(read), start + 8 - (px + 5)
    check(abs(gone - 2 * gap) <= 3, f"cruza {gone} px estando a {gap}")
    check(read("o_y") == HIGH and read("o_dir") == 0, "no vuelve arriba mirando a Aria")
    low = e["py", 2] - 20
    check(max(ys) in (low - 1, low), f"baja hasta {max(ys)}, el pecho pide {low}")
    check(ys[15] > HIGH + (low - HIGH) // 2 and ys[0] < HIGH + 8, f"no es un arco: {ys[::8]}")
    # descansa 40 antes de volver a abrir
    n = during(g, read, 0)
    check(n == 40 + 1, f"descansa {n}")


def test_angel_dodge(g, states):
    """De pie quita 2; agachada pasa por encima. Cruza también hacia la derecha, y con ella muy cerca se va 96 px."""
    for dx in (60, -60):
        angel(g, states, dx)
        g.run(100)
        check(lost(g) == 2, f"desde {dx} quita {lost(g)}")
        angel(g, states, dx)
        g.run(100, "DOWN")
        check(lost(g) == 0, f"desde {dx} le da agachada ({lost(g)})")
    for dx in (20, -20):
        read = angel(g, states, dx)
        during(g, read, 1)
        start = left(read)
        pinned(g, 64)
        gone = start - left(read)
        check(gone == (96 if dx > 0 else -96), f"cerca, desde {dx}, cruza {gone}")
    read = angel(g, states)
    for _ in range(100):                                        # Aria volando pegada al techo: no se tira hacia abajo
        g.e["py", 2], g.e["pvy", 2], g.e["invuln"] = 8, 0, 60
        g.run(1)
        check(read("o_y") == HIGH, f"con Aria arriba baja a {read('o_y')}")
    # en el cruce de pantalla (x = 1024) llega igual
    stage(g, states, LEVEL)
    travel(g, 1024 - 30)
    hold(g, 60)
    g.e["invuln"], g.e["hp"] = 0, g.e["max_hp"]
    read = foe(g, "N", 60, HIGH)
    during(g, read, 1)
    start = left(read)
    check(start > 1024, "no está al otro lado del borde")
    pinned(g, 64)
    check(100 <= start - left(read) <= 130, f"en el borde cruza {start - left(read)}")


def test_angel_hits(g, states):
    dies(g, states, LEVEL, "N", 16, 3)
    elements(g, states, LEVEL, "N", 16)
    check(g.level_data("foe_elem", 11)[kind("N") - 1] == WIND, "el ángel es de WIND")


# ---------------------------------------------------------- O, página que corta

def leaf(g, states, dx=90, y=120):
    stage(g, states, LEVEL)
    return foe(g, "O", dx, y)


def test_leaf(g, states):
    """Cruza a 1,5 px por cuadro hacia Aria, con 16 px de zigzag, cuando se la ve; de un toque se rompe."""
    for dx, moves in ((117, True), (118, False), (-122, True), (-123, False)):      # a 119 y 120 px de centro a centro
        read = leaf(g, states, dx)
        g.run(3)
        check((read("o_state") == 1) == moves, f"a {dx} px: estado {read('o_state')}")
    for dx in (90, -90):
        read = leaf(g, states, dx)
        g.run(1)
        x, ys = left(read), []
        for _ in range(64):
            g.e["invuln"] = 60
            g.run(1)
            ys.append(read("o_y"))
        check(x - left(read) == (96 if dx > 0 else -96), f"desde {dx} avanza {x - left(read)}")
        check(min(ys) == 112 and max(ys) == 127, f"zigzag de {min(ys)} a {max(ys)}")
        check(ys[:32] == ys[32:] and len({ys[i] for i in range(0, 32, 2)}) > 8, f"no es un zigzag: {ys[:32]}")
    leaf(g, states)
    check(watch(g, ("O0", "O1"), 40) == {"O0", "O1"}, "no gira")
    leaf(g, states, 60, 150)
    g.run(60)
    check(lost(g) == 2, f"quita {lost(g)}")
    dies(g, states, LEVEL, "O", 8, 1, y=150)


# ---------------------------------------------------------- M, páginas que flotan

def page(g, states, number, bar=0, beat=0, dx=60, y=150):
    """Una página (su número en el mapa decide cuánto sube y su desfase), con el compás a punto."""
    stage(g, states, LEVEL)
    clock(g, bar, beat)
    return put_enemy(g, kind("M"), g.e["px", 2] + dx, y, 0, o_aux=number, o_spawn=0xFE)


def cycle(g, read, frames=CYCLE):
    ys = []
    for _ in range(frames):
        g.e["invuln"] = 60
        g.run(1)
        ys.append(150 - read("o_y"))
    return ys


def test_pages(g, states):
    """Suben y bajan con el compás: 32 px (las dos primeras, 16), y cada dos compases repiten."""
    base = None
    for number, rise in ((1, 16), (3, 32), (5, 32)):
        read = page(g, states, number)
        ys = cycle(g, read, 2 * CYCLE)
        check(min(ys) == 0 and max(ys) == rise, f"la {number} va de {min(ys)} a {max(ys)}")
        check(ys[:CYCLE] == ys[CYCLE:], f"la {number} no repite cada dos compases")
        check(all(abs(a - b) <= 1 for a, b in zip(ys, ys[1:])), f"la {number} da un salto")
        check(ys.count(0) >= 46 and ys.count(rise) >= 46, f"la {number} no para en las puntas: {ys.count(0)} y {ys.count(rise)}")
        base = ys if number == 3 else base
    # desfases: la 2 y la 4 van al revés que la 1 y la 3; la 6 y la 7, a un tercio y dos
    for number, shift in ((4, BAR), (6, 75), (7, 150)):
        got = cycle(g, page(g, states, number))
        want = cycle(g, page(g, states, 5))
        check(got == want[shift:] + want[:shift], f"la {number} no va {shift} cuadros por delante")
    check(base[:20] == [0] * 20 and base[BAR - 10:BAR] == [32] * 10, "no sube en el primer compás")


def test_page_ride(g, states):
    """Se pisa por los 32 px de la caja y lleva a Aria; los disparos no la ven y no quita nada."""
    e = g.e
    stage(g, states, LEVEL)
    clock(g, 0, 0)
    px = e["px", 2]
    read = put_enemy(g, kind("M"), px - 26, e["py", 2] + 28, 0, o_aux=3, o_spawn=0xFE)
    g.run(BAR)
    check(e["py", 2] + 28 == read("o_y") and e["px", 2] == px and lost(g) == 0, f"no la lleva: {e['py', 2]} sobre {read('o_y')}")
    check(ms(g, "M0") or ms(g, "M1"), "no se ve")
    check(watch(g, ("M0", "M1"), 40) == {"M0", "M1"}, "no aletea")
    xs = sorted(x for x, _, _ in oam(g, "M0") or oam(g, "M1"))
    check(xs[-1] - xs[0] == 16, f"dibujo de {xs[-1] - xs[0] + 8} px")
    put_shot(e, 0, 1, left(read) - 10, read("o_y"))
    g.run(12)
    check(read("o_type") == kind("M"), "un disparo la mata")


# ---------------------------------------------------------- la subida

TIERS = [bytes.fromhex(h.replace(" ", "")) for h in ("061626 071737 070615", "071727 182838 070815",
                                                     "172737 182830 071715", "273730 172830 081828")]


def colors(g, name="pal_buf"):
    at = g.e.symbols[name]
    return bytes(g.e[at + i] for i in range(32))


def backgrounds(g, name="pal_buf"):
    pal = colors(g, name)
    return pal[1:4] + pal[5:8] + pal[9:12]


def test_climb(g, states):
    """Cada tres tramos, otra paleta: según el centro de la pantalla, subiendo y bajando, sin tocar marcador ni sprites."""
    e = g.e
    e.load(start_level(g, states, LEVEL))
    check(backgrounds(g) == TIERS[0], f"empieza con {backgrounds(g).hex()}")
    rest = colors(g)[12:]
    # el centro de la pantalla es Aria, o 10 px de ella: se mira a 40 px de cada borde y en cada tramo
    looks = []                                                  # y que llega a la pantalla, no solo a la memoria
    for chunk in (1, 4, 7, 10):
        travel(g, chunk * 256 + 128)
        hold(g, 4)
        shot = e.image().convert("RGB")
        looks.append(set(shot.crop((0, shot.height - 24, shot.width, shot.height)).getdata()))
    check(all(looks[i] != looks[j] for i in range(4) for j in range(i)), "la pantalla no cambia de color")
    e.load(start_level(g, states, LEVEL))
    seen = []
    for chunk in list(range(11)) + list(range(9, -1, -1)):
        travel(g, max(chunk * 256 + 128, 60))
        hold(g, 2)
        want = TIERS[min(chunk // 3, 3)]
        check(backgrounds(g) == want and backgrounds(g, "pal_target") == want, f"tramo {chunk}: {backgrounds(g).hex()}")
        check(colors(g)[12:18] == rest[:6] and colors(g)[19:] == rest[7:], f"tramo {chunk}: cambia marcador o sprites")
        seen.append(chunk)
    for tier, edge in enumerate((3 * 256, 6 * 256, 9 * 256)):
        for x, want in ((edge + 40, tier + 1), (edge - 40, tier), (edge + 40, tier + 1)):
            travel(g, x)
            hold(g, 2)
            check(backgrounds(g) == TIERS[want], f"en x={x}: {backgrounds(g).hex()}")
        for _ in range(300):                                    # el centro, justo en el borde
            if e["cam_x", 2] + 128 <= edge:
                break
            travel(g, e["px", 2] - 1)
        hold(g, 2)
        check(e["cam_x", 2] + 128 == edge and backgrounds(g) == TIERS[tier + 1], f"borde {edge}: cámara {e['cam_x', 2]}")
        for _ in range(8):
            if e["cam_x", 2] + 128 < edge:
                break
            travel(g, e["px", 2] - 1)
        hold(g, 2)
        check(e["cam_x", 2] + 128 == edge - 1 and backgrounds(g) == TIERS[tier], f"borde {edge} - 1: {backgrounds(g).hex()}")


def test_climb_back(g, states):
    """Al reaparecer en cada baliza y al volver del menú, la paleta de ese sitio, ya puesta al encenderse la pantalla."""
    e = g.e
    for part, tier in ((0, 0), (1, 1), (2, 2), (3, 3)):
        e.load(start_level(g, states, LEVEL, checkpoint=part))
        check(backgrounds(g) == TIERS[tier], f"baliza {part}: {backgrounds(g).hex()}")
        g.die()
        check(backgrounds(g, "pal_target") == TIERS[tier], f"tras morir en la baliza {part}: {backgrounds(g, 'pal_target').hex()}")
        g.run(30)
        check(backgrounds(g) == TIERS[tier], f"tras morir en la baliza {part}: {backgrounds(g).hex()}")
    e.load(start_level(g, states, LEVEL, checkpoint=2))
    for _ in range(2):
        hold(g, 2, "START")
        hold(g, 30)
    check(e["state"] == PLAY and backgrounds(g) == TIERS[2], f"tras el menú: {backgrounds(g).hex()}")


# ---------------------------------------------------------- la sala de los portales

ROOM = 10 * 256                     # x del tramo 10
PORTAL_COL = (1, 3, 5, 7, 9, 2, 4, 6, 8)
STAND = (100,) * 5 + (148,) * 4     # y de Aria ante cada uno: en la repisa o en el suelo
TOP = (5,) * 5 + (8,) * 4           # fila del arco
ALL = 0x1FF
FINAL = [(c, r) for c in (13, 14, 15) for r in (7, 8, 9, 10)]


def block(g, col, row):
    name = g.e[g.e.symbols["level_ram"] + (160 + col) * 16 + row]
    return next(k[len("world14.BLOCK_"):] for k, v in g.e.symbols.items() if k.startswith("world14.BLOCK_") and v == name)


def sealed(g, value=None):
    at = g.e.symbols["sealed"]
    if value is not None:
        g.e[at], g.e[at + 1] = value & 255, value >> 8
    return g.e[at] | g.e[at + 1] << 8


def room(g, states, done=0):
    """En la baliza de la sala, con esos jefes ya vencidos cuando se carga el nivel."""
    new_game(g, states, NORMAL)
    g.e["world"], g.e["reach"], g.e["checkpoint"] = LEVEL - 1, LEVEL - 1, 3
    sealed(g, done)
    wait_play(g)
    g.run(90)
    return g.e


def stand(g, x, y):
    e = g.e
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = x, y, 0, 0
    hold(g, 30)
    check((e["px", 2], e["py"], e["grounded"]) == (x, y, 1), f"Aria no se tiene en ({x - ROOM}, {y}): {e['px', 2] - ROOM}, {e['py']}")


def before(g, i):
    stand(g, ROOM + PORTAL_COL[i] * 16 + 11, STAND[i])


def frame_of(g, i):
    return [block(g, PORTAL_COL[i] + c, TOP[i] + r) for r in (0, 2) for c in (0, 1)]


def names(i, state):
    low = "l" if i >= 5 else ""
    return [f"{low}{state}_tl", f"{low}{state}_tr", f"{state}_bl", f"{state}_br"]


def test_portals(g, states, which=range(5)):
    """Cada portal enciende su marco, ARRIBA entra en la arena de su jefe y al vencerlo se vuelve ante él, sellado."""
    e, done = room(g, states), 0
    lives = e["lives"]
    for i in which:
        before(g, i)
        seen = set()
        for _ in range(64):
            g.run(1)
            seen.add(tuple(frame_of(g, i)))
            if frame_of(g, i) == names(i, "lit"):
                g.shot(f"portal_{i + 1}")
        check(seen == {tuple(names(i, "lit")), tuple(names(i, "shut"))}, f"portal {i + 1}: el marco no brilla {seen}")
        hold(g, 90, "A")                # salta y cae sin soltar A
        e["px", 2], e["py", 2] = ROOM + PORTAL_COL[i] * 16 + 11, STAND[i]
        hold(g, 30, "A")
        check((e["grounded"], e["py"]) == (1, STAND[i]), f"portal {i + 1}: no vuelve ante él")
        hold(g, 4, "A", "UP")
        check(not e["loan"], f"portal {i + 1}: con A pulsada también entra")
        hold(g, 60)
        before(g, i)
        e.press("UP", 2)
        for _ in range(600):
            e["invuln"] = 60
            g.run(1)
            if e["boss_state"] > B_INTRO:
                break
        check((e["loan"], e["prg_b"]) == (i + 1, 16 + i) and e["boss_state"] > B_INTRO, f"portal {i + 1}: préstamo {e['loan']}, estado {e['boss_state']}")
        check(e["boss_hp"] == e["boss_half"] * 10, f"portal {i + 1}: el jefe prestado llega con {e['boss_hp']} de vida")   # cinco octavos
        doors.fell(g)
        g.run(100)
        done |= 1 << i
        got = (sealed(g), e["world"], e["px", 2], e["py"], e["lives"], e["hp"] == e["max_hp"], e["arena_locked"])
        check(got == (done, LEVEL - 1, ROOM + PORTAL_COL[i] * 16 + 11, STAND[i], lives, True, 0), f"portal {i + 1}: al volver {got}")
        check(frame_of(g, i) == names(i, "shut"), f"portal {i + 1}: no queda apagado {frame_of(g, i)}")
        check(block(g, PORTAL_COL[i], TOP[i] + 1) == f"s{i + 1}l", f"portal {i + 1}: el emblema no se apaga")
        g.shot(f"sealed_{i + 1}")
        e.press("UP", 30)
        check(not e["loan"], f"portal {i + 1}: sellado y aún deja entrar")


def test_portals_low(g, states):
    """Los cuatro de abajo."""
    test_portals(g, states, range(5, 9))


def final_state(g):
    kinds = {block(g, c, r).split("_")[0] for c, r in FINAL}
    check(len(kinds) == 1, f"el portal final está a medias: {kinds}")
    return kinds.pop()


def walk_right(g, frames=90):
    e = g.e
    stand(g, ROOM + 12 * 16, 148)
    for _ in range(frames):
        e["invuln"] = 60
        g.run(1, "RIGHT")
    return e["px", 2] - ROOM


def test_final_shut(g, states):
    """Con uno solo sin vencer, sea cual sea, el portal final está apagado y no se pasa."""
    for i in range(9):
        room(g, states, ALL ^ 1 << i)
        check(final_state(g) == "shutfin", f"sin el {i + 1}: está abierto")
        x = walk_right(g)
        check(x <= 13 * 16 - 10, f"sin el {i + 1}: se cruza (x {x})")
    g.shot("final_shut")


def test_final_open(g, states):
    """Con los nueve, abierto desde que carga el nivel, y andando se llega a la arena del jefe final."""
    e = room(g, states, ALL)
    check(final_state(g) == "openfin", "con los nueve sigue cerrado")
    g.shot("final_open")
    walk_right(g)
    for _ in range(600):
        e["invuln"] = 60
        g.run(1, "RIGHT")
        if e["boss_state"]:
            break
    check(e["boss_state"] and e["arena_locked"], f"no se llega a la arena (x {e['px', 2]})")


def test_final_lights(g, states):
    """Al volver del noveno se enciende a la vista, con destello y sonido; muriendo luego, sigue abierto."""
    e = room(g, states, ALL ^ 0x100)
    before(g, 8)
    e.press("UP", 2)
    g.run(120)
    doors.fell(g)
    while e["at_door"]:             # hasta que la etapa vuelve a estar cargada
        g.run(1)
    g.run(25)
    check(final_state(g) == "shutfin", "se abre antes de que se vea")
    white = False
    for _ in range(90):
        g.run(1)
        if not white and e[e.symbols["pal_buf"] + 1] == 0x30:
            white = True
            check(final_state(g) == "openfin", "el destello no lo abre")
    check(white and final_state(g) == "openfin", f"destello {white}, portal {final_state(g)}")
    pal = e.symbols["pal_buf"]
    check(all(e[pal + i] == e[e.symbols["pal_target"] + i] for i in range(16)), "el destello no se quita")
    g.shot("final_lit")
    g.die()
    g.run(30)
    check(sealed(g) == ALL and final_state(g) == "openfin", "al morir se cierra")


def test_portal_death(g, states):
    """Morir dentro cuesta una vida y devuelve a la baliza de la sala; lo sellado sigue sellado."""
    e = room(g, states, 0b10)
    lives, beacon = e["lives"], e["px", 2]
    before(g, 6)
    e.press("UP", 2)
    g.run(120)
    check(e["loan"] == 7, "no entra")
    g.die()
    g.run(30)
    got = (e["loan"], sealed(g), e["lives"], e["checkpoint"], e["px", 2])
    check(got == (0, 0b10, lives - 1, 3, beacon), f"al morir dentro: {got}")
    check(frame_of(g, 1) == names(1, "shut") and frame_of(g, 6) == names(6, "door"), "los marcos no se reponen")


def test_nook(g, states):
    """Del hueco del corazón, en el tramo 2, se sale dejándose caer por la izquierda."""
    e = g.e
    e.load(start_level(g, states, 14))
    travel(g, 600)
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = 704, 36, 0, 0
    g.run(40)
    check(e["grounded"] and e["py"] < 60, f"no se queda en la repisa (y {e['py']})")
    e["invuln"] = 200
    g.run(60, "LEFT")
    check(e["py"] > 100, f"encerrada en ({e['px', 2]}, {e['py']})")


GROUPS = [[test_nook, test_guard, test_baton, test_angel, test_angel_dodge], [test_angel_hits, test_leaf, test_pages, test_page_ride], [test_climb, test_climb_back], [test_portals, test_portal_death], [test_portals_low], [test_final_shut, test_final_open, test_final_lights]]
