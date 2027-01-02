"""La historia: la intro, el menú del título, la melodía que guarda la partida y CONTINUE."""
import random

from cpu import Cpu
from game import *  # noqa: F401,F403
from game import ROOT
from scenes import read_story

DIES_IRAE = [4, 3, 4, 2, 3, 1, 2, 2, 4, 4]
STORY_TEXT = [(word, args, TR.lines(lines)) for word, args, lines in read_story(ROOT / "assets" / "story.txt")]
POLY = 0x733
MASK = 0x152A43F0
NEEDS = {1: 2, 2: 4, 4: 6}            # LEAP, TIDE y WING: el reach que piden (bits de suits >> 1)


def remainder(data):
    """El resto de dividir por el polinomio los 20 bits de la partida seguidos de diez ceros."""
    rest = data << 10
    for i in range(19, -1, -1):
        if rest >> 10 + i & 1:
            rest ^= POLY << i
    return rest


def encode(data):
    """Las diez notas, del 1 al 8, de esos 20 bits."""
    rest = remainder(data)
    value = ((data ^ (rest | rest << 10)) & 0xFFFFF) << 10 | rest
    return tuple(((value ^ MASK) >> 3 * i & 7) + 1 for i in range(9, -1, -1))


def melody(reach, dif, tanks=0, pages=0, suits=1):
    return encode(reach << 16 | (dif * 10 + tanks) << 11 | pages << 3 | suits >> 1)


def valid(reach, pages, suits):
    return pages >> reach == 0 and all(reach >= need for bit, need in NEEDS.items() if suits >> 1 & bit)


def test_codec(g, states):
    """Muestra de partidas con reach de 1 a 14, ida y vuelta; y el rechazo de lo imposible."""
    cpu = Cpu(g.e.symbols["BANK_STORY"])
    at, fields = cpu.sym["song"], ("reach", "dif", "tanks", "pages", "suits")
    chance = random.Random(1)

    def read(notes):
        cpu.mem[at:at + 10] = bytes(n - 1 for n in notes)
        cpu["reach"] = 99
        cpu.call("song_read")
        return cpu.c and tuple(cpu[name] for name in fields)

    def make(game):
        for name, value in zip(fields, game):
            cpu[name] = value
        cpu.call("song_make")
        return tuple(n + 1 for n in cpu.mem[at:at + 10])
    games = [(reach, dif, tanks, 0, 1) for reach in range(1, 15) for dif in range(3) for tanks in range(5)]
    games += [(reach, chance.randrange(3), chance.randrange(5), chance.randrange(256), chance.randrange(8) * 2 + 1)
              for reach in range(1, 15) for _ in range(60)]
    for game in games:
        notes = make(game)
        check(notes == melody(*game), f"{game} canta {notes} y no {melody(*game)}")
        ok = game[0] <= cpu.sym["LEVEL_COUNT"] and valid(game[0], game[3], game[4])
        check(read(notes) == (game if ok else 0), f"{game} se lee {read(notes)}")
    for tanks in range(5, 10):             # una contraseña de cuando cabían 9: vale, con 4
        check(read(melody(1, NORMAL, tanks)) == (1, NORMAL, 4, 0, 1), f"{tanks} botes se leen {read(melody(1, NORMAL, tanks))}")
    for game in ((0, 0, 0, 0, 1), (cpu.sym["LEVEL_COUNT"] + 1, 0, 0, 0, 1)):
        check(not read(melody(*game)), f"{game} vale")
    check(not read(encode(1 << 16 | 30 << 11)), "vale una dificultad que no existe")
    wrong = [DIES_IRAE, [2, 3, 4, 5, 6, 4, 3, 2, 1, 1]] + [[chance.randint(1, 8) for _ in range(10)] for _ in range(300)]
    for notes in wrong:
        data = read(notes)
        check(not data or melody(*data) == tuple(notes), f"{notes} se toma por una partida")
    return f"{len(games)} partidas, {len(wrong)} melodías ajenas"


def test_code_distance(g, states):
    """Cambiar una nota o trocar dos cualesquiera nunca da otra partida: el código es lineal, así que basta con cada error."""
    def passes(error):
        rest = error & 0x3FF
        return remainder((error >> 10 ^ (rest | rest << 10)) & 0xFFFFF) == rest
    errors = [d << 3 * i for i in range(10) for d in range(1, 8)]
    errors += [d << 3 * i | d << 3 * j for i in range(10) for j in range(i + 1, 10) for d in range(1, 8)]
    check(not any(map(passes, errors)), "algún cambio de una o dos notas da otra partida válida")
    near = min(sum(a != b for a, b in zip(melody(r, d, t), melody(r, d, (t + 1) % 10))) for r in range(1, 15) for d in range(3) for t in range(10))
    check(near >= 5, f"un bote de diferencia solo cambia {near} notas")
    return f"{len(errors)} errores, ninguno pasa; un bote más cambia {near} notas o más"


def idle_title(g, states):
    """El título, a punto de cansarse de esperar."""
    g.e.load(states["title"])
    g.e["title_idle"] = 224
    for _ in range(90):
        g.run(1)
        if g.e["state"] == STORY:
            g.run(12)                 # el estado cambia antes de cargarla
            return
    raise AssertionError("el título no repite la historia")


def test_intro(g, states):
    """Las seis escenas en su orden, con su texto entero y tiempo de leerlo, y el título al final con su música ya sonando."""
    e = g.e
    idle_title(g, states)
    e["lag_count"] = 0
    check(e["mus_now"] == e.symbols["MUS_INTRO"], "la intro no lleva su música")
    for n, (_, (name, seconds, *_), lines) in enumerate(STORY_TEXT[:6]):
        check(e["sc_now"] == e.symbols[f"SC_{name}"], f"la escena {n + 1} no es {name}")
        frames, ready = 0, None
        while e["state"] == STORY and e["sc_now"] == e.symbols[f"SC_{name}"]:
            g.run(1)
            frames += 1
            if e["ty_wait"] == 255 and ready is None:
                g.run(2)
                frames, ready = frames + 2, frames + 2
                seen = [line.strip() for line in read_screen(g)]
                missing = [line for line in lines if line not in seen]
                check(not missing, f"{name}: no se lee {missing}")
            if frames == 180:
                g.shot(f"story_{name}")
                want = "MUS_TITLE" if n == 5 else "MUS_INTRO"
                check(e["mus_now"] == e.symbols[want], f"en {name} no suena {want}")
        check(abs(frames / 60.1 - int(seconds)) < 1, f"{name} dura {frames / 60.1:.1f} s y no {seconds}")
        check(frames - ready >= 90, f"{name}: solo quedan {frames - ready} cuadros para leer el texto entero")
    check(e["state"] == TITLE and e["mus_now"] == e.symbols["MUS_TITLE"], f"tras la intro no viene el título (estado {e['state']})")
    check(e["mus_ptr", 2] - e["mus_start", 2] > 20, "la música del título vuelve a empezar al llegar a él")
    check(e["lag_count"] == 0, f"{e['lag_count']} cuadros perdidos")


def test_skip(g, states):
    e = g.e
    idle_title(g, states)
    g.run(30)
    e.press("A", 60)
    check(e["state"] == STORY and e["sc_now"] == e.symbols["SC_intro2"], "A no pasa a la escena siguiente")
    e.press("START", 60)
    check(e["state"] == TITLE and e["mus_now"] == e.symbols["MUS_TITLE"], "START no se salta la historia")


def test_title_menu(g, states):
    e = g.e
    e.load(states["title"])
    e["title_idle"] = 0
    waited = 0
    while e["state"] == TITLE and waited < 1200:
        g.run(1)
        waited += 1
        if waited == 600:
            e.press("LEFT", 1)
            waited = 0
            check(e["title_idle"] < 3, "tocar un botón no vuelve a empezar la espera")
            e["title_idle"] = 150
    check(290 < waited < 330, f"la historia se repite a los {(waited + 600) / 60:.1f} s")
    e.load(states["title"])
    lines = read_screen(g)
    g.run(1)
    lines = read_screen(g)
    check(any(T("NEW GAME") in line for line in lines) and any(T("CONTINUE") in line for line in lines), "el título no enseña su menú")
    for button, pick in (("DOWN", 1), ("DOWN", 0), ("UP", 1), ("SELECT", 0), ("UP", 1)):
        e.press(button, 3)
        check(e["title_pick"] == pick, f"{button} deja señalada la opción {e['title_pick']}")
    e.press("A", 60)
    check(e["state"] == SING, "CONTINUE no lleva a cantar la melodía")
    g.run(60)
    e.press("B", 60)
    check(e["state"] == TITLE, "B no vuelve al título")


def sing(g, states, notes):
    """En CONTINUE, escribe esas notas con el mando, las canta y espera a que las juzgue."""
    e = g.e
    e.load(states["title"])
    e.press("DOWN", 6)
    e["sg_wait"] = 50                 # lo que dejara ahí el nivel
    e.press("START", 60)
    check(e["state"] == SING, f"CONTINUE no abre su pantalla (estado {e['state']})")
    at = e.symbols["song"]
    check([e[at + i] for i in range(10)] == [0] * 10 and e["sg_wait"] == 0, "no empieza en blanco")
    for i, note in enumerate(notes):
        for _ in range(8):
            if e[at + i] == note - 1:
                break
            e.press("UP" if (note - 1 - e[at + i]) % 8 < 5 else "DOWN", 3)
        if i < 9:
            e.press("RIGHT", 3)
    check([e[at + i] + 1 for i in range(10)] == list(notes) and e["sg_sel"] == 9, "el mando no escribe las notas")
    e.press("START", 3)
    heard = []
    for _ in range(320):
        g.run(1)
        if e["state"] != SING:
            break
        if e["sg_pos"] < 10 and (not heard or heard[-1] != e["sg_pos"]):
            heard.append(e["sg_pos"])
        if len(heard) == 10 and e["sg_pos"] == 255:
            break
    check(heard == list(range(10)), f"canta las notas {heard}")
    g.run(60)


def test_continue(g, states):
    """La melodía devuelve al tablero con lo guardado y tres vidas."""
    e = g.e
    for dif, tanks, pages, suits, reach in ((NORMAL, 0, 0, 1, 1), (EASY, 3, 1, 3, 2), (HARD, 9, 5, 15, 7)):
        sing(g, states, melody(reach, dif, tanks, pages, suits))
        got = [e[k] for k in ("state", "reach", "dif", "tanks", "pages", "suits", "lives", "crystals", "checkpoint")]
        check(got == [BOARD, reach, dif, min(tanks, 4), pages, suits, 3, 0, 0], f"CONTINUE deja {got}")
    sing(g, states, melody(1, NORMAL))
    next_level(g)
    check((e["world"], e["voice_count"], e["hp"]) == (1, 1, 16), "no empieza el nivel 2")


def test_wrong_song(g, states):
    e = g.e
    notes = list(melody(1, NORMAL))
    notes[3] = notes[3] % 8 + 1
    sing(g, states, notes)
    check(e["state"] == SING and [e[e.symbols["song"] + i] + 1 for i in range(10)] == notes, "una melodía mala no se queda para corregirla")
    for _ in range(6):
        e.press("LEFT", 3)
    check(e["sg_sel"] == 3, f"la flecha va por la nota {e['sg_sel'] + 1}")
    e.press("DOWN", 3)
    e.press("START", 3)
    g.run(320)
    check(e["state"] == BOARD and e["reach"] == 1, f"corregida, no vale (estado {e['state']})")


def test_secret_song(g, states):
    e = g.e
    sing(g, states, DIES_IRAE)
    check(e["state"] == MODE, f"el Dies irae no lleva a elegir la dificultad (estado {e['state']})")
    e.press("START", 60)
    next_level(g)
    check((e["world"], e["voice_count"], e["suits"]) == (0, 6, 15), f"mundo {e['world']} con {e['voice_count']} voces y trajes {e['suits']}")
    e.load(states["title"])
    e["all_voices"], e["suits"] = 1, 15
    e.press("START", 60)
    e.press("START", 60)
    next_level(g)
    check((e["voice_count"], e["suits"]) == (1, 1), "NEW GAME después del Dies irae conserva las voces o los trajes")


def digits(lines):
    """Los números de la melodía que se ven en pantalla: cinco en cada pentagrama."""
    rows = [list(map(int, line.split())) for line in lines if len(line.split()) == 5 and line.replace(" ", "").isdigit()]
    return tuple(sum(rows, [])) or None


def test_next_song(g, states):
    """Al vencer por primera vez sale la melodía, en números y cantada; Start lleva al tablero."""
    e = g.e
    for dif, pages, name in ((NORMAL, 0, "NORMAL"), (EASY, 1, "EASY"), (HARD, 1, "HARD")):
        new_game(g, states, dif)
        e["state"], e["state_timer"], e["pages"], e["world"] = VICTORY, 0, pages, 0
        e.press("START", 90)
        check(e["state"] == SONG, f"no sale la melodía (estado {e['state']})")
        lines = read_screen(g)
        check(digits(lines) == melody(1, dif, 0, pages), f"enseña {digits(lines)} y no {melody(1, dif, 0, pages)}")
        for text in (T("REMEMBER THIS SONG"), f"{T('LEVEL')} 02 - {T(name)}"):
            check(any(text in line for line in lines), f"no se lee {text}")
        g.shot(f"song_{name.lower()}")
        g.run(240)
        check(e["sg_pos"] == 10, "no la canta entera")
        e.press("A", 30)
        check(e["sg_pos"] < 10, "A no la repite")
        e.press("START", 60)
        check(e["state"] == BOARD and e["reach"] == 1, "Start no lleva al tablero")


def test_song_level(g, states):
    """LEVEL nn es el más alto al que se ha llegado; del 11 al 14, STAGE 1 a 4."""
    e = g.e
    for reach, levels, text in ((3, 7, "LEVEL 04"), (7, 7, "LEVEL 07"), (9, 14, "LEVEL 10"), (10, 14, "STAGE 01"), (14, 14, "STAGE 04")):
        new_game(g, states)
        e["reach"], e["open_levels"], e["world"] = reach, levels, 0
        e["state"], e["state_timer"] = VICTORY, 0
        e.press("START", 90)
        lines = read_screen(g)
        check(any(T(text.split()[0]) + text[5:] + " - " + T("NORMAL") in line for line in lines), f"con reach {reach} no se lee {text}")


def test_gameover_song(g, states):
    e = g.e
    start_level(g, states, 2, dif=HARD)
    e["lives"], e["pages"], e["tanks"] = 1, 1, 4
    g.die()
    g.run(60)
    lines = read_screen(g)
    check(e["state"] == GAMEOVER and digits(lines) == melody(1, HARD, 4, 1), f"en GAME OVER enseña {digits(lines)}")
    for text in map(T, ("GAME OVER", "SELECT STAGES")):
        check(any(text in line for line in lines), f"no dice {text}")
    g.shot("song_gameover")
    g.run(60)
    e.press("START", 60)
    wait_play(g)
    check((e["world"], e["lives"], e["pages"], e["dif"]) == (1, 3, 1, HARD), "continuar pierde algo de la partida")


GROUPS = [(test_codec, test_code_distance), (test_intro, test_skip), (test_title_menu, test_continue, test_wrong_song),
          (test_secret_song, test_next_song, test_song_level, test_gameover_song)]
