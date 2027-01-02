"""Lo que enseña y avisa el juego: consejos, Select, marcador, menú, golpe congelado, nombres y textos."""
from game import *  # noqa: F401,F403
from board import arena_screen
from doors import before_door, borrow

HINT_W = 26


def hint(en, centred=False):
    """Un aviso del marcador tal como se lee en pantalla, en el idioma de la ROM."""
    return T(en.center(HINT_W) if centred else en.ljust(HINT_W)).strip()


def screen(g):
    return " ".join(read_screen(g))


def hud(g):
    return " ".join(read_screen(g)[:4])


def playing(g, e, sfx, frames):
    """¿Arranca ese efecto en los próximos cuadros? Devuelve cuántas veces."""
    lo = e.symbols[f"sfx_{sfx}"]
    starts, inside = 0, False
    for _ in range(frames):
        g.run(1)
        at_ = e["sfx_ptr", 2]
        now = lo <= at_ < lo + 24 and e["sfx_on"] == 1
        starts += now and not inside
        inside = now
    return starts


def test_tips(g, states):
    """Cada consejo del nivel 1 sale una vez al llegar a su sitio."""
    e = g.e
    e.load(start_level(g, states, 1))
    g.clear_enemies()
    for x, text in ((48, "START: VOICES AND ITEMS"), (288, "DOWN: DUCK AND SHOOT LOW"),
                    (1072, "HOLD B: CHARGE YOUR SHOT"), (2288, "DOWN AND A: SLIDE")):
        e["px", 2], e["invuln"] = x + 4, 200
        g.run(40)
        g.clear_enemies()
        check(hint(text) in hud(g), f"x={x}: no sale «{hint(text)}»: {hud(g).split()}")
        g.shot(f"consejo_{x}")
        e["hint_t"] = 1
        g.run(8)
        e["px", 2] = x + 8
        g.run(8)
        check(hint(text) not in hud(g), f"x={x}: el consejo se repite")


def test_select_voice(g, states):
    """Select pasa a la siguiente voz sin abrir el menú ni perder cuadros; con una sola no hace nada."""
    e = g.e
    e.load(start_level(g, states, 1))
    e.press("SELECT", 8)
    check((e["state"], e["voice"]) == (PLAY, 0), "con una voz, SELECT hace algo")
    e.load(start_level(g, states, 7))
    g.clear_enemies()
    g.run(8)
    count, lag, colors = e["voice_count"], e["lag_count"], set()
    check(count == 6, f"en el nivel 7 hay {count} voces")
    for want in [*range(1, count), 0]:
        e.press("SELECT", 8)
        check((e["state"], e["voice"], e["suit"]) == (PLAY, want, 0), f"SELECT deja la voz {e['voice']}, no la {want}")
        colors.add(e[e.symbols["pal_buf"] + 18])
    check(len(colors) == count and e["lag_count"] == lag, f"{len(colors)} colores, {e['lag_count'] - lag} cuadros perdidos")
    e["suit"] = 1
    e.press("SELECT", 8)
    check((e["suit"], e["voice"]) == (0, 1), "con traje, SELECT no lo quita")
    check(T("FIRE    ").strip() in hud(g), f"el marcador no dice la voz: {hud(g).split()}")


def test_menu_help(g, states):
    """El menú dice en el marcador qué hace lo señalado, y al cerrarlo se va."""
    e = g.e
    e.load(start_level(g, states, 6))
    g.clear_enemies()
    e.press("START", 14)
    check(hint("NO ELEMENT. HOLD B: BLAST") in hud(g), f"sin ayuda de CRIMSON: {hud(g).split()}")
    check(T("THE PAGE").strip() in screen(g), "las notas no llevan rótulo")
    e.press("DOWN", 8)
    check(hint("FLAME AND DASH. BEATS ICE") in hud(g), f"sin ayuda de FIRE: {hud(g).split()}")
    g.shot("menu_ayuda")
    e.press("UP", 4)
    e.press("UP", 8)
    check(hint("A: REFILL LIFE FROM TANK") in hud(g), f"sin ayuda del bote: {hud(g).split()}")
    e.press("START", 20)
    check(e["state"] == PLAY and hint("A: REFILL LIFE FROM TANK") not in hud(g), "la ayuda se queda puesta")


def test_low_life(g, states):
    """Con un corazón las celdas parpadean y suena un aviso, una sola vez."""
    e = g.e
    e.load(start_level(g, states, 2))
    g.clear_enemies()
    g.run(160)
    full = [read_cells(g)]
    e["hp"], e["hud_dirty"] = 2, 1
    lag = e["lag_count"]
    starts = playing(g, e, "LOW", 150)
    check(e["lag_count"] == lag, "el parpadeo pierde cuadros")
    check(starts == 1, f"el aviso suena {starts} veces")
    seen_ = set()
    for _ in range(8):
        g.run(8)
        seen_.add(read_cells(g))
    check(len(seen_) == 2, f"no parpadea: {len(seen_)} dibujos; {full}")
    e["hp"], e["hud_dirty"] = e["max_hp"], 1
    g.run(40)
    check(e["low_t"] == 0 and read_cells(g) == full[0], "curada, sigue parpadeando")


def read_cells(g):
    img = g.e.image()
    top = (240 - img.height) // 2
    left = (256 - img.width) // 2
    return img.crop((7 * 8 - left, 8 - top, 17 * 8 - left, 16 - top)).tobytes()


def test_hit_stop(g, states):
    """Un golpe cargado y el daño recibido congelan la acción; en el nivel 8, que va al compás, no."""
    for level, stops in ((2, True), (8, False)):
        e = g.e
        e.load(start_level(g, states, level))
        g.clear_enemies()
        g.run(60)
        e["invuln"] = 0
        put_bullet(g, 0, 1, e["px", 2], e["py", 2] + 8)
        hp, froze = e["hp"], 0
        for _ in range(12):
            e.run(1)
            froze = max(froze, e["stop_t"])
        check(e["hp"] < hp and bool(froze) == stops, f"nivel {level}: al recibir daño se congela {froze}")
    e.load(start_level(g, states, 1))
    g.clear_enemies()
    g.run(60)
    read = put_enemy(g, WALKER, e["px", 2] + 40, e["py", 2] + 12, hp=20)
    e["charge"], e["buttons"] = e["charge_full"], 0x40     # como special(), pero sin saltarse lo congelado
    e.run(1, "B")
    froze = 0
    for _ in range(40):
        e["invuln"] = 60
        e.run(1)
        froze = max(froze, e["stop_t"])
    check(read("o_hp") < 20 and froze, f"el cargado no congela: {froze}, vida {read('o_hp')}")


def test_weak_sound(g, states):
    """El golpe al punto débil suena distinto del normal."""
    e = g.e
    e.load(start_level(g, states, 1))
    g.clear_enemies()
    g.run(30)
    use(g, FIRE)
    g.run(40)
    base = e.save()
    lo = e.symbols["sfx_WEAK"]
    for elem in (0, 2):                                  # FIRE contra nada y contra ICE, que es su debilidad
        e.load(base)
        read = put_enemy(g, WALKER, e["px", 2] + 24, e["py", 2] + 12, hp=20, o_elem=elem)
        heard = False
        for i in range(30):
            e["invuln"] = 60
            g.run(1, *(["B"] if i == 0 else []))
            heard |= lo <= e["sfx_ptr", 2] < lo + 16
        check(read("o_hp") < 20 and heard == (elem == 2), f"elemento {elem}: vida {read('o_hp')}, suena el doble: {heard}")


def test_page_hint(g, states):
    """Al coger un fragmento de la última página, se dice qué es."""
    e = g.e
    e.load(start_level(g, states, 2))
    g.clear_enemies()
    g.run(30)
    put_enemy(g, e.symbols["OBJ_PAGE"], e["px", 2], e["py", 2] + 8)
    g.run(20)
    check(e["pages"] and hint("A PAGE OF THE LAST SONG") in hud(g), f"fragmento mudo: {hud(g).split()}")
    g.shot("fragmento")


NAMES = ("THE CRIMSON SENTINEL", "THE BLACK SENTINEL", "THE PALE SENTINEL", "THE JADE SENTINEL", "THE AMBER SENTINEL",
         "THE AZURE SENTINEL", "THE SMITH", "THE METRONOME", "ECHO", "THE MAESTRO", "THE EMPTY CHOIR", "THE LAST MEASURE",
         "THE WEEPING BELL", "THE HEART")
ELEMENTS = "  FIICWITHWA"


def test_boss_names(g, states):
    """Cada jefe se presenta por su nombre al cerrarse la arena, y el marcador dice su elemento con letras."""
    e = g.e
    for level, name in enumerate(NAMES, 1):
        e.load(start_level(g, states, level, checkpoint=3))
        for i in range(64):
            e[e.symbols["spawn_state"] + i] = 3
        travel(g, MAX_CAM + 128)
        travel(g, MAX_CAM + 40)
        for _ in range(200):
            e["invuln"] = 60
            g.run(1)
            if e["boss_state"]:
                break
        e["invuln"] = 60
        g.run(8)
        check(hint(name, True) in hud(g), f"nivel {level}: no dice «{hint(name, True)}»: {hud(g).split()}")
        for _ in range(150):
            e["invuln"] = 60
            g.run(1)
        letters = ("  " + T(ELEMENTS).strip())[2 * e["boss_elem"]:2 * e["boss_elem"] + 2].strip()
        got = read_screen(g)[2][28:30].strip()
        check(got == letters, f"nivel {level}: elemento {e['boss_elem']}, se lee «{got}» y no «{letters}»")
        if level in (2, 9):
            g.shot(f"jefe{level}_elemento")


def grey_row(g, row):
    img = g.e.image()
    left, top, pixels = (256 - img.width) // 2, (240 - img.height) // 2, img.load()
    return "".join(GLYPHS.get(tuple(tuple(min(pixels[col * 8 + x - left, row * 8 + y - top]) > 120 if 0 <= col * 8 + x - left < img.width else False
                                          for x in range(8)) for y in range(8)), " ") for col in range(32)).strip()


def test_portal_name_and_own_voice(g, states):
    """En un portal se presenta el jefe de su nivel; en The Heart, al teñirse, se dice que canta ella."""
    e = g.e
    before_door(g, states)
    borrow(g, 3)
    g.run(8)
    check(hint("THE PALE SENTINEL", True) in hud(g), f"el portal no presenta a su jefe: {hud(g).split()}")
    arena(g, states, 14)
    e["boss_rage"] = 1
    for _ in range(900):              # se tiñe en el siguiente descanso
        e["invuln"] = 60
        g.run(1)
        if e["white"]:
            break
    e["invuln"] = 60
    g.run(8)
    check(e["white"] and hint("YOUR OWN VOICE SINGS") in hud(g), f"no dice que canta su voz: {hud(g).split()}")
    g.shot("voz_propia")


def test_first_sentinel(g, states):
    """El primer Centinela estaba hecho para Aria."""
    arena_screen(g, states, 0, 0, g.e.symbols["SCR_VICTORY"])
    check(T("IT WAS MADE FOR YOU.") in screen(g), f"sin la frase: {screen(g).split()}")


def test_voice_screen(g, states):
    """Cada pantalla de voz dice qué cuenta su cantora y a quién vence."""
    e = g.e
    for voice, (quote, beats) in enumerate((("AGNES: I STILL BURN TO SING.", "ICE"), ("CLARA: THE SILENCE WAS COLD.", "WIND"),
                                            ("VERA: AT LAST I CAN BREATHE.", "THUNDER"), ("IRENE: I HEARD YOU COMING.", "WATER"),
                                            ("MARINA: NO MORE WEEPING.", "FIRE")), 1):
        open_scene(g, states, "voice", voice)
        for _ in range(900):
            g.run(1)
            if e["ty_wait"] == 0xFF:
                break
        g.run(4)
        g.shot(f"voz{voice}")
        text = screen(g) + " " + grey_row(g, 5)          # lo de la cantora sale en gris
        for want in (T(quote), T(f"STRONG AGAINST {beats}")):
            check(want in text, f"voz {voice}: falta «{want}»: {text.split()}")


def test_wave_puts_out_embers(g, states):
    """La ola de WATER apaga las brasas que alcanza; sin ola, la brasa sigue."""
    e = g.e
    for wave in (False, True):
        arena(g, states, 2, voice=WATER)
        e["invuln"] = 200
        if wave:
            special(g)
        x = e["px", 2] + 40
        put_bullet(g, 7, 5, x, FLOOR + 8)                 # 5 = EB_EMBER
        for _ in range(8):
            e["invuln"] = 200
            g.run(1)
        check(bool(e[e.symbols["e_type"] + 7]) != wave, f"con la ola={wave}, la brasa queda en {e[e.symbols['e_type'] + 7]}")


GROUPS = [(test_tips, test_select_voice, test_menu_help), (test_low_life, test_hit_stop, test_weak_sound, test_page_hint),
          (test_boss_names,), (test_portal_name_and_own_voice, test_first_sentinel), (test_voice_screen,), (test_wave_puts_out_embers,)]
