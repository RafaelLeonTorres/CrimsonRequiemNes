#!/usr/bin/env python3
"""Música y efectos originales de CRIMSON REQUIEM -> build/gen/music.asm (datos) y common.asm (tablas del motor).

Notación: "NOTA:ticks" (un tick = 1/16), "R:n" silencio, "|" separa compases de 16 ticks.
En el ruido: k bombo, s caja, h platillo. El triángulo se escribe en su octava real.
"""

CPU_HZ = 1789773
BANK, BANK_SIZE = 20, 0x2000       # primer banco de música; en él van también los efectos
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# nombre: (ciclo de trabajo, volumen, cuadros por cada -1 de volumen; 0 = sostenido)
INSTRUMENTS = {
    "lead": (2, 9, 9), "soft": (1, 6, 10), "arp": (0, 6, 3), "bass": (0, 15, 0),
    "stab": (0, 8, 1), "kick": (0, 11, 2), "snare": (0, 8, 2), "hat": (0, 4, 1),
}
DRUMS = {"k": ("kick", 13), "s": ("snare", 6), "h": ("hat", 1)}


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
    "BOSS": dict(
        tempo=5, loop=True,
        p1=("lead", """D5:2 D5:2 F5:2 D5:2 A5:4 G#5:4 | A5:2 G5:2 F5:2 E5:2 F5:4 D5:4 |
                       F5:2 D5:2 F5:2 A#5:2 A5:4 F5:4 | E5:2 C#5:2 E5:2 A5:2 G5:2 E5:2 C#5:4 |
                       D6:4 C6:2 A5:2 D6:4 C6:2 A5:2 | A#5:2 A5:2 G5:2 F5:2 E5:2 F5:2 D5:4 |
                       G5:2 A#5:2 D6:4 C6:2 A#5:2 A5:4 | A5:2 C#6:2 E6:4 C#6:4 A5:4"""),
        p2=("stab", arp([DM, DM, BB, AH, DM, DM, GH, AH], (0, 2, 0, 3, 0, 2, 0, 3))),
        tri=("bass", bass("D2 D2 A#2 A2 D2 D2 G2 A2".split(), (0, 0, 12, 0, 0, 0, 10, 12))),
        noise=("hat", " | ".join(["k:2 k:2 s:2 h:2 k:2 h:2 s:2 s:2"] * 8)),
    ),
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


def encode_channel(song, key, default, text):
    """Devuelve (bytes del canal, ticks totales)."""
    out, total, current = [], 0, None

    def use(inst):
        nonlocal current
        if inst != current:
            out.extend([0xF0, list(INSTRUMENTS).index(inst)])
            current = inst

    for bar_no, bar in enumerate(text.split("|"), 1):
        ticks = 0
        for token in bar.split():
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
        assert ticks == 16, f"{song}/{key}: el compás {bar_no} suma {ticks} ticks, no 16"
        total += ticks
    return out, total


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
    "ALERT": (0, 3, pulse(1, notes("E6 A5 E6", 3, 7))),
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
}


def byte_lines(data):
    return "".join("    .byte " + ",".join(f"${b:02X}" for b in data[i:i + 16]) + "\n" for i in range(0, len(data), 16))


def generate():
    """Devuelve (constantes, tablas que el motor necesita siempre a la vista, datos por bancos)."""
    consts = "".join(f"MUS_{n} = {i}\n" for i, n in enumerate(SONGS))
    consts += "".join(f"SFX_{n} = {i}\n" for i, n in enumerate(SFX))
    out = []
    periods = [round(CPU_HZ / (16 * freq(i)) - 1) for i in range(61)]
    out.append("note_lo:\n" + byte_lines([p & 0xFF for p in periods]))
    out.append("note_hi:\n" + byte_lines([(p >> 8) | 0x08 for p in periods]))
    out.append("inst_duty:\n" + byte_lines([(d << 6) | 0x30 for d, _, _ in INSTRUMENTS.values()]))
    out.append("inst_vol:\n" + byte_lines([v for _, v, _ in INSTRUMENTS.values()]))
    out.append("inst_decay:\n" + byte_lines([k for _, _, k in INSTRUMENTS.values()]))
    sfx = "".join(f"sfx_{n}:\n" + byte_lines(d) for n, (_, _, d) in SFX.items())
    music, free, banks = [f".bank {BANK}, $8000\n" + sfx], [BANK_SIZE - sum(len(d) for _, _, d in SFX.values())], []
    for name, song in SONGS.items():
        channels, lengths = [], set()
        for key in ("p1", "p2", "tri", "noise"):
            data, total = encode_channel(name, key, *song[key])
            data.append(0xFF if song["loop"] else 0xFE)
            channels.append(data)
            lengths.add(total)
        assert len(lengths) == 1, f"{name}: los canales duran distinto {lengths}"
        labels = [f"song_{name}_{i}" for i in range(4)]
        text = f"song_{name}:\n    .byte {song['tempo']}\n    .word {', '.join(labels)}\n"
        text += "".join(f"{label}:\n" + byte_lines(data) for label, data in zip(labels, channels))
        size = 9 + sum(map(len, channels))
        slot = next((i for i, room in enumerate(free) if room >= size), len(free))
        assert slot < 3, "la música no cabe en sus tres bancos"
        if slot == len(free):
            music.append(f".bank {BANK + slot}, $8000\n")
            free.append(BANK_SIZE)
        music[slot] += text
        free[slot] -= size
        banks.append(BANK + slot)
    out.append("song_bank:\n" + byte_lines(banks))
    out.append("song_lo:\n" + "".join(f"    .byte <song_{n}\n" for n in SONGS))
    out.append("song_hi:\n" + "".join(f"    .byte >song_{n}\n" for n in SONGS))
    out.append("sfx_chan:\n" + byte_lines([c for c, _, _ in SFX.values()]))
    out.append("sfx_priority:\n" + byte_lines([p for _, p, _ in SFX.values()]))
    out.append("sfx_lo:\n" + "".join(f"    .byte <sfx_{n}\n" for n in SFX))
    out.append("sfx_hi:\n" + "".join(f"    .byte >sfx_{n}\n" for n in SFX))
    return consts, "".join(out), "".join(music)
