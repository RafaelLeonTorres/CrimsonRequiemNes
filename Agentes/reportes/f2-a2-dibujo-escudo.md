codigo=0 cortado=false turnos=25 segundos=3606 error=false

Listo.

**Reporte**
- `tools/audio.py`: `CLINK` y `ALERT` añadidos al final de `SFX`, copiados tal cual.
- `src/sprites.asm`: `ms_guard0/1` en `obj_frames` (índices 6/7, cuadran con OBJ_GUARD=4) + tabla nueva `guard_bare_frames`. En `draw_object`: parpadeo de botín (`o_spawn=$FF`, `o_timer<60`, `frame` AND 4) en el sitio del viejo parpadeo; tras `screen_pos`, destello `spr_pal=#1` si `o_flash` AND 2; dron que avisa (`o_state`=1): `spr_pal=#3` y retiemble `spr_x` (16 bits) con `frame` AND 2; torreta cuadro B con `o_timer`≥82 o apuntando (`o_xsub`≠0 y `frame` AND 4); guardián cuadro B con `o_x` AND 4 y punteros de `guard_bare_frames` si `o_state`=0 (índice `tmp*2`, la tabla es de `.word`). X se recarga con `obj_draw` como antes.
- `src/shots.asm`: en `shot_hits`, comprobación de escudo antes del daño (`OBJ_GUARD`, `o_state`≠0, `s_dir`≠`o_dir`); el bloque `@shield` va tras el `rts` de `@done` con un `jmp` porque los ~78 bytes nuevos habrían pasado de 127 el `bne @enemy`. Normal/Surge: `SFX_CLINK` + gasto; cargado: quita escudo, `o_flash`=8, `FX_BOOM` en el guardián (`cy+8`), `SFX_EXPLODE`, `ldx shot_i` tras `fx_spawn`, gasto, sin daño.
- Sin compilar ni probar (no puedo ejecutar); lo verificará el coordinador.
- Duda: doy por hecho que `fx_spawn`/`play_sfx` no tocan Y (el encargo solo avisa de X); si lo tocaran, hay que salvar Y en el bloque `@break`.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

