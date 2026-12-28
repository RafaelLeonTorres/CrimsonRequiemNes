codigo=0 cortado=false turnos=44 segundos=908 error=false

Hecho. Cambios aplicados con Edit:

- `src/level.asm`: cabecera nueva; `mt_at` vía `(map_lo/map_hi)` + `lvl_ptr` y `ov_t+1`; en `prepare_column`, el bucle `@rows` lee la columna desde `col_ptr` (26 tiles) y el bloque `@attr` usa `col_ptr`/`col_ptr2` para los 7 atributos; borrada `pal_at`.
- `src/play.asm`: `new_game` deja `world` a 0; `level_enter` llama a `world_setup` y saca paleta de `world_pal` y música de `world_song`; `reset_actors` arranca `spawn_cursor` en `spawn_first`; añadidas `world_setup` y las tablas `world_bank`/`world_song`/`world_map`/`world_pal` tras `level_enter`.
- `src/objects.asm`: `spawn_update` da la vuelta con `cpx spawn_end` → `ldx spawn_first`.
- `src/player.asm`: `player_spawn` indexa `cp_*` como `world*4 + checkpoint`.
- `src/system.asm`: borradas las dos líneas de `level_data`/`lvl_ptr` con su comentario.

Comprobado: ya no queda ninguna referencia a `pal_at`, `level_data` ni `pal_level` (sin sufijo) en `src/`; `ov_t` es `.res 2`, así que `ov_t+1` existe; las constantes `MUS_CATHEDRAL`, `map{i}_lo/hi`, `pal_level{i}` y `world_spawn` las genera el generador (`tools/audio.py`, `tools/assets.py`). Nota: en `level_enter` queda un `ldx world` extra tras `load_palette` para leer `world_song`; mínimo y necesario. No he compilado ni probado (no puedo ejecutar).

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

