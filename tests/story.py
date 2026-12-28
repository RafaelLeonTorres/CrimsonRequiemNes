"""La historia: la intro, el menú del título, la melodía que guarda la partida y CONTINUE."""
import random

from cpu import Cpu
from game import *  # noqa: F401,F403
from game import ROOT
from scenes import read_story

DIES_IRAE = [4, 3, 4, 2, 3, 1, 2, 2]
STORY_TEXT = read_story(ROOT / "assets" / "story.txt")


def melody(level, dif, pages):
    """La cuenta de PLAN.md hecha aparte: las ocho notas, del 1 al 8. Nivel 11 = juego acabado."""
    data = level - 1 << 10 | dif << 8 | pages
    rest = data << 10
    for i in range(13, -1, -1):
        if rest >> 10 + i & 1:
            rest ^= 0x4F9 << i
    value = (data << 10 | rest) ^ 0x2A43F0
    return tuple((value >> 3 * i & 7) + 1 for i in range(7, -1, -1))


def games():
    return [(level, dif, pages) for level in range(2, 12) for dif in range(3) for pages in range(1 << min(level, 9) - 1)]


def test_codec(g, states):
    """Las 3 066 partidas posibles, ida y vuelta, y melodías que no son de ninguna."""
    cpu = Cpu(24)
    at, known, fields = cpu.sym["song"], {melody(*game): game for game in games()}, ("world", "dif", "pages")

    def read(notes):
        cpu.mem[at:at + 8] = bytes(n - 1 for n in notes)
        cpu["reach"] = 99
        cpu.call("song_read")
        return cpu.c and (cpu["world"] + 1, cpu["dif"], cpu["pages"])
    for notes, game in known.items():
        for name, value in zip(fields, (game[0] - 1, *game[1:])):
            cpu[name] = value
        cpu.call("song_make")
        got = tuple(n + 1 for n in cpu.mem[at:at + 8])
        check(got == notes, f"{game} canta {got} y no {notes}")
    made = {notes: game for notes, game in known.items() if game[0] <= cpu.sym["LEVEL_COUNT"] or game[0] == 11}
    chance = random.Random(1)
    some = chance.sample(sorted(made), min(len(made), 300))
    for notes in some:
        check(read(notes) == made[notes] and cpu["reach"] == cpu["world"], f"{notes} no devuelve {made[notes]}")
    wrong = [DIES_IRAE, [2, 3, 4, 5, 6, 4, 3, 2]] + [[chance.randint(1, 8) for _ in range(8)] for _ in range(300)]
    for notes in chance.sample(sorted(known), 300):
        i, j = chance.sample(range(8), 2)
        changed, swapped = list(notes), list(notes)
        changed[i] = changed[i] % 8 + 1
        swapped[i], swapped[j] = swapped[j], swapped[i]
        wrong += [changed, swapped]
    for notes in wrong:
        check((read(notes) or None) == made.get(tuple(notes)), f"{notes} se toma por una partida")
    return f"{len(known)} partidas, {len(wrong)} melodías ajenas"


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
    check(any("NEW GAME" in line for line in lines) and any("CONTINUE" in line for line in lines), "el título no enseña su menú")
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
    check([e[at + i] for i in range(8)] == [0] * 8 and e["sg_wait"] == 0, "no empieza en blanco")
    for i, note in enumerate(notes):
        for _ in range(8):
            if e[at + i] == note - 1:
                break
            e.press("UP" if (note - 1 - e[at + i]) % 8 < 5 else "DOWN", 3)
        if i < 7:
            e.press("RIGHT", 3)
    check([e[at + i] + 1 for i in range(8)] == list(notes) and e["sg_sel"] == 7, "el mando no escribe las notas")
    e.press("START", 3)
    heard = []
    for _ in range(260):
        g.run(1)
        if e["state"] != SING:
            break
        if e["sg_pos"] < 8 and (not heard or heard[-1] != e["sg_pos"]):
            heard.append(e["sg_pos"])
        if len(heard) == 8 and e["sg_pos"] == 255:
            break
    check(heard == list(range(8)), f"canta las notas {heard}")
    g.run(60)


def test_continue(g, states):
    """La melodía de cada dificultad devuelve la partida con lo que toca por el nivel."""
    e = g.e
    for dif, pages in ((NORMAL, 0), (EASY, 1), (HARD, 1)):
        sing(g, states, melody(2, dif, pages))
        got = [e[k] for k in ("state", "world", "reach", "dif", "pages", "lives", "crystals", "checkpoint")]
        check(got == [INTRO, 1, 1, dif, pages, 3, 0, 0], f"CONTINUE deja {got}")
        wait_play(g)
        check((e["world"], e["voice_count"], e["hp"]) == (1, 1, 16), "no empieza el nivel 2")


def test_wrong_song(g, states):
    e = g.e
    notes = list(melody(2, NORMAL, 0))
    notes[3] = notes[3] % 8 + 1
    sing(g, states, notes)
    check(e["state"] == SING and [e[e.symbols["song"] + i] + 1 for i in range(8)] == notes, "una melodía mala no se queda para corregirla")
    for _ in range(4):
        e.press("LEFT", 3)
    check(e["sg_sel"] == 3, f"la flecha va por la nota {e['sg_sel'] + 1}")
    e.press("DOWN", 3)
    e.press("START", 3)
    g.run(260)
    check(e["state"] == INTRO and e["world"] == 1, "corregida, no vale")


def test_secret_song(g, states):
    e = g.e
    sing(g, states, DIES_IRAE)
    check(e["state"] == MODE, f"el Dies irae no lleva a elegir la dificultad (estado {e['state']})")
    e.press("START", 60)
    wait_play(g)
    check((e["world"], e["voice_count"]) == (0, 6), f"mundo {e['world']} con {e['voice_count']} voces")
    e.load(states["title"])
    e["all_voices"] = 1
    e.press("START", 60)
    e.press("START", 60)
    wait_play(g)
    check(e["voice_count"] == 1, "NEW GAME después del Dies irae conserva las seis voces")


def test_finished_song(g, states):
    """Con el juego acabado se elige el nivel, sin pasarse de los que hay."""
    e = g.e
    sing(g, states, melody(11, HARD, 255))
    check(e["state"] == SING and e["sg_pick"] == 1, "el juego acabado no deja elegir el nivel")
    check(any("START AT LEVEL 01" in line for line in read_screen(g)), "no dice por qué nivel se empieza")
    e.press("DOWN", 4)
    check(e["sg_pick"] == 1, "deja elegir el nivel 0")
    for _ in range(12):
        e.press("UP", 4)
    last = e.symbols["LEVEL_COUNT"]
    check(e["sg_pick"] == last and any(f"START AT LEVEL {last:02}" in line for line in read_screen(g)), f"llega al nivel {e['sg_pick']}")
    e.press("START", 60)
    got = [e[k] for k in ("state", "world", "reach", "dif", "pages")]
    check(got == [INTRO, last - 1, 10, HARD, 255], f"empieza con {got}")


def digits(lines):
    """Los números de la melodía que se ven en pantalla."""
    return next((tuple(map(int, line.split())) for line in lines if len(line.split()) == 8 and line.replace(" ", "").isdigit()), None)


def test_next_song(g, states):
    """Al pasar de nivel sale su melodía, en números y cantada; Start sigue con el nivel."""
    e = g.e
    for dif, pages, name in ((NORMAL, 0, "NORMAL"), (EASY, 1, "EASY"), (HARD, 1, "HARD")):
        new_game(g, states, dif)
        e["state"], e["state_timer"], e["pages"], e["world"] = VICTORY, 0, pages, 0
        e.press("START", 90)
        check(e["state"] == SONG, f"no sale la melodía (estado {e['state']})")
        lines = read_screen(g)
        check(digits(lines) == melody(2, dif, pages), f"enseña {digits(lines)} y no {melody(2, dif, pages)}")
        for text in ("REMEMBER THIS SONG", f"LEVEL 02 - {name}"):
            check(any(text in line for line in lines), f"no se lee {text}")
        g.shot(f"song_{name.lower()}")
        g.run(200)
        check(e["sg_pos"] == 8, "no la canta entera")
        e.press("A", 30)
        check(e["sg_pos"] < 8, "A no la repite")
        e.press("START", 60)
        check(e["state"] == INTRO and e["world"] == 1, "Start no sigue con el nivel")


def test_gameover_song(g, states):
    e = g.e
    start_level(g, states, 2, dif=HARD)
    e["lives"], e["pages"] = 1, 1
    g.die()
    g.run(60)
    lines = read_screen(g)
    check(e["state"] == GAMEOVER and digits(lines) == melody(2, HARD, 1), f"en GAME OVER enseña {digits(lines)}")
    check(any("GAME OVER" in line for line in lines), "no dice GAME OVER")
    g.shot("song_gameover")
    g.run(60)
    e.press("START", 60)
    wait_play(g)
    check((e["world"], e["lives"], e["pages"], e["dif"]) == (1, 3, 1, HARD), "continuar pierde algo de la partida")


GROUPS = [(test_codec,), (test_intro, test_skip), (test_title_menu, test_continue, test_wrong_song),
          (test_secret_song, test_finished_song, test_next_song, test_gameover_song)]
