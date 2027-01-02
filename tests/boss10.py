"""El Maestro (pentagrama, esquirla, bajada al teclado) y The Requiem Engine (cinco tubos), con el cambio de fase y la victoria."""
from bosses import *  # noqa: F401,F403

IDLE, GLOW, NOTES, POINT, SHARD, FADE, APPEAR, DOWN, FADE_UP, APPEAR_UP, SOUND = range(2, 13)
NOTE, BAT, FLAME, ICICLE, FEATHER, BOLT, BUBBLE = range(7)        # las balas, desde EB_OWN
EB_OWN = 3
LINES = [72, 96, 120, 144, 160]
STAVES = [(3, 0, 1), (0, 1, 4), (3, 0, 2), (4, 0, 2), (3, 1, 2), (4, 1, 2)]
TUBES = [16, 64, 112, 160, 208]
HOME, BALCONY = 112, 16
# la caja de cada bala: dx, dy, ancho, alto
BOXES = {NOTE: (2, 2, 12, 12), BAT: (2, 4, 4, 8), FLAME: (2, 6, 12, 10), ICICLE: (2, 2, 4, 14), FEATHER: (2, 4, 12, 8),
         BOLT: (2, 0, 12, 176), BUBBLE: (2, 2, 12, 12)}


def var(e, name, i=0, value=None):
    at = e.symbols["boss10." + name] + i
    if value is not None:
        e[at] = value
    return e[at]


def bul(e, kind=None):
    """Las balas en vuelo: (tipo, x en la arena, y, hueco)."""
    s, out = e.symbols, []
    for i in range(EBULLETS):
        t = e[s["e_type"] + i]
        if t and (kind is None or t - EB_OWN == kind):
            out.append((t - EB_OWN, e[s["e_x"] + i] + 256 * e[s["e_xh"] + i] - CAM, e[s["e_y"] + i], i))
    return out


def stand(e, x, y=148):
    e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = CAM + x, y, 0, 0


def safe(e):
    e["invuln"] = 60


def whole(e):
    e["hp"], e["invuln"] = e["max_hp"], 0


def until(g, cond, limit=900, keep=None):
    """Avanza, sin que nada toque a Aria, hasta que se cumple; devuelve los cuadros."""
    for n in range(limit):
        if cond():
            return n
        safe(g.e)
        if keep is not None:
            stand(g.e, keep)
        g.run(1)
    raise AssertionError(f"no llega a pasar: estado {g.e['boss_state']}")


def maestro(g, states, state, timer, aria=40, dif=NORMAL, voice=CRIMSON):
    """El Maestro en ese estado, con ese tiempo."""
    arena(g, states, 10, voice, dif)
    e = g.e
    stand(e, aria)
    g.run(1)
    e["boss_state"], e["boss_timer"] = state, timer
    whole(e)
    return e


def staff(g, states, n, aria=40, dif=NORMAL):
    """El dibujo n del pentagrama, con las líneas recién encendidas."""
    e = maestro(g, states, IDLE, 1, aria, dif)
    var(e, "pat_n", value=n)
    e["boss_attack"] = 0
    g.run(1)
    check(e["boss_state"] == GLOW and e["boss_timer"] == 30, f"estado {e['boss_state']}")
    return e


def organ(g, states, dif=NORMAL, voice=CRIMSON):
    """El órgano recién empezado, en el primer silencio: se le ha quitado al Maestro su último punto."""
    key = ("organ", dif)
    if key not in states:
        arena(g, states, 10, dif=dif)
        e = g.e
        stand(e, 40)
        e["boss_hp"] = 1
        put_shot(e, 0, 1, CAM + HOME + 6, 40)
        g.run(3)
        check(e["boss_state"] == B_RAGE, f"el Maestro no cae: estado {e['boss_state']}")
        until(g, lambda: e["boss_state"] == IDLE, keep=40)
        for i in range(MAX_OBJ):                  # la cápsula estorbaría en las demás pruebas
            e[e.symbols["o_type"] + i] = 0
        e["invuln"] = 0
        g.run(2)
        states[key] = e.save()
    g.e.load(states[key])
    use(g, voice)
    whole(g.e)
    return g.e


def sound(g, states, k, aria=100, dif=NORMAL, voice=CRIMSON):
    """El tubo k recién elegido: todavía no ha hecho nada."""
    e = organ(g, states, dif, voice)
    stand(e, aria)
    for i in range(5):
        var(e, "tube_hp", i, (6 if dif == EASY else 8) if i == k else 0)
    e["boss_timer"] = 1
    g.run(1)
    for i in range(5):
        var(e, "tube_hp", i, 6 if dif == EASY else 8)
    check(e["boss_state"] == SOUND and var(e, "tube") == k, f"suena el {var(e, 'tube')}, estado {e['boss_state']}")
    whole(e)
    return e


def margin(g, frames, press, starts, enough=8):
    """En cuántos cuadros seguidos se puede empezar la esquiva press(k - at) y salir ilesa. Desde la partida de ahora."""
    e, best, run = g.e, 0, 0
    now = e.save()
    for at in starts:
        e.load(now)
        clean = True
        for k in range(frames):
            e.run(1, *(press(k - at) if k >= at else ()))
            if e["hp"] < e["max_hp"]:
                clean = False
                break
        run = run + 1 if clean else 0
        best = max(best, run)
        if best >= enough:
            break
    e.load(now)
    return best


def jump(k):
    return ("A",) if k < 30 else ()


def test_intro(g, states):
    for dif, life in ((NORMAL, 48), (EASY, 36), (HARD, 48)):
        arena(g, states, 10, dif=dif)
        e = g.e
        check((e["boss_hp"], e["boss_elem"], e["boss_rage"], e["boss_more"], e["boss_part"]) == (life, 0, 0, 1, 0),
              f"dif {dif}: vida {e['boss_hp']}, elemento {e['boss_elem']}, {e['boss_rage']}, {e['boss_more']}, {e['boss_part']}")
        check(x_of(e) == HOME and e["boss_y", 2] == BALCONY, f"no está en el balcón: {x_of(e)}, {e['boss_y', 2]}")
    g.run(2)
    pal = e.symbols["pal_buf"]
    got = [e[pal + i] for i in (0, 25, 26, 27, 29, 30, 31)]
    check(got == [0x0F, 0x05, 0x15, 0x37, 0x16, 0x27, 0x30], f"paleta {got}")
    check(boxes(e) == [4, 4, 24, 44, 8, 10, 16, 36] and e["boss_touch"] == 4, f"cajas {boxes(e)}, toque {e['boss_touch']}")
    photo(g, "boss10_maestro", 2)
    # la entrada: primero un destello, luego él, y no se le puede dar
    e = maestro(g, states, B_INTRO, 90)
    var(e, "phase2", value=0)
    glints = 0
    for _ in range(10):
        g.run(1)
        glints += drawn(g, "boss10.ms_glint0")
        check(not drawn(g, "boss10.ms_boss_idle") and not drawn(g, "boss10.ms_boss_beat"), "entra ya visible")
    check(3 <= glints <= 7, f"entra sin destello: {glints}")
    n = until(g, lambda: e["boss_state"] != B_INTRO)
    check(n == 80 and e["boss_state"] == IDLE and e["boss_timer"] == 48, f"la entrada dura {n}, reposo {e['boss_timer']}")


def test_order(g, states):
    """Pentagrama, batuta, baja; batuta, pentagrama, baja. Con sus tiempos, y abajo a más de 64 px de Aria."""
    for aria, low in ((40, 184), (200, 40)):
        arena(g, states, 10)
        e = g.e
        e["boss_state"], e["boss_timer"], e["boss_attack"] = IDLE, 1, 0
        seen, lengths, spots, last, n = [], {}, [], IDLE, 0
        for _ in range(2500):
            safe(e)
            stand(e, aria)
            g.run(1)
            now = e["boss_state"]
            if now != last:
                seen.append(now)
                lengths.setdefault(last, set()).add(n)
                if now in (APPEAR, APPEAR_UP):
                    spots.append((x_of(e), e["boss_y", 2]))
                    if now == APPEAR:
                        check(abs(x_of(e) + 16 - (aria + 5)) > 64, f"aparece a {abs(x_of(e) + 11 - aria)} de Aria")
                last, n = now, 0
            n += 1
            if len(seen) > 20:
                break
        down = [FADE, APPEAR, DOWN, FADE_UP, APPEAR_UP, IDLE]
        want = [GLOW, NOTES, IDLE, POINT, SHARD] + down + [POINT, SHARD, IDLE, GLOW, NOTES] + down
        check(seen[:len(want)] == want[:len(seen)] and len(seen) > 20, f"Aria en {aria}: {seen}")
        for state, long in ((GLOW, 30), (POINT, 30), (FADE, 16), (APPEAR, 24), (DOWN, 90), (FADE_UP, 16), (APPEAR_UP, 24)):
            check(lengths[state] == {long}, f"el estado {state} dura {lengths[state]}")
        check(lengths[IDLE] >= {64, 24}, f"reposos de {lengths[IDLE]}")
        check(spots[:2] == [(low, 128), (HOME, BALCONY)], f"aparece en {spots}")


def test_looks(g, states):
    """Dirige al compás; señala; se funde parpadeando y aparece con un destello; abajo se le ve."""
    e = maestro(g, states, IDLE, 250)
    seen = []
    for _ in range(100):
        safe(e)
        e["boss_timer"] = 200
        g.run(1)
        pose = [n for n in ("idle", "beat") if drawn(g, "boss10.ms_boss_" + n)]
        check(len(pose) == 1 or e["shake"], f"posturas {pose}")
        seen.append(pose[0])
    runs = [len(list(r)) for _, r in __import__("itertools").groupby(seen)]
    check(set(seen) == {"idle", "beat"} and set(runs[1:-1]) == {4 * e["mus_tempo"]}, f"no va a tiempo: {runs}")
    for state, name in ((FADE, "fade"), (FADE_UP, "fade_up"), (APPEAR, "appear"), (APPEAR_UP, "appear_up")):
        e = maestro(g, states, state, 24)
        shown = glints = 0
        for _ in range(16):
            safe(e)
            e["boss_timer"] = 20
            g.run(1)
            shown += drawn(g, "boss10.ms_boss_idle") or drawn(g, "boss10.ms_boss_beat")
            glints += drawn(g, "boss10.ms_glint0")
        if state in (FADE, FADE_UP):
            check(4 <= shown <= 12 and not glints, f"{name}: se ve {shown} de 16")
        else:
            check(not shown and 4 <= glints <= 12, f"{name}: se ve {shown}, destellos {glints}")
    e = maestro(g, states, POINT, 25)
    g.run(3)
    check(drawn(g, "boss10.ms_boss_point"), "no señala")
    photo(g, "boss10_senala", 3)


def test_boxes(g, states):
    """En el balcón y abajo se le da; fundido no, ni con el rayo de THUNDER. Desde el balcón también."""
    for state, y, hit in ((IDLE, 40, 1), (DOWN, 140, 1), (FADE, 40, 0), (APPEAR, 140, 0), (FADE_UP, 140, 0), (APPEAR_UP, 40, 0),
                          (POINT, 40, 1), (GLOW, 40, 1)):
        e = maestro(g, states, state, 200)
        e["boss_y", 2] = 128 if y > 100 else BALCONY
        g.run(2)
        check((e["boss_touch"] == 4) == bool(hit), f"estado {state}: toque {e['boss_touch']}")
        hp = e["boss_hp"]
        put_shot(e, 0, 1, CAM + x_of(e), y)
        safe(e)
        g.run(3)
        check((e["boss_hp"] < hp) == hit, f"estado {state}: vida {hp} -> {e['boss_hp']}")
    for state, hit in ((APPEAR, 0), (IDLE, 1)):
        e = maestro(g, states, state, 200, voice=THUNDER)
        g.run(2)
        hp = e["boss_hp"]
        safe(e)
        special(g, 30)
        check((e["boss_hp"] < hp) == hit, f"THUNDER en el estado {state}: {hp} -> {e['boss_hp']}")
    e = maestro(g, states, IDLE, 250)
    stand(e, 100, 36)                                 # en el balcón, a su izquierda, mirando hacia él
    safe(e)
    g.run(10)
    check(e["py", 2] == 36, f"no se sostiene en el balcón: {e['py', 2]}")
    hp = e["boss_hp"]
    tap(g, 40)
    check(e["boss_hp"] < hp, "desde el balcón no se le da")


def test_contact(g, states):
    for state, y, hurt in ((DOWN, 128, 4), (IDLE, BALCONY, 4), (APPEAR, 128, 0)):
        e = maestro(g, states, state, 200)
        e["boss_y", 2], e["boss_x", 2] = y, CAM + 100
        g.run(2)
        stand(e, 111, 148 if y == 128 else 36)
        whole(e)
        g.run(2)
        check(lost(g) == hurt, f"estado {state}: quita {lost(g)}")


def test_staves(g, states):
    """Los seis dibujos: líneas, orden, lado, velocidad, separación y destellos."""
    for n, lines in enumerate(STAVES):
        for aria, start, vx in ((40, 240, -2), (200, 0, 2)):
            e = staff(g, states, n, aria)
            glow, born, t = 0, [], 0
            while e["boss_state"] == GLOW:
                safe(e)
                check(not bul(e), "notas antes de tiempo")
                g.run(1)
                glow += 1
                if glow == 4:
                    ys = sorted({e.ram[i] - 31 for i in range(0x200, 0x300, 4)
                                 if e.ram[i + 1] == g.rom("boss10.ms_glint0", 4)[3] and e.ram[i] < 239})
                    check(all(any(abs(y - LINES[k]) <= e["shake"] + 1 for y in ys) for k in lines) and len(ys) == 3,
                          f"dibujo {n}: brillan {ys}")
                    photo(g, f"boss10_dibujo{n}", 0)
            check(glow == 30, f"brillan {glow}")
            seen, x0 = set(), {}
            while e["boss_state"] == NOTES:
                for _, x, y, i in bul(e, NOTE):
                    if i not in seen:
                        seen.add(i)
                        born.append((t, x, y))
                        x0[i] = (t, x)
                    else:
                        check(x - x0[i][1] == vx * (t - x0[i][0]), f"la nota va a {(x - x0[i][1]) / (t - x0[i][0])}")
                safe(e)
                stand(e, aria)
                g.run(1)
                t += 1
                if n == 3 and t == 70 and aria == 40:
                    photo(g, "boss10_notas", 0)
            check(born == [(24 * k, start + vx, LINES[line]) for k, line in enumerate(lines)], f"dibujo {n}: {born}")
    e = maestro(g, states, IDLE, 1)
    var(e, "pat_n", value=0)
    got = []
    for _ in range(8):
        e["boss_state"], e["boss_timer"], e["boss_attack"] = IDLE, 1, 0
        g.run(1)
        got.append(var(e, "pat") // 3)
    check(got == [0, 1, 2, 3, 4, 5, 0, 1], f"los dibujos salen {got}")


def staff_dodge(g, states, n):
    """Cada dibujo se pasa agachada o saltando, con margen; quieta y de pie, quita 3."""
    low = next(k for k in STAVES[n] if k >= 3)
    notes = []
    for aria in (24, 90, 150, 215):
        e = staff(g, states, n, aria)
        check(damage(g, 200) == 4, f"dibujo {n}, quieta en {aria}: pierde {e['max_hp'] - e['hp']}")
        e = staff(g, states, n, aria)
        if low == 3:
            check(damage(g, 200, lambda k: ("DOWN",)) == 0, f"dibujo {n}, agachada en {aria}: le dan")
        else:
            due = 30 + 24 * STAVES[n].index(low) + abs((240 if aria + 5 < 128 else 0) - aria) // 2      # cuando le llega
            best = margin(g, 200, jump, range(max(0, due - 45), due + 15))
            check(best >= 8, f"dibujo {n}, saltando en {aria}: {best} cuadros de margen")
            notes.append(best)
    return f"margen {notes}" if notes else "agachada"


def test_staff_0(g, states):
    return staff_dodge(g, states, 0)


def test_staff_1(g, states):
    return staff_dodge(g, states, 1)


def test_staff_2(g, states):
    return staff_dodge(g, states, 2)


def test_staff_3(g, states):
    return staff_dodge(g, states, 3)


def test_staff_4(g, states):
    return staff_dodge(g, states, 4)


def test_staff_5(g, states):
    return staff_dodge(g, states, 5)


def velocity(e, i):
    s = e.symbols
    return [((e[s[lo] + i] + 256 * e[s[hi] + i] + 0x8000) % 0x10000 - 0x8000) / 256
            for lo, hi in (("e_vxl", "e_vxh"), ("e_vyl", "e_vyh"))]


def test_shard(g, states):
    """30 cuadros señalando y una esquirla recta, a 3 px por cuadro, adonde está al lanzarla. Desde el balcón y desde abajo."""
    for aria, boss, y, side in ((10, HOME, BALCONY, 1), (220, HOME, BALCONY, 0), (116, HOME, BALCONY, 0), (60, 184, BALCONY, 1),
                                (100, 16, 128, 0), (220, 20, BALCONY, 0), (80, HOME, 120, 1)):
        e = maestro(g, states, POINT, 30, aria)
        e["boss_x", 2], e["boss_y", 2] = CAM + boss, y
        n = 0
        while e["boss_state"] == POINT:
            safe(e)
            stand(e, aria)
            check(not bul(e), "lanza antes de tiempo")
            g.run(1)
            n += 1
        ((_, x, sy, i),) = bul(e, BAT)
        vx, vy = velocity(e, i)
        hand = boss + (0 if x_of(e) + 16 > aria + 5 else 24)
        to = (aria + 1 - hand, 154 - (y + 16))
        speed, dist = (vx * vx + vy * vy) ** .5, (to[0] ** 2 + to[1] ** 2) ** .5
        cos = (vx * to[0] + vy * to[1]) / speed / dist
        check(n == 30 and 2.6 <= speed <= 3.4 and cos > .999, f"desde ({boss}, {y}) a {aria}: avisa {n}, a {speed:.2f}, coseno {cos:.4f}")
        check(abs(x - hand) <= 4 and abs(sy - (y + 16)) <= 4, f"sale de ({x}, {sy}), la mano en ({hand}, {y + 16})")
    for aria in (20, 116, 220):
        e = maestro(g, states, POINT, 30, aria)
        check(damage(g, 110) == 4, f"quieta en {aria}: pierde {e['max_hp'] - e['hp']}")
        e = maestro(g, states, POINT, 30, aria)
        way = ("LEFT",) if aria > 116 else ("RIGHT",)
        best = margin(g, 110, lambda k: way, range(0, 80))
        check(best >= 8, f"andando desde {aria}: margen {best}")
    e = maestro(g, states, POINT, 30, 40)
    g.run(3)
    check(drawn(g, "boss10.ms_glint0"), "no señala a quién")
    g.run(40)
    check(drawn(g, "boss10.ms_spike0"), "no se ve la esquirla")
    photo(g, "boss10_esquirla", 0)


def test_bullet_boxes(g, states):
    """Cada bala, un píxel dentro y uno fuera de su caja, y lo que quita."""
    s = g.e.symbols
    for kind, (dx, dy, w, h) in BOXES.items():
        e = maestro(g, states, IDLE, 250)
        safe(e)
        g.run(2)
        now = e.save()
        x0, y0 = 60, 96 if kind != BOLT else 0
        side = 148 + 14 - dy - h // 2
        cases = [(x0 - dx - w + 1, side, 1), (x0 - dx - w, side, 0), (x0 - dx + 9, side, 1), (x0 - dx + 10, side, 0)]
        if kind != BOLT:
            cases += [(x0, 148 - dy - h + 1, 1), (x0, 148 - dy - h, 0), (x0, 176 - dy - 1, 1), (x0, 176 - dy, 0)][:2 if kind == BAT else 4]      # la esquirla muere en el suelo
        for x, y, want in cases:
            e.load(now)
            stand(e, x0)
            put_bullet(g, 0, EB_OWN + kind, CAM + x, y)
            whole(e)
            g.run(1)
            check(lost(g) == (4 if want else 0), f"bala {kind} en ({x}, {y}): quita {lost(g)}")


def test_change(g, states):
    """Al caer el Maestro: 60 cuadros de cambio, cápsula, barra que se llena, sentado, música más deprisa."""
    for dif, hp in ((NORMAL, 8), (EASY, 6), (HARD, 8)):
        arena(g, states, 10, dif=dif)
        e = g.e
        stand(e, 40)
        tempo = e["mus_tempo"]
        e["boss_hp"] = 1
        put_shot(e, 0, 1, CAM + HOME + 6, 40)
        g.run(3)
        check(e["boss_state"] == B_RAGE and e["boss_part"] == 1 and e["boss_hp"] == 0, f"estado {e['boss_state']}, parte {e['boss_part']}")
        n = 2
        capsules = g.objects(HEALTH)
        check(len(capsules) == 1, f"cápsulas: {len(capsules)}")
        i = capsules[0]
        y0 = e[e.symbols["o_y"] + i]
        g.run(20)
        check(e[e.symbols["o_y"] + i] > y0 and e[e.symbols["o_x"] + i] == 48, f"la cápsula no cae: {e[e.symbols['o_x'] + i]}")
        check(drawn(g, "boss10.ms_boss_seat") and not drawn(g, "boss10.ms_boss_idle"), "no se sienta")
        photo(g, f"boss10_cambio{dif}", 0)
        bars = [e["boss_hp"]]
        while e["boss_state"] == B_RAGE:
            safe(e)
            g.run(1)
            bars.append(e["boss_hp"])
        n += 20 + len(bars) - 1
        check(59 <= n <= 62, f"el cambio dura {n}")
        check(bars == sorted(bars) and bars[-1] == 240 and len(set(bars)) > 8, f"la barra {bars}")
        g.run(2)
        check((e["boss_hp"], e["boss_half"], e["mus_tempo"], e["boss_more"]) == (240, 15, tempo - 1, 0),
              f"vida {e['boss_hp']}, {e['boss_half']}, tempo {e['mus_tempo']}")
        check([var(e, "tube_hp", k) for k in range(5)] == [hp] * 5, "tubos")
        check(e.ram[e.symbols["pal_buf"]] == 0x0F, "el cielo se queda rojo")
    e = maestro(g, states, IDLE, 250, aria=200)
    e["boss_hp"] = 1
    put_shot(e, 0, 1, CAM + HOME + 6, 40)
    g.run(3)
    check(e[e.symbols["o_x"] + g.objects(HEALTH)[0]] == 192, "con Aria a la derecha, la cápsula no cae a su lado")


def test_capsule(g, states):
    """La cápsula se puede coger y cura."""
    arena(g, states, 10)
    e = g.e
    stand(e, 40)
    e["boss_hp"] = 1
    put_shot(e, 0, 1, CAM + HOME + 6, 40)
    g.run(100)
    i = g.objects(HEALTH)[0]
    check(e[e.symbols["o_y"] + i] == 160, f"no llega al suelo: {e[e.symbols['o_y'] + i]}")
    e["hp"] = 4
    stand(e, 48)
    safe(e)
    g.run(10)
    check(e["hp"] > 4, f"no cura: {e['hp']}")
    arena(g, states, 10)                             # y si no se coge, se va
    stand(e, 200)
    e["boss_hp"] = 1
    put_shot(e, 0, 1, CAM + HOME + 6, 40)
    g.run(3)
    for _ in range(330):
        safe(e)
        g.run(1)
    check(not g.objects(HEALTH), "la cápsula se queda")


def test_picks(g, states):
    """Uno cada vez, entre los vivos, sin repetir; 240 cuadros (HARD 180); silencio de 120, y de 80 con dos; su color."""
    colors = [[0x06, 0x16, 0x27], [0x11, 0x21, 0x31], [0x0A, 0x1A, 0x3A], [0x17, 0x28, 0x38], [0x02, 0x12, 0x32]]
    for dif, long in ((NORMAL, 240), (EASY, 240), (HARD, 180)):
        e = organ(g, states, dif)
        check(e["boss_timer"] <= 24, f"primer silencio {e['boss_timer']}")
        order, last = [], None
        for turn in range(14):
            until(g, lambda: e["boss_state"] == SOUND, keep=100)
            k = var(e, "tube")
            check(e["boss_elem"] == k + 1 and x_of(e) == TUBES[k] and e["boss_y", 2] == 128, f"tubo {k}: {e['boss_elem']}, {x_of(e)}")
            g.run(2)
            pal = e.symbols["pal_buf"]
            check([e[pal + i] for i in (29, 30, 31)] == colors[k], f"tubo {k}: paleta")
            check(k != last, f"repite {k}")
            last = k
            order.append(k)
            n = 2 + until(g, lambda: e["boss_state"] != SOUND, keep=100)
            check(n == long and e["boss_state"] == IDLE, f"suena {n}")
            check(e["boss_timer"] == 60, f"silencio de {e['boss_timer']}")
        check(set(order) == set(range(5)), f"solo suenan {set(order)}")
    for alive, gap in ((3, 60), (2, 48), (1, 48)):
        e = organ(g, states)
        for i in range(5):
            var(e, "tube_hp", i, 8 if i < alive else 0)
        order = []
        for turn in range(8):
            until(g, lambda: e["boss_state"] == SOUND, keep=100)
            order.append(var(e, "tube"))
            until(g, lambda: e["boss_state"] == IDLE, keep=100)
            check(e["boss_timer"] == gap, f"con {alive} vivos, silencio de {e['boss_timer']}")
        check(set(order) == set(range(alive)), f"con {alive} vivos suenan {order}")
        check(alive == 1 or all(a != b for a, b in zip(order, order[1:])), f"repite: {order}")


def test_mouth(g, states):
    """Solo se le da al que suena, en la boca, de pie o agachada."""
    for k, left in enumerate(TUBES):
        e = sound(g, states, k)
        safe(e)
        g.run(2)
        check(boxes(e)[:4] == [0, 8, 32, 40] and e["boss_touch"] == 0, f"cajas {boxes(e)}")
        now = e.save()
        for x, y, hit in ((left + 8, 158, 1), (left + 8, 166, 1), (left + 8, 127, 1), (left + 8, 126, 0), (left + 8, 170, 1),
                           (left - 8, 158, 0), (left - 7, 158, 1), (left + 31, 158, 1), (left + 32, 158, 0)):
            if x > 230 and k == 4:                      # ahí está la pared
                continue
            e.load(now)
            hp = e["boss_hp"]
            put_shot(e, 0, 1, CAM + x - 4, y)          # en ese cuadro avanza 4 px
            safe(e)
            g.run(1)
            check((e["boss_hp"] < hp) == hit, f"tubo {k}, disparo en ({x}, {y}): {hp} -> {e['boss_hp']}")
    for held in ((), ("DOWN",)):                        # disparando de verdad
        e = sound(g, states, 1, aria=30)
        safe(e)
        g.run(4, "RIGHT")
        g.run(4, *held)
        g.run(2, "B", *held)
        g.run(30, *held)
        check(var(e, "tube_hp", 1) == 7, f"{held}: vida del tubo {var(e, 'tube_hp', 1)}")


def test_damage(g, states):
    """El débil le quita el doble, su elemento nada; la barra es la suma; entre tubos no se le da."""
    for k in range(5):
        for voice in range(6):
            e = sound(g, states, k, voice=voice)
            safe(e)
            g.run(2)
            put_shot(e, 0, 1, CAM + TUBES[k] + 6, 150)
            g.run(3)
            took = 8 - var(e, "tube_hp", k)
            want = 0 if voice == k + 1 else (2 if voice and BEATS[voice] == k + 1 else 1) * (2 if voice == WATER else 1) // (2 if voice == WATER else 1)
            check(took == want, f"tubo {k}, voz {voice}: quita {took}")
            check(e["boss_hp"] == 6 * (40 - took) and all(var(e, "tube_hp", i) == 8 for i in range(5) if i != k), f"barra {e['boss_hp']}")
    e = sound(g, states, 0, dif=EASY)
    safe(e)
    g.run(2)
    put_shot(e, 0, 1, CAM + TUBES[0] + 6, 150)
    g.run(3)
    check((var(e, "tube_hp", 0), e["boss_hp"]) == (5, 232), f"EASY: {var(e, 'tube_hp', 0)}, {e['boss_hp']}")
    e = organ(g, states, voice=THUNDER)
    e["boss_timer"] = 200
    safe(e)
    g.run(2)
    special(g, 30)
    for x in TUBES:
        put_shot(e, 0, 1, CAM + x + 6, 150)
        g.run(20)
    check(e["boss_hp"] == 240 and e["boss_state"] == IDLE, f"en silencio le quitan: {e['boss_hp']}")


def bursts(g, states, k, kind, aria=100, dif=NORMAL):
    """Los ataques de un turno: [(cuadros de sonar, x, y, hueco)] y cuántos cuadros llevaba."""
    e = sound(g, states, k, aria, dif)
    born, seen = [], set()
    while e["boss_state"] == SOUND:
        safe(e)
        stand(e, aria)
        t = var(e, "since")
        g.run(1)
        now = bul(e, kind)
        for _, x, y, i in now:
            if i not in seen:
                born.append((t, x, y, i))
        seen = {i for _, _, _, i in now}
    return born


def test_flame(g, states):
    born = bursts(g, states, 0, FLAME)
    check([(t, x, y) for t, x, y, _ in born] == [(36, TUBES[0] + 8 + s, 160) for _ in (0,) for s in (2, -2)] +
          [(138, TUBES[0] + 8 + s, 160) for s in (2, -2)], f"llamas {born}")
    check([t for t, *_ in bursts(g, states, 0, FLAME, dif=HARD)] == [36, 36, 108, 108], "en HARD")
    e = sound(g, states, 0, 200)
    until(g, lambda: bul(e, FLAME), keep=200)
    xs, n = {}, 0
    while bul(e, FLAME):
        for _, x, _, i in bul(e, FLAME):
            xs.setdefault(i, []).append(x)
        safe(e)
        stand(e, 200)
        g.run(1)
        n += 1
        if n == 10:
            check(drawn(g, "boss10.ms_lowfire0") or drawn(g, "boss10.ms_lowfire1"), "no se ven")
            photo(g, "boss10_llama", 0)
    ends = sorted(v[-1] - (TUBES[0] + 8) for v in xs.values())
    check(n == 40 and ends[1] == 80 and ends[0] <= -24, f"recorren {ends} en {n}")
    for aria in (60, 100):
        e = sound(g, states, 0, aria)
        check(damage(g, 100) == 4, f"quieta en {aria}")
        e = sound(g, states, 0, aria)
        check(damage(g, 100, lambda k: ("DOWN",)) == 4, "agachada se libra")
        e = sound(g, states, 0, aria)
        best = margin(g, 100, jump, range(10, 90))
        check(best >= 8, f"saltando en {aria}: margen {best}")


def test_icicles(g, states):
    for aria, xs in ((100, (30, 94, 158)), (20, (17, 81, 145)), (220, (81, 145, 209))):
        xs = tuple(sorted({100: (30, 94, 158), 20: (17, 81, 145), 220: (81, 145, 209)}[aria]))
        born = bursts(g, states, 1, ICICLE, aria)
        first = sorted(x for t, x, _, _ in born if t == 36)
        check(first == sorted(x for t, x, _, _ in born if t == 138) and len(born) == 6, f"carámbanos {born}")
        check({y for _, _, y, _ in born} == {20}, f"salen de {born}")
        check(all(b - a == 64 for a, b in zip(first, first[1:])) and 0 <= first[0] and first[-1] <= 224, f"en {aria}: {first}")
        check(any(abs(x + 8 - (aria + 5)) <= 8 for x in first), f"ninguno encima de Aria en {aria}: {first}")
    e = sound(g, states, 1, 100)
    g.run(1)
    for _ in range(20):
        safe(e)
        g.run(1)
    check(drawn(g, "boss10.ms_shadow0") and not bul(e), "sin sombras en el aviso")
    photo(g, "boss10_sombras", 0)
    until(g, lambda: bul(e, ICICLE), keep=100)
    n = 0
    while bul(e, ICICLE):
        safe(e)
        g.run(1)
        n += 1
        if n == 14:
            check(drawn(g, "boss10.ms_icicle0") and drawn(g, "boss10.ms_shadow0"), "no se ven")
            photo(g, "boss10_carambanos", 0)
    check(n == 37, f"caen en {n}")
    g.run(3)
    check(not drawn(g, "boss10.ms_shadow0"), "las sombras se quedan")
    for aria in (20, 100, 220):
        e = sound(g, states, 1, aria)
        check(damage(g, 100) == 4, f"quieta en {aria}: {e['max_hp'] - e['hp']}")
        e = sound(g, states, 1, aria)
        way = ("LEFT",) if aria > 100 else ("RIGHT",)
        best = margin(g, 100, lambda k: way if k < 20 else (), range(0, 80))
        check(best >= 8, f"apartándose en {aria}: margen {best}")


def test_wind(g, states):
    for aria, sign in ((60, -1), (180, 1)):
        born = bursts(g, states, 2, FEATHER, aria)
        check([(t, x, y) for t, x, y, _ in born] == [(36, 120 + 2 * sign, 144), (76, 120 + 2 * sign, 160),
                                                     (138, 120 + 2 * sign, 144), (178, 120 + 2 * sign, 160)], f"en {aria}: {born}")
        e = sound(g, states, 2, aria)
        e["px", 2] = CAM + aria
        safe(e)
        g.run(37)
        x, n, total = e["px", 2], 0, 0
        for k in range(120):
            safe(e)
            g.run(1)
            n += e["px", 2] != x
            total += e["px", 2] - x
            x = e["px", 2]
            if k == 20:
                check(drawn(g, "boss10.ms_feather0"), "no se ven las plumas")
                photo(g, "boss10_rafaga", 0)
        check(total * sign > 40 and n <= 90, f"en {aria}: empuja {total} en {n} cuadros")
    e = sound(g, states, 2, 30)
    safe(e)
    g.run(37)
    stand(e, 100)
    moved = 0
    for _ in range(80):
        safe(e)
        g.run(1)
    check(100 - (e["px", 2] - CAM) >= 90, f"solo empuja {100 - (e['px', 2] - CAM)}")
    e = sound(g, states, 2, 30)
    g.run(1)
    n = 0
    for _ in range(200):
        safe(e)
        before = e["px", 2]
        g.run(1)
        n += e["px", 2] != before
        stand(e, 100)
        if var(e, "since") > 130:
            break
    check(n == 90, f"empuja durante {n}")

    for aria in (30, 200):
        def fly(y, press):
            e = sound(g, states, 2, aria)
            safe(e)
            stand(e, aria)
            until(g, lambda: any(b[2] == y for b in bul(e, FEATHER)), keep=aria)
            for _, x, by, i in bul(e, FEATHER):
                if by != y:
                    e[e.symbols["e_type"] + i] = 0
            var(e, "wind_t", value=0)
            e["boss_state"], e["boss_timer"] = IDLE, 250
            stand(e, aria)
            whole(e)
            return e
        e = fly(144, ())
        check(damage(g, 100) == 4, "la alta no da")
        e = fly(144, ())
        check(damage(g, 100, lambda k: ("DOWN",)) == 0, "la alta da agachada")
        e = fly(160, ())
        check(damage(g, 100, lambda k: ("DOWN",)) == 4, "la baja no da agachada")
        e = fly(160, ())
        best = margin(g, 100, jump, range(0, 90))
        check(best >= 8, f"la baja en {aria}: margen {best}")
    for aria in (40, 100, 170, 220):               # las dos de un turno, con el empujón: agacharse y saltar
        e = sound(g, states, 2, aria)
        now = e.save()
        found = 0
        for at in range(56, 130, 2):
            e.load(now)
            n = damage(g, 137, lambda k: ("DOWN",) if 30 <= k < at - 4 else jump(k - at) if k >= at else ())
            found += not n
        check(found >= 4, f"en {aria}: agachada y saltando se libra con {found} saltos")


def test_bolt(g, states):
    for aria in (30, 100, 220):
        born = bursts(g, states, 3, BOLT, aria)
        check([(t, x, y) for t, x, y, _ in born] == [(36, aria - 3, 0), (138, aria - 3, 0)], f"en {aria}: {born}")
    e = sound(g, states, 3, 100)
    for _ in range(12):
        safe(e)
        g.run(1)
    check(drawn(g, "boss10.ms_glint0") or (g.run(4) or drawn(g, "boss10.ms_glint0")), "no marca la columna")
    xs = [e.ram[i + 3] for i in range(0x200, 0x300, 4) if e.ram[i + 1] == g.rom("boss10.ms_glint0", 4)[3] and e.ram[i] < 239]
    check(xs and all(abs(x - 101) <= 1 for x in xs), f"marca en {xs}")
    photo(g, "boss10_marca", 0)
    until(g, lambda: bul(e, BOLT), keep=100)
    n = 0
    while bul(e, BOLT):
        safe(e)
        g.run(1)
        n += 1
        if n == 4:
            check(drawn(g, "boss10.ms_ray0"), "no se ve el rayo")
            rows = {e.ram[i] - 31 for i in range(0x200, 0x300, 4) if e.ram[i + 1] == g.rom("boss10.ms_ray0", 4)[3] and e.ram[i] < 239}
            check(len(rows) == 6 and max(rows) == 144 and min(rows) == 0, f"el rayo, a {sorted(rows)}")
            photo(g, "boss10_rayo", 0)
    check(n == 12, f"el rayo dura {n}")
    for aria in (40, 160):
        e = sound(g, states, 3, aria)
        check(damage(g, 100) == 4, "quieta no le da")
        e = sound(g, states, 3, aria)
        best = margin(g, 100, lambda k: ("RIGHT",) if k < 24 else (), range(0, 60))
        check(best >= 8, f"apartándose: margen {best}")


def test_bubbles(g, states):
    notes = []
    for aria in (40, 200):
        born = bursts(g, states, 4, BUBBLE, aria)
        check([t for t, *_ in born] == [36, 56, 76, 138, 158, 178], f"burbujas {born}")
    e = sound(g, states, 4, 40)
    until(g, lambda: bul(e, BUBBLE), keep=40)
    ((_, x, y, i),) = bul(e, BUBBLE)
    vx, vy = velocity(e, i)
    check(abs((vx * vx + vy * vy) ** .5 - 1) < .05 and vx < -.9 and abs(x - (TUBES[4] + 8)) <= 1 and abs(y - 140) <= 1,
          f"sale de ({x}, {y}) a ({vx}, {vy})")
    for _ in range(50):
        safe(e)
        g.run(1)
    check(len(bul(e, BUBBLE)) == 3 and drawn(g, "boss10.ms_bubble0"), "no se ven las tres")
    check(drawn(g, "boss10.ms_glowsm0") and not drawn(g, "boss10.ms_glow0"), "la luz ancha tapa las burbujas")
    photo(g, "boss10_burbujas", 0)
    n = len(bul(e, BUBBLE))
    _, x, y, i = bul(e, BUBBLE)[0]
    put_shot(e, 0, 1, CAM + x - 14, y + 4)
    safe(e)
    g.run(3)
    check(len(bul(e, BUBBLE)) == n - 1, "un disparo no la revienta")
    for aria in (40, 120, 170):                      # agachada, saltando o reventándola a tiros
        e = sound(g, states, 4, aria)
        check(damage(g, 230) >= 4, f"quieta en {aria} no le dan")
        e = sound(g, states, 4, aria)
        until(g, lambda: bul(e, BUBBLE), keep=aria)
        e["boss_state"], e["boss_timer"] = IDLE, 250  # solo la primera
        stand(e, aria)
        whole(e)
        e["facing"] = 0
        ways = {"agachada": (lambda k: ("DOWN",), range(0, 60)), "saltando": (jump, range(0, 200, 1)),
                "disparando": (lambda k: ("B",) if k % 12 < 3 else (), range(0, 60))}
        got = [name for name, (press, starts) in ways.items() if margin(g, 230, press, starts) >= 8]
        check(got, f"la burbuja no se esquiva desde {aria}")
        notes.append("/".join(got))
    return f"desde 40, 120 y 170: {', '.join(notes)}"


def test_broken(g, states):
    """Un tubo sin vida se raja, humea y ya no suena; se corta lo que hacía."""
    e = sound(g, states, 1, 100)
    for _ in range(50):
        safe(e)
        g.run(1)
    check(bul(e), "sin ataque")
    var(e, "tube_hp", 1, 1)
    e["boss_hp"] = 6 * 33
    var(e, "shadow", value=6 * 33)
    put_shot(e, 0, 1, CAM + TUBES[1] + 6, 150)
    g.run(3)
    check(e["boss_state"] == IDLE and not bul(e) and e["shake"] and e["boss_hp"] == 192 and e["boss_timer"] > 40,
          f"estado {e['boss_state']}, vida {e['boss_hp']}")
    g.run(30)
    check(drawn(g, "boss10.ms_crack0") and drawn(g, "boss10.ms_smoke0"), "no se raja ni humea")
    ys = set()
    smoke = g.rom("boss10.ms_smoke0", 4)[3]
    for _ in range(130):
        safe(e)
        e["boss_timer"] = 100
        g.run(1)
        ys |= {e.ram[i] for i in range(0x200, 0x300, 4) if e.ram[i + 1] == smoke and e.ram[i] < 239}
    check(len(ys) > 10, "el humo no sube")
    photo(g, "boss10_roto", 0)
    for _ in range(6):
        until(g, lambda: e["boss_state"] == SOUND, keep=100)
        check(var(e, "tube") != 1, "vuelve a sonar")
        until(g, lambda: e["boss_state"] == IDLE, keep=100)
    e = sound(g, states, 2, 100)                     # roto mientras sopla: el viento para
    for _ in range(50):
        safe(e)
        g.run(1)
    var(e, "tube_hp", 2, 1)
    put_shot(e, 0, 1, CAM + TUBES[2] + 6, 150)
    g.run(3)
    x = e["px", 2]
    g.run(10)
    check(e["px", 2] == x and not var(e, "wind_t"), "el viento sigue")


def test_mouth_looks(g, states):
    """La boca encendida del que suena, temblando mientras vibra; con un golpe cambia de color."""
    e = sound(g, states, 2, 30)
    seen = []
    glow = g.rom("boss10.ms_glow0", 4)[3]
    for _ in range(100):
        safe(e)
        t = var(e, "since")
        g.run(1)
        xs = [e.ram[i + 3] for i in range(0x200, 0x300, 4) if e.ram[i + 1] == glow and e.ram[i] < 239]
        check(xs, f"sin luz en {t}")
        seen.append((t, min(xs)))
    moving = {t for (t, x), (_, y) in zip(seen[1:], seen) if x != y}
    check(all(t < 38 or t >= 100 for t in moving) and len({x for t, x in seen if t < 36}) >= 2, f"tiembla en {sorted(moving)}")
    photo(g, "boss10_boca", 0)


def die(g):
    """La mata una bala (el vacío, en EASY, no mata) y espera a que reaparezca o salga GAME OVER."""
    e = g.e
    e["hp"], e["invuln"] = 1, 0
    put_bullet(g, 7, 1, e["px", 2], e["py", 2] + 4)
    g.run(10)
    check(e["dead_timer"], "no muere")
    for _ in range(600):
        g.run(1)
        if e["state"] == GAMEOVER or e["state"] == PLAY and not e["dead_timer"] and e["hp"] == e["max_hp"]:
            return
    raise AssertionError("Aria no reapareció")


def test_dead_states(g, states):
    """Muriendo: se vuelve a la fase en la que estaba; al salir del nivel o continuar, desde la primera."""
    e = maestro(g, states, IDLE, 250)
    e["boss_hp"] = 10
    die(g)
    check(not e["boss_state"] and not e["boss_part"], "sigue la pelea")

    def back():
        travel(g, MAX_CAM + 200)
        travel(g, MAX_CAM + 40)
        until(g, lambda: e["boss_state"] > B_INTRO, keep=40)
    back()
    check((e["boss_hp"], e["boss_rage"], x_of(e)) == (48, 0, HOME), f"primera fase: {e['boss_hp']}, {e['boss_rage']}")
    for dif, hp in ((NORMAL, 8), (EASY, 6)):
        e = sound(g, states, 0, dif=dif)
        var(e, "tube_hp", 0, 1)
        var(e, "tube_hp", 3, 0)
        tempo = e["mus_tempo"]
        die(g)
        check(not e["boss_state"] and e["boss_part"] == 1, f"parte {e['boss_part']}")
        travel(g, MAX_CAM + 200)
        travel(g, MAX_CAM + 40)
        until(g, lambda: e["boss_state"] == B_INTRO, keep=40)
        e["boss_timer"] = 90
        g.run(2)
        photo(g, "boss10_vuelta", 20)
        check(e["mus_tempo"] == tempo and e["boss_rage"] == 1, f"tempo {e['mus_tempo']} (era {tempo})")
        check(drawn(g, "boss10.ms_boss_seat"), "el Maestro no está sentado")
        lit = set()
        glow = g.rom("boss10.ms_glowsm0", 4)[3]
        while e["boss_state"] == B_INTRO:
            safe(e)
            g.run(1)
            lit |= {e.ram[i + 3] // 48 for i in range(0x200, 0x300, 4) if e.ram[i + 1] == glow and e.ram[i] < 239}
        check(len(lit) >= 5, f"los tubos no se encienden: {lit}")
        until(g, lambda: e["boss_state"] == IDLE, keep=40)
        check((e["boss_hp"], e["boss_half"], e["boss_more"]) == (240, 15, 0) and [var(e, "tube_hp", k) for k in range(5)] == [hp] * 5,
              f"vida {e['boss_hp']}, tubos {[var(e, 'tube_hp', k) for k in range(5)]}")


def test_forget(g, states):
    """GAME OVER y continuar, salir al tablero u otra partida: desde el Maestro."""
    for button in ("START", "SELECT"):
        e = sound(g, states, 0)
        e["lives"] = 1
        die(g)
        check(e["state"] == GAMEOVER and e["boss_part"] == 1, f"estado {e['state']}")
        g.run(120)
        if button == "START":
            e.press("START", 10)
            wait_play(g)
        else:
            e.press("SELECT", 120)
            e.press("A", 45)
            wait_play(g)
        check(not e["boss_part"], f"{button}: se acuerda de la segunda fase")
        travel(g, MAX_CAM + 200)
        travel(g, MAX_CAM + 40)
        until(g, lambda: e["boss_state"] > B_INTRO, keep=40)
        check(e["boss_hp"] == 48 and not e["boss_rage"], f"{button}: {e['boss_hp']}")
    sound(g, states, 0)
    new_game(g, states)
    wait_play(g)
    check(not g.e["boss_part"], "otra partida se acuerda")


def fall(g, states, reach):
    e = sound(g, states, 4, 40)
    e["reach"] = reach
    for i in range(4):
        var(e, "tube_hp", i, 0)
    var(e, "tube_hp", 4, 1)
    e["boss_hp"] = 6
    var(e, "shadow", value=6)
    safe(e)
    g.run(2)
    put_shot(e, 0, 1, CAM + TUBES[4] + 6, 150)
    for _ in range(3):
        g.run(1)
        if e["boss_state"] == B_DYING:
            check(e["boss_timer"] == 180, f"la caída empieza en {e['boss_timer']}")
            g.run(2)
            break
    return e


def test_victory(g, states):
    e = fall(g, states, 9)
    check(e["boss_state"] == B_DYING and e["boss_hp"] == 0 and not bul(e), f"estado {e['boss_state']}")
    lit, shook, n = [], 0, 0
    small = g.rom("boss10.ms_glowsm0", 4)[3]
    on = set()
    while e["boss_state"] == B_DYING:
        safe(e)
        g.run(1)
        n += 1
        shook += bool(e["shake"])
        on |= {e.ram[i + 3] // 48 for i in range(0x200, 0x300, 4) if e.ram[i + 1] == small and e.ram[i] < 239}
        if n % 30 == 0:
            lit.append(len(on))
            on = set()
        if n == 50:
            photo(g, "boss10_cayendo", 1)
    check(n > 170 and shook >= n - 2, f"tiembla {shook} de {n}")
    check(lit == sorted(lit, reverse=True) and lit[0] == 5 and lit[-1] <= 1, f"encendidos {lit}")
    until(g, lambda: e["state"] == VICTORY, limit=300)
    g.run(60)
    text = " ".join(read_screen(g))
    check(T("LEVEL CLEAR") in text and T("THE ORGAN IS OPEN") in text, f"pantalla: {text.split()}")
    g.shot("boss10_victoria")
    g.run(150)
    e.press("START", 90)
    check(e["sc_now"] == e.symbols["SC_bridge1"], f"tras el Maestro no sale el puente: estado {e['state']}")
    g.shot("boss10_puente")
    e.press("START", 90)
    check(e["state"] == SONG, f"no sale la melodía (estado {e['state']})")
    e.press("START", 90)
    for _ in range(600):
        if e["state"] == MAP and e["ppumask"]:
            break
        g.run(1)
    check((e["state"], e["reach"]) == (MAP, 10), f"estado {e['state']}, reach {e['reach']}")
    g.run(30)
    g.shot("boss10_mapa")
    e = fall(g, states, 10)                          # ya vencido: sin el anuncio
    until(g, lambda: e["state"] == VICTORY, limit=600)
    g.run(60)
    text = " ".join(read_screen(g))
    check(T("LEVEL CLEAR") in text and T("THE ORGAN IS OPEN") not in text, f"pantalla: {text.split()}")


def test_long(g, states):
    """Combate largo en HARD: queda sitio en las 8 balas y no se pierden cuadros."""
    e = organ(g, states, HARD)
    e["lag_count"] = 0
    most = 0
    for k in range(2400):
        safe(e)
        g.run(1, *(("LEFT",) if k // 90 % 2 else ("RIGHT",)))
        most = max(most, len(bul(e)))
    check(most < 8 and e["lag_count"] == 0, f"{most} balas, {e['lag_count']} cuadros perdidos")
    arena(g, states, 10, dif=HARD)
    e = g.e
    e["lag_count"] = 0
    for k in range(1800):
        safe(e)
        g.run(1, *(("LEFT",) if k // 90 % 2 else ("RIGHT",)))
        most = max(most, len(bul(e)))
    check(most < 8 and e["lag_count"] == 0, f"Maestro: {most} balas, {e['lag_count']} cuadros perdidos")
    return f"{most} balas como mucho"


def test_chain(g, states):
    """Tras la tercera nota no espera a que salgan: a los 40 cuadros ya está en otra cosa."""
    e = staff(g, states, 0)
    born = None
    for t in range(200):
        safe(e)
        g.run(1)
        if born is None and len(bul(e, NOTE)) == 3:
            born = t
        if born is not None and e["boss_state"] != NOTES:
            break
    check(born is not None and t - born == 40 and len(bul(e, NOTE)) >= 2, f"encadena a los {t - born}, con {len(bul(e, NOTE))} notas")


def test_strike(g, states):
    """Abajo, en el teclado, señala 24 cuadros y lanza otra esquirla. Quieta le da; andando se libra."""
    for aria in (60, 116):
        e = maestro(g, states, DOWN, 90, aria)
        e["boss_x", 2], e["boss_y", 2] = CAM + 184, 128
        warned = 0
        for t in range(90):
            safe(e)
            stand(e, aria)
            g.run(1)
            warned += drawn(g, "boss10.ms_glint0")
            if bul(e, BAT):
                break
        check(e["boss_timer"] <= 36 and 8 <= warned <= 16, f"lanza en {e['boss_timer']}, destello {warned} cuadros")
        e = maestro(g, states, DOWN, 90, aria)
        e["boss_x", 2], e["boss_y", 2] = CAM + 184, 128
        check(damage(g, 100) == 4, f"quieta en {aria} no le da")
        e = maestro(g, states, DOWN, 90, aria)
        e["boss_x", 2], e["boss_y", 2] = CAM + 184, 128
        best = margin(g, 110, lambda k: ("LEFT",), range(20, 100))
        check(best >= 8, f"andando desde {aria}: margen {best}")


# dónde se puede quedar subida: (x, altura de los pies)
PERCHES = [(24, 32), (72, 64), (100, 64), (146, 64), (122, 96), (176, 64), (218, 32)]


def perched(g, e, x, feet, frames=1):
    stand(e, x, feet - 28)
    g.run(frames)


def test_perch(g, states):
    """Subida a una punta o al balcón, con la llama y las plumas le sale del tubo una esquirla; desde el suelo, no."""
    for k in (0, 2):
        for x, feet in PERCHES:
            e = sound(g, states, k, aria=x)
            stand(e, x, feet - 28)
            hurt = 0
            for _ in range(140):
                e["invuln"] = 0
                g.run(1)
                hurt = hurt or e["max_hp"] - e["hp"]
            check(hurt == 4, f"tubo {k}, en ({x}, {feet}): pierde {hurt}")
        e = sound(g, states, k, aria=100)
        for _ in range(60):
            safe(e)
            g.run(1)
            check(not bul(e, BAT), f"tubo {k}: esquirla con ella en el suelo")
        e = sound(g, states, k, aria=24)                # y la esquirla se esquiva
        stand(e, 24, 4)
        g.run(2)
        whole(e)
        best = margin(g, 100, lambda j: ("RIGHT",), range(20, 70))
        check(best >= 8, f"tubo {k}: desde la punta, margen {best}")


def test_cross(g, states):
    """Las puntas no paran ninguna bala."""
    for kind in BOXES:
        if kind == BOLT:
            continue
        e = maestro(g, states, IDLE, 250, aria=200)
        safe(e)
        g.run(2)
        put_bullet(g, 0, EB_OWN + kind, CAM + 72, 40, 0, 512)
        for _ in range(30):
            safe(e)
            g.run(1)
        check(bul(e, kind) and bul(e, kind)[0][2] >= 90, f"la bala {kind} no cruza la punta")


def still(g, e, x, feet):
    """Quieta donde la dejan, cargando y soltando: cae ella."""
    stand(e, x, feet - 28)
    whole(e)
    for _ in range(9000):
        g.run(1, *(("B",) if e["charge"] < e["charge_full"] else ()))
        if e["dead_timer"]:
            return
        check(e["boss_state"] not in (B_DYING,) and (e["boss_state"] != B_RAGE or e["boss_more"] or e["boss_part"]), f"quieta en ({x}, {feet}) lo vence: está en ({e['px', 2] - CAM}, {e['py', 2]}), tubos {[var(e, 'tube_hp', k) for k in range(5)]}")
    raise AssertionError(f"quieta en ({x}, {feet}) no cae: vida {e['hp']}, jefe {e['boss_hp']}")


def test_still_maestro(g, states):
    for x, feet in PERCHES:
        arena(g, states, 10)
        e = g.e
        stand(e, x, feet - 28)
        still(g, e, x, feet)
        check(not e["boss_part"], f"quieta en ({x}, {feet}) pasa al Maestro")


def test_still_organ(g, states):
    for x, feet in PERCHES:
        e = organ(g, states)
        still(g, e, x, feet)


def test_dead_change(g, states):
    """Muriendo durante el cambio de fase: se vuelve al órgano, sin cápsulas repetidas."""
    arena(g, states, 10)
    e = g.e
    stand(e, 40)
    e["boss_hp"] = 1
    put_shot(e, 0, 1, CAM + HOME + 6, 40)
    g.run(10)
    die(g)
    check(not e["boss_state"] and e["boss_part"] == 1 and not e["boss_more"] and not g.objects(HEALTH), "quedan restos")
    travel(g, MAX_CAM + 200)
    travel(g, MAX_CAM + 40)
    until(g, lambda: e["boss_state"] == IDLE, keep=40)
    check(e["boss_hp"] == 240 and not g.objects(HEALTH), f"vida {e['boss_hp']}")
    e = maestro(g, states, IDLE, 250)                 # y morir ante el Maestro no deja a nadie con dos barras
    die(g)
    check(not e["boss_more"], "boss_more se queda")


def test_leave(g, states):
    """Con el nivel ya vencido, salir al tablero desde el menú olvida la segunda fase."""
    e = sound(g, states, 0)
    e["world"], e["reach"] = 3, 5                    # con los diez vencidos saldría el mapa
    e["shake"] = 0
    safe(e)
    e.press("START", 14)
    e.press("SELECT", 4)
    e.press("SELECT", 90)
    check(e["state"] == BOARD, f"no sale al tablero: {e['state']}")
    e.press("A", 45)
    wait_play(g)
    check(not e["boss_part"] and not e["boss_state"], f"parte {e['boss_part']}")


GROUPS = [(test_intro, test_order, test_looks, test_boxes, test_contact), (test_staves, test_shard, test_bullet_boxes),
          (test_staff_0, test_staff_1, test_staff_2), (test_staff_3, test_staff_4, test_staff_5),
          (test_change, test_capsule, test_picks, test_mouth, test_damage), (test_flame, test_icicles, test_wind),
          (test_bolt, test_bubbles, test_broken, test_mouth_looks), (test_dead_states, test_forget, test_victory, test_long),
          (test_chain, test_strike, test_perch, test_cross), (test_still_maestro,), (test_still_organ,), (test_dead_change, test_leave)]
