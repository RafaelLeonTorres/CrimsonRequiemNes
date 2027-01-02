"""El tablero de jefes, el mapa del nivel oculto y por dónde se pasa de uno a otro (src/board.asm)."""
from game import *  # noqa: F401,F403
from game import ROOT
from cpu import Cpu
from hub import beaten

BLOCKS = {b.name: b for b in art.parse(ROOT / "assets" / "art" / "board.txt")[2]}
CELL_LEVEL = [3, 1, 5, 6, 8, 2, 0, 4, 7]       # el nivel (desde 0) de cada casilla
NAMES = ["AUTOMATON FOREST", "IRON CATHEDRAL", "FROZEN CRYPT", "HOWLING PASS", "STORM SPIRES", "DROWNED AQUEDUCT",
         "EMBER FOUNDRY", "CLOCKWORK GALLERY", "CRIMSON KEEP", "THE REQUIEM ENGINE"]
STAGE_NAMES = ["I  KYRIE", "II  DIES IRAE", "III  LACRIMOSA", "IV  LUX AETERNA"]
NAMES, STAGE_NAMES = [T(n) for n in NAMES], [T(n) for n in STAGE_NAMES]
TENTH = 9
FADE = 17                                      # cuadros que tarda en subir el brillo, con el tablero parado


class Face:
    def __init__(self, rows):
        self.rows = rows


def open_hub(g, states, reach, unveil=0, levels=None, wait=30, **more):
    """El tablero (o el mapa) recién abierto con esos niveles vencidos, escritos en la RAM antes de elegir la dificultad."""
    e = g.e
    pick_mode(g, states)
    e["reach"], e["unveil"] = reach, unveil
    if levels:
        e["open_levels"] = levels
    for name, value in more.items():
        e[name] = value
    e.press("START", 1)
    for _ in range(200):
        g.run(1)
        if e["state"] in (BOARD, MAP) and e["ppumask"]:
            break
    check(e["state"] in (BOARD, MAP), f"no se abre (estado {e['state']})")
    g.run(FADE + wait)


def shows(g, cell):
    """Qué enseña una casilla: 'velo', 'vencida', 'encendida' u otra cosa."""
    x, y = 48 + 64 * (cell % 3), 32 + 64 * (cell // 3)
    face = BLOCKS[f"face{CELL_LEVEL[cell] + 1}"]
    for name, block in (("velo", BLOCKS["velo"]), ("vencida", Face(beaten(face.rows))), ("encendida", face)):
        if looks_like(g, block, x, y, False):
            return name
    return "otra cosa"


def expected(cell, reach, levels):
    level = CELL_LEVEL[cell]
    return "velo" if level > reach or level >= levels else "encendida" if level == reach else "vencida"


def text(g):
    return [line.strip() for line in read_screen(g)]


def tenth_shown(g):
    """El órgano y el Maestro, en el centro."""
    return looks_like(g, BLOCKS["decimo"], 96, 80, False)


def test_states(g, states):
    """Con cada número de niveles vencidos: qué casillas se ven, dónde empieza el cursor y qué se lee."""
    e = g.e
    for reach, levels in [(r, 7) for r in range(8)] + [(r, 9) for r in range(5, 10)] + [(9, 7), (8, 7)]:
        open_hub(g, states, reach, levels=levels, tanks=reach % 10, suits=15 if reach > 5 else 1)
        cells = [0, 1, 2, 3, 5, 6, 7, 8] + ([] if reach >= 9 else [4])
        got = {c: shows(g, c) for c in cells}
        want = {c: expected(c, reach, levels) for c in cells}
        check(got == want, f"reach {reach}, {levels} niveles: {got}")
        top = min(reach, levels - 1)
        cur = TENTH if reach >= 9 else CELL_LEVEL.index(top)
        check(e["bd_cur"] == cur, f"reach {reach}: el cursor empieza en {e['bd_cur']} y no en {cur}")
        counts = T("TANKS 0  SUITS 1").replace("1", str(4 if reach > 5 else 1)).replace("0", str(reach % 10))
        second = T("ALL NINE ARE SILENT") if cur == TENTH else counts
        name = NAMES[TENTH if cur == TENTH else top]
        lines = text(g)
        for want_line in (T("SELECT A STAGE"), name, second):
            check(want_line in lines, f"reach {reach}: no se lee {want_line}")
        check(tenth_shown(g) == (reach >= 9), f"reach {reach}: el décimo {'no ' if reach >= 9 else ''}está")
        check(e["mus_now"] == e.symbols["MUS_SELECT"], "no suena la música del tablero")
        g.shot(f"board_{reach}_{levels}")
    check(e["lag_count"] == 0, f"{e['lag_count']} cuadros perdidos")


def moves(g, steps):
    for button, cell in steps:
        g.e.press(button, 12)
        check(g.e["bd_cur"] == cell, f"{button} lleva a la casilla {g.e['bd_cur']} y no a la {cell}")
        name = NAMES[TENTH if cell == TENTH else CELL_LEVEL[cell]]
        g.run(20)
        check(name in text(g), f"en la casilla {cell} no se lee {name}")


def test_cursor(g, states):
    e = g.e
    open_hub(g, states, 0)
    moves(g, [(b, 6) for b in ("UP", "DOWN", "LEFT", "RIGHT")])
    open_hub(g, states, 3)                # se ven las casillas 6, 1, 5 y 0; empieza en la 0
    moves(g, [("LEFT", 0), ("UP", 0), ("RIGHT", 1), ("RIGHT", 5), ("RIGHT", 5), ("DOWN", 6), ("DOWN", 6), ("UP", 0), ("DOWN", 6)])
    open_hub(g, states, 7, levels=7)      # sin el décimo, arriba no hay nada
    moves(g, [("UP", 0), ("UP", 0)])


def test_tenth(g, states):
    """Del décimo se baja a las nueve casillas y se vuelve, y con los nueve vencidos se entra."""
    e = g.e
    open_hub(g, states, 9, levels=9)
    moves(g, [("DOWN", 4)])
    check(not tenth_shown(g) and shows(g, 4) == "vencida", f"al bajar, el centro enseña {shows(g, 4)}")
    moves(g, [("UP", 1), ("UP", TENTH)])
    check(tenth_shown(g), "no vuelve el décimo")
    moves(g, [("LEFT", 3), ("UP", 0), ("UP", TENTH), ("RIGHT", 5)])
    open_hub(g, states, 9, levels=7)      # con siete niveles, el centro está tapado
    moves(g, [("DOWN", 7)])
    check(shows(g, 4) == "velo", f"el centro enseña {shows(g, 4)}")
    g.shot("board_hidden_tenth")
    for button in ("A", "START"):
        open_hub(g, states, 9)
        e.press(button, 60)
        check((e["state"], e["world"]) == (INTRO, TENTH), f"con los nueve vencidos no se entra en el décimo: estado {e['state']}, {e['world']}")
    check(e["lag_count"] == 0, f"{e['lag_count']} cuadros perdidos")


def test_enter(g, states):
    e = g.e
    for button in ("A", "START"):
        open_hub(g, states, 3, checkpoint=2)
        moves(g, [("RIGHT", 1)])
        e[e.symbols["spawn_state"] + 5] = 3
        e["fallen"] = 1
        e.press(button, 45)
        got = [e[k] for k in ("state", "world", "checkpoint", "reach")]
        check(got == [INTRO, 1, 0, 3], f"{button} deja {got}")
        check(T("THE IRON CATHEDRAL") in text(g), "no sale su rótulo")
        wait_play(g)
        check(e[e.symbols["spawn_state"] + 5] != 3, "lo recogido otra vez no vuelve")
        check(not e["fallen"], "en un nivel recién empezado, la cápsula no da su vida")
    open_hub(g, states, TENTH)             # ya están los diez: con nueve vencidos el cursor va al centro
    check(e["bd_cur"] == TENTH, f"empieza en {e['bd_cur']}")
    e.press("SELECT", 30)
    check(e["state"] == BOARD, "SELECT lleva a un mapa que aún no toca")


def test_unveil(g, states):
    """Primero la cara vencida con su aspa; luego, con un destello, la siguiente. Menos de 2 segundos, y un botón lo salta."""
    e = g.e
    for reach, new in ((1, 1), (6, 3), (8, 4)):
        open_hub(g, states, reach, unveil=1, levels=9, wait=0)
        check(shows(g, new) == "velo", f"reach {reach}: la nueva no empieza tapada")
        white, frames = [], 0
        while e["bd_anim"] and frames < 150:
            g.run(1)
            white.append(e[e.symbols["pal_buf"] + 9] == 0x30)
            frames += 1
        check(not e["bd_anim"] and frames < 100, f"reach {reach}: tarda {frames} cuadros más el fundido")
        flashes = sum(b and not a for a, b in zip([False] + white, white))
        check(flashes == 1 and 4 <= sum(white) <= 30, f"reach {reach}: {flashes} destellos de {sum(white)} cuadros")
        g.run(30)
        check(shows(g, new) == "encendida" and e["bd_cur"] == new and e["unveil"] == 0, f"reach {reach}: queda {shows(g, new)}")
        check(e["lag_count"] == 0, f"{e['lag_count']} cuadros perdidos")
    open_hub(g, states, 1, unveil=1, wait=5)
    e.press("A", 40)
    check(e["state"] == BOARD and not e["bd_anim"] and shows(g, 1) == "encendida", "A no salta el destape, o además entra")
    open_hub(g, states, 9, unveil=1, levels=9, wait=0)
    check(not tenth_shown(g) and shows(g, 4) == "vencida", "el décimo está antes de destaparse")
    g.run(130)
    check(tenth_shown(g) and e["bd_cur"] == TENTH, "no se destapa el décimo")
    open_hub(g, states, 7, unveil=1, levels=7, wait=0)
    check(not e["bd_anim"], "sin nivel nuevo no hay nada que destapar")


def win(g, world):
    """Desde el rótulo o GAME OVER, vence el nivel world (se fuerza la victoria) y pasa hasta la pantalla que sigue."""
    e = g.e
    e["world"], e["state"], e["state_timer"] = world, VICTORY, 0
    e.press("START", 90)


def test_flow(g, states):
    """La primera vez: voz o LEVEL CLEAR, melodía y destape. Al repetir: LEVEL CLEAR, melodía y sin destape."""
    e = g.e
    new_game(g, states)
    wait_play(g)
    fresh = [e[e.symbols["spawn_state"] + i] == 3 for i in range(64)]        # en NORMAL, los de HARD ya cuentan como recogidos
    g.run(20)
    hold(g, 90, "RIGHT")
    check([e[e.symbols["spawn_state"] + i] == 3 for i in range(64)] != fresh, "no recoge nada")
    give_up(g)
    win(g, 0)
    check((e["state"], e["reach"]) == (SONG, 1), f"tras vencer: estado {e['state']}, reach {e['reach']}")
    e.press("START", 45)
    check(e["state"] == BOARD and e["bd_anim"] == 1, "no hay destape")
    g.run(120)
    moves(g, [("DOWN", 6)])
    e.press("A", 45)
    wait_play(g)
    states_now = [e[e.symbols["spawn_state"] + i] for i in range(64)]
    check([s == 3 for s in states_now] == fresh and e["checkpoint"] == 0, "el nivel repetido no empieza limpio")
    give_up(g)
    win(g, 0)
    check((e["state"], e["reach"]) == (SONG, 1), f"al repetir: estado {e['state']}, reach {e['reach']}")
    e.press("START", 45)
    check(e["state"] == BOARD and e["bd_anim"] == 0, "al repetir hay destape")

    boss = e.symbols["SCR_VICTORY"]
    for world, reach, voice, cells in ((0, 0, False, False), (1, 1, True, False), (1, 3, False, False), (6, 6, False, True),
                                       (6, 7, False, False), (5, 5, True, False), (5, 6, False, False)):
        arena_screen(g, states, world, reach, boss)
        if voice:
            check(e["state"] == STORY and e["sc_now"] == e.symbols["SC_voice"], f"nivel {world + 1}: no libera su voz")
            continue
        lines = text(g)
        check(e["state"] == VICTORY and T("LEVEL CLEAR") in lines, f"nivel {world + 1} con reach {reach}: estado {e['state']}")
        check((T("TWO MORE LIFE CELLS") in lines) == cells, f"nivel {world + 1} con reach {reach}: la vida")
        if cells:
            g.shot("clear_life")


def give_up(g):
    """Desde la partida, a GAME OVER: allí está el banco de las pantallas y se puede forzar la victoria."""
    g.e["lives"] = 1
    g.die()
    g.run(30)


def arena_screen(g, states, world, reach, screen):
    """Lo que sale al caer el jefe de ese nivel: se hace que la historia abra la pantalla de victoria."""
    open_scene(g, states, "intro3")
    e = g.e
    e["world"], e["reach"], e["sc_exit"] = world, reach, screen
    e.press("START", 90)


def test_gameover(g, states):
    """En GAME OVER, START continúa y SELECT va al tablero, también desde el nivel 1."""
    e = g.e
    start_level(g, states, 1)
    e["lives"] = 1
    g.die()
    g.run(130)
    check(e["state"] == GAMEOVER and T("SELECT STAGES") in text(g), "no ofrece el tablero")
    saved = e.save()
    e.press("SELECT", 90)
    got = [e[k] for k in ("state", "lives", "crystals", "bd_anim")]
    check(got == [BOARD, 3, 0, 0], f"SELECT deja {got}")
    e.press("A", 45)
    wait_play(g)
    check((e["world"], e["lives"], e["checkpoint"]) == (0, 3, 0), "no se entra desde el tablero")
    e.load(saved)
    e.press("START", 45)
    wait_play(g)
    check((e["world"], e["lives"]) == (0, 3), "START no continúa")


def test_from_menu(g, states):
    """En un nivel ya vencido, SELECT dentro del menú sale al tablero; en el que toca, no hace nada."""
    e = g.e
    for level in (1, 4):
        e.load(start_level(g, states, level))
        e["shake"] = 40
        e.press("START", 14)
        e["reach"] = level - 1
        e.press("SELECT", 90)
        check(e["state"] == MENU, f"SELECT saca del nivel {level} sin haberlo vencido")
        e["reach"] = level
        e.press("SELECT", 20)
        check(e["state"] == MENU, "la primera pulsación de SELECT ya sale")
        e.press("SELECT", 90)
        check(e["state"] == BOARD and not e["split_on"], f"desde el nivel {level} no sale el tablero (estado {e['state']})")
        check(shows(g, CELL_LEVEL.index(level - 1)) == "vencida" and T("SELECT A STAGE") in text(g), "el tablero sale roto")
        e.press("A", 45)
        wait_play(g)
        check(e["world"] == level and not e["mus_paused"], "del tablero no se entra en el nivel que toca")


def mark(g, stage_):
    """El color del aro de una etapa: 'rojo', 'naranja' o 'gris'."""
    x, y = ((32, 176), (80, 128), (160, 144), (192, 64))[stage_]
    r, gr, b = g.e.image().convert("RGB").getpixel((x + 8 - (256 - g.e.image().width) // 2, y + 1 - (240 - g.e.image().height) // 2))[:3]
    if abs(r - gr) < 30 and abs(gr - b) < 30:
        return "gris"
    return "naranja" if gr > 90 else "rojo"


def lit(g, segment):
    """Puntos blancos en el centro de un tramo del pentagrama."""
    x, y = ((64, 160), (128, 144), (184, 112))[segment]
    img = g.e.image().convert("RGB")
    left_, top = (256 - img.width) // 2, (240 - img.height) // 2
    return sum(min(img.getpixel((x + i - left_, y + j - top))) > 200 for i in range(-6, 7) for j in range(-6, 7)) > 5


def test_map(g, states):
    """Con 10 a 14: aros, tramos encendidos, nombre y la cruceta."""
    e = g.e
    for reach in range(10, 15):
        open_hub(g, states, reach)
        done = reach - 10
        check(e["state"] == MAP, f"reach {reach}: no sale el mapa")
        got = [mark(g, s) for s in range(4)]
        want = ["rojo"] * done + ["naranja"][:4 - done] + ["gris"] * (3 - done)
        check(got == want, f"reach {reach}: los aros son {got}")
        check([lit(g, s) for s in range(3)] == [s < done for s in range(3)], f"reach {reach}: tramos {[lit(g, s) for s in range(3)]}")
        here = min(done, 3)
        lines = text(g)
        for line in (T("THE UNFINISHED SCORE"), STAGE_NAMES[here]):
            check(line in lines, f"reach {reach}: no se lee {line}")
        check(e["mp_pos"] == here * 24, f"reach {reach}: Aria está en el paso {e['mp_pos']}")
        g.shot(f"map_{reach}")
        for button, want_stage in [("RIGHT", here), ("UP", here)] + [("LEFT", max(here - n, 0)) for n in (1, 2, 3, 4)] + \
                                  [("RIGHT", min(1, here)), ("UP", min(2, here)), ("DOWN", max(min(2, here) - 1, 0))]:
            e.press(button, 40)
            check(e["mp_goal"] == want_stage * 24 == e["mp_pos"], f"reach {reach}: {button} lleva a {e['mp_pos']}")
            check(STAGE_NAMES[want_stage] in text(g), f"reach {reach}: no dice {STAGE_NAMES[want_stage]}")
        saved, stage_ = e.save(), e["mp_goal"] // 24
        for button in ("A", "START"):
            e.load(saved)
            e.press(button, 40)
            if e.symbols["LEVEL_COUNT"] <= 10 + stage_:
                check(e["state"] == MAP, "deja entrar en una etapa que no existe")
                continue
            check((e["state"], e["world"]) == (INTRO, 10 + stage_), f"{button} no entra en la etapa {stage_ + 1}: estado {e['state']}")
            wait_play(g)
    check(e["lag_count"] == 0, f"{e['lag_count']} cuadros perdidos")


def test_map_walk(g, states):
    """Tras vencer una etapa, Aria anda hasta la siguiente y el tramo se ilumina a su paso."""
    e = g.e
    for reach in (11, 12, 13):
        open_hub(g, states, reach, unveil=1, wait=0)
        start, goal = (reach - 11) * 24, (reach - 10) * 24
        check(e["mp_pos"] <= start + 2 and e["mp_goal"] == goal, f"reach {reach}: sale en {e['mp_pos']}")
        counts, frames = [], 0
        while e["mp_pos"] != goal and frames < 100:
            g.run(1)
            counts.append(e["mp_lit"])
            frames += 1
        check(frames < 60 and counts == sorted(counts) and len(set(counts)) > 5, f"reach {reach}: {frames} cuadros, {len(set(counts))} pasos")
        g.run(5)
        check(lit(g, reach - 11) and e["unveil"] == 0, "el tramo no queda encendido")
    open_hub(g, states, 11, unveil=1, wait=3)
    e.press("A", 10)
    check(e["mp_pos"] == 24 and e["state"] == MAP and lit(g, 0), "un botón no lleva a Aria al final")
    for reach in (10, 14):
        open_hub(g, states, reach, unveil=1, wait=0)
        check(e["mp_pos"] == e["mp_goal"], f"reach {reach}: anda sin venir de una etapa")
    check(e["lag_count"] == 0, f"{e['lag_count']} cuadros perdidos")


def test_select(g, states):
    """SELECT va del mapa al tablero y vuelve; al vencer el décimo jefe sale el mapa."""
    e = g.e
    open_hub(g, states, 10, levels=9)
    e.press("SELECT", 60)
    check(e["state"] == BOARD and tenth_shown(g) and shows(g, 0) == "vencida", f"SELECT no lleva al tablero (estado {e['state']})")
    moves(g, [("DOWN", 4)])
    e.press("SELECT", 60)
    check(e["state"] == MAP, "SELECT no vuelve al mapa")
    new_game(g, states)
    e["reach"], e["open_levels"] = 9, 14
    win(g, 9)
    check((e["state"], e["sc_now"]) == (STORY, e.symbols["SC_bridge1"]), f"tras el Maestro no sale el puente: estado {e['state']}")
    e.press("START", 90)                            # el puente
    e.press("START", 90)                            # la melodía
    check((e["state"], e["reach"]) == (MAP, 10), f"tras el décimo: estado {e['state']}, reach {e['reach']}")


VBLANK_LIMIT = 2250      # ciclos desde que entra la NMI hasta la última escritura en $2007; el vblank NTSC dura 2273


def test_vblank(g, states):
    """Lo que la NMI sube en cada cuadro cabe en el vblank: en el tablero, en el mapa y andando por un nivel."""
    e, sym = g.e, g.e.symbols
    cpu = Cpu(sym["BANK_STORY"])
    worst = [0, b""]

    def cost(ram):
        cpu.mem[:0x800] = ram
        cpu["nmi_ready"], cpu["ppu_busy"] = 1, 0
        cpu.call("nmi", stop="cli")
        return cpu.io.get(0x2007, 0)

    def look():
        if e["nmi_ready"] and e["ppumask"] and not e["ppu_busy"]:
            ram = bytes(e.ram[i] for i in range(0x800))
            took = cost(ram)
            if took > worst[0]:
                worst[:] = took, ram
    run = g.run

    def spy(frames, *buttons):
        for _ in range(frames):
            run(1, *buttons)
            look()
    g.run, seen = spy, {}
    try:
        test_unveil(g, states)
        test_flow(g, states)          # aquí sale lo más caro: la paleta y cinco filas de la cara vencida
        seen["tablero"], board = worst[0], worst[1]
        worst[:] = 0, b""
        test_map_walk(g, states)
        seen["mapa"] = worst[0]
        worst[:] = 0, b""
        e.load(start_level(g, states, 1))
        travel(g, 900)                # por el aire: suben columnas
        seen["nivel"] = worst[0]
    finally:
        g.run = run
    check(max(seen.values()) <= VBLANK_LIMIT, f"se sale del vblank: {seen}")
    check(min(seen.values()) > 600, f"no se ha medido nada: {seen}")
    # el medidor nota lo que cuesta de más: una fila de 20 baldosas en el peor cuadro del tablero ya no cabe
    more = bytearray(board)
    at = sym["vram_buf"] + more[sym["vram_len"]]
    more[at:at + 24] = bytes([0x20, 0x00, 20]) + bytes(20) + bytes(1)
    check(cost(bytes(more)) > VBLANK_LIMIT, f"con 20 baldosas más el medidor dice {cost(bytes(more))}")
    return ", ".join(f"{k} {v}" for k, v in seen.items())


GROUPS = [(test_vblank,), (test_states,), (test_cursor, test_tenth, test_enter), (test_unveil, test_flow), (test_gameover, test_from_menu),
          (test_map, test_map_walk, test_select)]
