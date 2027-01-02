#!/usr/bin/env python3
"""Construye las dos ROMs: build/crimson_requiem.nes (inglés) y crimson_requiem_es.nes (español). Solo necesita Python 3 (sin paquetes)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
sys.stdout.reconfigure(encoding="utf-8")

import asm6502  # noqa: E402
import assets   # noqa: E402
from lang import Lang  # noqa: E402

# iNES: PRG de 16 KB, 32 x 8 KB de CHR, mapper 4 (MMC3), espejado vertical, 8 KB de RAM en el cartucho
HEADER = b"NES\x1a" + bytes([assets.PRG_BANKS // 2, 32, 0x41, 0x00, 1]) + bytes(7)
BANK = 0x2000


def legal(source, target):
    """¿Puede el código de un banco usar una etiqueta de otro? El motor está siempre; las voces, durante la partida."""
    if target == assets.BANK_TEXT:           # quien lo usa lo pone en $8000
        return source >= assets.BANK_ENGINE or source == assets.BANK_STORY
    return target >= assets.BANK_ENGINE or target == assets.BANK_PLAY and (
        source >= assets.BANK_ENGINE or source < assets.BANK_MUSIC or source == assets.BANK_ROOM)


def build(suffix, tr):
    charmap, chr_rom, summary = assets.generate(ROOT, ROOT / "build" / "gen", tr)
    asm = asm6502.Assembler(charmap, assets.PRG_BANKS * BANK, tr)
    try:
        prg, symbols = asm.run(ROOT / "src" / "main.asm")
    except asm6502.AsmError as e:
        raise SystemExit(str(e))
    wrong = [f"{where} usa algo del banco {b}, que no está puesto" for (a, b), where in asm.crossings.items() if not legal(a, b)]
    if wrong:
        raise SystemExit("\n".join(wrong))
    tr.check()
    rom = ROOT / "build" / f"crimson_requiem{suffix}.nes"
    rom.write_bytes(HEADER + prg + chr_rom)
    # nombre, valor y, si es una etiqueta de la ROM, su posición en ella
    (ROOT / "build" / f"symbols{suffix}.txt").write_text(
        "".join(f"{name} {value} {asm.offsets.get(name, '')}".rstrip() + "\n" for name, value in sorted(symbols.items())),
        encoding="utf-8")
    print(summary)
    print(f"motor: {symbols['engine_end'] - 0xC000} de {symbols['boot'] - 0xC000} bytes")
    used = [sum(asm.used[n * BANK:(n + 1) * BANK]) for n in range(assets.BANK_ENGINE)]
    print(f"bancos (de {BANK} bytes): " + ", ".join(f"{n}: {size}" for n, size in enumerate(used) if size))
    print(f"{rom} ({rom.stat().st_size} bytes)")


def main():
    build("_es", Lang(ROOT / "assets" / "es.txt"))
    build("", Lang())          # la inglesa, la última: en build/gen queda lo suyo


if __name__ == "__main__":
    main()
