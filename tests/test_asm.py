#!/usr/bin/env python3
"""Comprueba el ensamblador. Si hay un nestest.log, contrasta todos los opcodes oficiales contra él.

    python tests/test_asm.py [ruta/a/nestest.log]
"""
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from asm6502 import OPCODES, Assembler, AsmError, assemble  # noqa: E402


def build(source):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "t.asm"
        p.write_text(source, encoding="utf-8")
        return assemble(p, {"A": 7, "B": 8})


rom, sym = build("""
ZP = $10
.org $8000
start:
    lda #<table
    ldx #>table
    sta ZP
    sta $0200,x
    lda (ZP),y
    lda (ZP,x)
    stx ZP,y
    asl a
    lsr
    jmp (table)
@loop:
    dex
    bne @loop
    beq later
    lda later        ; referencia adelantada: absoluta
later:
    rts
table: .word start, $1234
    .byte 1+2*3, (1+2)*3, %101, 'A', -1
    .text "AB", $FF
""")
# start..rts ocupa 29 bytes: 'later' = $801C y 'table' = $801D
assert sym["later"] == 0x801C and sym["table"] == 0x801D, (hex(sym["later"]), hex(sym["table"]))
expected = bytes.fromhex("A91DA2808510 9D0002 B110 A110 9610 0A 4A 6C1D80 CA D0FD F003 AD1C80 60")
assert bytes(rom[:29]) == expected, rom[:29].hex(" ")
assert bytes(rom[29:41]) == bytes([0x00, 0x80, 0x34, 0x12, 7, 9, 5, 65, 0xFF, 7, 8, 0xFF]), rom[29:41].hex(" ")

for bad in ("lda #256", "bne far\n.res 200\nfar:", "foo #1", "sta #1", "jmp nowhere", "a:\na:"):
    try:
        build(bad)
    except AsmError:
        continue
    raise AssertionError(f"debía fallar: {bad!r}")

# bancos y ámbitos: cada banco sigue donde se quedó y los nombres de un ámbito no chocan con los de otro
source = """
.bank 2, $A000
.scope uno
dato: .byte 1
    lda dato
.endscope
.bank 6, $C000, $4000
motor: lda dos.dato
.bank 3, $A000
.scope dos
dato: .byte 2
@local: jmp @local
    jsr motor
.endscope
.bank 2, $A000
    .byte 9
"""
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / "t.asm"
    p.write_text(source, encoding="utf-8")
    asm = Assembler(size=0x10000)
    rom, sym = asm.run(p)
    assert bytes(rom[0x4000:0x4005]) == bytes.fromhex("01AD00A009"), rom[0x4000:0x4005].hex(" ")
    assert bytes(rom[0x6000:0x6007]) == bytes.fromhex("024C01A02000C0"), rom[0x6000:0x6007].hex(" ")
    assert bytes(rom[0xC000:0xC003]) == bytes.fromhex("AD00A0"), rom[0xC000:0xC003].hex(" ")
    assert asm.offsets["uno.dato"] == 0x4000 and asm.offsets["dos.dato"] == 0x6000 and asm.offsets["motor"] == 0xC000
    for bad, why in ((".bank 1, $A000\n.res $2001", "sobran 1 bytes"),
                     (".bank 1, $A000\nx: rts\n.scope s\nx: rts\n.endscope", "se llama igual"),
                     (".bank 1, $A000\n.scope s\nx: rts\n.endscope\n.bank 2, $C000\n jsr x", "sin definir: x")):
        p.write_text(bad, encoding="utf-8")
        try:
            Assembler(size=0x10000).run(p)
        except AsmError as e:
            assert why in str(e), e
        else:
            raise AssertionError(f"debía fallar: {bad!r}")

log = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "Emulador NES/tests/nes-test-roms/other/nestest.log"
checked, seen = 0, set()
if log.exists():
    for line in log.read_text().splitlines():
        if line[15] == "*" or line[0] < "8":  # opcode no oficial, o código ejecutado desde RAM
            continue
        pc = int(line[:4], 16)
        code = bytes.fromhex(line[6:14])
        text = re.sub(r"\s*(@|=).*$", "", line[16:48].strip())
        key = (code[0], text.split()[0])
        rom, _ = build(f".org ${pc:04X}\n{text.lower()}\n")
        got = bytes(rom[pc - 0x8000:pc - 0x8000 + len(code)])
        assert got == code, f"{line[:48]!r}: {got.hex(' ')}"
        seen.add(key)
        checked += 1
        if checked >= 1500 and len(seen) > 140:
            break
total = sum(len(m) for m in OPCODES.values())
if checked:
    print(f"ensamblador OK ({checked} líneas de nestest.log, {len(seen)}/{total} opcodes contrastados)")
else:
    print(f"ensamblador OK, pero OMITIDO el contraste de opcodes: no está {log}")
