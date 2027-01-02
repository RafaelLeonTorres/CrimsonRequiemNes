"""La música: lo que pide el plan (compases, Dies irae, eco, choques) y que el motor la toca entera sin desincronizarse."""
import audio
from cpu import Cpu
from game import ROOT, SUFFIX, Emu, check

CHANNELS = ("p1", "p2", "tri", "noise")
PITCH = {n: i for i, n in enumerate(audio.NAMES)}
# F E F D E C D D: el canto, en semitonos de una nota a la siguiente, así vale en cualquier tono
IRAE = [-1, 1, -3, 2, -4, 2, 0]
IRAE_SECOND = [0, 2, -2, -1, -2, -2, 4, 1, -1, -2]      # F F G F E D C E F E D
CLASH = {1, 6, 11}                                      # segunda menor (o su inversión) y tritono


class Song:
    """La canción tal como está en la ROM. Cada canal: eventos (tick, duración, nota o None, instrumento)."""

    def __init__(self, g, name):
        at = g.e.offsets[f"song_{name}"]
        head = g.rom_bytes[at:at + 9]
        self.name, self.tempo, self.bank = name, head[0], at // 0x2000
        self.start = [head[1 + 2 * i] | head[2 + 2 * i] << 8 for i in range(4)]
        self.events, self.last, self.end, ticks = [], [], [], set()
        self.loop_tick, self.loop_at = 0, None
        for channel, address in enumerate(self.start):
            pos, inst, tick, events = self.bank * 0x2000 + address - 0x8000, 0, 0, []
            while g.rom_bytes[pos] not in (0xFE, 0xFF):
                if g.rom_bytes[pos] == 0xF1:                # aquí vuelve: el tick y los bytes
                    self.loop_tick, self.loop_at = tick, pos - self.bank * 0x2000 + 0x8000 + 1
                    pos += 1
                    continue
                code, arg = g.rom_bytes[pos], g.rom_bytes[pos + 1]
                pos += 2
                if code == 0xF0:
                    inst = arg
                    continue
                events.append((tick, arg, None if code == 0x80 else code, inst))
                tick += arg
            self.events.append(events)
            self.end.append(pos - self.bank * 0x2000 + 0x8000)
            self.loop = g.rom_bytes[pos] == 0xFF
            ticks.add(tick)
        check(len(ticks) == 1, f"{name}: los canales duran {ticks} ticks")
        self.ticks = ticks.pop()

    def notes(self, channel):
        return [e[2] for e in self.events[CHANNELS.index(channel)] if e[2] is not None]

    def grid(self, channel):
        """Por cada tick: (nota que suena o None, ¿empieza aquí?, instrumento)."""
        out = []
        for _, length, note, inst in self.events[CHANNELS.index(channel)]:
            out += [(note, i == 0, inst) for i in range(length)]
        return out


def songs(g):
    return [Song(g, n) for n in audio.SONGS]


def has(notes, intervals):
    steps = [b - a for a, b in zip(notes, notes[1:])]
    return any(steps[i:i + len(intervals)] == intervals for i in range(len(steps)))


def test_compases(g, states):
    clock, metronome = Song(g, "CLOCK"), Song(g, "METRONOME")
    for song in (clock, metronome):
        check(song.tempo * 16 == 96, f"{song.name}: un compás dura {song.tempo * 16} cuadros")
        ticks = [(e[0], e[1], e[2]) for e in song.events[3]]
        check([t for t, _, _ in ticks] == list(range(0, song.ticks, 4)) and all(n is not None for _, _, n in ticks),
              f"{song.name}: el tictac se para")
    check(clock.events[3] == metronome.events[3], "METRONOME no lleva el tictac de CLOCK")


def test_dies_irae(g, states):
    check(has(Song(g, "INTRO").notes("tri"), IRAE), "INTRO: no asoma en el bajo")
    check(has([n for n, _, _ in Song(g, "CRYPT").grid("tri")[::16]][:4], IRAE[:3]), "CRYPT: el bajo no lleva las cuatro primeras notas")
    engine = Song(g, "ENGINE")
    check(has(engine.notes("p1"), IRAE) and has(engine.notes("p1"), IRAE_SECOND), "ENGINE: faltan versos en la melodía")
    # el triángulo lo articula en corcheas: la nota del canto es la que cae en cada medio compás
    half = [note for note, _, _ in engine.grid("tri")[::8]]
    check(has(half, IRAE), "ENGINE: el triángulo solo no dice el Dies irae")
    check(has([note for note, _, _ in Song(g, "MAESTRO").grid("tri")[::8]], IRAE), "MAESTRO: no está en el bajo")
    check(has(Song(g, "MAESTRO").notes("p2"), IRAE), "MAESTRO: no está en el segundo pulso")
    requiem = Song(g, "REQUIEM")
    check([n % 12 for n in requiem.notes("p1")[:8]] == [PITCH[n] for n in "D E F G A F E D".split()],
          "REQUIEM: la melodía no es la última página")
    check(requiem.events[0][-1][2] is None and requiem.events[0][-1][1] >= 8, "REQUIEM: no descansa al final")


def test_echo(g, states):
    song = Song(g, "AQUEDUCT")
    first, second = song.grid("p1"), song.grid("p2")
    def heard(grid):
        return [(note, note is not None and new) for note, new, _ in grid]
    check(heard(second) == heard(first[-2:] + first[:-2]), "el eco no es exacto a dos ticks")
    volumes = list(audio.INSTRUMENTS.values())
    check(volumes[second[2][2]][1] < volumes[first[0][2]][1], "el eco no es más flojo")


def clashes(song):
    """Tiempos fuertes (1 y 3 de cada compás) donde melodía y bajo suenan a segunda menor o tritono y no se resuelve.

    Se da por resuelta si, en las 4 semicorcheas siguientes, la siguiente nota de la melodía se mueve por grado
    (1 o 2 semitonos) y ya no choca con el bajo que suene entonces.
    """
    melody, low, bad = song.grid("p1"), song.grid("tri"), []

    def clash(a, b):
        return a is not None and b is not None and (a - b) % 12 in CLASH
    for tick in range(0, song.ticks, 8):
        note = melody[tick][0]
        if not clash(note, low[tick][0]):
            continue
        following = next((t for t in range(tick + 1, min(tick + 5, song.ticks)) if melody[t][1]), None)
        if (following is None or melody[following][0] is None or not 1 <= abs(melody[following][0] - note) <= 2
                or clash(melody[following][0], low[following][0])):
            bad.append(f"compás {tick // 16 + 1} tiempo {tick % 16 // 4 + 1}")
    return bad


def test_clashes(g, states):
    # LEVEL es anterior al criterio y no se toca: tiene una séptima mayor en un tiempo 3
    found = {s.name: clashes(s) for s in songs(g) if s.name != "LEVEL"}
    check(not any(found.values()), "; ".join(f"{n}: {', '.join(b)}" for n, b in found.items() if b))


def test_boss_song(g, states):
    """La del combate: dos compases de entrada, a golpes y una escala que sube, y 24 que se repiten en tres partes."""
    song = Song(g, "BOSS")
    check((song.tempo, song.ticks, song.loop_tick, song.loop) == (5, 26 * 16, 2 * 16, True),
          f"tempo {song.tempo}, {song.ticks // 16} compases, vuelve al tick {song.loop_tick}")
    hits = [{(t, n is None) for t, _, n, _ in song.events[c] if t < 16} for c in range(3)]
    check(hits[0] == hits[1] == hits[2] and any(silent for _, silent in hits[0]), "la entrada no va a golpes al unísono")
    scale = [n for n, _, _ in song.grid("p1")[16:32]]
    check(scale == sorted(scale) and len(set(scale)) == 16, f"la escala no sube: {scale}")
    bass = [n for n, new, _ in song.grid("tri")[32:48]]
    check([bass[i] - bass[0] for i in (0, 2, 3, 4)] == [0, 12, 12, 0], "el bajo no galopa en octavas")
    melody = [n for n, _, _ in song.grid("p1")]
    a, higher = melody[32:32 + 128], melody[160:288]
    check({y - x for x, y in zip(a, higher)} == {5}, "la segunda parte no es la primera, más alta")
    check({7, 12} <= {abs(b - a) for a, b in zip(song.notes("p1"), song.notes("p1")[1:])}, "no salta quintas y octavas")


def test_board_songs(g, states):
    select, score = Song(g, "SELECT"), Song(g, "SCORE")
    check((select.tempo, select.ticks, select.loop) == (7, 128, True), f"SELECT: tempo {select.tempo}, {select.ticks} ticks")
    check((score.tempo, score.ticks, score.loop) == (9, 128, True), f"SCORE: tempo {score.tempo}, {score.ticks} ticks")
    for channel in ("p1", "tri"):
        check(has([n for n, _, _ in score.grid(channel)[::8]][:4], IRAE[:3]), f"SCORE: {channel} no empieza por el Dies irae")


def test_lengths(g, states):
    def seconds(name):
        song = Song(g, name)
        return song.ticks * song.tempo / 60.0988
    check(34 <= seconds("INTRO") <= 40, f"INTRO dura {seconds('INTRO'):.1f} s")
    check(5 <= seconds("VOICE") <= 7 and not Song(g, "VOICE").loop, f"VOICE dura {seconds('VOICE'):.1f} s")
    for name in ("CRYPT", "PASS", "SPIRES", "AQUEDUCT", "FOUNDRY", "CLOCK", "KEEP", "ENGINE"):
        song = Song(g, name)
        check(song.ticks >= 16 * 16 and song.loop, f"{name}: {song.ticks // 16} compases")
    new = list(audio.SFX)[list(audio.SFX).index("NOTE1"):]
    data = {n: tuple(audio.SFX[n][2]) for n in new}
    for name, (channel, priority, frames) in ((n, audio.SFX[n]) for n in new):
        length = len(frames) // (3 if channel == 0 else 2)
        check(length < 40, f"{name}: {length} cuadros")
        check(not name.startswith("NOTE") or priority == 8, f"{name}: prioridad {priority}")
    check(len(set(data.values())) == len(data), "dos efectos iguales")


def test_alerts(g, states):
    """Un aviso de enemigo no lo tapan el disparo ni el cristal, lleguen antes o después; la herida sí."""
    cpu = Cpu(g.e.symbols["BANK_STORY"])
    sym = cpu.sym

    def sounds(*names):
        cpu.mem[sym["sfx_on"]:sym["sfx_on"] + 2] = bytes(2)
        for name in names:
            cpu.call("play_sfx", a=sym[f"SFX_{name}"])
        return cpu.mem[sym["sfx_ptr"]] | cpu.mem[sym["sfx_ptr"] + 1] << 8
    for alert in ("ALERT", "ALERT_FALL", "ALERT_CHARGE"):
        for other in ("SHOOT", "CRYSTAL"):
            for pair in ((alert, other), (other, alert)):
                check(sounds(*pair) == sym[f"sfx_{alert}"], f"{pair}: el aviso se pierde")
        check(sounds(alert, "HURT") == sym["sfx_HURT"], f"{alert} tapa la herida")
    check(audio.SONGS["HEART"]["loop"] is True, "el tema de The Heart no se repite")


def play(g, states, name):
    """Lo que hace play_music, escrito desde fuera, y dos vueltas en la consola."""
    e, song = g.e, Song(g, name)
    e.load(states["title"])
    at = e.symbols

    def put(label, values):
        for i, value in enumerate(values):
            e[at[label] + i] = value

    def get(label, count):
        return [e[at[label] + i] for i in range(count)]
    e["mus_on"] = 0
    words = [byte for address in song.start for byte in (address & 255, address >> 8)]
    put("mus_ptr", words)
    put("mus_start", words)
    for label in ("mus_wait", "mus_vol", "mus_new", "mus_inst"):
        put(label, [0] * 4)
    put("mus_note", [0x80] * 4)
    e["mus_bank"], e["mus_tempo"], e["mus_tick"], e["mus_paused"], e["mus_on"] = song.bank, song.tempo, 1, 0, 1
    e.audio_peak = 0

    def state():
        e["title_idle"] = 0                 # que el título no se canse de esperar y repita la historia
        ptr = get("mus_ptr", 8)
        return [ptr[2 * i] | ptr[2 * i + 1] << 8 for i in range(4)], get("mus_wait", 4), get("mus_note", 4)
    seen = []
    e.run(1)
    for _ in range(song.ticks - 1):
        seen.append(state())
        e.run(song.tempo)
    seen.append(state())
    check(e.audio_peak > 1000, f"{name}: no suena")
    for channel in range(4):
        pointers = [s[0][channel] for s in seen]
        check(pointers == sorted(pointers) and pointers[-1] == song.end[channel],
              f"{name}: el canal {CHANNELS[channel]} no recorre sus datos")
    if not song.loop:
        e.run(song.tempo * 2)
        check(state()[2] == [0x80] * 4 and state()[0] == song.end, f"{name}: no termina")
        return
    # segunda vuelta: en cada tick, lo mismo que en la primera (el primer tick difiere solo en de dónde viene)
    e.run(song.tempo)
    for tick in range(song.loop_tick, song.ticks):
        check(state() == seen[tick], f"{name}: se desincroniza en el tick {tick} de la segunda vuelta")
        e.run(song.tempo)
    check(e["mus_bank"] == song.bank, f"{name}: el juego cambió de canción")


def test_play_story(g, states):
    for name in ("TITLE", "INTRO", "VOICE", "ENDING", "REQUIEM"):
        play(g, states, name)


def test_play_levels(g, states):
    for name in ("LEVEL", "CATHEDRAL", "CRYPT", "PASS", "SPIRES", "AQUEDUCT", "FOUNDRY", "CLOCK"):
        play(g, states, name)


def test_play_end(g, states):
    for name in ("KEEP", "ENGINE", "BOSS", "COURT", "METRONOME", "MAESTRO", "VICTORY", "GAMEOVER", "SELECT", "SCORE"):
        play(g, states, name)


def test_pal(g, states):
    """A 50 Hz la música va al mismo paso que a 60: en 10 segundos de consola avanza lo mismo, con un 2 % de margen.
    Va sola en su grupo: el núcleo es uno por proceso, y arrancar otra consola deja inservible la de las demás."""
    e = g.e
    if g.core != "fceumm":              # solo FCEUmm deja elegir la región; en los otros la consola es NTSC
        return f"omitido en {g.core}"
    rom, symbols = ROOT / "build" / f"crimson_requiem{SUFFIX}.nes", ROOT / "build" / f"symbols{SUFFIX}.txt"
    rates = {}
    for region, fps in (("NTSC", 60.0988), ("PAL", 50.007), ("Dendy", 50.007)):
        other = Emu(g.core, rom, symbols, {"fceumm_region": region})
        other.run(60)
        check(other["tv_pal"] == (region != "NTSC"), f"{region}: la consola se toma por {other['tv_pal']}")
        ticks, before = 0, other["mus_frame"]
        for _ in range(500):
            other.run(1)
            now = other["mus_frame"]
            ticks += (now - before) % (16 * other["mus_tempo"])
            before = now
        rates[region] = ticks / (500 / fps)
    slow = {r: round(v, 1) for r, v in rates.items() if abs(v / rates["NTSC"] - 1) > 0.02}
    check(not slow, f"pasos de música por segundo {slow}, en NTSC {rates['NTSC']:.1f}")
    return ", ".join(f"{r} {v:.1f}" for r, v in rates.items())


GROUPS = [[test_compases, test_dies_irae, test_echo, test_clashes, test_boss_song, test_board_songs, test_lengths, test_alerts, test_play_story],
          [test_play_levels], [test_play_end], [test_pal]]
