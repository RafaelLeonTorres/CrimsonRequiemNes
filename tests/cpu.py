"""Un 6502 simulado para llamar a una rutina suelta: devuelve lo que deja y cuántos ciclos gasta. No hay PPU ni interrupciones."""
from collections import Counter

from game import ROOT
from asm6502 import OPCODES

BANK = 0x2000
DECODE = {code: (op, mode) for op, modes in OPCODES.items() for mode, code in modes.items()}
READS = {"adc", "and", "bit", "cmp", "cpx", "cpy", "eor", "lda", "ldx", "ldy", "ora", "sbc"}
SHIFTS = {"asl", "lsr", "rol", "ror", "inc", "dec"}
FLAGS = {"bcc": ("c", 0), "bcs": ("c", 1), "bne": ("z", 0), "beq": ("z", 1), "bpl": ("n", 0), "bmi": ("n", 1), "bvc": ("v", 0), "bvs": ("v", 1)}
MOVES = {"tax": "ax", "tay": "ay", "txa": "xa", "tya": "ya", "tsx": "sx"}
STEPS = {"inx": ("x", 1), "iny": ("y", 1), "dex": ("x", -1), "dey": ("y", -1)}
RETURN = 0xFFF0                   # dirección de vuelta falsa: ahí termina la llamada


def cycles(op, mode):
    if op in ("jsr", "rts"):
        return 6
    if op == "jmp":
        return 3 if mode == "abs" else 5
    if op in ("pha", "php", "pla", "plp"):
        return 3 if op[1] == "h" else 4
    if mode in ("imp", "acc", "imm", "rel"):
        return 2
    if op in SHIFTS:
        return {"zp": 5, "zpx": 6, "abs": 6, "abx": 7}[mode]
    base = {"zp": 3, "izx": 6, "izy": 5}.get(mode, 4)
    return base + (op in ("sta", "stx", "sty") and mode in ("abx", "aby", "izy"))


class Cpu:
    """El motor en su sitio, BANK_PLAY en $8000 y el que se pida en $A000. mem es toda la memoria."""

    def __init__(self, bank, build=ROOT / "build"):
        rom = (build / "crimson_requiem.nes").read_bytes()[16:]
        self.sym, places = {}, {}
        for line in (build / "symbols.txt").read_text(encoding="utf-8").splitlines():
            name, value, *at = line.split()
            self.sym[name] = int(value)
            if at and "@" not in name:
                places[name] = int(at[0]) // BANK
        self.mem = bytearray(0x8000)
        used = (self.sym["BANK_PLAY"], bank, self.sym["BANK_ENGINE"], self.sym["BANK_ENGINE"] + 1)
        for n in used:
            self.mem += rom[n * BANK:(n + 1) * BANK]
        self.labels = {self.sym[name]: name.split(".")[-1] for name, n in places.items() if n in used}
        self.a = self.x = self.y = self.n = self.v = self.z = self.c = 0

    def __getitem__(self, name):
        return self.mem[self.sym[name]]

    def __setitem__(self, name, value):
        self.mem[self.sym[name]] = value & 255

    def _nz(self, value):
        self.n, self.z = value >> 7, int(value == 0)
        return value

    def call(self, name, a=0, x=0, y=0, limit=60000, stop=None):
        """Ejecuta la rutina hasta que vuelve (o hasta la instrucción stop). Devuelve sus ciclos; en self.spent, los de cada rutina
        sin contar las que llama; en self.io, en qué ciclo se escribió por última vez en cada registro ($2000-$4017)."""
        mem, self.a, self.x, self.y = self.mem, a, x, y
        mem[0x1FF], mem[0x1FE], s = RETURN - 1 >> 8, RETURN - 1 & 255, 0xFD
        pc, total, self.spent, self.io = self.sym[name], 0, Counter(), {}
        here = name
        while pc != RETURN:
            limit -= 1
            if limit < 0:
                raise AssertionError(f"{name} no termina: va por {here}")
            here = self.labels.get(pc, here)
            op, mode = DECODE[mem[pc]]
            if op == stop:
                break
            cost, at, start = cycles(op, mode), None, pc
            arg, word = mem[pc + 1], mem[pc + 1] | mem[pc + 2 & 0xFFFF] << 8
            pc += {"imp": 1, "acc": 1, "abs": 3, "abx": 3, "aby": 3, "ind": 3}.get(mode, 2)
            if mode == "imm":
                at = start + 1
            elif mode == "zp":
                at = arg
            elif mode in ("zpx", "zpy"):
                at = arg + (self.x if mode == "zpx" else self.y) & 255
            elif mode in ("abs", "ind"):
                at = word
            elif mode in ("abx", "aby", "izy"):
                base = word if mode != "izy" else mem[arg] | mem[arg + 1 & 255] << 8
                at = base + (self.x if mode == "abx" else self.y) & 0xFFFF
                cost += op in READS and at >> 8 != base >> 8
            if op in FLAGS:
                flag, want = FLAGS[op]
                if getattr(self, flag) == want:
                    to = pc + (arg - 256 if arg > 127 else arg)
                    cost += 1 + (to >> 8 != pc >> 8)
                    pc = to
            elif op in ("lda", "ldx", "ldy"):
                setattr(self, op[2], self._nz(mem[at]))
            elif op in ("sta", "stx", "sty"):
                if at < 0x8000:
                    mem[at] = getattr(self, op[2])
                    if 0x2000 <= at < 0x4018:
                        cost += 514 * (at == 0x4014)          # la copia de los sprites para la CPU
                        self.io[at] = total + cost
            elif op in ("adc", "sbc"):
                value = mem[at] ^ (255 if op == "sbc" else 0)
                r = self.a + value + self.c
                self.v = (~(self.a ^ value) & (self.a ^ r)) >> 7 & 1
                self.c, self.a = r >> 8, self._nz(r & 255)
            elif op in ("cmp", "cpx", "cpy"):
                r = getattr(self, "a" if op == "cmp" else op[2]) - mem[at]
                self.c = int(r >= 0)
                self._nz(r & 255)
            elif op == "and":
                self.a = self._nz(self.a & mem[at])
            elif op == "ora":
                self.a = self._nz(self.a | mem[at])
            elif op == "eor":
                self.a = self._nz(self.a ^ mem[at])
            elif op == "bit":
                self.n, self.v, self.z = mem[at] >> 7, mem[at] >> 6 & 1, int(not mem[at] & self.a)
            elif op in SHIFTS:
                old = self.a if mode == "acc" else mem[at]
                carry = self.c
                if op in ("asl", "rol"):
                    new, self.c = old << 1 & 255 | (carry if op == "rol" else 0), old >> 7
                elif op in ("lsr", "ror"):
                    new, self.c = old >> 1 | (carry << 7 if op == "ror" else 0), old & 1
                else:
                    new = old + (1 if op == "inc" else -1) & 255
                self._nz(new)
                if mode == "acc":
                    self.a = new
                else:
                    mem[at] = new
            elif op == "jsr":
                mem[0x100 + s], mem[0xFF + s], s = pc - 1 >> 8, pc - 1 & 255, s - 2
                pc = word
            elif op == "rts":
                s += 2
                pc = (mem[0xFF + s] | mem[0x100 + s] << 8) + 1 & 0xFFFF
            elif op == "jmp":
                pc = at if mode == "abs" else mem[at] | mem[at & 0xFF00 | at + 1 & 255] << 8
            elif op == "pha":
                mem[0x100 + s], s = self.a, s - 1
            elif op == "pla":
                s += 1
                self.a = self._nz(mem[0x100 + s])
            elif op in MOVES and op != "tsx":
                setattr(self, MOVES[op][1], self._nz(getattr(self, MOVES[op][0])))
            elif op in STEPS:
                reg, d = STEPS[op]
                setattr(self, reg, self._nz(getattr(self, reg) + d & 255))
            elif op in ("clc", "sec"):
                self.c = int(op == "sec")
            else:
                raise AssertionError(f"el simulador no conoce {op}")
            total += cost
            self.spent[here] += cost
        return total


def frozen(g):
    """La partida de ese instante en el simulador, con el banco que tenga puesto."""
    cpu = Cpu(g.e["prg_b"])
    cpu.mem[:0x800] = bytes(g.e.ram[i] for i in range(0x800))
    cpu.mem[0x6000:0x8000] = bytes(g.e[0x6000 + i] for i in range(0x2000))
    return cpu
