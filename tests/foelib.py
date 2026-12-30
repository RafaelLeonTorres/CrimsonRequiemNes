"""Las ayudas de src/foelib.asm, llamadas una a una en el 6502 simulado."""
import math

from game import *  # noqa: F401,F403
from cpu import Cpu, frozen

SLOT, FOE = 3, WALKER            # caja del andante: 2, 3, 12 x 13


def scene(px=600, py=148, x=700, y=160, direction=1, holes=(), walls=(), kind=FOE):
    """Suelo en la fila 11 del nivel (y = 176), con huecos y paredes en esas columnas, y un enemigo en el hueco 3."""
    cpu = Cpu(BANK_ROOM)
    mem, sym = cpu.mem, cpu.sym
    mem[sym["mt_coll"] + 1] = 1
    for col in range(192):
        for row in range(13):
            solid = row >= 11 and col not in holes or row >= 8 and col in walls
            mem[0x6000 + col * 16 + row] = int(solid)
    for name, value in (("px", px), ("py", py), ("o_x", None)):
        if value is not None:
            mem[sym[name]], mem[sym[name] + 1] = value & 255, value >> 8
    for name, value in (("o_type", kind), ("o_x", x & 255), ("o_xh", x >> 8), ("o_y", y), ("o_dir", direction), ("o_spawn", 5)):
        mem[sym[name] + SLOT] = value
    cpu["obj_i"], cpu["hp"], cpu["max_hp"], cpu["dead_timer"] = SLOT, 16, 16, 0
    return cpu


def get(cpu, name, high=None):
    value = cpu.mem[cpu.sym[name] + SLOT]
    return value | cpu.mem[cpu.sym[high] + SLOT] << 8 if high else value


def put(cpu, **values):
    for name, value in values.items():
        cpu.mem[cpu.sym[name] + SLOT] = value & 255


def call(cpu, name, **regs):
    cost = cpu.call(name, x=SLOT, **regs)
    check(cpu.x == SLOT, f"{name} no conserva X")
    return cost


def signed(cpu, at):
    value = cpu.mem[at] | cpu.mem[at + 1] << 8
    return value - 0x10000 if value & 0x8000 else value


def test_near(g, states):
    for d in (-600, -255, -200, -31, -1, 0, 1, 31, 200, 255, 600):
        cpu = scene(px=1000, x=1000 - 3 - d)      # centros a d píxeles
        call(cpu, "foe_face")
        check(abs(cpu.a - min(abs(d), 255)) <= 1 and cpu.y == (d < 0) and get(cpu, "o_dir") == (d < 0),
              f"a {d} px: distancia {cpu.a}, lado {cpu.y}")


def test_fall(g, states):
    """Cae, se queda justo encima del suelo y, si no lo hay, desaparece y su sitio queda libre."""
    cpu = scene(y=60)
    for n in range(90):
        for name in ("foe_gravity", "foe_move", "foe_floor"):
            call(cpu, name)
        if cpu.c:
            break
        check(get(cpu, "o_vyh") <= 4, "cae a más de 4 px por cuadro")
    check(cpu.c and get(cpu, "o_y") == 176 - 16 and get(cpu, "o_vyh") == 0, f"aterriza en y={get(cpu, 'o_y')} tras {n} cuadros")
    cpu = scene(y=60, holes=(43, 44))
    for n in range(120):
        for name in ("foe_gravity", "foe_move"):
            call(cpu, name)
        if not get(cpu, "o_type"):
            break
    check(not get(cpu, "o_type") and cpu.mem[cpu.sym["spawn_state"] + 5] == 2, "no desaparece al caer al vacío")


def test_walk(g, states):
    """Da la vuelta ante una pared y ante un hueco, sin meterse en ninguno de los dos."""
    for kwargs, low, high in (({"walls": (40, 47)}, 41 * 16, 47 * 16), ({"holes": (40, 47)}, 41 * 16, 47 * 16)):
        cpu, seen, turns, worst = scene(**kwargs), [], 0, 0
        for _ in range(400):
            worst = max(worst, call(cpu, "foe_walk", a=0x80, y=0))
            turns += cpu.c
            seen.append(get(cpu, "o_x", "o_xh"))
        check(low <= min(seen) + 2 <= low + 2 and high - 2 <= max(seen) + 14 <= high, f"{kwargs}: anda de {min(seen)} a {max(seen)}")
        check(turns >= 2, f"{kwargs}: {turns} vueltas")
    return f"{worst} ciclos"


def test_aim(g, states):
    """A cualquier sitio: con menos de 16 grados de error y a la velocidad pedida."""
    worst = 0
    for angle in range(0, 360, 5):
        for far in (24, 90, 200):
            for halves in (2, 3, 5, 8):
                cpu = scene(px=1000, py=100)
                dx, dy = far * math.cos(math.radians(angle)), far * math.sin(math.radians(angle))
                x, y = round(1005 - dx), round(114 - dy)
                if not 0 <= y < 250:
                    continue
                cpu["cx"], cpu.mem[cpu.sym["cx"] + 1], cpu["cy"] = x, x >> 8, y
                call(cpu, "foe_aim", a=halves)
                vx, vy = signed(cpu, cpu.sym["tmp"]), signed(cpu, cpu.sym["tmp"] + 2)
                off = abs((math.degrees(math.atan2(vy, vx)) - math.degrees(math.atan2(114 - y, 1005 - x)) + 180) % 360 - 180)
                worst = max(worst, off)
                check(off < 16, f"hacia {angle} grados a {far} px se desvía {off:.0f}")
                check(abs(math.hypot(vx, vy) - halves * 128) <= halves * 4, f"velocidad {math.hypot(vx, vy):.0f}, no {halves * 128}")
    return f"{worst:.0f} grados como mucho"


def test_shoot(g, states):
    """La boca y la velocidad se reflejan según hacia dónde mire."""
    for direction, x, v in ((0, 712, 0x180), (1, 696, -0x180)):
        cpu = scene(direction=direction)
        tmp = cpu.sym["tmp"]
        cpu.mem[tmp] = 5
        call(cpu, "foe_muzzle", a=12, y=256 - 4)
        check(cpu["cx"] | cpu.mem[cpu.sym["cx"] + 1] << 8 == x and cpu["cy"] == 165, f"boca en {cpu['cx']}, {cpu['cy']}")
        cpu.mem[tmp:tmp + 4] = bytes((0x80, 1, 0, 0))
        call(cpu, "foe_shoot", a=1)
        check(cpu.c and cpu.y == 0 and cpu["e_type"] == 1, "no sale la bala")
        check((cpu["e_vxl"] | cpu["e_vxh"] << 8) == v & 0xFFFF, "la bala va hacia el otro lado")


def test_strike(g, states):
    """Una caja de 48 px delante del enemigo, a la altura del pecho: solo toca a quien está dentro."""
    def hit(px, direction, duck=0):
        cpu = scene(px=px, direction=direction)
        cpu["duck"] = duck
        tmp = cpu.sym["tmp"]
        cpu.mem[tmp:tmp + 4] = bytes((256 - 48, 256 - 8, 48, 8))
        call(cpu, "foe_strike", a=2, y=16)
        check((cpu["hp"] < 16) == bool(cpu.c), "C no dice si la ha tocado")
        return bool(cpu.c)
    check(hit(700 - 40, 1) and hit(700 + 16 + 30, 0), "no toca a quien está delante")
    check(not hit(700 - 60, 1) and not hit(700 + 16 + 50, 0), "llega demasiado lejos")
    check(not hit(700 - 40, 0) and not hit(700 + 16 + 30, 1), "toca por la espalda")
    check(not hit(700 - 40, 1, duck=1), "agachada no se libra")


def test_spawn(g, states):
    cpu = scene()
    cpu["cx"], cpu.mem[cpu.sym["cx"] + 1], cpu["cy"] = 300 & 255, 300 >> 8, 96
    call(cpu, "foe_spawn", a=GUARD)
    new = {n: cpu.mem[cpu.sym[n] + cpu.y] for n in ("o_type", "o_x", "o_xh", "o_y", "o_hp", "o_dir", "o_spawn")}
    check(cpu.c and new == dict(o_type=GUARD, o_x=44, o_xh=1, o_y=96, o_hp=3, o_dir=1, o_spawn=0xFE), f"nace mal: {new}")


def test_cost(g, states):
    """El simulador cuenta lo mismo que la consola: un cuadro de partida cabe en 29.780 ciclos y no pierde ninguno."""
    start_level(g, states, 1)
    cost = frozen(g).call("play_update")
    check(4000 < cost < 15000, f"un cuadro tranquilo cuesta {cost} ciclos")
    return f"{cost} ciclos el cuadro"
