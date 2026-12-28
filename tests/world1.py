"""Los enemigos del nivel 1."""
from game import *  # noqa: F401,F403

LEVEL = 1


def test_trap(g, states):
    """El cepo tiembla 20 cuadros a 32 px y se cierra: quita 3. De lejos no hace nada, se salta y aguanta 2."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "N", 31)                        # centros a 33 px
    g.run(40)
    check(read("o_state") == 0 and e["hp"] == e["max_hp"], "salta de lejos")

    read = foe(g, "N", 30)                        # a 32
    n = during(g, read, 1)
    check(n == 20, f"avisa {n} cuadros")
    g.run(20)
    check(read("o_state") == 2 and e["hp"] == e["max_hp"], "cerrado, muerde a quien no lo toca")

    stage(g, states, LEVEL)
    read = foe(g, "N", 30)
    g.run(10)
    e["px", 2] = left(read) + 3                   # se le ha metido encima durante el aviso
    g.run(15)
    check(lost(g) == 3, f"quita {lost(g)}")

    stage(g, states, LEVEL)
    read, start = foe(g, "N", 30), e["px", 2]
    g.run(2)
    g.run(30, "RIGHT", "A")
    g.run(30, "RIGHT")
    check(e["px", 2] > start + 45 and e["hp"] == e["max_hp"], "no se puede saltar")

    stage(g, states, LEVEL)
    read = foe(g, "N", 70)
    g.run(1, "RIGHT")
    g.run(20)
    for _ in range(12):
        g.run(20, "DOWN")
        g.run(1, "DOWN", "B")
    check(read("o_type") != kind("N"), "no se rompe de lejos, disparando agachada")
    read = foe(g, "N", 70)
    n = hits_to_kill(g, read, "N", 10)
    check(n == 2, f"aguanta {n} disparos")


def test_crow(g, states):
    """El cuervo grazna 20 cuadros a 64 px, cruza una vez en línea recta hacia donde estaba Aria y se va."""
    e = g.e
    stage(g, states, LEVEL)
    read = foe(g, "O", 63, y=112)                 # centros a 65 px
    g.run(40)
    check(read("o_state") == 0, "grazna de lejos")

    read = foe(g, "O", 55, y=112)
    n = during(g, read, 1)
    check(n == 20, f"avisa {n} cuadros")
    speed = [read(v) for v in ("o_vxl", "o_vxh", "o_vyl", "o_vyh")]
    check(speed[1] >= 128 and speed[3] < 128 and (speed[2] or speed[3]), "no va en diagonal hacia abajo")
    for _ in range(90):
        if read("o_type") != kind("O"):
            break
        check([read(v) for v in ("o_vxl", "o_vxh", "o_vyl", "o_vyh")] == speed, "cambia de rumbo")
        check(read("o_y") < 176, "atraviesa el suelo")
        g.run(1)
    check(read("o_type") != kind("O"), "no se va")
    check(lost(g) == 2, f"a quien se queda quieta le quita {lost(g)}")

    stage(g, states, LEVEL)
    read = foe(g, "O", 55, y=112)
    during(g, read, 1)
    g.run(60, "LEFT")                             # se aparta de donde estaba
    check(e["hp"] == e["max_hp"], "no se esquiva apartándose")

    stage(g, states, LEVEL)
    read = foe(g, "O", 90, y=112)
    n = hits_to_kill(g, read, "O", 10)
    check(n == 1, f"aguanta {n} disparos")
