"""Los dos finales: cada escena con sus textos y lo que se mueve, la página con 0, 5, 7 y 8 fragmentos, saltárselo y el teclado."""
from collections import Counter

from game import *  # noqa: F401,F403
from game import GLYPHS, ROOT
from scenes import read_story

TEXT = {args[0]: TR.lines(lines) for word, args, lines in read_story(ROOT / "assets" / "story.txt") if word == "scene"}
MELODY = (2, 3, 4, 5, 6, 4, 3, 2)
NORMAL_END = ("end1", "end2", "end3", "end4", "end5")
SECRET_END = ("page2", "page3", "page4", "page5", "page6", "page7")
B_DEAD = 0x82


def finale(g, states, pages):
    """Cae el jefe de la última etapa con esos fragmentos reunidos."""
    arena(g, states, 14)
    e = g.e
    e["pages"], e["boss_state"], e["boss_timer"] = pages, B_DEAD, 1
    for _ in range(200):
        g.run(1)
        if e["state"] == STORY and e["sc_t", 2] > 0:
            e["lag_count"] = 0
            return e
    raise AssertionError(f"el último jefe no abre el final (estado {e['state']})")


def now(e, name):
    return e["sc_now"] == e.symbols["SC_" + name]


def reach_scene(g, name, limit=900):
    for _ in range(limit):
        if now(g.e, name) and g.e["sc_t", 2] > 0:
            return
        g.run(1)
    raise AssertionError(f"no llega la escena {name} (va por la {g.e['sc_now'] - g.e.symbols['SC_end1']})")


def next_scene(g, name):
    """A: la escena siguiente (las que esperan no miran los botones en los primeros 90 cuadros)."""
    if g.e["sc_t", 2] < 95:
        g.run(95 - g.e["sc_t", 2])
    g.e.press("A", 0)
    reach_scene(g, name)


def sprites(e):
    """Los que se ven: (x, y, dibujo, atributo)."""
    out = []
    for i in range(1, 64):
        y, tile, attr, x = e.ram[0x200 + i * 4: 0x204 + i * 4]
        if y < 239:
            out.append((x, y + 1, tile, attr))
    return out


def watch(g, frames, *buttons):
    """Avanza mirando el límite de 8 sprites por línea."""
    worst = 0
    for _ in range(frames):
        g.run(1, *buttons)
        lines = Counter()
        for _, y, _, _ in sprites(g.e):
            lines.update(range(y, y + 16))
        worst = max(worst, max(lines.values(), default=0))
    check(worst <= 8, f"escena {g.e['sc_now'] - g.e.symbols['SC_end1']}: {worst} sprites en una línea")
    check(not g.e["lag_count"], f"escena {g.e['sc_now'] - g.e.symbols['SC_end1']}: {g.e['lag_count']} cuadros perdidos")


def last_page(have):
    """THE LAST PAGE: n OF 8, con los espacios como los deja screen()."""
    return " ".join(f"{T('THE LAST PAGE: ')} {have} {T('  OF 8')}".split())


def screen(g):
    return " ".join(" ".join(read_screen(g)).split())


def dark_screen(g):
    """Como read_screen, para las letras oscuras sobre el cielo claro."""
    img = g.e.image()
    left, top, pixels = (256 - img.width) // 2, (240 - img.height) // 2, img.load()

    def dark(x, y):
        return 0 <= x < img.width and 0 <= y < img.height and max(pixels[x, y]) < 40
    rows = ["".join(GLYPHS.get(tuple(tuple(dark(c * 8 + x - left, r * 8 + y - top) for x in range(8)) for y in range(8)), " ")
                    for c in range(32)) for r in range(30)]
    return " ".join(" ".join(rows).split())


def pixel(g, x, y):
    img = g.e.image()
    return img.getpixel((x - (256 - img.width) // 2, y - (240 - img.height) // 2))[:3]


def inked(g, x0, x1, y0=112, y1=144):
    """Cuántos puntos de ese recuadro no son fondo."""
    back = pixel(g, 4, 64)
    return sum(pixel(g, x, y) != back for x in range(x0, x1, 2) for y in range(y0, y1, 2))


def says(g, name, frames=0, read=screen):
    watch(g, frames)
    text = read(g)
    for line in TEXT[name]:
        check(" ".join(line.split()) in text, f"{name}: falta «{line}» en {text!r}")


def pal(e, i):
    return e[e.symbols["pal_buf"] + i]


def note_sfx(e):
    """El efecto que acaba de empezar en el pulso 2: su nombre."""
    ptr = e["sfx_ptr", 2]
    starts = {v: n[4:] for n, v in e.symbols.items() if n.startswith("sfx_") and n[4:].startswith(("NOTE", "SOFT", "JUMP"))}
    near = [v for v in starts if 0 <= ptr - v <= 6]
    return starts[max(near)] if near else None


def leave_by_song(g, states):
    """La melodía de la partida y, con Start, el título."""
    e = g.e
    for _ in range(200):
        g.run(1)
        if e["state"] == SONG:
            break
    check((e["state"], e["reach"]) == (SONG, 14), f"tras el final: estado {e['state']}, reach {e['reach']}")
    g.run(60)
    check(T("REMEMBER THIS SONG") in screen(g), "no se enseña la melodía")
    e.press("START", 90)
    check((e["state"], e["finale"]) == (TITLE, 0), f"Start no vuelve al título (estado {e['state']}, finale {e['finale']})")


def test_normal(g, states):
    """Sin ninguno: las cinco escenas con su texto y su música, la página vacía, la melodía y el título."""
    e = finale(g, states, 0)
    check(now(e, "end1") and e["mus_now"] == e.symbols["MUS_ENDING"], f"escena {e['sc_now']}, música {e['mus_now']}")

    # 1: los muertos andan, se paran y los tubos se enfrían
    watch(g, 30)
    before = [s for s in sprites(e)]
    bronze = pal(e, 2)
    watch(g, 270)
    says(g, "end1")
    check(pal(e, 2) != bronze and pal(e, 1) == 0x0C, f"los tubos no se enfrían: {bronze:02X} -> {pal(e, 2):02X}")
    guards = sorted(s for s in sprites(e) if 100 <= s[1] < 168 and s[0] >= 80)
    watch(g, 40)
    check(len(before) > 8 and guards == sorted(s for s in sprites(e) if 100 <= s[1] < 168 and s[0] >= 80), "el hierro no se queda quieto")

    # 2: las cinco despiertan una a una, con su color
    next_scene(g, "end2")
    slots = (1, 5, 9, 2, 6)
    watch(g, 40)
    check(all(pal(e, s) == 0x1C for s in slots), f"no empiezan dormidas: {[pal(e, s) for s in slots]}")
    lying = [inked(g, 40 + 32 * i, 56 + 32 * i) for i in range(5)]
    watch(g, 140 - e["sc_t", 2])
    check([pal(e, s) for s in slots] == [0x27, 0x1C, 0x1C, 0x1C, 0x1C], "no despierta primero la de fuego")
    up = [inked(g, 40 + 32 * i, 56 + 32 * i) - lying[i] for i in range(5)]
    check(up[0] > 20 and up[1:] == [0, 0, 0, 0], f"la primera no se pone en pie: {up}")
    watch(g, 460 - e["sc_t", 2])
    says(g, "end2")
    check([pal(e, s) for s in slots] == [0x27, 0x21, 0x2A, 0x38, 0x12], f"no despiertan las cinco: {[pal(e, s) for s in slots]}")
    up = [inked(g, 40 + 32 * i, 56 + 32 * i) - lying[i] for i in range(5)]
    check(min(up) > 20, f"no se ponen las cinco en pie: {up}")

    check([pal(e, s) for s in (3, 7, 11)] == [0x37] * 3, "las caras no vuelven a su color")

    # 3: Aria gris, sube, canta y recupera su color
    next_scene(g, "end3")
    watch(g, 20)
    check(pal(e, 18) == 0x00, f"no empieza vacía: {pal(e, 18):02X}")
    low = min(y for x, y, _, a in sprites(e) if a & 3 == 0)
    watch(g, 200)
    says(g, "end3")
    aria = [s for s in sprites(e) if 110 <= s[0] < 140 and 60 <= s[1] < 100 and not s[3] & 3]
    check(pal(e, 18) == 0x16 and aria and min(s[1] for s in aria) < low - 40, f"no sube a cantar ({pal(e, 18):02X}, {aria})")
    notes = [s for s in sprites(e) if s[3] & 3]
    check(len(notes) >= 5 and {s[3] & 3 for s in notes} == {1, 2} and len({s[2] for s in notes}) >= 1, f"no salen los colores: {notes}")
    watch(g, 12)
    check(notes != [s for s in sprites(e) if s[3] & 3], "las notas no se mueven")

    # 4: se tumban uno a uno
    next_scene(g, "end4")
    watch(g, 40)
    wide = lambda: sorted(Counter(y for x, y, _, _ in sprites(e)).items())
    standing = wide()
    check(sum(n for _, n in standing) == 16, f"no hay cuatro en pie: {standing}")
    watch(g, 560 - e["sc_t", 2])
    says(g, "end4")
    check(wide() == [(128, 8), (160, 8)], f"no quedan los cuatro tumbados: {wide()}")

    # 5: THE END
    next_scene(g, "end5")
    watch(g, 200)
    says(g, "end5")
    first = sorted(sprites(e))
    watch(g, 16)
    check(first != sorted(sprites(e)), "no suben las notas")
    g.shot("end5")
    next_scene(g, "page1")
    watch(g, 100)
    text = screen(g)
    check(T("EIGHT ARE MISSING.") in text and last_page(0) in text, f"página vacía: {text!r}")
    e.press("A", 0)
    leave_by_song(g, states)


def test_missing(g, states):
    """La página: un hueco justo donde falta cada fragmento, y cuántos son."""
    for pages, words in ((0b01011011, "THREE ARE MISSING."), (0xBF, "ALL BUT ONE."), (0x7F, "ALL BUT ONE."), (0x01, "SEVEN ARE MISSING."),
                         (0b00110000, "SIX ARE MISSING."), (0b11000011, "FOUR ARE MISSING."), (0b10101000, "FIVE ARE MISSING."),
                         (0b01111110, "TWO ARE MISSING.")):
        e = finale(g, states, pages)
        for name in NORMAL_END[1:] + ("page1",):
            next_scene(g, name)
        watch(g, 60)
        text = screen(g)
        have = bin(pages).count("1")
        check(T(words) in text and last_page(have) in text, f"con {have}: {text!r}")
        holes = [pixel(g, 32 + 24 * i + 12, 80) == pixel(g, 4, 4) for i in range(8)]
        check(holes == [not pages >> i & 1 for i in range(8)], f"{pages:08b}: huecos {holes}")
        check(any(x < 32 for x, _, _, _ in sprites(e)), "no está Aria")


def test_skip(g, states):
    """Start se salta cualquiera de los dos finales, pero la melodía y el título siguen ahí."""
    for pages, first in ((5, "end1"), (0xFF, "page2")):
        e = finale(g, states, pages)
        check(now(e, first), f"con {pages:08b} empieza por {e['sc_now']}")
        g.run(30)
        e.press("START", 0)
        leave_by_song(g, states)


def secret(g, states):
    """Hasta el teclado, comprobando las dos primeras escenas."""
    e = finale(g, states, 0xFF)
    check(now(e, "page2") and e["mus_now"] == e.symbols["MUS_REQUIEM"], f"con los ocho: escena {e['sc_now']}, música {e['mus_now']}")
    watch(g, 100)
    living = (pal(e, 21), pal(e, 22), pal(e, 23))
    a = sorted(sprites(e))
    watch(g, 32)
    check(a != sorted(sprites(e)), "el Maestro no dirige")
    says(g, "page2", 180)
    watch(g, 120)
    check(living == (0x0F, 0x13, 0x36) and (pal(e, 21), pal(e, 22), pal(e, 23)) == (0x0C, 0x1C, 0x3C), f"no se le ve muerto: {living}")

    next_scene(g, "page3")
    watch(g, 40)
    none = len(sprites(e))
    spread = lambda: max(x for x, _, _, _ in sprites(e)) - min(x for x, _, _, _ in sprites(e))
    watch(g, 120 - e["sc_t", 2])
    half = spread()
    says(g, "page3", 220)
    pieces = sprites(e)
    check(half < spread() - 30, f"los pedazos no salen volando poco a poco: {half} -> {spread()}")
    check(not none and len(pieces) == 16 and max(x for x, _, _, _ in pieces) - min(x for x, _, _, _ in pieces) > 100,
          f"no salen los ocho pedazos: {none} antes, {len(pieces)} después")
    next_scene(g, "page4")
    check(e["mus_now"] == 0xFF, f"el teclado suena con música: {e['mus_now']}")
    for _ in range(30):                              # el fundido: la A de la escena anterior no la hace saltar
        g.run(1)
        check(e["kground"] == 1 and e["ky", 2] == 160 << 8, "la A de la escena anterior la hace saltar")
    e["lag_count"] = 0
    return e


def key_colors(g):
    return [pixel(g, 32 * k + 6, 204) for k in range(8)]


def centre(e):
    return e["kx", 2] / 256 + 12


def put(g, key):
    """Deja a Aria de pie sobre esa tecla."""
    e = g.e
    e["kx", 2], e["kvx", 2], e["ky", 2], e["kvy", 2], e["kground"] = (32 * key + 4) << 8, 0, 160 << 8, 0, 1
    g.run(1)


def test_keyboard(g, states):
    """La tecla que toca se enciende; la buena suena alto y avanza, otra suena bajito y no pasa nada; con las ocho, se sigue."""
    e = secret(g, states)
    check(g.rom("end_notes", 8) == bytes(MELODY), "la melodía no es la de la página")
    watch(g, 100)
    says(g, "page4")
    lit = key_colors(g)
    check(lit[2] != lit[0] and len({c for k, c in enumerate(lit) if k != 2}) == 1, f"no se enciende la segunda tecla: {lit}")
    hp = e["hp"]

    # quieta mucho rato: no hay tiempo ni se pierde; Start no se lleva la escena
    watch(g, 1500)
    e.press("START", 20)
    watch(g, 5)
    check(now(e, "page4") and e["state"] == STORY and e["kstep"] == 0 and e["hp"] == hp, "quieta o con Start pasa algo")

    for wrong in (5, 0, 7, 1):
        put(g, wrong)
        check(e["kstep"] == 0 and note_sfx(e) == f"SOFT{wrong + 1}", f"la tecla {wrong}: paso {e['kstep']}, suena {note_sfx(e)}")
        g.run(40)
    for step, key in enumerate(MELODY):
        g.run(2)
        grey = key_colors(g)
        check(now(e, "page4"), "se fue antes de tiempo")
        put(g, key)
        check(e["kstep"] == step + 1 and note_sfx(e) == f"NOTE{key + 1}", f"nota {step}: paso {e['kstep']}, suena {note_sfx(e)}")
        watch(g, 4)
        check(key_colors(g)[key] != (188, 188, 188) and sprites(e), "la tecla pisada no responde")
        watch(g, 30)
        if step < 7:
            now_lit = key_colors(g)
            nxt = MELODY[step + 1]
            check(now_lit[nxt] == grey[MELODY[step]] and now_lit[key] != now_lit[nxt], f"tras la nota {step} no se enciende la {nxt}: {now_lit}")
    for n in range(200):
        if not now(e, "page4"):
            break
        g.run(1)
    check(30 < n < 150, f"la octava tarda {n} cuadros en dar paso")
    reach_scene(g, "page5")


def test_staff(g, states):
    """Cada nota acertada se enciende en el pentagrama, y solo ella."""
    e = secret(g, states)
    watch(g, 20)

    def staff():
        img = [g.e.image()]
        return [sorted({img[0].getpixel((x, y - 8 if img[0].height == 224 else y))[:3] for x in range(32 * i + 8, 32 * i + 22)
                        for y in range(66, 126)}) for i in range(8)]
    seen = [staff()]
    for key in MELODY[:7]:
        put(g, key)
        watch(g, 6)
        seen.append(staff())
    for step in range(7):
        changed = [i for i in range(8) if seen[step][i] != seen[step + 1][i]]
        check(changed == [step], f"la nota {step} enciende las columnas {changed}")


def test_moves(g, states):
    """Andar, correr, las paredes y saltar, con los números de la partida."""
    e = secret(g, states)

    def move(frames, *buttons):
        for _ in range(frames):
            e["kstep"] = 0                            # al andar se pisan teclas: que no complete la melodía
            watch(g, 1, *buttons)
    move(60, "LEFT")
    check(e["kx", 2] == 0, f"pared izquierda: {e['kx', 2]}")
    move(20)
    move(8, "RIGHT")
    walk = e["kvx", 2]
    move(30, "RIGHT")
    check(0 < walk <= 0x0140, f"andando va a {walk:#x}")
    check(e["kvx", 2] == 0x0220, f"no corre: {e['kvx', 2]:#x}")
    move(120, "RIGHT")
    check(e["kx", 2] == 232 << 8, f"pared derecha: {e['kx', 2] / 256}")
    move(1)
    check(e["kvx", 2] == 0, "en la pared no se queda quieta")
    move(10)
    move(40, "LEFT")
    check(e["kvx", 2] == 0x10000 - 0x0220, f"no corre a la izquierda: {e['kvx', 2]:#x}")
    move(2, "RIGHT")
    check(e["kvx", 2] == 0x10000 - 0x0220 + 2 * 0x40, f"al darse la vuelta frena a {e['kvx', 2]:#x}")
    move(40, "LEFT")
    move(1)
    check(e["kvx", 2] == 0x10000 - 0x0220 + 0x28, f"al soltar frena a {e['kvx', 2]:#x}")
    move(40)
    check(e["kvx", 2] == 0, "no se para")
    heights = []
    for held in (40, 4):                              # soltar A antes corta el salto; al caer vuelve a pisar
        move(1, "A")
        check(not e["kground"], "no salta")
        top = 160
        for n in range(80):
            move(1, *(["A"] if n < held else []))
            top = min(top, e["ky", 2] >> 8)
        heights.append(160 - top)
        check(e["kground"] == 1 and e["ky", 2] == 160 << 8, "no vuelve al suelo")
    check(45 <= heights[0] <= 60 and heights[1] < heights[0] - 15, f"saltos de {heights}")


def test_real_play(g, states):
    """El teclado entero con los botones, sin tocar la memoria."""
    e = secret(g, states)

    def goto(key):
        for _ in range(400):
            v = ((e["kvx", 2] + 0x8000 & 0xFFFF) - 0x8000) / 256
            d = 32 * key + 16 - centre(e)
            if e["kstep"] == 8 or abs(d) < 8 and e["kground"] and not v:   # con la octava se queda donde está
                return
            rest = d - v * abs(v) * 256 / (2 * 0x28)          # lo que faltará si suelta ya
            watch(g, 1, *([] if abs(rest) < 6 else ["RIGHT" if rest > 0 else "LEFT"]))
        raise AssertionError(f"no llega a la tecla {key} (está en {centre(e):.0f})")
    for key in MELODY:
        goto(key)
        if e["kstep"] < 8:
            watch(g, 10)
    check(e["kstep"] == 8, f"jugando se queda en la nota {e['kstep']}")
    reach_scene(g, "page5", 300)


def test_dawn(g, states):
    """Tras el teclado: la batuta cae, el Maestro descansa y amanece. Música de REQUIEM, melodía y título."""
    e = secret(g, states)
    for key in MELODY:
        put(g, key)
        g.run(8)
    reach_scene(g, "page5", 300)
    g.run(20)
    check(e["mus_now"] == e.symbols["MUS_REQUIEM"], f"no vuelve la música: {e['mus_now']}")
    baton = lambda: max(y for x, y, _, _ in sprites(e))
    high, grey = baton(), pal(e, 2)
    says(g, "page5", 400)
    check(high < 110 and baton() == 144 and pal(e, 2) != grey, f"la batuta va de {high} a {baton()}")

    next_scene(g, "page6")
    watch(g, 60)
    body = pal(e, 10)
    watch(g, 140)
    check(any(y < 100 for _, y, _, _ in sprites(e)), "no suben las luces")
    says(g, "page6", 260)
    check(body == 0x13 and (pal(e, 10), pal(e, 11)) == (0x0F, 0x0F), f"no descansa: {body:02X} -> {pal(e, 10):02X}")
    left = sprites(e)
    check(left and all(x < 100 for x, _, _, _ in left), "queda algo además de Aria")

    next_scene(g, "page7")
    watch(g, 30)
    night = pixel(g, 4, 64)
    sun = lambda: min(y for x, y, _, _ in sprites(e) if 196 <= x < 232)
    low = sun()
    watch(g, 320)
    day = pixel(g, 4, 64)
    says(g, "page7", 0, dark_screen)
    check(sum(day) > sum(night) + 150 and pal(e, 0) == 0x36, f"no amanece: {night} -> {day}")
    a = sorted(sprites(e))
    watch(g, 20)
    check(a != sorted(sprites(e)), "los pájaros no vuelan")
    watch(g, 200)
    check(low >= 110 and sun() == 96, f"el sol va de {low} a {sun()}")
    g.shot("page7")
    e.press("A", 0)
    leave_by_song(g, states)
