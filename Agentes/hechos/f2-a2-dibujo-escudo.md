<!-- pensar: 1 -->
# Encargo: dibujo y escudo de la fase 2 en `src/sprites.asm`, `src/shots.asm` y `tools/audio.py`

Lee esos tres archivos y, solo para consultar nombres, `src/defs.asm`. Cambia SOLO los tres primeros, con Edit. Otro agente cambia a la vez `src/objects.asm`: no lo abras.

`defs.asm` ya está actualizado: hay un enemigo nuevo, el guardián (`OBJ_GUARD` = 4), los recogibles empiezan en `OBJ_CRYSTAL` = 5 y existe el arreglo `o_state`. Los dibujos `ms_guard0`, `ms_guard1` (con escudo), `ms_guard_bare0` y `ms_guard_bare1` (sin él) ya existen.

Estados que verás:
- Dron: `o_state` = 1 mientras avisa antes de bajar.
- Torreta: `o_xsub` distinto de 0 mientras apunta; tras disparar, `o_timer` empieza en 90 y baja.
- Guardián: `o_state` = 1 con escudo, 0 sin él. `o_dir`: 0 mira a la derecha, 1 a la izquierda.

`screen_pos` conserva X e Y y deja `spr_pal` = $FF. `play_sfx` conserva X e Y. `fx_spawn` cambia X.

## 1. `tools/audio.py`
Añade al final del diccionario `SFX`:
```python
    "CLINK": (0, 5, pulse(1, [(2900, 9), (2200, 8), (2900, 6), (2200, 5), (2900, 3), (2200, 2)])),
    "ALERT": (0, 3, pulse(1, notes("E6 A5 E6", 3, 7))),
```

## 2. `src/sprites.asm`
- `obj_frames`: después de las torretas, `ms_guard0, ms_guard1`. Actualiza el comentario de encima.
- Tabla nueva `guard_bare_frames: .word ms_guard_bare0, ms_guard_bare1` junto a `obj_frames`.
- `draw_object`:
  1. El enemigo golpeado ya no desaparece. Quita el parpadeo de `o_flash` del principio y, después de `jsr screen_pos`, si `o_flash,x` AND 2 no es 0, pon `spr_pal` = 1.
  2. Botín a punto de irse: si `o_spawn,x` = $FF, `o_timer,x` < 60 y `frame` AND 4 no es 0, no se dibuja (`rts`). Va al principio, donde estaba el otro parpadeo.
  3. Dron que avisa (`o_type` = OBJ_DRONE y `o_state` = 1): `spr_pal` = 3 y, si `frame` AND 2 no es 0, `spr_x` += 1 (16 bits, como hace `draw_boss` en `@warn`).
  4. Torreta: usa el cuadro B si `o_timer` >= 82, o si `o_xsub` no es 0 y `frame` AND 4 no es 0. Si no, el A. (Hoy usa 96.)
  5. Guardián: cuadro B si `o_x,x` AND 4 no es 0, para que los pies sigan al movimiento. Si `o_state,x` = 0, los punteros salen de `guard_bare_frames` y no de `obj_frames`.
  X tiene que seguir siendo el objeto al salir: la rutina ya lo recarga con `ldx obj_draw`.

## 3. `src/shots.asm`, en `shot_hits`
Después de comprobar que el disparo toca al enemigo (`bcc @skip`) y antes de aplicar el daño, el escudo:
- Solo si `o_type,y` = OBJ_GUARD, `o_state,y` no es 0 y el disparo llega de frente: `s_dir` del disparo es DISTINTO de `o_dir,y`. En cualquier otro caso, todo sigue como ahora.
- Disparo normal o de Surge: suena `SFX_CLINK` y el disparo se gasta igual que en `@spend` (`shot_poof`, `s_type` = 0, `rts`). El guardián no pierde vida.
- Disparo cargado (`SHOT_CHARGE`): `o_state,y` = 0 (rompe el escudo), `o_flash,y` = 8, `cx`/`cy` = `o_x`/`o_y` del guardián (16 bits; en `cy` suma 8 y pon `cy+1` = 0), `fx_spawn` con `FX_BOOM`, suena `SFX_EXPLODE`, y el disparo también se gasta. Tampoco pierde vida.
- En ese punto Y es el enemigo y `shot_i` el disparo. `tmp` a `tmp+7` los puede cambiar cualquier `jsr`.

Vigila el alcance de las ramas al insertar código: si una rama corta queda a más de 127 bytes, usa la contraria sobre un `jmp`.
