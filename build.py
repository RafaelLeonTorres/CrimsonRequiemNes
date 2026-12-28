#!/usr/bin/env python3
"""Construye build/crimson_requiem.nes. Solo necesita Python 3 (sin paquetes)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
sys.stdout.reconfigure(encoding="utf-8")

import asm6502  # noqa: E402
import assets   # noqa: E402

# iNES: 16 x 16 KB de PRG, 32 x 8 KB de CHR, mapper 4 (MMC3), espejado vertical, 8 KB de RAM en el cartucho
HEADER = b"NES\x1a" + bytes([16, 32, 0x41, 0x00, 1]) + bytes(7)
BANK = 0x2000


def main():
    charmap, chr_rom, summary = assets.generate(ROOT, ROOT / "build" / "gen")
    asm = asm6502.Assembler(charmap, 32 * BANK)
    try:
        prg, symbols = asm.run(ROOT / "src" / "main.asm")
    except asm6502.AsmError as e:
        raise SystemExit(str(e))
    rom = ROOT / "build" / "crimson_requiem.nes"
    rom.write_bytes(HEADER + prg + chr_rom)
    # nombre, valor y, si es una etiqueta de la ROM, su posición en ella
    (ROOT / "build" / "symbols.txt").write_text(
        "".join(f"{name} {value} {asm.offsets.get(name, '')}".rstrip() + "\n" for name, value in sorted(symbols.items())),
        encoding="utf-8")
    print(summary)
    print(f"motor: {symbols['engine_end'] - 0xC000} de {symbols['boot'] - 0xC000} bytes")
    used = [sum(asm.used[n * BANK:(n + 1) * BANK]) for n in range(30)]
    print(f"bancos (de {BANK} bytes): " + ", ".join(f"{n}: {size}" for n, size in enumerate(used) if size))
    print(f"{rom} ({rom.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
