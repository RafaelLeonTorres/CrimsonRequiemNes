codigo=0 cortado=false turnos=30 segundos=745 error=false

Reporte:

- **Archivo**: solo `src/boss.asm`, con Edit, en el orden del encargo.
- Tablas: `boss_pattern` a dos filas de 8 con `BOSS_PATTERN_LEN = 8`, tabla `volley` debajo y `b_leap-1`/`b_rage-1` en `boss_table`.
- `boss_sky` extraída antes de `boss_start`; allí se inicializan también `boss_rage`, `boss_xsub` y `boss_vx`.
- Pausa de `boss_idle_start` por `boss_rage` (24/48); `b_idle` elige fila con `boss_rage*8 + boss_attack` y avisa 44 cuadros antes de `B_LEAP`; `b_shoot` alterna series de `volley`; `b_shock` lanza una sola onda según `boss_dir`.
- Nuevas `b_leap` (salto con vx = distancia·6/256, clamp a BOSS_MIN_X/MAX_X y aterrizaje) y `b_rage` (parpadeo del cielo a $06); `boss_box` no recibe daño desde `B_RAGE`; `clear_ebullets` al final, llamada en `@die` y al enfurecerse.
- El bloque de `b_leap`/`b_rage`, la tabla `volley` y el daño van copiados tal cual del encargo. En `boss_idle_start`, `@warn` (40/44 con etiqueta propia) y `b_shock` usé branches propios porque el encargo no daba código; solo quité un comentario redundante.
- Releído: ninguna etiqueta `@` repetida dentro de una misma rutina. No compilado ni probado aquí: lo hace el coordinador.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

