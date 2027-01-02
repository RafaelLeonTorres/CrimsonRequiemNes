#!/usr/bin/env python3
"""Música y efectos originales de CRIMSON REQUIEM -> build/gen/music.asm (datos) y common.asm (tablas del motor).

Notación: "NOTA:ticks" (un tick = 1/16), "R:n" silencio, "|" separa compases de 16 ticks.
En el ruido: k bombo, s caja, h platillo. El triángulo se escribe en su octava real.
loop: True vuelve al principio; un número, al compás que sigue a esos tantos de entrada.
"""

CPU_HZ = 1789773
BANK_SIZE = 0x2000
SPARE = 1024                 # lo que queda libre en cada banco de música
MORE_BANKS = (45, 46, 47)    # a partir del cuarto, detrás del de textos (44)
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# nombre: (ciclo de trabajo, volumen, cuadros por cada -1 de volumen; 0 = sostenido)
INSTRUMENTS = {
    "lead": (2, 9, 9), "soft": (1, 6, 10), "arp": (0, 6, 3), "bass": (0, 15, 0),
    "stab": (0, 8, 1), "kick": (0, 11, 2), "snare": (0, 8, 2), "hat": (0, 4, 1),
    "organ": (2, 8, 0), "pipes": (1, 5, 0), "crystal": (0, 6, 4), "whistle": (2, 9, 24), "drop": (1, 9, 5),
    "echo": (1, 4, 5), "mbox": (1, 9, 7), "tick": (0, 6, 1), "tock": (0, 4, 1), "hammer": (0, 14, 2),
    "thunder": (0, 11, 5),
}
DRUMS = {"k": ("kick", 13), "s": ("snare", 6), "h": ("hat", 1),
         "t": ("tick", 3), "o": ("tock", 7), "m": ("hammer", 11), "r": ("thunder", 14)}


def note_index(name):
    pitch, octave = name[:-1], int(name[-1])
    return (octave - 2) * 12 + NAMES.index(pitch)


def freq(index):
    return 65.406 * 2 ** (index / 12)


# ------------------------------------------------------------------ canciones
def arp(chords, shape=(0, 1, 2, 3, 2, 1, 0, 2)):
    return " | ".join(" ".join(f"{c.split()[i]}:2" for i in shape) for c in chords)


def bass(roots, shape=(0, 0, 12, 0, 0, 0, 7, 12)):
    def up(name, semis):
        i = note_index(name) + semis
        return f"{NAMES[i % 12]}{i // 12 + 2}"
    return " | ".join(" ".join(f"{up(r, s)}:2" for s in shape) for r in roots)


AM, F, C, G = "A3 C4 E4 A4", "F3 A3 C4 F4", "C3 E3 G3 C4", "G3 B3 D4 G4"
DM, E, EM, D = "D3 F3 A3 D4", "E3 G#3 B3 E4", "E4 G4 B4 E5", "D4 F#4 A4 D5"
CH, BM, AMH = "C4 E4 G4 C5", "B3 D#4 F#4 B4", "A3 C4 E4 A4"
GH, BB, AH = "G3 B3 D4 G4", "A#3 D4 F4 A#4", "A3 C#4 E4 A4"
GM, FH = "G3 A#3 D4 G4", "A3 C4 F4 A4"

DRUM_BAR = "k:2 h:2 s:2 h:2 k:2 k:2 s:2 h:2"

SONGS = {
    "TITLE": dict(
        tempo=10, loop=True,
        p1=("soft", """A4:6 E5:2 D5:4 C5:4 | C5:6 A4:2 F4:8 | E5:6 G5:2 E5:4 D5:4 | D5:8 B4:8 |
                       A4:6 C5:2 E5:4 A5:4 | A5:6 G5:2 F5:8 | F5:4 E5:4 D5:4 F5:4 | E5:12 R:4"""),
        p2=("arp", arp([AM, F, C, G, AM, F, DM, E])),
        tri=("bass", "A2:16 | F2:16 | C3:16 | G2:16 | A2:16 | F2:16 | D3:16 | E2:16"),
        noise=("hat", " | ".join(["R:16"] * 8)),
    ),
    "LEVEL": dict(
        tempo=7, loop=True,
        p1=("lead", """E5:2 B4:2 E5:2 F#5:2 G5:4 F#5:2 E5:2 | F#5:2 E5:2 D5:2 B4:2 D5:6 R:2 |
                       E5:2 C5:2 E5:2 G5:2 A5:4 G5:2 E5:2 | F#5:6 D5:2 F#5:4 A5:4 |
                       B5:4 G5:2 E5:2 G5:2 A5:2 B5:4 | A5:2 G5:2 F#5:2 E5:2 F#5:4 B4:4 |
                       C5:2 E5:2 G5:2 C6:2 B5:4 G5:4 | F#5:8 D#5:4 B4:4 |
                       D5:4 G5:4 B5:6 A5:2 | A5:4 F#5:4 D5:8 | C5:4 E5:4 A5:6 G5:2 | G5:4 E5:4 B4:8 |
                       D5:2 G5:2 B5:2 D6:2 C6:2 B5:2 A5:4 | F#5:2 A5:2 D6:4 C#6:2 B5:2 A5:4 |
                       E5:2 G5:2 C6:4 B5:4 A5:4 | B5:6 A5:2 F#5:4 D#5:4"""),
        p2=("arp", arp([EM, EM, CH, D, EM, EM, CH, BM, GH, D, AMH, EM, GH, D, CH, BM])),
        tri=("bass", bass("E2 E2 C3 D3 E2 E2 C3 B2 G2 D3 A2 E2 G2 D3 C3 B2".split())),
        noise=("hat", " | ".join([DRUM_BAR] * 16)),
    ),
    "CATHEDRAL": dict(
        tempo=7, loop=True,
        p1=("lead", """D5:4 A4:2 D5:2 F5:4 E5:2 D5:2 | D5:2 F5:2 A#5:4 A5:2 G5:2 F5:4 |
                       G5:4 A#5:2 A5:2 G5:2 F5:2 E5:2 D5:2 | E5:6 F5:2 E5:4 C#5:4 |
                       D5:2 F5:2 A5:2 D6:2 C6:4 A5:4 | A5:2 G5:2 F5:2 G5:2 A5:4 C6:4 |
                       G5:4 E5:2 G5:2 C6:4 A#5:2 G5:2 | A5:8 G5:4 E5:4 |
                       F5:2 D5:2 A#4:2 D5:2 F5:4 A#5:4 | G5:2 E5:2 C5:2 E5:2 G5:4 C6:4 |
                       A5:6 G5:2 F5:4 E5:4 | D5:4 F5:4 A5:8 |
                       A#5:4 A5:2 G5:2 D6:4 A#5:4 | A5:4 F5:2 E5:2 D5:4 F5:4 |
                       G5:2 F5:2 E5:2 D5:2 A#4:4 D5:4 | C#5:4 E5:4 A5:4 G5:2 E5:2"""),
        p2=("arp", arp([DM, BB, GM, AH, DM, FH, CH, AH, BB, CH, DM, DM, GM, DM, GM, AH], (0, 2, 1, 2, 3, 2, 1, 2))),
        tri=("bass", bass("D2 A#2 G2 A2 D2 F2 C3 A2 A#2 C3 D2 D2 G2 D2 G2 A2".split(), (0, 0, 0, 12, 0, 7, 0, 12))),
        noise=("hat", " | ".join(["k:4 h:2 h:2 s:4 h:2 k:2"] * 16)),
    ),
    "BOSS": None,               # más abajo: se arma por partes, y aquí guarda su sitio
    "VICTORY": dict(
        tempo=8, loop=False,
        p1=("lead", "G4:2 C5:2 E5:2 G5:6 E5:4 | F5:4 A5:4 G5:8 | E5:2 F5:2 G5:2 A5:2 B5:4 D6:4 | C6:16"),
        p2=("soft", "E4:2 G4:2 C5:2 E5:6 C5:4 | C5:4 F5:4 D5:8 | C5:2 D5:2 E5:2 F5:2 G5:4 F5:4 | E5:16"),
        tri=("bass", "C3:16 | F2:8 G2:8 | C3:8 G2:8 | C3:16"),
        noise=("hat", "k:4 R:4 k:2 k:2 s:4 | k:4 s:4 k:4 s:4 | h:2 h:2 h:2 h:2 s:2 s:2 s:2 s:2 | k:16"),
    ),
    "GAMEOVER": dict(
        tempo=10, loop=False,
        p1=("soft", "E5:4 D#5:4 D5:4 C#5:4 | C5:6 B4:2 A4:8"),
        p2=("soft", "C5:4 B4:4 A#4:4 A4:4 | A4:6 G#4:2 E4:8"),
        tri=("bass", "A2:8 G#2:8 | A2:16"),
        noise=("hat", "R:16 | R:16"),
    ),
}


# ------------------------------------------------------- canciones de la historia, los niveles 3 a 10 y los finales
def shift(name, semis):
    i = note_index(name) + semis
    return f"{NAMES[i % 12]}{i // 12 + 2}"


def riff(roots, pattern):
    """Un compás por nota de roots (o media, o lo que sume pattern). pattern = "semitonos:ticks"; R es silencio."""
    steps = [t.split(":") for t in pattern.split()]
    return " | ".join(" ".join(f"{'R' if s == 'R' else shift(r, int(s))}:{n}" for s, n in steps) for r in roots.split())


def comp(chords, pattern):
    """Como riff, pero pattern elige notas del acorde: "índice:ticks"."""
    steps = [t.split(":") for t in pattern.split()]
    return " | ".join(" ".join(f"{'R' if i == 'R' else c.split()[int(i)]}:{n}" for i, n in steps) for c in chords)


def echo(text, delay=2):
    """La misma línea, delay ticks después. Tiene que acabar en un silencio al menos así de largo."""
    tokens = text.replace("|", " ").split()
    name, length = tokens[-1].split(":")
    assert name == "R" and int(length) >= delay, "el eco pisaría el principio del bucle"
    return " ".join([f"R:{delay}"] + tokens[:-1] + [f"R:{int(length) - delay}"] * (int(length) > delay))


def rest(bars):
    return " | ".join(["R:16"] * bars)


def drums(bar, bars):
    return " | ".join([bar] * bars)


def halves(roots, pattern):
    """Bajo con dos notas por compás: roots = "C3 B2 | ..." y pattern suma 8 ticks."""
    return " | ".join(" ".join(riff(r, pattern) for r in bar.split()) for bar in roots.split("|"))


# acordes, de grave a agudo
Dm4, Bb3, Gm3, A3 = "D4 F4 A4 D5", "A#3 D4 F4 A#4", "G3 A#3 D4 G4", "A3 C#4 E4 A4"
Am3, F3, C4, G3, E3 = "A3 C4 E4 A4", "F3 A3 C4 F4", "C4 E4 G4 C5", "G3 B3 D4 G4", "G#3 B3 E4 G#4"

TICTAC = "t:4 o:4 t:4 o:4"                                  # el mismo en CLOCK y METRONOME
CLOCKWORK = "0:2 R:2 7:2 R:2 0:2 R:2 7:2 R:2"
DRIVE = "0:2 0:2 12:2 0:2"

# el primer verso y el segundo del Dies irae, en la (dos notas por compás en el primero)
IRAE_A = "C5:8 B4:8 | C5:8 A4:8 | B4:8 G4:8 | A4:8 A4:8"
IRAE_B = "C5:4 C5:4 D5:4 C5:4 | B4:4 A4:4 G4:8 | B4:4 C5:4 B4:8 | A4:16"

THEME = """A4:6 E5:2 D5:4 C5:4 | C5:6 A4:2 F4:8 | E5:6 G5:2 E5:4 D5:4 | D5:8 B4:8 |
           A4:6 C5:2 E5:4 A5:4 | A5:6 G5:2 F5:8 | F5:4 E5:4 D5:4 F5:4 | E5:12 R:4"""
THEME_HIGH = """A5:6 E6:2 D6:4 C6:4 | C6:6 A5:2 F5:8 | E6:6 G6:2 E6:4 D6:4 | D6:8 B5:8 |
                A5:6 C6:2 E6:4 A6:4 | A6:6 G6:2 F6:8 | F6:4 E6:4 D6:4 F6:4 | E6:12 R:4"""

AQUEDUCT_P1 = """A4:4 C5:4 F5:6 R:2 | E5:4 C5:4 A4:6 R:2 | D5:4 F5:4 A#5:6 R:2 | G5:8 E5:6 R:2 |
    F5:4 A5:4 C6:6 R:2 | A5:4 F5:4 D5:6 R:2 | G5:2 A5:2 A#5:4 D5:6 R:2 | E5:4 D5:4 C5:6 R:2 |
    F5:2 R:2 D5:2 R:2 A#4:6 R:2 | G5:2 R:2 E5:2 R:2 C5:6 R:2 | A5:2 R:2 E5:2 R:2 C5:6 R:2 |
    D5:2 R:2 F5:2 R:2 A5:6 R:2 | A#5:6 A5:2 G5:6 R:2 | G5:4 A#5:4 E5:6 R:2 | F5:8 A5:6 R:2 | F5:12 R:4"""

SONGS.update({
    "INTRO": dict(
        tempo=9, loop=True,
        p1=("soft", """A4:8 F4:4 E4:4 | D4:12 R:4 | A4:6 A#4:2 A4:8 | G4:8 E4:8 |
                       D5:6 C5:2 A4:8 | A#4:4 D5:4 F5:8 | G5:6 F5:2 D5:8 | E5:8 C#5:8 |
                       @lead A4:8 C5:4 D5:4 | G4:4 C5:4 A4:8 | D5:8 F5:4 E5:4 | C5:8 D5:8 |
                       F5:6 E5:2 D5:8 | D5:4 G5:4 A#5:8 | A5:4 E5:4 C#5:4 A4:4"""),
        p2=("echo", " | ".join([rest(2), "D4:16 | C#4:16",
                                comp([Dm4, Bb3, Gm3, A3], "0:4 1:4 2:4 1:4"),
                                "@arp " + comp([Dm4, "C4 E4 A4 C5", Dm4, "C4 E4 G4 C5"], "0:2 1:2 2:2 1:2 0:2 1:2 2:2 3:2"),
                                comp([Bb3, Gm3, A3], "0:2 2:2 1:2 3:2 0:2 2:2 1:2 3:2")])),
        tri=("bass", " | ".join(["D2:16 | D2:16 | F2:16 | A2:16", "D2:16 | A#2:16 | G2:16 | A2:16",
                                 "F2:4 E2:4 F2:4 D2:4 | E2:4 C2:4 D2:4 D2:4",
                                 "F2:4 E2:4 F2:4 D2:4 | E2:4 C2:4 D2:4 D2:4",
                                 riff("A#2 G2 A2", DRIVE + " " + DRIVE)])),
        noise=("hat", " | ".join([rest(4), drums("k:2 k:2 R:12", 4), drums("k:4 h:4 k:4 h:4", 4),
                                  DRUM_BAR, DRUM_BAR, "s:2 s:2 s:2 s:2 s:2 s:2 k:4"])),
    ),
    "VOICE": dict(
        tempo=6, loop=False,
        p1=("organ", "B4:4 E5:4 F#5:2 G#5:6 | G5:4 C6:4 E6:8 | F#5:4 A5:4 D6:8 | E6:16"),
        p2=("crystal", "E4:2 G#4:2 B4:2 E5:2 G#4:2 B4:2 E5:2 G#5:2 | E4:2 G4:2 C5:2 E5:2 G4:2 C5:2 E5:2 G5:2 |"
                       "F#4:2 A4:2 D5:2 F#5:2 A4:2 D5:2 F#5:2 A5:2 | B4:2 E5:2 G#5:2 B5:2 E6:8"),
        tri=("bass", "E2:16 | C3:16 | D3:16 | E3:16"),
        noise=("hat", "R:16 | h:4 R:4 h:4 R:4 | h:2 h:2 h:2 h:2 h:2 h:2 h:2 h:2 | r:16"),
    ),
    "CRYPT": dict(
        tempo=9, loop=True,
        p1=("lead", """B3:8 E4:4 G4:4 | F#4:12 D4:4 | E4:4 G4:4 B4:6 A4:2 | G4:12 R:4 |
                       B3:8 E4:4 G4:4 | A4:12 F#4:4 | G4:4 F#4:4 E4:4 D4:4 | E4:12 R:4 |
                       G4:6 E4:2 C4:8 | F#4:6 D4:2 B3:8 | E4:6 C4:2 A4:8 | F#4:8 D#4:8 |
                       E4:4 G4:4 C5:8 | A4:8 F#4:8 | C5:4 B4:4 A4:8 | B4:8 D#4:4 F#4:4"""),
        p2=("crystal", comp(["E5 G5 B5 E6", "F#5 A5 D6 F#6", "E5 G5 B5 E6", "G5 B5 E6 G6"] * 2
                            + ["E5 G5 C6 E6", "F#5 B5 D6 F#6", "E5 A5 C6 E6", "F#5 B5 D#6 F#6",
                               "E5 G5 C6 E6", "F#5 A5 D6 F#6", "E5 A5 C6 E6", "F#5 B5 D#6 F#6"],
                            "0:2 1:2 2:2 3:2 2:2 1:2 3:2 1:2")),
        tri=("bass", riff("G2 F#2 G2 E2 G2 F#2 G2 E2 C3 B2 A2 B2 C3 D3 A2 B2", "0:6 0:2 0:8")),
        noise=("hat", " | ".join([drums("R:4 t:4 R:4 t:4", 8), drums("k:4 t:4 R:4 t:2 t:2", 8)])),
    ),
    "PASS": dict(
        tempo=7, loop=True,
        p1=("whistle", """D5:12 G5:4 | G5:8 A#5:8 | A5:12 C6:4 | A#5:12 R:4 |
                          D5:8 G5:4 A#5:4 | D#5:8 G5:8 | C6:6 A#5:2 G5:8 | F#5:8 A5:8 |
                          F5:12 D5:4 | C5:8 F5:4 A5:4 | D#5:12 G5:4 | D5:12 R:4 |
                          G5:8 A#5:4 D#6:4 | C6:8 A5:8 | A5:6 F#5:2 D6:8 | C6:4 A5:4 F#5:4 D5:4"""),
        p2=("stab", comp([Gm3, "G3 A#3 D#4 G4", "A3 C4 F4 A4", Gm3, Gm3, "G3 A#3 D#4 G4", "G3 C4 D#4 G4",
                          "F#3 A3 D4 F#4", "F3 A#3 D4 F4", "F3 A3 C4 F4", "G3 C4 D#4 G4", Gm3,
                          "G3 A#3 D#4 G4", "A3 C4 F4 A4", "F#3 A3 D4 F#4", "A3 C4 D4 F#4"],
                         "R:2 1:2 R:2 2:2 R:2 1:2 R:2 3:2")),
        tri=("bass", riff("G2 D#2 F2 G2 G2 D#2 C3 D3 A#2 F2 C3 G2 D#2 F2 D2 D2",
                          "0:2 0:1 0:1 0:2 0:1 0:1 0:2 0:1 0:1 7:2 7:1 12:1")),
        noise=("hat", drums("k:2 h:1 h:1 s:2 h:1 h:1 k:2 h:1 h:1 s:2 h:1 h:1", 16)),
    ),
    "SPIRES": dict(
        tempo=6, loop=True,
        p1=("lead", """B4:3 D5:3 F#5:4 E5:3 D5:3 | D5:3 G5:3 B5:4 A5:3 G5:3 | C#5:3 E5:3 A5:4 G5:3 E5:3 |
                       F#5:6 C#5:6 A#4:4 | B4:3 D5:3 F#5:4 B5:3 A5:3 | G5:3 D5:3 B4:4 D5:3 G5:3 |
                       E5:3 A5:3 C#6:4 B5:3 A5:3 | A#5:6 F#5:10 |
                       G5:6 F#5:2 E5:3 G5:3 B5:2 | A5:6 E5:4 C#5:6 | F#5:6 A5:4 D6:6 | B5:10 G5:6 |
                       E5:3 G5:3 B5:4 A5:3 G5:3 | E5:3 G5:3 C6:4 B5:3 G5:3 | F#5:6 A#5:4 C#6:6 |
                       C#6:3 A#5:3 F#5:4 R:6"""),
        p2=("stab", comp(["B3 D4 F#4 B4", "B3 D4 G4 B4", "A3 C#4 E4 A4", "A#3 C#4 F#4 A#4"] * 2
                         + ["B3 E4 G4 B4", "A3 C#4 E4 A4", "A3 D4 F#4 A4", "B3 D4 G4 B4",
                            "B3 E4 G4 B4", "C4 E4 G4 C5", "A#3 C#4 F#4 A#4", "A#3 C#4 F#4 A#4"],
                         "R:3 1:3 R:2 2:2 R:1 0:3 2:2")),
        tri=("bass", riff("B2 G2 A2 F#2 B2 G2 A2 F#2 E2 A2 D2 G2 E2 C3 F#2 F#2", "0:3 0:3 12:2 0:3 7:3 12:2")),
        noise=("hat", drums("r:6 h:2 s:3 h:3 s:2 | k:3 k:3 s:2 h:3 k:3 s:2 | k:3 h:3 s:2 h:3 h:3 s:2 |"
                            "r:8 k:3 s:3 s:2", 4)),
    ),
    "AQUEDUCT": dict(
        tempo=8, loop=True,
        p1=("drop", AQUEDUCT_P1),
        p2=("echo", echo(AQUEDUCT_P1)),
        tri=("bass", riff("F2 A2 A#2 C3 F2 D3 G2 C3 A#2 C3 A2 D3 G2 C3 F2 F2", "0:6 7:2 12:6 7:2")),
        noise=("hat", " | ".join([drums("R:4 t:4 R:6 t:2", 8), drums("k:4 R:2 t:2 o:4 R:2 t:2", 8)])),
    ),
    "FOUNDRY": dict(
        tempo=7, loop=True,
        p1=("lead", """C5:6 C5:2 D#5:4 D5:4 | C5:4 G4:4 C5:8 | D#5:6 D#5:2 G#5:4 G5:4 | G5:8 D5:4 B4:4 |
                       C5:6 C5:2 D#5:4 G5:4 | G#5:6 G5:2 F5:8 | D#5:4 C5:4 D#5:4 G#5:4 | G5:12 R:4 |
                       C5:4 F5:4 G#5:8 | D5:4 F5:4 A#5:8 | D#5:4 G5:4 A#5:6 G5:2 | G#5:8 D#5:8 |
                       F5:6 G5:2 G#5:8 | D5:6 D#5:2 F5:4 D5:4 | G5:6 F5:2 D5:8 | B4:4 D5:4 G5:4 B4:4"""),
        p2=("stab", comp(["C3 G3 C4 D#4"] * 2 + ["G#3 C4 D#4 G#4", "G3 B3 D4 G4", "C3 G3 C4 D#4",
                         "F3 G#3 C4 F4", "G#3 C4 D#4 G#4", "G3 B3 D4 G4", "F3 G#3 C4 F4", "F3 A#3 D4 F4",
                         "G3 A#3 D#4 G4", "G#3 C4 D#4 G#4", "F3 G#3 C4 F4"] + ["G3 B3 D4 G4"] * 3,
                         "0:4 2:2 2:2 1:4 3:2 2:2")),
        tri=("bass", riff("C2 C2 G#2 G2 C2 F2 G#2 G2 F2 A#2 D#2 G#2 F2 G2 G2 G2", "0:4 0:2 0:2 0:4 12:2 7:2")),
        noise=("hat", drums("m:4 h:2 h:2 m:4 k:2 h:2", 16)),
    ),
    "CLOCK": dict(
        tempo=6, loop=True,
        p1=("mbox", """D5:4 F#5:4 A5:4 F#5:4 | E5:4 C#5:4 A4:8 | D5:4 F#5:4 B5:4 F#5:4 | A#5:4 F#5:4 C#5:8 |
                       B4:4 D5:4 G5:4 B5:4 | A5:8 F#5:4 D5:4 | E5:4 G5:4 B5:6 G5:2 | A5:8 C#5:4 E5:4 |
                       F#5:6 E5:2 D5:4 B4:4 | C#5:6 D5:2 C#5:4 A4:4 | D5:6 E5:2 D5:4 G5:4 | F#5:12 A5:4 |
                       G5:6 F#5:2 E5:4 G5:4 | C#6:6 B5:2 A5:4 E5:4 | D5:4 A5:4 D6:8 | C#6:4 B5:2 A5:2 E5:4 C#5:4"""),
        p2=("stab", comp(["D4 F#4 A4", "C#4 E4 A4", "D4 F#4 B4", "C#4 F#4 A#4", "D4 G4 B4", "D4 F#4 A4",
                          "E4 G4 B4", "C#4 E4 A4", "D4 F#4 B4", "C#4 F#4 A4", "D4 G4 B4", "D4 F#4 A4",
                          "E4 G4 B4", "C#4 E4 A4", "D4 F#4 A4", "C#4 E4 A4"],
                         "R:2 0:2 R:2 1:2 R:2 2:2 R:2 1:2")),
        tri=("bass", riff("D3 A2 B2 F#2 G2 D3 E2 A2 B2 F#2 G2 D3 E2 A2 D3 A2", CLOCKWORK)),
        noise=("hat", drums(TICTAC, 16)),
    ),
    "KEEP": dict(
        tempo=9, loop=True,
        p1=("organ", THEME + """ |
                       G5:8 E5:4 C5:4 | D5:8 B4:4 G4:4 | C5:6 D5:2 E5:8 | B4:12 G#4:4 |
                       A5:8 F5:4 C5:4 | E5:8 G5:8 | F5:4 E5:4 D5:4 A4:4 | B4:8 E5:8"""),
        p2=("pipes", comp([Am3, F3, "G3 C4 E4 G4", G3, Am3, F3, "A3 D4 F4 A4", E3], "0:4 1:4 2:4 1:4") + " | "
                     + comp(["G3 C4 E4 G4", G3, Am3, E3, F3, "G3 C4 E4 G4", "A3 D4 F4 A4", E3], "0:8 1:4 2:4")),
        tri=("bass", "A2:16 | F2:16 | C3:16 | G2:16 | A2:16 | F2:16 | D3:16 | E2:16 |"
                     + riff("C3 G2 A2 E2 F2 C3 D3 E2", "0:8 0:4 7:4")),
        noise=("hat", " | ".join([drums("k:4 R:4 o:4 R:4", 8), drums("k:4 h:4 s:4 h:4", 8)])),
    ),
    "ENGINE": dict(
        tempo=6, loop=True,
        p1=("lead", """F5:8 E5:8 | F5:8 D5:8 | E5:8 C5:8 | D5:8 D5:8 |
                       F5:4 F5:4 G5:4 F5:4 | E5:4 D5:4 C5:8 | E5:4 F5:4 E5:8 | D5:16 |
                       A5:8 G5:8 | A5:4 C6:4 A5:4 F5:4 | G5:8 E5:8 | F5:4 E5:4 D5:4 A5:4 |
                       A5:8 A#5:8 | G5:8 E5:8 | C#6:8 A5:8 | D6:8 A5:8"""),
        p2=("stab", comp([Dm4, Dm4, A3, Dm4] + [Dm4, A3, A3, Dm4] + [Dm4, Dm4, "C4 E4 G4 C5", Dm4]
                         + [Dm4, "C4 E4 G4 C5", A3, Dm4], "0:2 2:2 1:2 2:2 0:2 2:2 3:2 2:2")),
        tri=("bass", " | ".join([
            halves("D2 A2 | D2 D2 | A2 C3 | D2 D2", DRIVE),
            halves("D2 G2 | A2 C3 | A2 A2 | D2 D2", DRIVE),
            "F3:6 F3:2 E3:6 E3:2 | F3:6 F3:2 D3:6 D3:2 | E3:6 E3:2 C3:6 C3:2 | D3:4 D3:4 D3:6 D3:2",
            "F3:4 F3:4 G3:4 F3:4 | E3:4 D3:4 C3:6 C3:2 | E3:4 F3:4 E3:6 E3:2 | D3:4 D2:4 D3:4 D2:4"])),
        noise=("hat", drums(DRUM_BAR, 16)),
    ),
    "COURT": dict(
        tempo=5, loop=True,
        p1=("lead", """F#5:3 F#5:3 A5:2 C6:2 C#6:6 | D6:4 B5:2 G5:2 B5:4 G5:4 | F#5:3 F#5:3 A5:2 F#5:2 C#5:6 |
                       E5:3 G5:3 C6:4 G5:6 | F#5:3 F#5:3 A5:2 E6:4 C#6:4 | D6:3 C#6:3 B5:2 D6:4 G5:4 |
                       A5:3 A5:3 D6:2 F#6:4 D6:4 | F6:4 C#6:4 G#5:4 F5:4 |
                       B5:6 F#5:2 D6:6 C#6:2 | C6:6 A5:2 F5:8 | A5:6 E5:2 C6:6 B5:2 | C#6:6 G#5:2 F5:8 |
                       D6:3 C#6:3 B5:2 F#5:3 B5:3 D6:2 | F6:4 C6:4 A5:4 F5:4 | F#5:3 A5:3 D6:2 F#6:8 |
                       F6:4 C#6:4 G#5:2 F5:2 C#5:4"""),
        p2=("arp", comp(["F#4 A4 C5 C#5", "G4 B4 C#5 D5", "F#4 A4 C5 C#5", "G4 C5 E5 F#5", "F#4 A4 C5 C#5",
                         "G4 B4 C#5 D5", "F#4 A4 D5 D#5", "F4 G#4 C#5 D5", "F#4 B4 D5 F5", "F4 A4 C5 F#5",
                         "E4 A4 C5 D#5", "F4 G#4 C#5 D5", "F#4 B4 D5 F5", "F4 A4 C5 B4", "F#4 A4 D5 G#5",
                         "F4 G#4 B4 C#5"], "0:1 2:1 1:1 3:1 0:1 2:1 1:1 3:1 0:1 2:1 1:1 3:1 0:1 2:1 1:1 3:1")),
        tri=("bass", riff("F#2 G2 F#2 C3 F#2 G2 D3 C#3 B2 F2 A2 C#3 B2 F2 D3 C#3",
                          "0:2 0:2 1:2 0:2 0:2 0:2 6:2 1:2")),
        noise=("hat", drums("k:2 h:1 h:1 s:2 k:2 h:2 k:2 s:2 h:1 h:1", 16)),
    ),
    "METRONOME": dict(
        tempo=6, loop=True,
        p1=("lead", """F5:2 R:2 F5:2 R:2 G#5:2 G5:2 F5:4 | C6:4 G#5:4 F5:4 C5:4 | C#5:2 R:2 F5:2 R:2 G#5:8 |
                       G5:4 E5:4 G5:4 C6:4 | F5:2 R:2 G#5:2 R:2 C6:4 C#6:4 | C#6:4 A#5:4 F5:4 A#5:4 |
                       G#5:4 F5:4 C#5:4 F5:4 | E5:4 G5:4 C5:8 |
                       A#4:4 C#5:4 F5:6 F#5:2 | F5:4 C5:4 G#4:8 | F#5:4 A#5:4 C#6:8 | C6:8 G5:4 E5:4 |
                       C#6:2 C6:2 A#5:4 F5:4 C#6:4 | C6:2 A#5:2 G#5:4 F5:8 | F5:4 G#5:4 C#6:8 |
                       C6:2 R:2 G5:2 R:2 E5:2 R:2 C5:2 R:2"""),
        p2=("stab", comp(["F4 G#4 C5"] * 2 + ["F4 G#4 C#5", "E4 G4 C5", "F4 G#4 C5", "F4 A#4 C#5",
                         "F4 G#4 C#5", "E4 G4 C5", "F4 A#4 C#5", "F4 G#4 C5", "F#4 A#4 C#5", "E4 G4 C5",
                         "F4 A#4 C#5", "F4 G#4 C5", "F4 G#4 C#5", "E4 G4 C5"],
                         "R:2 0:2 1:2 R:2 R:2 2:2 1:2 R:2")),
        tri=("bass", riff("F2 F2 C#3 C3 F2 A#2 C#3 C3 A#2 F2 F#2 C3 A#2 F2 C#3 C3", CLOCKWORK)),
        noise=("hat", drums(TICTAC, 16)),
    ),
    "MAESTRO": dict(
        tempo=6, loop=True,
        p1=("lead", THEME + """ |
                       A5:6 C6:2 B5:4 G#5:4 | A5:6 C6:2 A5:4 F5:4 | G#5:4 B5:4 G5:4 E5:4 | A5:8 E5:8 |
                       C6:6 A5:2 B5:4 D6:4 | B5:4 G#5:4 C6:8 | B5:6 G#5:2 E6:8 | E6:4 C6:4 A5:8 | """ + THEME_HIGH),
        p2=("stab", " | ".join([
            comp([Am3, F3, "G3 C4 E4 G4", G3, Am3, F3, "A3 D4 F4 A4", E3], "0:2 2:2 1:2 2:2 0:2 2:2 3:2 2:2"),
            "@organ " + IRAE_A, IRAE_B,
            IRAE_A, "C5:8 B4:8 | C5:8 A4:8 | D5:8 D5:8 | B4:8 G#4:8"])),
        tri=("bass", " | ".join([
            halves("C3 B2 | C3 A2 | B2 G2 | A2 A2 | C3 B2 | C3 A2 | D3 D3 | E2 E2", DRIVE),
            halves("A2 E2 | F2 D2 | E2 C3 | A2 A2 | F2 G2 | E2 C3 | E2 E2 | A2 A2", DRIVE),
            halves("C3 B2 | C3 A2 | B2 G2 | A2 A2 | C3 B2 | C3 A2 | D3 D3 | E2 E2", DRIVE)])),
        noise=("hat", " | ".join([drums(DRUM_BAR, 8), drums("k:4 s:4 k:2 k:2 s:4", 8),
                                  drums("k:2 h:2 s:2 h:2 k:2 k:2 s:2 s:2", 8)])),
    ),
    "ENDING": dict(
        tempo=10, loop=True,
        p1=("soft", """D5:8 B4:4 G4:4 | E5:12 G4:4 | E5:6 D5:2 C5:8 | D#5:12 D5:4 |
                       B4:8 D5:4 G5:4 | F#5:12 D5:4 | E5:6 C5:2 A4:8 | A4:12 R:4 |
                       G5:8 E5:4 C5:4 | F#5:8 D5:4 A4:4 | D5:6 E5:2 F#5:8 | G5:12 B4:4 |
                       C5:8 E5:4 A5:4 | G5:12 D#5:4 | D5:8 B4:8 | A4:12 R:4"""),
        p2=("echo", "@arp " + comp(["G3 B3 D4 G4", "G3 B3 E4 G4", "G3 C4 E4 G4", "G3 C4 D#4 G4", "G3 B3 D4 G4",
                                    "F#3 B3 D4 F#4", "A3 C4 E4 A4", "F#3 A3 D4 F#4", "G3 C4 E4 G4",
                                    "F#3 A3 D4 F#4", "F#3 B3 D4 F#4", "G3 B3 E4 G4", "A3 C4 E4 A4",
                                    "G3 C4 D#4 G4", "G3 B3 D4 G4", "F#3 A3 D4 E4"], "0:4 1:4 2:4 3:4")),
        tri=("bass", riff("G2 E2 C3 C3 G2 B2 A2 D3 C3 D3 B2 E2 A2 C3 G2 D3", "0:12 0:4")),
        noise=("hat", drums("R:8 o:4 R:4", 16)),
    ),
    "REQUIEM": dict(
        tempo=10, loop=True,
        p1=("organ", """D5:8 E5:8 | F5:8 G5:8 | A5:8 F5:8 | E5:8 D5:8 |
                        E5:6 F5:2 G5:8 | A5:6 G5:2 F5:8 | D5:6 E5:2 F5:4 D5:4 | C5:12 R:4 |
                        D5:8 E5:8 | F5:8 G5:8 | A5:8 F5:8 | E5:8 D5:8 |
                        E5:6 F5:2 G5:8 | F5:6 E5:2 D5:8 | C5:16 | C5:8 R:8"""),
        p2=("echo", "@crystal " + comp(["F4 A4 D5", "A4 C5 F5", "A4 C5 F5", "E4 G4 C5", "E4 G4 C5", "A4 C5 F5",
                                        "B3 D4 G4", "E4 G4 C5", "B3 D4 G4", "F4 A4 D5", "F4 A4 D5", "E4 A4 C5",
                                        "E4 G4 C5", "B3 D4 G4", "E4 G4 C5"], "0:4 1:4 2:4 1:4") + " | R:16"),
        tri=("bass", halves("D3 C3 | F2 C3 | F2 D3 | C3 G2", "0:8")
                     + " | " + riff("C3 F2 G2", "0:12 7:4") + " | C3:16 | "
                     + halves("G2 C3 | D3 E3 | D3 A2 | A2 G2", "0:8")
                     + " | C3:16 | G2:16 | C2:16 | C2:8 R:8"),
        noise=("hat", " | ".join([rest(8), drums("R:8 o:4 R:4", 6), rest(2)])),
    ),
})


# ------------------------------------------------- el combate con los Centinelas, el tablero y el mapa del nivel oculto
def gallop(roots):
    """Bajo al galope, en octavas: corchea y dos semicorcheas, cuatro veces por compás."""
    return riff(roots, "0:2 12:1 12:1 " * 4)


def lift(text, semis):
    """La misma línea, semis semitonos más arriba."""
    return " ".join(t if t == "|" or t[0] in "R@" else f"{shift(t.split(':')[0], semis)}:{t.split(':')[1]}" for t in text.split())


def answer(text):
    """El segundo pulso contesta: en la segunda mitad de cada compás, la primera mitad del primero, una octava abajo."""
    out = []
    for bar in text.split("|"):
        ticks, half = 0, []
        for token in bar.split():
            name, length = token.split(":")
            length = min(int(length), 8 - ticks)
            if length > 0:
                half.append(f"{shift(name, -12)}:{length}")
                ticks += length
        out.append("R:8 " + " ".join(half))
    return " | ".join(out)


BOSS_A = """D5:2 D5:2 A5:4 D6:4 C6:2 A5:2 | G5:2 A5:2 F5:4 D5:2 A5:2 G5:2 F5:2 |
    A#4:2 A#4:2 F5:4 A#5:4 A5:2 F5:2 | G5:2 E5:2 C5:4 C6:4 A#5:2 G5:2 | A5:6 D5:2 D6:6 C6:2 |
    A#5:4 G5:2 D5:2 G5:4 A#5:4 | D6:4 A#5:2 F5:2 A#5:4 D6:4 | C#6:4 A5:2 E5:2 A5:2 C#6:2 E6:4"""
BOSS_A_ROOTS = "D2 D2 A#2 C3 D2 G2 A#2 A2"
BOSS_B = "A5:12 C6:4 | C6:8 G5:8 | A5:12 F5:4 | D6:8 A#5:8 | C6:12 A5:4 | E6:8 C6:8 | A#5:8 D6:8 | C#6:8 E6:4 G6:4"
BOSS_B_ROOTS = "F2 C3 D2 A#2 F2 C3 G2 A2"
BOSS_B_CHORDS = ["A4 C5 F5 A5", "G4 C5 E5 G5", "A4 D5 F5 A5", "A#4 D5 F5 A#5", "A4 C5 F5 A5", "G4 C5 E5 G5", "A#4 D5 G5 A#5", "A4 C#5 E5 A5"]
GALLOP_DRUMS = "k:2 h:1 h:1 s:2 h:1 h:1 k:2 k:2 s:2 h:1 h:1"
ROLL = "k:2 s:2 s:2 s:2 s:1 s:1 s:1 s:1 s:1 s:1 k:2"

SONGS["BOSS"] = dict(
    tempo=5, loop=2,                        # los dos compases de entrada no se repiten
    p1=("lead", " | ".join([
        "D5:2 R:2 D5:2 R:2 F5:2 R:2 E5:2 R:2",
        "D4:1 E4:1 F4:1 G4:1 A4:1 A#4:1 C5:1 C#5:1 D5:1 E5:1 F5:1 G5:1 A5:1 A#5:1 C6:1 C#6:1",
        BOSS_A, lift(BOSS_A, 5), BOSS_B])),
    p2=("stab", " | ".join([
        "D4:2 R:2 D4:2 R:2 F4:2 R:2 E4:2 R:2",
        "D3:1 E3:1 F3:1 G3:1 A3:1 A#3:1 C4:1 C#4:1 D4:1 E4:1 F4:1 G4:1 A4:1 A#4:1 C5:1 C#5:1",
        comp([Dm4, Dm4, Bb3, "C4 E4 G4 C5", Dm4, Gm3, Bb3, A3], "R:2 0:2 R:2 2:2 R:2 1:2 R:2 3:2"),
        "@soft " + answer(lift(BOSS_A, 5)),
        "@arp " + comp(BOSS_B_CHORDS, "0:1 1:1 2:1 3:1 " * 4)])),
    tri=("bass", " | ".join([
        "D3:2 R:2 D3:2 R:2 F3:2 R:2 E3:2 R:2", "A2:4 A2:4 A2:4 A2:4",
        gallop(BOSS_A_ROOTS), gallop(lift(BOSS_A_ROOTS.replace(" ", ":0 ") + ":0", 5).replace(":0", "")), gallop(BOSS_B_ROOTS)])),
    noise=("hat", " | ".join(["k:2 R:2 k:2 R:2 s:2 R:2 s:2 R:2", "s:2 s:2 s:2 s:2 s:1 s:1 s:1 s:1 s:1 s:1 s:1 s:1"]
                             + [drums(GALLOP_DRUMS, 7), ROLL] * 3)),
)

SONGS["KYRIE"] = dict(                                       # canto llano en modo dórico, sobre el pedal del órgano
    tempo=9, loop=True,
    p1=("organ", """D4:8 F4:4 E4:4 | D4:4 C4:4 D4:8 | F4:4 G4:4 A4:8 | G4:4 F4:4 E4:8 |
                    A4:8 C5:4 B4:4 | A4:4 G4:4 A4:8 | F4:4 E4:4 F4:4 G4:4 | D4:12 R:4 |
                    D5:8 C5:4 B4:4 | A4:4 B4:4 C5:8 | B4:4 A4:4 G4:4 F4:4 | E4:8 A4:8 |
                    D5:6 E5:2 D5:4 C5:4 | A4:8 F4:8 | G4:4 F4:4 E4:4 C#4:4 | D4:12 R:4"""),
    p2=("pipes", comp([DM, DM, F3, C, Am3, Am3, F3, DM], "0:8 2:8") + " | " + comp([G3, Am3, G3, Am3, Bb3, F3, A3, DM], "0:4 1:4 2:4 1:4")),
    tri=("bass", riff("D2 D2 F2 C2 A2 A2 F2 D2 G2 A2 G2 A2 A#2 F2 A2 D2", "0:12 7:4")),
    noise=("hat", drums("k:16", 8) + " | " + drums("k:8 o:8", 8)),
)
SONGS["DIES"] = dict(                                        # el primer verso del Dies irae, corriendo
    tempo=5, loop=True,
    p1=("lead", """F5:4 E5:4 F5:4 D5:4 | E5:4 C5:4 D5:8 | F5:4 E5:4 F5:4 D5:4 | E5:4 C5:4 D5:4 A5:4 |
                   A#5:6 A5:2 G5:4 F5:4 | E5:4 G5:4 A5:8 | A#5:4 A5:4 G5:4 F5:4 | E5:8 C#5:8 |
                   D5:2 D5:2 F5:4 A5:4 F5:4 | G5:2 G5:2 E5:4 C5:4 E5:4 | F5:2 F5:2 A5:4 C6:4 A5:4 | A#5:4 G5:4 A5:8 |
                   D6:6 C6:2 A#5:4 A5:4 | G5:4 A5:4 A#5:4 G5:4 | A5:4 F5:4 E5:4 C#5:4 | D5:12 R:4"""),
    p2=("stab", comp([Dm4, Dm4, Dm4, Dm4, Gm3, A3, Gm3, A3, Dm4, C4, F3, Gm3, Bb3, Gm3, A3, Dm4], "R:2 0:2 R:2 1:2 R:2 2:2 1:2 0:2")),
    tri=("bass", riff("D2 D2 D2 D2 G2 A2 G2 A2 D2 C2 F2 G2 A#2 G2 A2 D2", "0:4 12:2 0:4 7:2 12:4")),
    noise=("hat", drums("k:4 s:2 h:2 k:2 k:2 s:4", 16)),
)
SONGS["LACRIMOSA"] = dict(                                   # arpegios como gotas y una voz larga encima
    tempo=9, loop=True,
    p1=("drop", comp(["E4 G4 B4 E5", "E4 G4 B4 E5", AMH, "B3 D#4 F#4 B4", "E4 G4 B4 E5", GH, AMH, "E4 G4 B4 E5",
                      CH, AMH, D, GH, AMH, "E4 G4 B4 E5", "B3 D#4 F#4 B4", "E4 G4 B4 E5"], "0:2 1:2 2:2 3:4 2:2 1:4")),
    p2=("whistle", """B4:12 C5:4 | B4:8 G4:8 | A4:12 B4:4 | F#4:16 | G4:8 B4:4 E5:4 | D5:12 C5:4 | B4:6 A4:2 G4:4 F#4:4 | E4:12 R:4 |
                      E5:12 D5:4 | C5:8 A4:8 | D5:12 C5:4 | B4:8 G4:8 | C5:6 B4:2 A4:4 C5:4 | B4:8 E5:8 | F#4:6 G4:2 A4:4 D#4:4 | E4:12 R:4"""),
    tri=("bass", riff("E2 E2 A2 B2 E2 G2 A2 E2 C3 A2 D3 G2 A2 E2 B2 E2", "0:12 R:4")),
    noise=("hat", " | ".join(["r:16" if n % 8 == 0 else "h:4 R:4 h:4 R:4" for n in range(16)])),
)
SONGS["LUX"] = dict(                                         # el tema del título, en modo mayor
    tempo=7, loop=True,
    p1=("lead", """A4:6 E5:2 D5:4 C#5:4 | C#5:6 A4:2 F#4:8 | E5:6 G#5:2 E5:4 D5:4 | D5:8 B4:8 |
                   A4:6 C#5:2 E5:4 A5:4 | A5:6 G#5:2 F#5:8 | F#5:4 E5:4 D5:4 F#5:4 | E5:12 R:4 |
                   F#5:6 E5:2 D5:8 | E5:6 C#5:2 A4:8 | D5:4 E5:4 F#5:4 A5:4 | G#5:8 E5:8 |
                   A5:6 B5:2 C#6:8 | B5:6 A5:2 F#5:8 | E5:4 F#5:4 G#5:4 B5:4 | A5:12 R:4"""),
    p2=("crystal", comp([AH, "F#3 A3 C#4 F#4", E, "B3 D4 F#4 B4", AH, D, "B3 D4 F#4 B4", E, D, AH, D, E, "F#3 A3 C#4 F#4", D, E, AH],
                        "0:2 2:2 1:2 3:2 2:4 1:4")),
    tri=("bass", riff("A2 F#2 E2 B2 A2 D3 B2 E2 D3 A2 D3 E2 F#2 D3 E2 A2", "0:6 7:2 12:4 7:4")),
    noise=("hat", drums("h:4 h:4 h:4 h:4", 8) + " | " + drums("k:4 h:4 k:4 h:4", 8)),
)
SONGS["SELECT"] = dict(
    tempo=7, loop=True,
    p1=("lead", """D5:4 F5:2 A5:2 D6:6 A5:2 | C6:4 A#5:2 A5:2 G5:4 E5:4 | F5:4 A5:2 D6:2 F6:6 D6:2 | E6:8 C#6:4 A5:4 |
        A#5:6 A5:2 G5:4 D5:4 | A5:6 G5:2 F5:4 D5:4 | E5:2 F5:2 G5:4 A#5:4 G5:4 | A5:8 C#5:4 E5:4"""),
    p2=("stab", comp([Dm4, "C4 E4 G4 C5", Dm4, A3, Gm3, Dm4, "A#3 D4 G4 A#4", A3], "R:2 1:2 R:2 2:2 R:2 1:2 R:2 3:2")),
    tri=("bass", riff("D2 C3 D2 A2 G2 D2 G2 A2", "0:4 12:2 0:2 7:4 12:4")),
    noise=("hat", drums("k:4 h:2 h:2 s:4 h:2 h:2", 7) + " | " + ROLL),
)

# sobre las cuatro primeras notas del Dies irae (gregoriano): F E F D
SONGS["SCORE"] = dict(
    tempo=9, loop=True,
    p1=("organ", """F5:8 E5:8 | F5:8 D5:8 | A5:8 G5:8 | A5:8 F5:8 |
        A#5:8 A5:8 | G5:8 E5:8 | F5:4 E5:4 F5:4 G5:4 | A5:12 C#5:4"""),
    p2=("pipes", comp([Dm4, Dm4, "C4 E4 G4 C5", Dm4, Gm3, "C4 E4 G4 C5", Dm4, A3], "0:4 1:4 2:4 1:4")),
    tri=("bass", "F3:8 E3:8 | F3:8 D3:8 | F3:8 E3:8 | F3:8 D3:8 | G2:16 | C3:16 | D3:16 | A2:16"),
    noise=("hat", drums("r:8 R:8", 1) + " | " + drums("R:16", 3) + " | r:8 R:8 | " + drums("R:16", 3)),
)

def encode_channel(song, key, default, text, mark=0):
    """Devuelve (bytes del canal, ticks totales). Un token "@nombre" cambia de instrumento a mitad del canal.

    mark = compases de entrada: tras ellos va la marca $F1, a la que vuelve la canción.
    """
    out, total, current = [], 0, None

    def use(inst):
        nonlocal current
        if inst != current:
            out.extend([0xF0, list(INSTRUMENTS).index(inst)])
            current = inst

    for bar_no, bar in enumerate(text.split("|"), 1):
        ticks = 0
        if mark and bar_no == mark + 1:
            out.append(0xF1)
            current = None                  # al volver, el instrumento es el que se quedó sonando
        for token in bar.split():
            if token.startswith("@"):
                default = token[1:]
                continue
            name, length = token.split(":")
            length = int(length)
            ticks += length
            if name == "R":
                out.extend([0x80, length])
            elif key == "noise":
                inst, period = DRUMS[name]
                use(inst)
                out.extend([period, length])
            else:
                use(default)
                # el triángulo divide por 32 y no por 16: con la misma tabla suena una octava abajo
                index = note_index(name) + (12 if key == "tri" else 0)
                assert 0 <= index <= 60, f"{song}/{key}: {name} fuera de la tabla de notas"
                out.extend([index, length])
        # el eco va corrido respecto al compás: es un solo tramo sin barras
        assert ticks == 16 or default == "echo" and ticks % 16 == 0, f"{song}/{key}: el compás {bar_no} suma {ticks} ticks, no 16"
        total += ticks
    return out, total


# The Heart: el tema del título sobre un latido y, en la segunda mitad, el Dies irae en la voz alta
HEART_ROOTS = "A2 F2 C3 G2 A2 F2 D3 E2 A2 A2 G2 A2 A2 G2 G2 A2".split()
SONGS["HEART"] = dict(
    tempo=5, loop=True,
    p1=("lead", THEME + " | " + IRAE_A + " | " + IRAE_B),
    p2=("arp", comp([Am3, F3, "G3 C4 E4 G4", G3, Am3, F3, "A3 D4 F4 A4", E3, Am3, Am3, G3, Am3, Am3, G3, G3, Am3],
                    "0:2 2:2 1:2 3:2 0:2 2:2 1:2 3:2")),
    tri=("bass", " | ".join(f"{r}:2 {r}:2 R:4 {r}:2 {r}:2 R:4" for r in HEART_ROOTS)),
    noise=("hat", drums("k:2 k:2 R:4 k:2 k:2 s:2 h:2", 16)),
)

# ------------------------------------------------------------------- efectos
def pulse(duty, frames):
    """frames = [(Hz, volumen)] -> datos de efecto para el canal de pulso."""
    data = []
    for hz, vol in frames:
        period = max(8, min(2047, round(CPU_HZ / (16 * hz) - 1)))
        data += [(duty << 6) | 0x30 | vol, period & 0xFF, (period >> 8) | 0x08]
    return data + [0]


def noise(frames):
    """frames = [(período 0-15, volumen)]"""
    data = []
    for period, vol in frames:
        data += [0x30 | vol, period]
    return data + [0]


def sweep(a, b, n, va, vb):
    return [(a * (b / a) ** (i / (n - 1)), round(va + (vb - va) * i / (n - 1))) for i in range(n)]


def notes(names, each, vol):
    return [(freq(note_index(n)), max(1, vol - (i % each))) for i, n in enumerate(
        name for name in names.split() for _ in range(each))]


# nombre: (canal 0 pulso / 1 ruido, prioridad, datos)
SFX = {
    "JUMP": (0, 3, pulse(2, sweep(220, 620, 10, 8, 3))),
    "LAND": (1, 1, noise([(12, 6), (13, 4), (14, 2)])),
    "SHOOT": (0, 4, pulse(1, sweep(1400, 520, 4, 9, 4))),
    "CHARGE": (0, 2, pulse(2, sweep(300, 520, 6, 5, 3))),
    "READY": (0, 5, pulse(2, notes("E6 A6", 4, 8))),
    "BLAST": (0, 6, pulse(2, [(hz * (1.2 if i % 2 else 1), v) for i, (hz, v) in enumerate(sweep(900, 160, 18, 13, 3))])),
    "HIT": (1, 3, noise([(4, 10), (6, 9), (5, 7), (7, 5), (7, 3), (8, 2)])),
    "EXPLODE": (1, 6, noise([(9 + (i // 8), max(1, 14 - i // 2)) for i in range(26)])),
    "HURT": (0, 8, pulse(1, [(hz * (0.8 if i % 3 == 0 else 1), v) for i, (hz, v) in enumerate(sweep(520, 130, 18, 11, 4))])),
    "DEATH": (0, 10, pulse(2, notes("A5 F5 D5 A4 F4 D4 A3 F3 D3", 7, 10))),
    "CRYSTAL": (0, 4, pulse(2, notes("B5 E6 E6", 3, 8))),
    "POWER": (0, 7, pulse(1, notes("C5 E5 G5 C6 E6 G6 C6 G6", 3, 9))),
    "LIFE": (0, 9, pulse(2, notes("E5 G5 E6 C6 D6 G6", 6, 10))),
    "CHECKPOINT": (0, 7, pulse(2, notes("G5 D6 G6 G6", 5, 9))),
    "ENEMY_SHOT": (1, 2, noise([(3, 8), (2, 7), (2, 6), (1, 5), (2, 3), (3, 1)])),
    "SLAM": (1, 7, noise([(14 - (i % 2), max(1, 15 - i // 2)) for i in range(24)])),
    "START": (0, 9, pulse(2, notes("B5 E6 B6 B6", 5, 10))),
    "PAUSE": (0, 9, pulse(2, notes("E6 C6 E6 C6", 4, 8))),
    "CLINK": (0, 5, pulse(1, [(2900, 9), (2200, 8), (2900, 6), (2200, 5), (2900, 3), (2200, 2)])),
    # tres avisos: va a disparar (ALERT), a caer o a embestir; por encima del disparo y del cristal, que no lo tapen
    "ALERT": (0, 5, pulse(1, notes("E6 A5 E6", 3, 7))),
    "ALERT_FALL": (0, 5, pulse(2, sweep(1800, 450, 9, 9, 5))),
    "ALERT_CHARGE": (0, 5, pulse(0, [(hz * (1.5 if i % 2 else 1), v) for i, (hz, v) in enumerate(sweep(150, 330, 9, 7, 10))])),
    # toques y especiales de las voces
    "FLAME": (1, 4, noise([(10, 9), (8, 10), (9, 8), (7, 7), (8, 5), (6, 4), (7, 2)])),
    "SHARD": (0, 4, pulse(0, sweep(2500, 3500, 7, 8, 2))),
    "BLADE": (0, 4, pulse(1, sweep(620, 1500, 5, 8, 6) + sweep(1500, 800, 4, 5, 2))),
    "ZAP": (0, 4, pulse(0, [(hz * (1.5 if i % 2 else 1), v) for i, (hz, v) in enumerate(sweep(1700, 900, 6, 9, 3))])),
    "DROP": (0, 4, pulse(2, sweep(950, 320, 5, 8, 5) + sweep(420, 760, 4, 5, 2))),
    "DASH": (1, 5, noise([(13 - i // 2, 12 - i // 2) for i in range(18)])),
    "FROST": (0, 6, pulse(0, [(hz * (1.12 if i % 4 < 2 else 1), v) for i, (hz, v) in enumerate(sweep(3300, 1500, 18, 9, 2))])),
    "WHIRL": (0, 6, pulse(1, [(520 + 260 * (i % 6) / 5, max(2, 9 - i // 4)) for i in range(30)])),
    "BOLT": (1, 7, noise([(2 if i < 3 else 4 + i // 3, max(1, 15 - i // 2)) for i in range(24)])),
    "SURF": (1, 5, noise([(abs(i - 11) // 2 + 4, 4 + min(i, 22 - i) // 2) for i in range(22)])),
    # lo que les pasa a los bloques y a los enemigos
    "FREEZE": (0, 5, pulse(0, notes("E6 G6 B6 E7", 3, 8))),
    "MELT": (1, 3, noise([(3 + i % 2, max(1, 9 - i // 2)) for i in range(16)])),
    "GRATE": (0, 6, pulse(0, [(150 if i % 4 < 2 else 215, max(2, 11 - i // 2)) for i in range(18)])),
    "SPLASH": (1, 2, noise([(8, 7), (6, 9), (4, 8), (5, 6), (6, 5), (7, 3), (9, 2)])),
    "CURSOR": (0, 8, pulse(2, notes("A5 E6", 2, 7))),
    "WEAK": (0, 5, pulse(2, notes("C6 G6 C7", 3, 11))),                  # golpe al punto débil
    "LOW": (0, 6, pulse(1, notes("A4 E4 A4 E4", 4, 9))),                  # queda un corazón
}


# las ocho notas de la contraseña, de do a do
for number, name in enumerate("C5 D5 E5 F5 G5 A5 B5 C6".split(), 1):
    SFX[f"NOTE{number}"] = (0, 8, pulse(2, [(freq(note_index(name)), v) for v in [12] * 10 + [10] * 6 + [8, 7, 6, 5, 4, 3, 2, 1]]))

# las mismas, bajito: la tecla que no toca en el final secreto
for number, name in enumerate("C5 D5 E5 F5 G5 A5 B5 C6".split(), 1):
    SFX[f"SOFT{number}"] = (0, 8, pulse(2, [(freq(note_index(name)), v) for v in (3, 3, 3, 3, 3, 3, 2, 2, 1, 1)]))

SFX.update({
    "WRONG": (0, 8, pulse(2, [(hz, v) for hz, v, n in ((196, 11, 9), (185, 0, 3), (139, 11, 18)) for _ in range(n)])),
    # campanada: el golpe mezcla la fundamental con un parcial desafinado y luego queda sola
    "BELL": (0, 6, pulse(1, [(466 if i < 12 and i % 3 == 2 else 196, max(1, 13 - i // 3)) for i in range(38)])),
    "STEAM": (1, 4, noise([(3 + (i > 22), min(3 + i, 10) if i < 20 else max(1, 30 - i)) for i in range(30)])),
    # dos dientes y el golpe de encaje
    "GEAR": (1, 5, noise([(5, 10), (5, 0), (5, 0), (5, 0), (6, 10), (6, 0), (6, 0), (6, 0), (6, 0), (11, 14), (11, 9),
                          (2, 7), (2, 3)])),
    "GUST": (1, 3, noise([(11 - min(i, 37 - i) // 4, 2 + min(i, 37 - i) // 3) for i in range(38)])),
    "STORM": (1, 7, noise([(2, 15), (4, 13)] + [(13 + i % 3 // 2, max(1, (14, 9, 12, 7)[i // 3 % 4] - i // 5))
                                                for i in range(36)])),
    "GLASS": (0, 5, pulse(0, [(hz, v) for hz, v in zip((3951, 2794, 3520, 2349, 4186, 3136), (12, 11, 10, 9, 8, 7))]
                          + [(3729 if i % 2 else 3520, max(1, 6 - i // 3)) for i in range(16)])),
    "PIPE": (0, 5, pulse(2, [(98 * (1.012 if i % 6 < 3 else 1), min(i + 4, 9) if i < 30 else 37 - i) for i in range(36)])),
    "CROAK": (0, 4, pulse(0, [(175 if i % 2 else 117, v) for i, v in enumerate(
        [9, 10, 11, 10, 9, 7, 0, 0, 0, 0, 9, 10, 11, 11, 10, 9, 7, 5])])),
    "SPRING": (0, 4, pulse(1, [(hz * (1.18 if i % 4 < 2 else 0.85), v) for i, (hz, v) in enumerate(sweep(260, 880, 20, 10, 3))])),
    "HAMMER": (1, 6, noise([(1, 15), (2, 12), (12, 15), (12, 12), (13, 9), (13, 6), (14, 4), (14, 2), (3, 0), (3, 0),
                            (3, 5), (3, 2)])),
})


def byte_lines(data):
    return "".join("    .byte " + ",".join(f"${b:02X}" for b in data[i:i + 16]) + "\n" for i in range(0, len(data), 16))


def generate(BANK):
    """Devuelve (constantes, tablas que el motor necesita siempre a la vista, datos por bancos). BANK es el primero de la música; en él van también los efectos."""
    consts = "".join(f"MUS_{n} = {i}\n" for i, n in enumerate(SONGS))
    consts += "".join(f"SFX_{n} = {i}\n" for i, n in enumerate(SFX))
    out = []
    periods = [round(CPU_HZ / (16 * freq(i)) - 1) for i in range(61)]
    out.append("note_lo:\n" + byte_lines([p & 0xFF for p in periods]))
    out.append("note_hi:\n" + byte_lines([(p >> 8) | 0x08 for p in periods]))
    out.append("inst_duty:\n" + byte_lines([(d << 6) | 0x30 for d, _, _ in INSTRUMENTS.values()]))
    out.append("inst_vol:\n" + byte_lines([v for _, v, _ in INSTRUMENTS.values()]))
    out.append("inst_decay:\n" + byte_lines([k for _, _, k in INSTRUMENTS.values()]))
    where = (BANK, BANK + 1, BANK + 2, *MORE_BANKS)
    sfx = "".join(f"sfx_{n}:\n" + byte_lines(d) for n, (_, _, d) in SFX.items())
    music, free, banks = [f".bank {BANK}, $8000\n" + sfx], [BANK_SIZE - sum(len(d) for _, _, d in SFX.values())], []
    for name, song in SONGS.items():
        channels, lengths = [], set()
        for key in ("p1", "p2", "tri", "noise"):
            data, total = encode_channel(name, key, *song[key], mark=0 if song["loop"] is True else int(song["loop"]))
            data.append(0xFF if song["loop"] else 0xFE)
            channels.append(data)
            lengths.add(total)
        assert len(lengths) == 1, f"{name}: los canales duran distinto {lengths}"
        labels = [f"song_{name}_{i}" for i in range(4)]
        text = f"song_{name}:\n    .byte {song['tempo']}\n    .word {', '.join(labels)}\n"
        text += "".join(f"{label}:\n" + byte_lines(data) for label, data in zip(labels, channels))
        size = 9 + sum(map(len, channels))
        slot = next((i for i, room in enumerate(free) if room - SPARE >= size), len(free))
        assert slot < len(where), "la música no cabe en sus bancos"
        if slot == len(free):
            music.append(f".bank {where[slot]}, $8000\n")
            free.append(BANK_SIZE)
        music[slot] += text
        free[slot] -= size
        banks.append(where[slot])
    out.append("song_bank:\n" + byte_lines(banks))
    out.append("song_lo:\n" + "".join(f"    .byte <song_{n}\n" for n in SONGS))
    out.append("song_hi:\n" + "".join(f"    .byte >song_{n}\n" for n in SONGS))
    out.append("sfx_chan:\n" + byte_lines([c for c, _, _ in SFX.values()]))
    out.append("sfx_priority:\n" + byte_lines([p for _, p, _ in SFX.values()]))
    out.append("sfx_lo:\n" + "".join(f"    .byte <sfx_{n}\n" for n in SFX))
    out.append("sfx_hi:\n" + "".join(f"    .byte >sfx_{n}\n" for n in SFX))
    return consts, "".join(out), "".join(music)
