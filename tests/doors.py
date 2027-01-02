"""Las arenas prestadas de la etapa IV (entrar en la de otro nivel, volver ante el portal, morir dentro) y el modo blanco."""
from game import *  # noqa: F401,F403
from cpu import frozen

STAGE = 14
DOOR = 100                        # x de Aria al pie de la torre, donde se la presta: el préstamo no mira dónde está
MARK = 60                         # un objeto que el nivel no tiene: se da por recogido para ver que se conserva
BANK_BOSS = 16


def before_door(g, states, dif=NORMAL, reach=STAGE - 1):
    e = g.e
    e.load(start_level(g, states, STAGE, dif=dif))
    travel(g, DOOR)
    hold(g, 60)
    e["reach"], e[e.symbols["spawn_state"] + MARK] = reach, 3
    check((e["px", 2], e["grounded"]) == (DOOR, 1), "Aria no está de pie ante la puerta")


def borrow(g, level):
    """Lo que hace una puerta: arena_borrow. Deja a Aria en la arena, con el combate empezado."""
    e, cpu = g.e, frozen(g)
    cpu.call("arena_borrow", a=level)
    for name, size in (("loan", 1), ("door_x", 2), ("door_y", 1), ("respawn_flag", 1)):
        for i in range(e.symbols[name], e.symbols[name] + size):
            e[i] = cpu.mem[i]
    for _ in range(120):
        before = e["mus_now"]
        g.run(1)
        if e["boss_state"]:
            break
    check(before == 0xFF, f"arena {level}: antes del jefe suena la canción {before}")
    got = [e[k] for k in ("state", "world", "loan", "prg_b", "boss_state")] + [e["cam_x", 2], e["px", 2]]
    check(got == [PLAY, STAGE - 1, level, BANK_BOSS + level - 1, B_INTRO, MAX_CAM, MAX_CAM + 40], f"arena {level}: {got}")


def fell(g):
    """Vence al jefe de un toque y espera a volver a la etapa."""
    e = g.e
    e["boss_hp"], e["boss_rage"], e["boss_more"] = 1, 1, 0
    for _ in range(900):
        e["invuln"] = 60
        if e["boss_state"] < B_DYING and not e["boss_flash"]:
            hit = e.symbols["boss_hit"]
            put_shot(e, 0, 1, e["boss_x", 2] + e[hit] + e[hit + 2] // 2 - 8, (e["boss_y"] + e[hit + 1] + e[hit + 3] // 2 - 4) & 255)
        g.run(1)
        check(e["state"] == PLAY, f"al caer el jefe sale otra pantalla ({e['state']})")
        if not e["loan"]:
            return
    raise AssertionError(f"el jefe no cae (estado {e['boss_state']})")


def at_door(g, sealed, lives, song):
    e = g.e
    for _ in range(90):
        g.run(1)
        if not e["arena_locked"]:
            break
    g.run(30)
    got = [e[k] for k in ("sealed", "lives", "world", "arena_locked", "boss_state", "mus_now")] + [e["px", 2], e["py"], e[e.symbols["spawn_state"] + MARK]]
    check(got == [sealed, lives, STAGE - 1, 0, 0, song, DOOR, FLOOR, 3], f"al volver: {got}")
    check(e["hp"] == e["max_hp"] and not e["at_door"], "no vuelve con la vida llena")


def test_doors(g, states, levels=(1, 2, 3, 4)):
    """Se entra en las arenas una tras otra; cada jefe es el suyo y al caer Aria está otra vez ante la puerta."""
    e, sealed = g.e, 0
    before_door(g, states)
    song, lives = g.level_data("level_song", 1)[0], e["lives"]
    for level in levels:
        borrow(g, level)
        check(not g.objects(*range(1, 20)), f"arena {level}: salen objetos de ese nivel")
        for _ in range(600):
            e["invuln"] = 60
            g.run(1)
            if e["boss_state"] > B_INTRO:
                break
        check(e["boss_state"] > B_INTRO and e["mus_now"] != song, f"el jefe {level} no pelea")
        g.shot(f"door_{level}")
        check(not e["lag_count"], f"arena {level}: {e['lag_count']} cuadros perdidos")
        fell(g)
        sealed |= 1 << level - 1
        check(e[e.symbols["sealed"] + 1] == sealed >> 8, f"arena {level}: el segundo byte")
        at_door(g, sealed & 255, lives, song)
    e["invuln"] = 90
    hold(g, 60, "LEFT")
    check(e["px", 2] < DOOR - 40 and not e["lag_count"], "tras volver no se puede seguir")


def test_doors_rest(g, states):
    """Las otras cinco arenas."""
    test_doors(g, states, (5, 6, 7, 8, 9))


def test_door_death(g, states):
    """Morir dentro devuelve a la baliza de la etapa con las puertas selladas; continuar tras GAME OVER, también."""
    e = g.e
    before_door(g, states)
    e["checkpoint"], e["sealed"], e[e.symbols["sealed"] + 1] = 1, 0b101, 1
    start = e.symbols["start_x"]
    beacon = g.level_data("start_x", 8)[1] + 256 * g.level_data("start_x", 8)[5]
    borrow(g, 2)
    g.run(120)
    g.die()
    got = [e[k] for k in ("loan", "sealed", "lives", "world", "checkpoint")] + [e["px", 2], e[e.symbols["spawn_state"] + MARK]]
    check(got == [0, 0b101, 2, STAGE - 1, 1, beacon, 3], f"al morir dentro: {got} ({start:#x})")
    borrow(g, 4)
    e["lives"] = 1
    g.run(120)
    g.die()
    g.run(130)
    check(e["state"] == GAMEOVER, "sin vidas no hay GAME OVER")
    saved = e.save()
    e.press("START", 45)
    wait_play(g)
    got = [e[k] for k in ("loan", "sealed", "world", "checkpoint")] + [e[e.symbols["sealed"] + 1]]
    check(got == [0, 0b101, STAGE - 1, 1, 1], f"al continuar: {got}")
    e.load(saved)
    e.press("SELECT", 90)
    check(e["state"] == MAP, "SELECT no lleva al mapa")
    e.press("A", 45)
    wait_play(g)
    got = [e[k] for k in ("loan", "sealed", "world", "checkpoint")]
    check(got == [0, 0, STAGE - 1, 0] and not e[e.symbols["sealed"] + 1], f"al entrar de nuevo desde el mapa: {got}")


def test_door_menu(g, states):
    """El menú se abre dentro y no saca de la arena; repitiendo la etapa, SELECT vuelve al mapa y la olvida."""
    e = g.e
    before_door(g, states, reach=STAGE)
    borrow(g, 3)
    g.run(150)
    e["hp"], e["invuln"] = 10, 0
    e.press("START", 16)
    check(e["state"] == MENU, "no se abre el menú")
    e.press("DOWN", 6)
    e.press("START", 24)
    check((e["state"], e["loan"], e["voice"], e["world"]) == (PLAY, 3, FIRE, STAGE - 1), "el menú cambia algo más que la voz")
    e.press("START", 16)
    e.press("SELECT", 4)
    e.press("SELECT", 90)
    check(e["state"] == MAP, f"SELECT no lleva al mapa (estado {e['state']})")
    e.press("LEFT", 40)
    e.press("A", 45)
    wait_play(g)
    check((e["loan"], e["boss_state"]) == (0, 0) and e["cam_x", 2] < 256, "la etapa empieza con la arena prestada")


def test_last_boss(g, states):
    """El jefe de la última etapa abre el final (mientras no lo haya, la victoria)."""
    e = g.e
    arena(g, states, 14)
    e["boss_state"], e["boss_timer"] = B_DYING, 2
    for _ in range(400):
        g.run(1)
        if e["state"] != PLAY:
            break
    check(e["state"] in (VICTORY, STORY), f"al caer el último jefe: estado {e['state']}")


def test_white(g, states):
    """Con white todo pega doble, la barra no baja y Aria se vuelve blanca, hasta que el nivel empieza otra vez."""
    e = g.e

    def hurt(voice, white, charged):
        arena(g, states, 1, voice)
        e["white"], e["boss_hp"], e["boss_flash"], e["boss_elem"] = white, 60, 0, 0
        g.run(2)
        put_shot(e, 3 if charged else 0, e.symbols["SHOT_CHARGE"] if charged else 1, e["boss_x", 2] - 10, e["boss_y"] + 20)
        for _ in range(40):
            e["invuln"] = 60
            g.run(1)
            if e["boss_hp"] < 60:
                break
        return 60 - e["boss_hp"]
    for voice in range(6):
        plain, double = hurt(voice, 0, False), hurt(voice, 1, False)
        check(plain and double == plain * 2, f"{VOICES[voice]}: quita {plain} y, en blanco, {double}")
    arena(g, states, 1, ICE)
    e["white"] = 1
    e.press("START", 16)
    e.press("DOWN", 6)
    e.press("START", 24)
    check(e["pal_buf"] is not None and e[e.symbols["pal_buf"] + 18] == 0x30, "Aria no se vuelve blanca")
    for _ in range(3):
        special(g, 60)
        e["invuln"], e["hp"] = 60, e["max_hp"]
        check(e["energy"] == 16, f"la barra baja a {e['energy']}")
    g.die()
    check(not e["white"] and e[e.symbols["pal_buf"] + 18] != 0x30, "al morir sigue blanca")


GROUPS = [(test_doors,), (test_doors_rest,), (test_door_death, test_door_menu), (test_last_boss, test_white)]
