<!-- pensar: 1 -->
# Encargo: enemigos de la fase 2 en `src/objects.asm`

Lee `src/objects.asm` y, solo para consultar nombres, `src/defs.asm`. Cambia SOLO `src/objects.asm`, con Edit, un cambio por apartado. No abras nada más.

`defs.asm` ya está actualizado: hay un enemigo nuevo, el guardián (`OBJ_GUARD` = 4), y los objetos recogibles empiezan ahora en `OBJ_CRYSTAL` = 5. También hay un arreglo nuevo, `o_state`. En `tools/audio.py` habrá un efecto `SFX_ALERT`.

Lo que conservan las rutinas que vas a llamar:
- `play_sfx` y `random` conservan X e Y.
- `coll_at` (punto en cx/cy de 16 bits, devuelve A = COL_...) cambia X e Y: recarga `ldx obj_i` después. Compara siempre con `cmp #COL_AIR` antes de ramificar.
- Dentro de `upd_...`, X = `obj_i` al empezar cada rutina con `ldx obj_i`. Todas terminan en `rts`.

## 1. Tablas por tipo (las primeras líneas y `update_table`)
Inserta la columna del guardián entre torreta y cristal:
- `box_ox` 4, `box_oy` 2, `box_w` 16, `box_h` 30. Actualiza el comentario de cabecera.
- `update_table`: `upd_guard-1` entre `upd_turret-1` y el primer `upd_item-1`.

## 2. `spawn_object`
- Pon también `o_state,y` a 0 con los demás.
- `o_dir`: hoy siempre 1. Ahora 0 si Aria está a la derecha (px >= o_x, comparación de 16 bits con `cmp` del byte bajo y `sbc` del alto) y 1 si está a la izquierda. `spawn_state,x` tiene que seguir valiendo 1.
- Al final, igual que la baliza, el guardián sube 16 px (mide 32 de alto) y además `o_state,y` = 1 (lleva escudo). `o_base` se guarda después de ese ajuste, como ahora.

## 3. `upd_drone`: picado
`o_state`: 0 patrulla, 1 avisa, 2 baja, 3 sube. `o_xsub` se usa de contador o de altura según el estado.
- **0 patrulla**: si `o_xsub` no es 0, resta 1 y sigue con la patrulla de siempre (el código actual, sin cambios). Si es 0 y se cumplen las tres condiciones, pasa a 1 con `o_xsub` = 20, suena `SFX_ALERT` y `rts`: la distancia horizontal px - o_x está entre -47 y 47 (16 bits: byte alto 0 y bajo < 48, o alto $FF y bajo >= $D1); `py+1` es 0; y `py` >= `o_y` + 8.
- **1 avisa**: quieto. Resta 1 a `o_xsub`; al llegar a 0 calcula la altura de destino = `py` + 12. Si `py+1` no es 0 o el destino es menor que `o_y`, cancela: `o_state` = 0 y `o_xsub` = 60. Si no, guarda el destino en `o_xsub` y pasa a 2.
- **2 baja**: `o_y` += 3 y avanza 1 px en horizontal hacia `o_dir` (0 derecha, 1 izquierda; 16 bits). Si `o_y` >= `o_xsub`, deja `o_y` = `o_xsub` y pasa a 3. Si no, mira el punto (o_x + 8, o_y + 14) con `coll_at`: si es `COL_SOLID`, pasa a 3.
- **3 sube**: `o_y` -= 1. Cuando `o_y` <= `o_base`: `o_y` = `o_base`, `o_state` = 0, `o_timer` = 0 y `o_xsub` = 60 (descanso).

## 4. `upd_turret`: avisa antes de disparar
`o_xsub` cuenta el apunte. Después de calcular `o_dir` (eso no cambia):
- Si `o_xsub` no es 0: resta 1; al llegar a 0 dispara con el código de `@fire`; si no, `rts`.
- Si `o_timer` no es 0: resta 1 y `rts`, como ahora.
- Si está lista y |dx| < 112: `o_xsub` = 20 y `rts` (ya no dispara en ese mismo cuadro).
- En `@shoot`, el tiempo de recarga baja de 110 a 90, para que el ritmo total sea el mismo.

## 5. `upd_guard` (nuevo, después de `upd_turret`)
El guardián mide 24x32, mira siempre hacia Aria y tarda en girarse.
- Lado de Aria: 0 si px >= o_x + 7 (16 bits), 1 si no.
- Si el lado es distinto de `o_dir`: suma 1 a `o_timer`; al llegar a 30 cambia `o_dir` (eor #1) y pone `o_timer` a 0. En los dos casos `rts` (mientras gira no camina).
- Si es el mismo: `o_timer` = 0. Suma a `o_xsub` $60 con escudo (`o_state` = 1) o $C0 sin él; si no hay acarreo, `rts`.
- Con acarreo, antes de moverse mira delante: x = o_x + 20 si mira a la derecha, o_x + 3 si mira a la izquierda. Si el punto a la altura o_y + 24 no es `COL_AIR`, no se mueve. Si el punto a la altura o_y + 32 no es `COL_SOLID` ni `COL_PLATFORM`, tampoco (no se tira a los fosos).
- Si puede, `o_x` cambia 1 px hacia `o_dir` (16 bits).

## 6. `upd_item`: el botín cae
Solo para el botín (`o_spawn` = $FF). Se conserva la cuenta de 4 segundos. Si no ha desaparecido:
- Mira el punto (o_x + 4, o_y + 16). Si es `COL_AIR`, `o_y` += 2; y si `o_y` >= 200 (cayó a un foso), `o_type` = 0.
- Si no es aire, `o_y` = `o_y` AND $F0 (queda apoyado).

## 7. `obj_damage`, en `@die`
Si el que cae es el guardián, la explosión sale centrada: suma 4 a cx (16 bits) y 8 a cy antes de seguir. Recuerda que ahí Y es el enemigo.

Vigila el alcance de las ramas: `upd_drone` crece, usa `jmp` donde haga falta.
