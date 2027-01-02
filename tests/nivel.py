#!/usr/bin/env python3
"""Comprueba un nivel contra PLAN.md: python tests/nivel.py N [--mapa] [--enemigos] [--jefe] [--fotos] [--pendientes]. Sin decir nada, todo.

--mapa      contenido de cada tramo, que se pueda cruzar con y sin trajes, que cada puerta pida su voz, premios, menú, parpadeo y las 12 fotos
--enemigos  vida y elemento, lo que cuestan de dibujos y de tiempo, y tests/worldN.py en los tres núcleos
--jefe      robots en las tres dificultades, destellos y tests/bossN.py en los tres núcleos
--fotos     solo las 12 fotos de build/nivelN/, sueltas y juntas en hoja.png
--pendientes  los botes, trajes y corazones nuevos que el mapa aún no tiene no cuentan como fallo

El explorador lleva siempre BREEZE, que se tiene desde el principio; los trajes escondidos, solo para lo que los pide.
"""
import argparse
import functools
import random
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import game
from game import *  # noqa: F401,F403
import assets
from cpu import frozen

CORES = ("fceumm", "mesen", "nestopia")
ELEMENTS = {"ninguno": 0, "FIRE": 1, "ICE": 2, "WIND": 3, "THUNDER": 4, "WATER": 5}
PRIZES = {"vida": "L", "fragmento": "J", "Surge": "U"}
STEPS = {(4, "J"): "O", (2, "$"): "E"}   # premios a los que se llega subiéndose a ese enemigo, congelado con ICE
STAGES = {11: "I", 12: "II", 13: "III", 14: "IV"}      # las etapas del nivel oculto: `### Etapa I: Kyrie`
NEW_PRIZES = {"bote": "$", "traje": "@", "corazón": "H"}
NEW_TITLE = "### Caminos y premios nuevos en los niveles 1 a 7"
SUITS = {name: suit for suit, name in SUIT_NAMES.items()}
# los bloques en los que cada voz cambia lo que Aria puede hacer; WIND planea en cualquier sitio
ACTS = {FIRE: {"ice", "melt"}, ICE: {"fan", "gust_right", "gust_left", "gust_level", "gust_up"}, THUNDER: {"conductor", "live"}, WATER: {"lava", "hot", "flame"}}
COST_LIMIT = 1500                 # ciclos de un enemigo por cuadro, entre moverse y dibujarse
FLICKER_LIMIT = 22                # tanto por ciento de cuadros con más de 8 sprites en una línea, disparando sin parar


# ------------------------------------------------------------------ lo que dice el plan

def table_rows(text):
    return [[c.strip() for c in line.strip().strip("|").split("|")] for line in text.splitlines() if line.startswith("|")]


def plan(level):
    """Enemigos {letra: (elemento, vida)} y, por tramo, letras, letras de HARD, puertas (las voces que abren cada una) y premios {letra: voz}."""
    text = (ROOT / "PLAN.md").read_text(encoding="utf-8")
    title = f"### Etapa {STAGES[level]}:" if level in STAGES else f"### Nivel {level}:" if level > 2 else "### Niveles 1 y 2:"
    check(title in text, f"PLAN.md no tiene el nivel {level}")
    rows = table_rows(text.split(title)[1].split("\n### ")[0])
    foes, chunks, inside = {}, [dict(foes="", hard="", gates=[], prizes={}, beacon=0, capsules=0) for _ in range(12)], level > 2
    for row in rows:
        if row[0] == "Letra":
            inside = level > 2 or row[1] == f"Nivel {level}"
        elif re.fullmatch(r"`\w`", row[0]) and inside:
            foes[row[0][1]] = ELEMENTS.get(row[2]), int(row[3]) if row[3].isdigit() else 0
        elif row[0].isdigit() and level <= 2:
            cell = row[2 * level]
            chunks[int(row[0])].update(foes=re.sub(r"\(.*?\)| ", "", cell), hard="".join(re.findall(r"\+(\w)", cell)))
        elif row[0].isdigit() and len(row) == 6:
            extra = row[5]
            chunks[int(row[0])] = dict(
                foes=row[2].replace(" ", ""), hard=row[3].replace(" ", ""), gates=[tuple(VOICES.index(v) for v in gate.split(" o ")) for gate in row[4].split(", ") if gate],
                prizes={ch: next((i for i, v in enumerate(VOICES) if re.search(rf"{name} \({v}\)", extra)), 0) for name, ch in PRIZES.items() if name in extra},
                beacon=int((re.findall(r"★(\d)", extra) or [0])[0]), capsules=int((re.findall(r"(\d) cápsulas", extra) or ["cápsula" in extra])[0]))
    if level == 2:                    # el único con fragmento de los dos que ya estaban
        chunks[int(re.search(r"^\| 2 \| (\d+) \| ninguna", text, re.M)[1])]["prizes"] = {"J": 0}
    return foes, chunks


def voices_at(level):
    """Con qué voces se llega a ese nivel."""
    return tuple(range(max(1, min(6, level - 1))))


def useful(level, voices):
    """De esas voces, las que en ese nivel cambian algo. Cada una de más multiplica la búsqueda."""
    kinds = {b.args[1] for b in art.parse(ROOT / "assets" / "art" / f"tiles{level}.txt")[2] if b.kind == "metatile"}
    kinds |= {"lava"} if level == 13 else set()      # su agua la mueve WATER a través de las pilas
    return tuple(v for v in voices if v == WIND or kinds & ACTS.get(v, set()))


def explorers(level, *without):
    """Lo que lleva el explorador: BREEZE, que hace de CRIMSON, y las voces útiles, menos las que se digan."""
    return (BREEZE, *useful(level, [v for v in voices_at(level) if v not in without]))


def start_level(g, states, level, **how):
    """El de game.py; la etapa IV, con sus nueve portales ya sellados: aquí se mira el camino, no los jefes."""
    state = game.start_level(g, states, level, **how)
    if level == 14:
        g.e["sealed"], g.e[g.e.symbols["sealed"] + 1] = 0xFF, 1
        g.run(2)
        state = g.e.save()
    return state


def new_prizes(level):
    """La tabla de caminos y premios nuevos: [(tramos, letra, [lo que pide])]."""
    text = (ROOT / "PLAN.md").read_text(encoding="utf-8")
    check(NEW_TITLE in text, "PLAN.md no tiene la tabla de premios nuevos")
    out = []
    for row in table_rows(text.split(NEW_TITLE)[1].split("\n### ")[0]):
        if row[0] != str(level):
            continue
        chunks = [int(n) for n in re.findall(r"\d+", row[1])]
        needs = re.findall(r"\b(?:BREEZE|LEAP|TIDE|WING|FIRE|ICE|WIND|THUNDER|WATER)\b", row[3])
        out += [(chunks, letter, needs) for name, letter in NEW_PRIZES.items() if name in row[2]]
    return out


def check_content(level):
    """El mapa contra el plan, tramo a tramo. Devuelve lo que no cuadra."""
    world = [b for b in art.parse(ROOT / "assets" / "art" / f"tiles{level}.txt")[2] if b.kind == "metatile"]
    columns, spawns, _ = assets.read_level(ROOT / "assets" / f"level{level}.txt", world)
    foes, chunks = plan(level)
    letters, wrong, there = assets.FOES + assets.ITEMS, [], [Counter() for _ in range(12)]
    for c, r, code, param in spawns:
        there[c // 16][letters[(code & ~assets.HARD) - 1] + ("+" if code & assets.HARD else "")] += 1
    for n, (want, have) in enumerate(zip(chunks, there)):
        for hard, mark in ((want["foes"], ""), (want["hard"], "+")):
            got = "".join(sorted(ch * have[ch + mark] for ch in assets.FOES if ch != "M"))
            if sorted(got) != sorted(hard):
                wrong.append(f"tramo {n}: enemigos{' de HARD' if mark else ''} '{got}', el plan dice '{hard}'")
        if level > 1 and have["J"] != ("J" in want["prizes"]):
            wrong.append(f"tramo {n}: {have['J']} fragmentos")
        if level > 2:
            for name, ch in PRIZES.items():
                if have[ch] != (ch in want["prizes"]):
                    wrong.append(f"tramo {n}: {have[ch]} de '{ch}' ({name}), debía haber {int(ch in want['prizes'])}")
            if have["K"] != (want["beacon"] > 0):
                wrong.append(f"tramo {n}: {have['K']} balizas")
            if have["H"] < want["capsules"]:
                wrong.append(f"tramo {n}: falta su cápsula")
    solid = [art.collision(b) == "solid" for b in world]
    if not all(solid[col[r]] for col in columns[176:] for r in (11, 12)):
        wrong.append("la arena (tramo 11) necesita suelo en las filas 11 y 12 de sus 16 columnas")
    if sum(there[11].values()):
        wrong.append("en la arena no va ningún objeto")
    return wrong


# ------------------------------------------------------------------ trabajos, cada uno en su proceso con su núcleo

def begin_worker():
    global G, STATES
    G, STATES = boot("fceumm")


def item_taken(letter):
    """Función que dice si ya se ha recogido el objeto de esa letra."""
    code = assets.type_of(letter)
    types = G.level_data("level_tables", 0x400)[0x380:0x3C0]
    at = G.e.symbols["spawn_state"] + types.index(code)
    return lambda: G.e[at] == 3


def job_cross(level, part):
    """De una baliza a la siguiente con las voces que se tienen; y luego lo mismo con enemigos, invulnerable y disparando, para medir."""
    e = G.e
    start = start_level(G, STATES, level, checkpoint=part)
    if e["hp"] < e["max_hp"]:
        return f"FALLO al reaparecer en la baliza {part} le pegan antes de que pueda moverse", 0, 0
    goal = (lambda: e["boss_state"]) if part == 3 else (lambda: e["checkpoint"] > part)
    state, way, tried = route(level, start, goal, explorers(level))
    if not state:
        return f"FALLO de la baliza {part} no se llega a la siguiente: lo más lejos, x={way} (tramo {way // 256}, columna {way % 256 // 16})", 0, 0
    e.load(start)
    lag, crowded, frames, most, sym = e["lag_count"], 0, 0, 0, e.symbols
    for move in way:
        if isinstance(move, int):
            use(G, move)
            if level in BY_CHUNKS and not isinstance(move, Voice):
                e.run(1)                    # como en la búsqueda: si no, el reloj se corre
            continue
        before, clean = e.save(), None
        if level in BY_CHUNKS:              # disparando se descuadra y se queda contra una puerta: se mira antes dónde debe acabar
            for pressed in presses(G, move):
                if e["dead_timer"] or e["boss_state"]:
                    break
                e["invuln"], e["hp"], e["energy"] = 60, e["max_hp"], 16
                e.run(1, *pressed)
            clean = e["px", 2]
            e.load(before)
        for tries in range(2):            # si con los disparos se cae, la repite sin disparar
            counted = [0, 0]
            for n, pressed in enumerate(presses(G, move)):
                if e["dead_timer"] or e["boss_state"]:
                    break
                e["invuln"], e["hp"], e["energy"] = 60, e["max_hp"], 16
                e.run(1, *pressed, *(["B"] if not tries and n % 8 < 4 and "B" not in pressed else []))
                lines = Counter()
                for i in range(1, 64):
                    y = e.ram[0x200 + i * 4]
                    if y < 239:
                        lines.update(range(y, y + 16))
                top = max(lines.values(), default=0)
                most, counted = max(most, top), [counted[0] + 1, counted[1] + (top > 8)]
            astray = clean is not None and abs(e["px", 2] - clean) > 12
            if clean is None or tries or not (e["dead_timer"] or astray):
                frames, crowded = frames + counted[0], crowded + counted[1]
            if not (e["dead_timer"] or astray and not tries):
                break
            e.load(before)
    lost = (e["lag_count"] - lag) % 256
    text = (f"baliza {part}: {len(way)} jugadas ({tried} probadas); con enemigos y disparando, {100 * crowded // max(frames, 1)} % de cuadros "
            f"con más de 8 sprites en una línea ({most} como mucho), {lost} perdidos")
    return ("FALLO " if lost else "") + text, crowded, frames


def job_foot(level, part):
    """Ningún traje hace falta para terminar: de una baliza a la siguiente sin BREEZE ni ningún otro."""
    start = start_level(G, STATES, level, checkpoint=part)
    goal = (lambda: G.e["boss_state"]) if part == 3 else (lambda: G.e["checkpoint"] > part)
    state, way, _ = route(level, start, goal, (CRIMSON, *useful(level, voices_at(level))), limit=30000)
    if not state:
        return f"FALLO de la baliza {part} no se llega a la siguiente sin trajes: lo más lejos, x={way} (tramo {way // 256}, columna {way % 256 // 16})"
    return f"baliza {part} sin ningún traje: {len(way)} jugadas"


# En el nivel 8 las plataformas no paran nunca y cada sitio se multiplica: se busca tramo a tramo y sin irse lejos hacia atrás
BY_CHUNKS = (8, 14)
LONG = {8: 40000, 9: 12000, 12: 40000, 14: 40000}              # y con seis voces, las búsquedas que hay que agotar son largas


class Voice(int):
    """La voz con la que empieza la búsqueda de un tramo: se pone sin gastar un cuadro."""


def shorten(start, way, done):
    """El explorador da muchas vueltas: quita de su camino las jugadas sin las que también se llega."""
    e = G.e

    def replay(moves):
        e.load(start)
        for i, move in enumerate(moves):
            if isinstance(move, Voice):
                use(G, move)
            elif not do_move(G, move):
                break
            elif done():
                return e.save(), moves[:i + 1]
        return None
    best = replay(way)
    check(best, "el camino no se repite igual")
    size = len(best[1]) // 2
    while size:
        i = 0
        while i < len(best[1]):
            shorter = replay(best[1][:i] + best[1][i + size:])
            if shorter:
                best = shorter
            else:
                i += size
        size //= 2
    return best


def route(level, start, done, voices, limit=6000, upto=None):
    """Como search hasta done() (o hasta la x upto); en los niveles de BY_CHUNKS, de tramo en tramo."""
    e = G.e
    if level not in BY_CHUNKS:
        if level in (9, 11):                # con voces y trajes de más la búsqueda no sale del tramo 6: bastan las que el nivel pide
            voices = (CRIMSON, *useful(level, voices_at(level)))
        return search(G, start, done, voices, limit=limit)
    state, way, tried = start, [], 0
    while True:
        e.load(state)
        begin, x = state, e["px", 2]
        target = (x // 256 + 1) * 256 + 4
        if upto:
            target = min(target, upto)
        for step in (12, 4):                           # hay sitios desde los que hay que ponerse muy justo
            state, moves, n = search(G, begin, lambda: done() or e["px", 2] >= target, voices, (max(x - 96, 0), target + 192), limit, step)
            tried += n
            if state:
                break
        if not state:
            return None, moves, tried
        e.load(state)
        end = e["px", 2], e["py", 2]                    # que acabe en el mismo sitio: desde otro puede no haber vuelta
        state, moves = shorten(begin, [Voice(voices[0]), *moves], lambda: done() or e["px", 2] >= target and abs(e["px", 2] - end[0]) <= 12 and e["py", 2] == end[1])
        way += moves
        e.load(state)
        if done():
            return state, way, tried


def reach_chunk(level, chunk, beacons):
    """Deja a Aria en el suelo al principio de ese tramo, habiendo pasado los de antes como toca."""
    part = sum(b < chunk for b in beacons)
    start = start_level(G, STATES, level, checkpoint=part)
    if chunk == 0:
        return start
    x = chunk * 256 + 4
    state, way, _ = route(level, start, lambda: G.e["px", 2] >= x, explorers(level), upto=x)
    check(state, f"no se llega al tramo {chunk}: lo más lejos, x={way}")
    return state


def named(what):
    """Si una búsqueda no acaba, que se sepa cuál."""
    def wrap(job):
        def run(*args):
            try:
                return job(*args)
            except AssertionError as error:
                raise AssertionError(f"{what} {args[1:3]}: {error}") from None
        run.__name__ = run.__qualname__ = job.__name__
        return functools.wraps(job)(run)
    return wrap


@named("puerta (tramo, voces)")
def job_gate(level, chunk, gate, beacons):
    """Sin esa voz, o sin ninguna de las que valen, no se pasa de ese tramo aunque se prueben todas las demás. Si valen varias, con una sola sí."""
    names = " ni ".join(VOICES[v] for v in gate)
    e = G.e
    start = reach_chunk(level, chunk, beacons)
    if e["px", 2] >= (chunk + 1) * 256:
        return f"FALLO la puerta de {names} del tramo {chunk} ya se ha pasado al llegar"
    goal = lambda: e["boss_state"] or e["px", 2] >= (chunk + 1) * 256 + 8  # noqa: E731
    area = (chunk * 256 - 32, (chunk + 1) * 256 + 128) if level in (*BY_CHUNKS, 12) else (chunk * 256 - 128, 0xFFFF)
    state, way, tried = search(G, start, goal, explorers(level, *gate), area=area, step=4, limit=LONG.get(level, 6000))
    if state:
        return f"FALLO el tramo {chunk} se cruza sin {names}: {way}"
    for voice in gate if len(gate) > 1 else ():
        others = [v for v in gate if v != voice]
        if not search(G, start, goal, explorers(level, *others), area=area, limit=LONG.get(level, 6000))[0]:
            return f"FALLO el tramo {chunk} no se cruza con {VOICES[voice]}, sin {' ni '.join(VOICES[v] for v in others)}"
    return f"tramo {chunk}: sin {names} no se pasa (lo más lejos, columna {way % 256 // 16}; {tried} jugadas)" + ("; con una sola, sí" if len(gate) > 1 else "")


# premios en un hueco cerrado por tres lados: sin su voz se busca desde el suelo de delante, sin las páginas de atrás (no se acaban de explorar)
MOUTH = {(14, "L"): (10, 9), (11, "L"): (8, 11)}        # (nivel, letra): (columna del tramo, fila del suelo)


@named("premio (tramo, letra)")
def job_prize(level, chunk, letter, voice, beacons):
    """El premio se alcanza con las voces que se tienen y no sin la que pide."""
    name, step = next(n for n, ch in PRIZES.items() if ch == letter), STEPS.get((level, letter))
    G.step = kind(step) if step else 0
    start = reach_chunk(level, chunk, beacons)
    taken, area = item_taken(letter), (chunk * 256, chunk * 256 + 288)
    state, way, tried = search(G, start, taken, explorers(level), area, limit=LONG.get(level, 6000))
    G.step = 0
    if not state:
        return f"FALLO no se alcanza {name} en el tramo {chunk} ({tried} jugadas)"
    if voice:
        if (level, letter) in MOUTH:
            col, row = MOUTH[level, letter]
            G.e.load(start)
            G.e["px", 2], G.e["py", 2], G.e["pvx", 2], G.e["pvy", 2] = chunk * 256 + col * 16, row * 16 - 28, 0, 0
            G.run(20)
            start, area = G.e.save(), (chunk * 256 + (col - 2) * 16, area[1])
        if search(G, start, taken, explorers(level, *(() if step else (voice,))), area, step=4, limit=LONG.get(level, 6000))[0]:      # sin escalón, ni con todas
            return f"FALLO {name} del tramo {chunk} se coge sin {VOICES[voice]}"
    return f"{name} del tramo {chunk}: en {len(way)} jugadas" + (f", y sin {VOICES[voice]} no se llega" if voice else "")


def job_new(level, chunks, letter, needs, beacons, pending):
    """Un bote, traje o corazón nuevo: se alcanza con lo que se tiene al llegar, BREEZE y lo que pide, y sin eso no."""
    name = next(n for n, ch in NEW_PRIZES.items() if ch == letter)
    where = f"{name} del tramo {' y '.join(map(str, chunks))} ({' y '.join(needs)})"
    later = "PENDIENTE" if pending else "FALLO PENDIENTE"
    world = [b for b in art.parse(ROOT / "assets" / "art" / f"tiles{level}.txt")[2] if b.kind == "metatile"]
    _, spawns, _ = assets.read_level(ROOT / "assets" / f"level{level}.txt", world)
    there = [i for i, s in enumerate(spawns) if s[2] == assets.type_of(letter) and s[0] // 16 in chunks]
    if not there:
        return f"{later} {where}: el mapa aún no lo tiene"
    e, at = G.e, G.e.symbols["spawn_state"]
    suits = [BREEZE] + [SUITS[n] for n in needs if n in SUITS and n != "BREEZE"]
    voices = range(6) if len(suits) > 1 else voices_at(level)

    def carried(drop=None, only=None):
        have = [s for s in suits if SUIT_NAMES[s] != drop]
        ours = useful(level, [v for v in voices if VOICES[v] != drop and (only is None or VOICES[v] in only)])
        return (*have, *ours) if BREEZE in have else (CRIMSON, *have, *ours)
    start = reach_chunk(level, min(chunks), beacons)
    step = kind(STEPS[level, letter]) if "ICE" in needs and (level, letter) in STEPS else 0
    iced = start
    if step:                      # con el enemigo del tramo aún en pie: si no, la llegada ya lo habría quitado
        G.step = step
        iced = reach_chunk(level, min(chunks), beacons)
    area = (max(min(chunks) * 256 - 128, 0), max(chunks) * 256 + 288)
    wrong = []
    for i in there:
        taken = lambda: e[at + i] == 3  # noqa: E731
        G.step = step
        state, way, tried = search(G, iced, taken, carried(), area, limit=12000)      # con trajes y voces hay mucho que probar: el bote del 5 pide 7000
        if not state:
            wrong.append(f"no se alcanza ({tried} jugadas)")
            continue
        # al quitar algo, solo las voces que el premio pide: con todas, la búsqueda entera no acaba
        extra = []
        for n in needs:
            G.step = 0 if n == "ICE" else step
            if search(G, start if n == "ICE" else iced, taken, carried(n, needs), area, limit=30000, step=4)[0]:
                extra.append(n)
        G.step = 0
        if not extra:
            if letter == "H":             # los demás corazones del tramo pueden ser los de antes
                return f"{where}: en {len(way)} jugadas, y sin ello no se llega"
        else:
            wrong.append(f"se coge sin {' ni '.join(extra)}")
    if letter == "H":
        return f"{later} {where}: ningún corazón de ahí pide eso ({'; '.join(wrong)})"
    return f"FALLO {where}: {'; '.join(wrong)}" if wrong else f"{where}: se alcanza, y sin ello no"


def pinned(e, x, frames, *buttons):
    """Esos cuadros sin que el viento, si lo hay, mueva a Aria y con ella la cámara."""
    for _ in range(frames):
        e["px", 2], e["pvx", 2] = x, 0
        e.run(1, *buttons)


def field(e, x):
    """El campo de juego sin sprites, con Aria en x."""
    shown = e["ppumask"]
    e["ppumask"] = 0x0A
    pinned(e, x, 2)
    data = bytes(e.raw[0])
    e["ppumask"] = shown
    pinned(e, x, 1)
    return data


def job_photos(level, first, menu):
    """Tres tramos desde first: la foto de cada uno con sus enemigos y, si toca, que el menú no deje restos."""
    e, wrong, alive, types = G.e, [], G.e.symbols["spawn_state"], G.e.symbols["o_type"]
    start = start_level(G, STATES, level, dif=HARD)
    for chunk in range(first, first + 3):
        e.load(start)
        travel(G, max(chunk * 256 + 116, 60))
        e.ram[types:types + MAX_OBJ] = bytes(MAX_OBJ)            # y ahora, cada uno en su sitio
        for i in range(assets.MAX_SPAWNS):
            e[alive + i] = 3 * (e[alive + i] == 3)
        for _ in range(12):
            e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2], e["invuln"], e["hp"] = max(chunk * 256 + 116, 60), 20, 0, 0, 0, 16
            e.run(1)
        e.screenshot(ROOT / "build" / f"nivel{level}" / f"tramo{chunk:02}.png", 3)
        if not menu or e["boss_state"]:
            continue
        if e["hint_t"]:                                          # al pasar cogió un sabueso: su aviso, que se vaya ya
            e["hint_t"] = 1
        e["fan_timer"] = 255                                     # ni ventiladores: el aviso de quien es empujada cambia el marcador
        hold(G, 3)
        e.ram[types:types + MAX_OBJ] = bytes(MAX_OBJ)            # sin golpes, premios ni nadie que aparezca: el marcador no cambia
        e["pal_dirty"], e["invuln"], e["spawn_end"] = 1, 90, 1
        x = e["px", 2]
        pinned(e, x, 2)
        before = field(e, x)
        for _ in range(2):
            pinned(e, x, 2, "START")
            pinned(e, x, 14)
        if e["state"] != PLAY or field(e, x) != before:
            wrong.append(chunk)
    return f"FALLO el menú deja restos en los tramos {wrong}" if wrong else f"tramos {first} a {first + 2}: fotos" + (" y menú limpio" if menu else "")


def sheet(level):
    """Las 12 fotos en una hoja, de izquierda a derecha y de arriba abajo."""
    from PIL import Image
    folder, page = ROOT / "build" / f"nivel{level}", None
    for n in range(12):
        photo = Image.open(folder / f"tramo{n:02}.png")
        w, h = photo.width // 2, photo.height // 2
        page = page or Image.new("RGB", (3 * w + 8, 4 * h + 12), (90, 90, 90))
        page.paste(photo.resize((w, h), Image.NEAREST), (n % 3 * (w + 4), n // 3 * (h + 4)))
    page.save(folder / "hoja.png")


def job_foe(level, letter, want):
    """Vida y elemento del plan, y lo que cuesta cada cuadro con Aria cerca, lejos y saltando."""
    e, t = G.e, kind(letter) - 1
    stage(G, STATES, level)
    hp, elem = G.level_data("foe_hp", 11)[t], G.level_data("foe_elem", 11)[t]
    wrong = []
    if want and want[1] != hp:
        wrong.append(f"tiene {hp} de vida, el plan dice {want[1]}")
    if want and want[0] not in (None, elem):
        wrong.append(f"su elemento es {elem}, el plan dice {want[0]}")
    worst, sprites, buttons = 0, 0, ((), ("LEFT",), ("RIGHT",), ("A",), ("RIGHT", "A"))
    for dx in (-90, 40, 100):
        stage(G, STATES, level)
        foe(G, letter, dx)
        for n in range(480):
            e["invuln"], e["hp"] = 60, e["max_hp"]
            e.run(1, *buttons[n // 48 % 5])
            if not e["o_type"]:
                break
            if n % 6 == 0:
                cpu = frozen(G)
                cpu["obj_i"] = 0
                cost = cpu.call("bk_update", x=0)
                cpu = frozen(G)
                cpu["oam_left"], cpu["oam_idx"], cpu["obj_draw"] = 50, 36, 0
                cost += cpu.call("draw_object", x=0)
                sprites = max(sprites, 50 - cpu["oam_left"])
                worst = max(worst, cost)
    if worst > COST_LIMIT:
        wrong.append(f"cuesta {worst} ciclos por cuadro (máximo {COST_LIMIT})")
    text = f"{letter}: vida {hp}, elemento {elem}, {worst} ciclos, {sprites} sprites"
    return f"FALLO {text}: {'; '.join(wrong)}" if wrong else text


# ------------------------------------------------------------------ el jefe

ACTIONS = [lambda k: [], lambda k: ["LEFT"], lambda k: ["RIGHT"], lambda k: ["A"] * (k < 22), lambda k: ["LEFT"] + ["A"] * (k < 22),
           lambda k: ["RIGHT"] + ["A"] * (k < 22), lambda k: ["DOWN"],
           lambda k: [["LEFT"], ["DOWN"], ["DOWN", "A"]][k] if k < 3 else [], lambda k: [["RIGHT"], ["DOWN"], ["DOWN", "A"]][k] if k < 3 else []]


def trigger(e, n):
    """Carga y suelta; con otra voz, especiales mientras quede barra y luego toques."""
    if e["voice"] and e["world"] == 11 and e["boss_y"] < 64:     # The Last Measure en lo alto: guarda el especial cargado
        return ["B"]
    if e["voice"] and e["energy"] < 4:
        return ["B"] if n % 10 < 3 else []
    return ["B"] if e["charge"] < e["charge_full"] else []


def job_fight(level, seed, dif, slips, voice=CRIMSON, still=False):
    """Un combate de 100 s como mucho. El robot mira 36 cuadros por delante y se equivoca slips de cada vez. Devuelve cómo acaba."""
    e, frames, light, flashes, lit = G.e, 0, None, [], 0
    arena(G, STATES, level, voice, dif)
    random.seed(seed)
    e.run(random.randrange(1, 60))
    over = lambda: e["dead_timer"] or e["boss_state"] >= B_DYING  # noqa: E731
    lag = e["lag_count"]

    def worth():
        d = (e["boss_x", 2] + 11 - e["px", 2] + 256) % 512 - 256      # el 14, invisible, está 512 px más allá
        life = e["boss_hp"] - 48 * (level == 14 and e["boss_part"] > 0)   # que la barra del 14 se llene otra vez es un avance
        return (e["hp"] * 100 * (not e["dead_timer"]) - life * 12 - abs(abs(d) - 90) * .15
                - (20 if (d > 0) == (e["facing"] == 1) else 0) + random.random() * 30)
    while frames < 6000 and not over():
        if level == 14 and e["boss_part"]:      # tercera fase: la voz que vence al color de ahora
            e["voice"] = (e["boss_elem"] - 2) % 5 + 1
        now, action = e.save(), ACTIONS[0]
        if not still:
            values = []
            for a in ACTIONS:
                e.load(now)
                for k in range(36):
                    e.run(1, *trigger(e, frames + k), *a(k))
                values.append(worth())
            e.load(now)
            action = random.choice(ACTIONS) if random.random() < slips else ACTIONS[values.index(max(values))]
        for k in range(16):
            e.run(1, *trigger(e, frames), *action(k))
            frames += 1
            if seed == 0 and frames % 2 == 0:
                level_now = brightness(e)
                if light is not None and abs(level_now - light) > 25:
                    flashes.append(frames)
                light = level_now
            if over():
                break
    won = e["boss_state"] >= B_DYING and not e["dead_timer"]
    per_second = max((sum(f <= g < f + 60 for g in flashes) for f in flashes), default=0)
    return dict(won=won, hp=e["hp"] if won else 0, left=e["boss_hp"], time=frames // 60, lag=(e["lag_count"] - lag) % 256, flashes=per_second)


def brightness(e):
    """Luz media de la pantalla, de 0 a 255."""
    return sum(e.image().convert("L").resize((16, 15)).getdata()) / 240


def check_boss(level, pool):
    def fights(count, *args, **more):
        return [pool.submit(job_fight, level, i, *args, **more) for i in range(count)]
    weak = {2: WATER, 3: FIRE, 4: ICE, 5: WIND, 6: THUNDER, 7: WATER, 12: WATER, 13: THUNDER}.get(level)
    groups = {"quieto y disparando": fights(2, NORMAL, 0, still=True), "NORMAL, CRIMSON, sin fallos": fights(10, NORMAL, 0),
              "EASY, CRIMSON, 3 fallos de 10": fights(10, EASY, .3), "HARD, CRIMSON, sin fallos": fights(10, HARD, 0),
              "NORMAL, CRIMSON, 5 fallos de 10": fights(10, NORMAL, .5)}      # el robot torpe: si gana casi siempre, el jefe es un paseo
    if weak:
        groups[f"NORMAL, {VOICES[weak]}, sin fallos"] = fights(6, NORMAL, 0, voice=weak)
    ok, times = True, {}
    for name, jobs in groups.items():
        done = [j.result() for j in jobs]
        wins = sum(d["won"] for d in done)
        times[name] = sum(d["time"] for d in done) / len(done)
        good = wins == 0 if "quieto" in name else wins <= 5 if "5 fallos" in name else wins >= len(done) * (.6 if "EASY" in name else .7)
        good &= not any(d["lag"] for d in done) and max(d["flashes"] for d in done) <= 2
        ok &= good
        print(f"  {'OK   ' if good else 'FALLO'} {name}: gana {wins} de {len(done)}, {times[name]:.0f} s de media, vida al ganar "
              f"{sum(d['hp'] for d in done) / max(wins, 1):.0f}, {sum(d['lag'] for d in done)} cuadros perdidos, "
              f"{max(d['flashes'] for d in done)} cambios fuertes de luz en un segundo", flush=True)
    if weak and times[f"NORMAL, {VOICES[weak]}, sin fallos"] >= times["NORMAL, CRIMSON, sin fallos"]:
        ok = False
        print(f"  FALLO con {VOICES[weak]}, que es su debilidad, no cae antes")
    return ok


# ------------------------------------------------------------------ todo junto

def modules(names):
    """Esos archivos de pruebas en los tres núcleos a la vez."""
    names = [n for n in names if (ROOT / "tests" / f"{n}.py").exists()]
    if not names:
        print("  FALLO no hay archivo de pruebas")
        return False
    runs = [subprocess.Popen([sys.executable, str(ROOT / "tests" / "playtest.py"), core, "--only", *names], stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, encoding="utf-8") for core in CORES]
    ok = True
    for core, run in zip(CORES, runs):
        text = run.communicate()[0]
        ok &= run.returncode == 0
        print(f"  {'OK   ' if run.returncode == 0 else 'FALLO'} pruebas en {core}")
        if run.returncode or core == "fceumm":
            print(text)
    return ok


def report(jobs):
    ok = True
    for job in jobs:
        try:
            text = job.result()
        except AssertionError as e:
            text = f"FALLO {e}"
        text = text if isinstance(text, str) else text[0]
        ok &= not text.startswith("FALLO")
        print("  " + (text if text.startswith(("FALLO", "PENDIENTE")) else "OK    " + text), flush=True)
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("level", type=int)
    for name in ("mapa", "enemigos", "jefe", "fotos", "pendientes"):
        ap.add_argument(f"--{name}", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    everything = not (args.mapa or args.enemigos or args.jefe or args.fotos)
    level = args.level
    built = subprocess.run([sys.executable, str(ROOT / "build.py")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
    print("\n".join(line for line in built.stdout.splitlines() if built.returncode or f"nivel {level}:" in line or f"jefe {level}:" in line or "bancos" in line))
    if built.returncode:
        sys.exit(1)
    foes, chunks = plan(level)
    ok = True
    with ProcessPoolExecutor(12, initializer=begin_worker) as pool:
        if args.mapa or everything:
            print("Mapa:")
            wrong = check_content(level)
            print("\n".join("  FALLO " + w for w in wrong) or "  OK    cada tramo lleva lo que dice el plan")
            beacons = [n for n, c in enumerate(chunks) if c["beacon"]]
            crossings = [pool.submit(job_cross, level, part) for part in range(4)]
            jobs = crossings + [pool.submit(job_foot, level, part) for part in range(4)]
            jobs += [pool.submit(job_gate, level, n, v, beacons) for n, c in enumerate(chunks) for v in c["gates"]]
            jobs += [pool.submit(job_prize, level, n, ch, v, beacons) for n, c in enumerate(chunks) for ch, v in c["prizes"].items()]
            jobs += [pool.submit(job_new, level, c, ch, needs, beacons, args.pendientes) for c, ch, needs in new_prizes(level)]
            jobs += [pool.submit(job_photos, level, first, True) for first in (0, 3, 6, 9)]
            ok &= report(jobs) and not wrong
            sheet(level)
            crowded, frames = (sum(j.result()[i] for j in crossings if not j.exception()) for i in (1, 2))
            share = 100 * crowded / max(frames, 1)
            ok &= share <= FLICKER_LIMIT
            print(f"  {'OK   ' if share <= FLICKER_LIMIT else 'FALLO'} en todo el nivel, {share:.0f} % de cuadros con más de 8 sprites en una línea (máximo {FLICKER_LIMIT})")
        elif args.fotos:
            ok &= report([pool.submit(job_photos, level, first, False) for first in (0, 3, 6, 9)])
            sheet(level)
        if args.enemigos or everything:
            print("Enemigos:")
            ok &= report([pool.submit(job_foe, level, letter, foes[letter]) for letter in foes])
            ok &= modules([f"world{level}"])
        if args.jefe or everything:
            print("Jefe:")
            ok &= check_boss(level, pool)
            ok &= level == 1 or modules([f"boss{level}"])
    print(f"nivel {level}: " + ("TODO OK" if ok else "hay FALLOS"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
