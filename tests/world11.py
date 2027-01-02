"""Los enemigos del nivel 11: capucha, cirio errante, murciélago de campana y corista."""
from foes import *  # noqa: F401,F403

LEVEL = 11
EB_OWN = 3
SEAT = 144                        # y de la capucha sentada con el suelo en la fila 11


def ms(g, name):
    return drawn(g, "world11.ms_" + name)


def clock(g, bar=0, beat=0):
    """El siguiente cuadro abre ese paso de ese compás."""
    e = g.e
    total = (bar * 16 + beat - 1) % 4096
    e["mus_bar"], e["mus_beat"], e["mus_tick"] = total // 16, total % 16, 1


def shards(g):
    s = g.e.symbols
    return [(g.e[s["e_x"] + i] + 256 * g.e[s["e_xh"] + i], g.e[s["e_type"] + i]) for i in range(EBULLETS) if g.e[s["e_type"] + i]]


def test_table(g, states):
    """La caja, la vida y el elemento; al tocar quitan 2, menos la capucha sentada o caída."""
    stage(g, states, LEVEL)
    names = ("box_ox", "box_oy", "box_w", "box_h", "foe_hp", "foe_elem")
    want = {"N": [2, 2, 12, 30, 2, 0], "O": [2, 2, 12, 14, 2, FIRE], "Q": [2, 2, 12, 12, 2, 0], "Y": [2, 2, 12, 30, 2, 0]}
    for letter, row in want.items():
        got = [g.level_data(n, 11)[kind(letter) - 1] for n in names]
        check(got == row, f"{letter} tiene {dict(zip(names, got))}")
    for letter, dmg, fields in (("N", 0, {}), ("N", 0, {"o_state": 3, "o_timer": 60}), ("O", 2, {}), ("Q", 2, {}), ("Y", 2, {})):
        stage(g, states, LEVEL)
        clock(g, 1, 8)
        foe(g, letter, 2, **fields)
        g.run(2)
        check(lost(g) == dmg, f"al tocar {letter} {fields} quita {lost(g)}")


# ---------------------------------------------------------- N

def risen(g, states, dx=-60):
    """Una capucha recién levantada, flotando, con Aria de espaldas."""
    stage(g, states, LEVEL)
    return foe(g, "N", dx, o_state=2, y=SEAT - 16, o_base=SEAT)


def test_hood_wakes(g, states):
    """Sentada respira (un píxel cada segundo); solo se levanta cuando Aria ya la ha pasado, en 30 cuadros, y flota 16 px arriba."""
    for dx in (60, -20, -140):
        stage(g, states, LEVEL)
        read = foe(g, "N", dx)
        g.run(3)
        check(read("o_state") == 0, f"con la capucha a {dx} px se levanta")
    stage(g, states, LEVEL)
    foe(g, "N", 60)
    g.run(2)
    seen = watch(g, ("N0", "N1"), 140)
    check(seen == {"N0", "N1"}, f"al respirar se ve {seen}")
    g.shot("w11-capucha-sentada")
    stage(g, states, LEVEL)
    read = foe(g, "N", -60)
    n = during(g, read, 1)
    check(n == 30 and read("o_state") == 2 and read("o_y") == SEAT - 16, f"se levanta en {n} y queda en y={read('o_y')}")
    x = left(read)
    g.run(20)
    check(left(read) - x == 20, f"flota {left(read) - x} px en 20 cuadros")
    check(ms(g, "N2") or ms(g, "N3"), "no se ve flotando")
    g.shot("w11-capucha-flota")


def test_hood_chase(g, states):
    """A quien anda sin pararse no la alcanza; si toca a Aria quita 2 y se aparta 32 px."""
    read = risen(g, states)
    px = g.e["px", 2]
    before = px - left(read)
    g.run(60, "RIGHT")
    after = g.e["px", 2] - left(read)
    check(g.e["px", 2] > px and after > before and lost(g) == 0, f"andando: de {before} a {after} px, pierde {lost(g)}")
    read = risen(g, states, -14)
    x = left(read)
    for _ in range(12):
        g.run(1)
        if lost(g):
            break
    g.run(1)
    gap = g.e["px", 2] - left(read)
    check(lost(g) == 2 and 32 <= gap <= 48, f"al tocar quita {lost(g)} y queda a {gap} px (salió de {g.e['px', 2] - x})")


def test_hood_rag(g, states):
    """Mirarla la tira 60 cuadros; al levantarse otra vez aguanta 60 cuadros aunque la miren."""
    read = risen(g, states)
    g.e["facing"] = 1
    g.run(1)
    check(read("o_state") == 3 and read("o_y") == SEAT, f"mirada: estado {read('o_state')}, y={read('o_y')}")
    g.run(2)
    check(ms(g, "N4"), "no cae como un trapo")
    g.shot("w11-capucha-trapo")
    read = risen(g, states)
    g.e["facing"] = 1
    n = during(g, read, 3)
    check(n == 60 and read("o_state") == 1, f"cae {n} y pasa a {read('o_state')}")
    frames = 0
    while read("o_state") != 3 and frames < 200:
        g.e["facing"], g.e["invuln"] = 1, 60
        g.run(1)
        frames += 1
    check(89 <= frames <= 91, f"mirada al levantarse aguanta {frames} cuadros (30 de levantarse y 60)")


# ---------------------------------------------------------- O

def test_candle(g, states):
    """Anda a 1 px por cuadro; cerca, se encoge 24 cuadros y salta 48 px hacia Aria."""
    stage(g, states, LEVEL)
    read = foe(g, "O", 100)
    g.run(2)
    x = left(read)
    g.run(20)
    check(x - left(read) == 20 and (ms(g, "O0") or ms(g, "O1")), f"anda {x - left(read)} px en 20 cuadros")
    g.shot("w11-cirio")
    stage(g, states, LEVEL)
    read = foe(g, "O", 60)
    g.run(3)
    check(read("o_state") == 1 and ms(g, "O2"), "no se encoge")
    g.shot("w11-cirio-encogido")
    stage(g, states, LEVEL)
    read = foe(g, "O", 60)
    n = during(g, read, 1)
    x, top = left(read), read("o_y")
    for _ in range(60):
        g.e["invuln"] = 60
        g.run(1)
        top = min(top, read("o_y"))
        if read("o_state") == 0:
            break
    check(n == 24 and 46 <= x - left(read) <= 50 and read("o_y") == 160 and top < 140,
          f"encogido {n}, salta {x - left(read)} px, sube hasta y={top} y cae en y={read('o_y')}")
    pen(g, states, LEVEL, "O", 160, 200, (-8, 4), (28, 40))
    elements(g, states, LEVEL, "O", 6)
    dies(g, states, LEVEL, "O", 6, 2)


# ---------------------------------------------------------- Q

def test_bat(g, states):
    """El murciélago se balancea 20 cuadros, cae 24 px y se va en zigzag hacia Aria."""
    stage(g, states, LEVEL)
    read = foe(g, "Q", 80, y=128)
    g.run(30)
    check(read("o_state") == 0 and ms(g, "Q2"), "se despierta de lejos")
    stage(g, states, LEVEL)
    read = foe(g, "Q", 50, y=100)
    n = during(g, read, 1)
    check(n == 20, f"se balancea {n}")
    g.run(12)
    check(read("o_y") == 124 and read("o_state") == 3, f"cae hasta y={read('o_y')}")
    x = left(read)
    ys = []
    for _ in range(40):
        g.e["invuln"] = 60
        g.run(1)
        ys.append(read("o_y"))
    check(left(read) == x - 40 and max(ys) - min(ys) >= 12 and (ms(g, "Q0") or ms(g, "Q1")), f"zigzag {x - left(read)} px, y de {min(ys)} a {max(ys)}")
    g.shot("w11-murcielago")
    for _ in range(120):             # al dejarla atrás vuelve, una sola vez y avisando
        g.e["invuln"] = 60
        g.run(1)
        if read("o_state") == 1:
            break
    n = during(g, read, 1)
    g.e["invuln"] = 60
    g.run(16)
    x = left(read)
    g.e["invuln"] = 60
    g.run(20)
    check(n == 24 and left(read) == x + 20 and read("o_aux") == 1, f"vuelta: avisa {n}, va {left(read) - x} px")
    dies(g, states, LEVEL, "Q", 6, 2, y=128)


# ---------------------------------------------------------- Y

def choir(g, states, n, dx=(70, 40, 100), bar=2):
    stage(g, states, LEVEL)
    clock(g, bar, 0)
    return [foe(g, "Y", dx[i], slot=i) for i in range(n)]


def reach(g, states, n):
    """Lo que recorre la onda de un coro de n."""
    choir(g, states, n, (100, 70, 40))
    for _ in range(45):
        pinned(g, 1, py=40)
        if shards(g):
            break
    check(len(shards(g)) == 1 and shards(g)[0][1] == EB_OWN, f"con {n}: balas {shards(g)}")
    first = last = shards(g)[0][0]
    for _ in range(90):
        pinned(g, 1, py=40)
        if not shards(g):
            break
        last = shards(g)[0][0]
    return first - last


def test_choir(g, states):
    """Toman aire 30 cuadros y cantan una sola onda: con uno llega a 48 px, con dos a 96 y con tres cruza. Agachada no da."""
    read = choir(g, states, 1)[0]
    g.run(3)
    check(read("o_state") == 1 and ms(g, "Y1"), "no toma aire")
    g.shot("w11-corista-aire")
    read = choir(g, states, 1)[0]
    n = during(g, read, 1)
    check(n == 30 and len(shards(g)) == 1 and read("o_state") == 2, f"toma aire {n}, balas {shards(g)}")
    g.run(8)
    check(ms(g, "Y2") and ms(g, "chant0"), "la onda o el canto")
    g.shot("w11-corista-canta")
    g.run(20)
    check(read("o_state") == 0 and ms(g, "Y0"), "no calla")
    got = [reach(g, states, n) for n in (1, 2, 3)]
    check(40 <= got[0] <= 50 and 87 <= got[1] <= 98 and got[2] >= 150, f"las ondas llegan a {got}")
    choir(g, states, 3, dx=(40, 60, 80))
    g.run(90)
    check(lost(g) == 2, f"la onda quita {lost(g)}")
    choir(g, states, 3, dx=(40, 60, 80))
    g.run(100, "DOWN")
    check(lost(g) == 0, "le da agachada")
    choir(g, states, 3, dx=(40, 60, 80))
    g.e["level_vars", 2] = 1 << 8        # la anterior salió al pecho: esta va a los pies
    g.run(100, "DOWN")
    check(lost(g) == 2, f"la onda baja quita {lost(g)}")
    read = choir(g, states, 1, bar=3)[0]
    g.run(20)
    check(read("o_state") == 0, "canta en el compás impar")
    dies(g, states, LEVEL, "Y", 12, 2)


def test_voices(g, states):
    for letter, y in (("N", None), ("Q", 128), ("Y", None)):
        elements(g, states, LEVEL, letter, 12 if letter != "Q" else 6, y=y)
    dies(g, states, LEVEL, "N", 12, 2)


GROUPS = [[test_table, test_hood_wakes, test_hood_chase], [test_hood_rag, test_candle], [test_bat, test_choir, test_voices]]
