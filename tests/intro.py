"""Lo que se mueve en las seis escenas de la intro y en la de las voces, y en qué orden."""
from game import *  # noqa: F401,F403

SINGERS = [32, 64, 96, 128, 160, 192]          # x de cada cantora; la última es Aria
SENTINELS = [16, 64, 112, 160, 208]
VOICE_COLOR = (0x27, 0x21, 0x2A, 0x38, 0x12)      # fuego, hielo, viento, trueno, agua
RED = 0x16                                        # el vestido de siempre


def sprites(e, pal=None):
    """[(x, línea de arriba, dibujo, atributos)] de los que se ven, todos o los de esa paleta."""
    oam = e.ram[0x200:0x300]
    return [(oam[i + 3], oam[i] + 1, oam[i + 1], oam[i + 2]) for i in range(0, 256, 4) if oam[i] < 239 and pal in (None, oam[i + 2] & 3)]


def pixel(img, x, y):
    return img.getpixel((x - (256 - img.width) // 2, y - (240 - img.height) // 2))


def sounding(e):
    at = e.symbols["sfx_on"]
    return any(e.ram[at:at + 2])


def voice_rgb(g, states):
    """El color de cada voz tal como se ve: el vestido de las cinco cantoras."""
    open_scene(g, states, "intro1")
    g.run(2)
    img = g.e.image()
    return [pixel(img, x + 7, 128 + 17) for x in SINGERS[:5]]


def test_choir(g, states):
    """Seis notas, cada una de su color, que salen de izquierda a derecha, suben y se apagan; la última, la roja de Aria."""
    voices = voice_rgb(g, states)
    open_scene(g, states, "intro1")
    e = g.e
    order, seen, colors, mouths = [], {}, {}, set()
    while e["sc_t", 2] < 415:
        g.run(1)
        now = sprites(e)
        for x, y, tile, attr in now:
            if y >= 128:
                if x == 195 or x < 190 and 132 <= y < 140:      # las bocas
                    mouths.add(next(i for i, s in enumerate(SINGERS) if s <= x < s + 24))
                elif x >= 192:
                    assert attr & 0x40, "Aria no mira hacia las otras"
                continue
            i = next(i for i, s in enumerate(SINGERS) if s <= x < s + 24)
            if i not in seen:
                order.append(i)
                seen[i] = []
                assert sounding(e), f"la nota {i} no suena"
            seen[i].append((e["sc_t", 2], y))
            img = e.image()
            rgb = pixel(img, x + 2, y + 10)    # la imagen va un cuadro por detrás de los sprites
            if rgb != img.getpixel((0, 0)):
                colors.setdefault(i, []).append(rgb)
    assert order == list(range(6)), f"las notas salen en el orden {order}"
    assert mouths == set(range(6)), f"solo abren la boca {sorted(mouths)}"
    for i in range(6):
        frames, ys = [t for t, _ in seen[i]], [y for _, y in seen[i]]
        assert ys == sorted(ys, reverse=True) and ys[0] - ys[-1] >= 24, f"la nota {i} no sube"
        assert frames[-1] < 400 and 40 < frames[-1] - frames[0] < 100, f"la nota {i} no se apaga a tiempo"
        assert sum(colors[i][-1]) < sum(colors[i][0]), f"la nota {i} se va sin perder luz"
    for i, rgb in enumerate(voices):
        assert colors[i][0] == rgb, f"la nota {i} es {colors[i][0]} y su cantora viste {rgb}"
    r, gr, b = colors[5][0]
    assert r > 2 * gr and r > 2 * b, "la nota de Aria no es roja"


def test_maestro(g, states):
    """El Maestro marca el compás desde el principio; el vapor no sale hasta la tercera línea, y entonces sube."""
    open_scene(g, states, "intro2")
    e = g.e
    poses, beats, line3, steam, last = [], [], None, [], None
    while e["sc_t", 2] < 415:
        g.run(1)
        t, now = e["sc_t", 2], sprites(e)
        body = frozenset(s for s in now if s[3] & 3 == 1)
        assert len(body) >= 12 and max(y for _, y, _, _ in body) >= 144, "no está el Maestro de pie en el suelo"
        if body != last:
            last = body
            beats.append(t)
            if body not in poses:
                poses.append(body)
        puffs = [s for s in now if s[3] & 3 == 2]
        if line3 is None and read_screen(g)[27].strip():
            line3 = t
        if puffs:
            assert line3 is not None, f"sale vapor en el cuadro {t}, antes de la tercera línea"
            assert max(y for _, y, _, _ in puffs) < 64, "el vapor no sale de lo alto de los tubos"
            steam.append((t, {(x, y) for x, y, _, _ in puffs}, sounding(e)))
    assert len(poses) == 2, f"la batuta tiene {len(poses)} posiciones"
    assert len(poses[0] & poses[1]) >= len(poses[0]) // 2, "cambia el cuerpo entero, no el brazo"
    gaps = {b - a for a, b in zip(beats[1:], beats[2:])}
    assert len(beats) >= 8 and max(gaps) - min(gaps) <= 2 and 15 <= min(gaps) <= 60, f"compás irregular: {sorted(gaps)}"
    assert steam and steam[0][0] - line3 < 60 and steam[-1][0] > 380, "el vapor no acompaña a la tercera línea"
    assert steam[0][2], "el órgano despierta sin sonar"
    assert len({x for _, puffs, _ in steam for x, _ in puffs}) >= 6, "solo humea un tubo"
    left = min(x for x, _ in steam[0][1])
    column = [min(y for x, y in puffs if x == left) for _, puffs, _ in steam[:20]]
    assert column[-1] < column[0], f"el vapor no sube: {column}"


def test_sentinels(g, states):
    """Cinco luces bajan y entran de una en una, de izquierda a derecha, cada una con su color; luego laten despacio."""
    voices = voice_rgb(g, states)
    open_scene(g, states, "intro3")
    e = g.e
    inside, high, chest = {}, set(), [[] for _ in SENTINELS]
    while e["sc_t", 2] < 415:
        g.run(1)
        t, now = e["sc_t", 2], sprites(e)
        img = e.image()
        for i, sx in enumerate(SENTINELS):
            column = [y for x, y, _, _ in now if x == sx + 12]
            if any(y < 60 for y in column):
                assert i not in inside, f"la luz {i} se sale del pecho"
                high.add(i)
            if 124 in column:
                if i not in inside:
                    assert i in high, f"la luz {i} aparece en el pecho sin haber bajado"
                    inside[i] = t
                    assert sounding(e), f"la luz {i} entra sin sonar"
                chest[i].append((t, pixel(img, sx + 13, 132)))
            else:
                assert i not in inside, f"la luz {i} se apaga"
    assert list(inside) == list(range(5)), f"entran en el orden {list(inside)}"
    times = list(inside.values())
    assert all(b - a >= 30 for a, b in zip(times, times[1:])), f"no entran de una en una: {times}"
    assert times[-1] < 300, "la quinta entra demasiado tarde"
    for i, rgb in enumerate(voices):
        assert chest[i][0][1] == rgb, f"el pecho {i} es {chest[i][0][1]} y su voz {rgb}"
        changes = [t for (_, a), (t, b) in zip(chest[i], chest[i][1:]) if a != b]
        assert len(changes) >= 2 and len({c for _, c in chest[i]}) == 2, f"la luz {i} no late"
        assert changes[0] >= times[-1], f"la luz {i} late antes de que estén las cinco"
        assert all(b - a >= 20 for a, b in zip(changes, changes[1:])), f"la luz {i} late deprisa"


def color(e, site):
    return e.ram[e.symbols["pal_buf"] + site]


def film(g, frames):
    """Cuadro a cuadro sin que la escena se acabe: (cuadro, lo que se mire)."""
    for _ in range(frames):
        g.e["sc_left"] = 0
        g.run(1)
        yield g.e["sc_t", 2]


def test_laugh(g, states):
    """Aria se va; con «HE LAUGHED» el castillo se ríe, ella se para, mira atrás y sigue."""
    open_scene(g, states, "intro4")
    e, seen = g.e, []
    for t in film(g, 414):
        aria, ha = sprites(e, 0), sprites(e, 1)
        seen.append((t, min(s[0] for s in aria), bool(aria[0][3] & 0x40), color(e, 7), ha, T("HE LAUGHED") in "".join(read_screen(g)) if t % 8 == 0 else None, sorted(s[2] for s in aria)))
    seen, poses = [s[:6] for s in seen], [s[6] for s in seen]
    laughing = [t for t, *_, ha, _ in seen if ha]
    typed = next(t for t, *_, text in seen if text)
    check(typed - 16 <= laughing[0] <= typed + 40, f"la risa empieza en {laughing[0]} y «HE LAUGHED» se lee en {typed}")
    check(laughing[-1] - laughing[0] >= 100 and laughing[-1] < 260, f"la risa dura de {laughing[0]} a {laughing[-1]}")
    check(max(len(ha) for *_, ha, _ in seen) >= 4, "no se juntan dos carcajadas")
    heights = [min(s[1] for s in ha) for t, *_, ha, _ in seen if laughing[0] <= t < laughing[0] + 20]
    check(heights[0] > heights[-1], "las carcajadas no suben")
    lights = [c for t, x, back, c, ha, _ in seen]
    blink = [c for t, x, back, c, *_ in seen if laughing[0] <= t <= laughing[-1] - 16]
    check(sum(a != b for a, b in zip(blink, blink[1:])) >= 8, "las ventanas no parpadean con la risa")
    check(lights[0] == lights[-1] == 0x3C and all(c == 0x3C for t, x, back, c, *_ in seen if t < laughing[0]), "las ventanas cambian sin risa")

    runs = [[seen[0]]]                                        # tramos seguidos sin moverse
    for i, now in enumerate(seen[1:], 1):
        if poses[i] == poses[i - 1]:                          # parada: el mismo dibujo, sin dar pasos
            runs[-1].append(now)
        else:
            runs.append([now])
    still = [t for t, *_ in max(runs, key=len)]
    check(len({(x, turned) for t, x, turned, *_ in max(runs, key=len)}) <= 2, "se desliza mientras está parada")
    check(len(still) >= 100 and laughing[0] < still[0] < laughing[0] + 50, f"no se para al oírla (quieta de {still[0]} a {still[-1]})")
    back = [t for t, x, turned, *_ in seen if turned]
    check(len(back) >= 40 and back[0] >= still[0] + 15 and back[-1] <= still[-1] - 8, f"no mira atrás estando parada: {back[:1]} a {back[-1:]}")
    xs = [x for _, x, turned, *_ in seen if not turned]
    check(all(-6 <= b - a <= 8 for a, b in zip(xs, xs[1:])), "Aria retrocede o salta")
    at = {t: x for t, x, *_ in seen}
    check(at[still[0]] - xs[0] >= 40 and xs[-1] - at[still[-1]] >= 60, "no anda antes y después de pararse")


def test_march(g, states):
    """Los muertos desfilan hacia la izquierda, al mismo paso, entrando y saliendo sin acabarse ni saltar."""
    open_scene(g, states, "intro5")
    e, seen = g.e, {}
    for t in film(g, 1300):
        seen[t] = sprites(e, 3)
    for t, now in seen.items():
        check(len(now) >= 5, f"cuadro {t}: el desfile se queda vacío")
        lines = [sum(y <= line < y + 16 for _, y, _, _ in now) for line in range(128, 160)]
        check(max(lines) <= 8 and max(y for _, y, _, _ in now) + 16 == 160, f"cuadro {t}: {max(lines)} en una línea o no pisan la 160")
        after = seen.get(t + 1)
        if after and t >> 4 == t + 1 >> 4:
            here, there = {(x, y) for x, y, *_ in now}, {(x, y) for x, y, *_ in after}
            check(all((x, y) in there or (x - 1, y) in there for x, y in here if x >= 1), f"cuadro {t}: uno salta o desaparece")
            check(all((x, y) in here or (x + 1, y) in here for x, y in there if x <= 247), f"cuadro {t}: uno aparece de la nada")
        later = seen.get(t + 32)
        if later:
            there = {(x, y) for x, y, *_ in later}
            check(all((x - 16, y) in there for x, y, *_ in now if x >= 24), f"cuadro {t}: no marchan al mismo paso")
    xs = [x for now in seen.values() for x, *_ in now]
    check(min(xs) == 0 and max(xs) >= 254, "no entran y salen por los bordes")
    heights = {y for x, y, *_ in seen[200]}
    check(heights == {128, 144}, f"no son guardias: {heights}")
    check(len({frozenset(s[2] for s in now) for now in seen.values()}) >= 2, "no mueven las piernas")


def test_tower(g, states):
    """La cámara sube 240 líneas; Aria solo se ve al llegar, quieta en la cornisa y con el viento en el pelo."""
    open_scene(g, states, "intro6")
    e, cameras, first = g.e, [g.e["sc_y"]], None
    check(cameras[0] >= 238 and not sprites(e, 0), "no empieza abajo y sin Aria")
    for t in film(g, 260):
        cameras.append(e["sc_y"])
        if first is None and sprites(e, 0):
            first = cameras[-1]
    check(all(0 <= a - b <= 1 for a, b in zip(cameras, cameras[1:])) and cameras[-1] == 0, "la cámara no sube seguida hasta arriba")
    check(230 <= cameras.index(0) <= 242, f"tarda {cameras.index(0)} cuadros en subir")
    check(first is not None and first < 100, f"Aria se ve con la cámara en {first}")
    shapes, places = set(), set()
    for _ in film(g, 64):
        aria = sprites(e, 0)
        shapes.add(tuple(sorted(s[:3] for s in aria)))
        places.add((max(s[1] for s in aria) + 16, all(s[3] & 0x40 for s in aria)))
    check(len(shapes) == 3, f"el viento tiene {len(shapes)} cuadros")
    check(places == {(112, True)}, f"Aria no está quieta en la cornisa mirando al castillo: {places}")


def test_voice(g, states):
    """La voz sale del Centinela, sube, cruza y entra en Aria, y solo entonces el vestido toma su color."""
    for voice, tint in enumerate(VOICE_COLOR, 1):
        open_scene(g, states, "voice", voice)
        e, seen, chest, heard = g.e, [], [], []
        for t in film(g, 330):
            seen.append((t, color(e, 18), color(e, 26), sprites(e, 2), sprites(e, 0)))
            chest.append(color(e, 11))
            heard.append(sounding(e))
        sparks = {s[2] for s in seen[-1][3]}
        flight = [(t, dress, [s for s in other if s[2] not in sparks], aria) for t, dress, _, other, aria in seen]
        flight = [(t, dress, singer, aria) for t, dress, singer, aria in flight if singer]
        check(flight, f"voz {voice}: no sale ninguna cantora")
        path = [(min(s[0] for s in singer), min(s[1] for s in singer)) for *_, singer, _ in flight]
        check(all(c == tint for _, _, c, *_ in seen), f"voz {voice}: la cantora no es de su color")
        check(path[0][0] >= 176 and path[0][1] >= 80, f"voz {voice}: no sale del pecho, sino de {path[0]}")
        check(min(y for _, y in path) <= 48, f"voz {voice}: no sube")
        aria_x = min(s[0] for s in flight[-1][3])
        check(abs(path[-1][0] - aria_x) <= 8 and path[-1][1] >= 88, f"voz {voice}: no llega a Aria, se queda en {path[-1]}")
        check(all(abs(a - c) <= 2 and abs(b - d) <= 2 for (a, b), (c, d) in zip(path, path[1:])), f"voz {voice}: la cantora salta")
        turned = next((t for t, dress, *_ in seen if dress != RED), None)
        check(turned is not None and 0 <= turned - flight[-1][0] <= 2, f"voz {voice}: el vestido cambia en {turned} y la voz llega en {flight[-1][0]}")
        check(turned <= 260 and all(dress == (RED if t < turned else tint) for t, dress, *_ in seen), f"voz {voice}: el vestido no queda de su color")
        check(heard[[s[0] for s in seen].index(turned)], f"voz {voice}: entra en Aria sin sonar")
        check(tint in chest[:40] and set(chest[80:]) == {tint & 0x0F}, f"voz {voice}: el pecho del Centinela no se queda sin su luz")
        rest = {tuple(sorted(s[:2] for s in other)) for t, _, _, other, _ in seen if t > turned + 30}
        check(len(rest) > 8, f"voz {voice}: al final no se mueve nada")
