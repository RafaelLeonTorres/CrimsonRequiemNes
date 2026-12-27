#!/usr/bin/env python3
"""Construye build/crimson_requiem.nes. Solo necesita Python 3 (sin paquetes)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
sys.stdout.reconfigure(encoding="utf-8")

import asm6502  # noqa: E402
import assets   # noqa: E402

# iNES: 2 x 16 KB de PRG, 4 x 8 KB de CHR, mapper 3 (CNROM), espejado vertical, NTSC
HEADER = b"NES\x1a" + bytes([2, 4, 0x31, 0x00]) + bytes(8)


def main():
    charmap, chr_rom, summary = assets.generate(ROOT, ROOT / "build" / "gen")
    try:
        prg, symbols = asm6502.assemble(ROOT / "src" / "main.asm", charmap)
    except asm6502.AsmError as e:
        raise SystemExit(str(e))
    assert len(chr_rom) == 32768, len(chr_rom)
    rom = ROOT / "build" / "crimson_requiem.nes"
    rom.write_bytes(HEADER + prg + chr_rom)
    (ROOT / "build" / "symbols.txt").write_text(
        "".join(f"{name} {value}\n" for name, value in sorted(symbols.items())), encoding="utf-8")
    code_end = max(v for n, v in symbols.items() if n == "level_data") + 3328
    print(summary)
    print(f"PRG usada: {code_end - 0x8000} de 32768 bytes")
    print(f"{rom} ({rom.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
