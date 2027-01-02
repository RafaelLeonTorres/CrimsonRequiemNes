#!/usr/bin/env python3
"""Ensamblador 6502 mínimo de dos pasadas para este proyecto (solo opcodes oficiales).

    etiqueta:          global             @local:      visible entre dos etiquetas globales
    NOMBRE = expr      constante
    .org e   .byte a,b   .word a,b   .res n[,relleno]   .align n   .assert e,"mensaje"
    .enum dir ... .ende   reparte direcciones de RAM sin generar bytes
    .text "HOLA"[,bytes]  (usa el charmap que pasa el build)
    .include "x.asm"   .incbin "x.bin"
    .bank n,origen[,tamaño]   sigue en el banco de 8 KB n de la ROM, que se ve en esa dirección
    .scope nombre ... .endscope   sus símbolos se llaman nombre.x por fuera y x por dentro
    números $FF %1010 12 'a'    * = PC    + - * / & | ^ << >> == != < > <= >=
    prefijos <x (byte bajo) y >x (byte alto); afectan solo al término: <(tabla+1)
"""
import re
from pathlib import Path

_TABLE = """
adc imm=69 zp=65 zpx=75 abs=6D abx=7D aby=79 izx=61 izy=71
and imm=29 zp=25 zpx=35 abs=2D abx=3D aby=39 izx=21 izy=31
asl acc=0A zp=06 zpx=16 abs=0E abx=1E
bcc rel=90
bcs rel=B0
beq rel=F0
bit zp=24 abs=2C
bmi rel=30
bne rel=D0
bpl rel=10
brk imp=00
bvc rel=50
bvs rel=70
clc imp=18
cld imp=D8
cli imp=58
clv imp=B8
cmp imm=C9 zp=C5 zpx=D5 abs=CD abx=DD aby=D9 izx=C1 izy=D1
cpx imm=E0 zp=E4 abs=EC
cpy imm=C0 zp=C4 abs=CC
dec zp=C6 zpx=D6 abs=CE abx=DE
dex imp=CA
dey imp=88
eor imm=49 zp=45 zpx=55 abs=4D abx=5D aby=59 izx=41 izy=51
inc zp=E6 zpx=F6 abs=EE abx=FE
inx imp=E8
iny imp=C8
jmp abs=4C ind=6C
jsr abs=20
lda imm=A9 zp=A5 zpx=B5 abs=AD abx=BD aby=B9 izx=A1 izy=B1
ldx imm=A2 zp=A6 zpy=B6 abs=AE aby=BE
ldy imm=A0 zp=A4 zpx=B4 abs=AC abx=BC
lsr acc=4A zp=46 zpx=56 abs=4E abx=5E
nop imp=EA
ora imm=09 zp=05 zpx=15 abs=0D abx=1D aby=19 izx=01 izy=11
pha imp=48
php imp=08
pla imp=68
plp imp=28
rol acc=2A zp=26 zpx=36 abs=2E abx=3E
ror acc=6A zp=66 zpx=76 abs=6E abx=7E
rti imp=40
rts imp=60
sbc imm=E9 zp=E5 zpx=F5 abs=ED abx=FD aby=F9 izx=E1 izy=F1
sec imp=38
sed imp=F8
sei imp=78
sta zp=85 zpx=95 abs=8D abx=9D aby=99 izx=81 izy=91
stx zp=86 zpy=96 abs=8E
sty zp=84 zpx=94 abs=8C
tax imp=AA
tay imp=A8
tsx imp=BA
txa imp=8A
txs imp=9A
tya imp=98
"""
OPCODES = {
    line.split()[0]: {k: int(v, 16) for k, v in (p.split("=") for p in line.split()[1:])}
    for line in _TABLE.strip().splitlines()
}
SIZE = dict(imp=1, acc=1, imm=2, zp=2, zpx=2, zpy=2, izx=2, izy=2, rel=2, abs=3, abx=3, aby=3, ind=3)

_TOKEN = re.compile(r"\s*(\$[0-9A-Fa-f]+|%[01]+|\d+|'.'|@?[A-Za-z_][\w.]*|<<|>>|==|!=|<=|>=|[-+*/&|^~<>()])")
_BINARY = {"==": 1, "!=": 1, "<": 1, ">": 1, "<=": 1, ">=": 1, "|": 2, "^": 3, "&": 4,
           "<<": 5, ">>": 5, "+": 6, "-": 6, "*": 7, "/": 7}
_APPLY = {
    "==": lambda a, b: int(a == b), "!=": lambda a, b: int(a != b), "<": lambda a, b: int(a < b),
    ">": lambda a, b: int(a > b), "<=": lambda a, b: int(a <= b), ">=": lambda a, b: int(a >= b),
    "|": lambda a, b: a | b, "^": lambda a, b: a ^ b, "&": lambda a, b: a & b,
    "<<": lambda a, b: a << b, ">>": lambda a, b: a >> b, "+": lambda a, b: a + b,
    "-": lambda a, b: a - b, "*": lambda a, b: a * b, "/": lambda a, b: a // b,
}


class AsmError(Exception):
    pass


class Undefined(AsmError):
    pass


def evaluate(expr, lookup, pc=0):
    expr = expr.strip()
    toks, pos = [], 0
    while pos < len(expr):
        m = _TOKEN.match(expr, pos)
        if not m:
            raise AsmError(f"expresión inválida: '{expr}'")
        toks.append(m.group(1))
        pos = m.end()
    i = 0

    def take():
        nonlocal i
        if i >= len(toks):
            raise AsmError(f"expresión incompleta: '{expr}'")
        i += 1
        return toks[i - 1]

    def unary():
        t = take()
        if t == "-":
            return -unary()
        if t == "~":
            return ~unary()
        if t == "<":
            return unary() & 0xFF
        if t == ">":
            return (unary() >> 8) & 0xFF
        if t == "*":
            return pc
        if t == "(":
            v = binary(0)
            if take() != ")":
                raise AsmError(f"falta ')' en '{expr}'")
            return v
        if t[0] == "$":
            return int(t[1:], 16)
        if t[0] == "%":
            return int(t[1:], 2)
        if t[0] == "'":
            return ord(t[1])
        if t[0].isdigit():
            return int(t)
        return lookup(t)

    def binary(min_prec):
        nonlocal i
        v = unary()
        while i < len(toks) and toks[i] in _BINARY and _BINARY[toks[i]] >= min_prec:
            op = take()
            v = _APPLY[op](v, binary(_BINARY[op] + 1))
        return v

    value = binary(0)
    if i != len(toks):
        raise AsmError(f"sobra texto en la expresión: '{expr}'")
    return value


def strip_comment(line):
    quote = None
    for i, c in enumerate(line):
        if quote:
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif c == ";":
            return line[:i]
    return line


def split_args(text):
    args, depth, quote, start = [], 0, None, 0
    for i, c in enumerate(text):
        if quote:
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        elif c == "," and depth == 0:
            args.append(text[start:i])
            start = i + 1
    args.append(text[start:])
    return [a.strip() for a in args if a.strip()]


def load_source(path):
    """Aplana los .include en una lista de (archivo, línea, texto)."""
    path = Path(path)
    lines = []
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        text = strip_comment(raw).strip()
        m = re.match(r'\.include\s+"(.+)"$', text)
        if m:
            lines += load_source(path.parent / m.group(1))
        elif text:
            lines.append((path, n, text))
    return lines


BANK = 0x2000


class Assembler:
    def __init__(self, charmap=None, size=0x8000, tr=None):
        self.charmap = charmap or {}
        self.tr = tr              # lang.Lang: traduce los textos de src/ (los de build/gen ya llegan traducidos)
        self.symbols = {}
        self.offsets = {}     # etiqueta -> posición en la ROM
        self.crossings = {}   # (banco, banco de la etiqueta que usa) -> dónde
        self.choice = {}
        self.rom = bytearray([0xFF]) * size
        self.used = bytearray(size)
        self.saved_pc = None

    def lookup(self, name):
        key = self.scope + name if name.startswith("@") else name
        if self.space + key in self.symbols:
            key = self.space + key
        if key not in self.symbols:
            raise Undefined(f"símbolo sin definir: {name}")
        self.last = key
        return self.symbols[key]

    def value(self, expr):
        return evaluate(expr, self.lookup, self.pc)

    def known(self, expr):
        """Valor de expr, o None si depende de algo que aún no existe (solo pasada 1)."""
        try:
            return self.value(expr)
        except Undefined:
            if self.final:
                raise
            return None

    def define(self, name, value):
        if not name.startswith(self.space):
            name = self.space + name
        if not self.final:
            if name in self.symbols:
                raise AsmError(f"símbolo repetido: {name}")
            self.symbols[name] = value
        elif self.symbols[name] != value:
            raise AsmError(f"{name} cambió entre pasadas ({self.symbols[name]:04X} -> {value:04X})")

    def offset(self):
        return self.bank * BANK + self.pc - self.banks[self.bank][0]

    def emit(self, byte):
        if self.final and self.saved_pc is None:
            origin, size, _ = self.banks[self.bank]
            i = self.offset()
            if not origin <= self.pc < origin + size:
                raise AsmError(f"código fuera del banco {self.bank} en ${self.pc:04X}")
            if self.used[i]:
                raise AsmError(f"dos cosas en la dirección ${self.pc:04X}")
            self.rom[i], self.used[i] = byte & 0xFF, 1
        self.pc += 1

    def byte(self, expr):
        v = self.known(expr)
        if v is not None and not -128 <= v <= 255:
            raise AsmError(f"'{expr}' = {v} no cabe en un byte")
        self.emit(v or 0)

    def word(self, expr):
        v = self.known(expr) or 0
        if not -32768 <= v <= 0xFFFF:
            raise AsmError(f"'{expr}' = {v} no cabe en una palabra")
        self.emit(v)
        self.emit(v >> 8)

    def run(self, path):
        lines = load_source(path)
        self.far = []         # saltos fuera de rango: se informan todos juntos
        for final in (False, True):
            self.final, self.pc, self.scope, self.space = final, 0x8000, "", ""
            self.bank, self.banks = 0, {0: [0x8000, 0x8000, 0x8000]}      # banco -> [origen, tamaño, dónde se quedó]
            for index, (file, n, text) in enumerate(lines):
                try:
                    self.where = f"{file.name}:{n}"
                    self.line(index, file, text)
                except AsmError as e:
                    raise AsmError(f"{file}:{n}: {e}\n    {text}") from None
            self.banks[self.bank][2] = self.pc
            for n, (origin, size, end) in self.banks.items():
                if end > origin + size:
                    raise AsmError(f"al banco {n} le sobran {end - origin - size} bytes: caben {size}")
            for name in self.symbols:
                if "." in name and name.split(".", 1)[1] in self.symbols:
                    raise AsmError(f"{name} se llama igual que algo del motor")
        if self.far:
            raise AsmError("saltos demasiado lejos:\n  " + "\n  ".join(self.far))
        return self.rom, self.symbols

    def line(self, index, file, text):
        m = re.match(r"(@?[A-Za-z_]\w*):\s*(.*)$", text)
        if m:
            name, text = m.group(1), m.group(2)
            if name.startswith("@"):
                self.define(self.scope + name, self.pc)
            else:
                self.scope = self.space + name
                self.define(name, self.pc)
                if self.saved_pc is None:
                    self.offsets[self.scope] = self.offset()
            if not text:
                return
        m = re.match(r"([A-Za-z_]\w*)\s*=(?!=)\s*(.+)$", text)
        if m:
            v = self.known(m.group(2))
            if v is None:
                raise AsmError("una constante solo puede usar símbolos ya definidos")
            self.define(m.group(1), v)
            return
        word, _, rest = text.partition(" ")
        word, rest = word.lower(), rest.strip()
        if word.startswith("."):
            self.directive(word, rest, file)
        else:
            self.instruction(index, word, rest)

    def directive(self, word, rest, file):
        args = split_args(rest)
        if word == ".org":
            self.pc = self.value(args[0])
        elif word == ".bank":
            n, origin, size = [self.value(a) for a in args] + [BANK] * (3 - len(args))
            self.banks[self.bank][2] = self.pc
            if n not in self.banks or self.banks[n][0] != origin:
                self.banks[n] = [origin, size, origin]
            self.bank, self.pc = n, self.banks[n][2]
        elif word == ".scope":
            self.space = self.scope = args[0] + "."
        elif word == ".endscope":
            self.space = self.scope = ""
        elif word == ".byte":
            for a in args:
                self.byte(a)
        elif word == ".word":
            for a in args:
                self.word(a)
        elif word == ".enum":
            self.saved_pc, self.pc = self.pc, self.value(args[0])
        elif word == ".ende":
            self.pc, self.saved_pc = self.saved_pc, None
        elif word == ".res":
            fill = self.value(args[1]) if len(args) > 1 else 0
            for _ in range(self.value(args[0])):
                self.emit(fill)
        elif word == ".align":
            self.pc += -self.pc % self.value(args[0])
        elif word == ".assert":
            if self.final and not self.value(args[0]):
                raise AsmError(args[1].strip('"') if len(args) > 1 else "falló .assert")
        elif word == ".text":
            en = args[0].strip('"')
            es = self.translate(file, en)
            if es != en and (len(es) > 30 if args[1:] else len(es) != len(en)):
                raise AsmError(f"'{es}' mide {len(es)} letras ({'máximo 30' if args[1:] else f'tienen que ser {len(en)}'})")
            self.string(es)
            for a in args[1:]:
                self.byte(a)
        elif word == ".ctext":      # .ctext dirección, "TEXTO": dirección, letras y $FF; al traducir sigue centrado donde estaba
            at, en = self.value(args[0]), args[1].strip('"')
            es = self.translate(file, en)
            col = (2 * (at & 31) + len(en) - len(es)) // 2
            if es != en and not (1 <= col and col + len(es) <= 31):
                raise AsmError(f"'{es}' no cabe centrado ({len(es)} letras)")
            at += col - (at & 31)
            self.emit(at >> 8)
            self.emit(at & 255)
            self.string(es)
            self.emit(0xFF)
        elif word == ".incbin":
            for b in (file.parent / args[0].strip('"')).read_bytes():
                self.emit(b)
        else:
            raise AsmError(f"directiva desconocida {word}")

    def translate(self, file, text):
        if not self.tr or file.parent.name != "src":
            return text
        return self.tr(text, hud=file.stem in ("hud", "hints", "suits", "voices"))

    def string(self, text):
        for ch in text:
            if ch not in self.charmap:
                raise AsmError(f"'{ch}' no está en el charmap")
            self.emit(self.charmap[ch])

    def instruction(self, index, mnem, operand):
        modes = OPCODES.get(mnem)
        if modes is None:
            raise AsmError(f"instrucción desconocida '{mnem}'")
        low = operand.replace(" ", "").lower()
        mode, expr = None, operand
        if not operand:
            mode = "imp" if "imp" in modes else "acc"
        elif low == "a" and "acc" in modes:
            mode = "acc"
        elif operand.startswith("#"):
            mode, expr = "imm", operand[1:]
        elif low.startswith("(") and low.endswith(",x)"):
            mode, expr = "izx", operand[1:operand.rindex(",")]
        elif low.startswith("(") and low.endswith("),y"):
            mode, expr = "izy", operand[1:operand.rindex(")")]
        elif mnem == "jmp" and low.startswith("("):
            mode, expr = "ind", operand[1:-1]
        elif "rel" in modes:
            mode = "rel"
        else:
            zp, ab = "zp", "abs"
            if low.endswith(",x"):
                zp, ab, expr = "zpx", "abx", operand[:operand.rindex(",")]
            elif low.endswith(",y"):
                zp, ab, expr = "zpy", "aby", operand[:operand.rindex(",")]
            if not self.final:
                v = self.known(expr)
                small = v is not None and 0 <= v < 0x100
                self.choice[index] = zp if zp in modes and (small or ab not in modes) else ab
            mode = self.choice[index]
        if mode not in modes:
            raise AsmError(f"{mnem} no admite el modo {mode}")
        if not self.final:
            self.pc += SIZE[mode]
            return
        opcode_pc, self.last = self.pc, None
        value = None if mode in ("imp", "acc") else self.value(expr)
        if SIZE[mode] == 3 and self.last in self.offsets and self.offsets[self.last] // BANK != self.bank:
            self.crossings.setdefault((self.bank, self.offsets[self.last] // BANK), f"{self.where}: {mnem} {operand}")
        self.emit(modes[mode])
        if mode == "rel":
            offset = value - (opcode_pc + 2)
            if not -128 <= offset <= 127:
                self.far.append(f"{self.where}: {mnem} {operand} ({offset})")
                offset = 0
            self.emit(offset)
        elif SIZE[mode] == 2:
            low_limit = -128 if mode == "imm" else 0
            if not low_limit <= value <= 255:
                raise AsmError(f"operando ${value:X} no cabe en un byte")
            self.emit(value)
        elif SIZE[mode] == 3:
            if not 0 <= value <= 0xFFFF:
                raise AsmError(f"dirección fuera de rango: {value}")
            self.emit(value)
            self.emit(value >> 8)


def assemble(path, charmap=None):
    """Devuelve (32 KB de PRG-ROM en $8000-$FFFF, símbolos)."""
    return Assembler(charmap).run(path)
