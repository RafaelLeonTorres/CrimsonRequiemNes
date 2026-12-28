codigo=0 cortado=false turnos=16 segundos=527 error=false

Listo. Resumen:

**Archivos cambiados**
- `src/play.asm` (`reset_actors`): el bucle `@spawn` ahora recorre hasta `SPAWN_COUNT-1`; si el estado es 3 y `spawn_type,x` es `OBJ_HEALTH`, también se resetea a 0. Comentario actualizado. Ruta sin ramas largas: `bne @reset`, `beq @reset`, `jmp @keep`.
- `src/player.asm` (`player_hazards`): las púas quitan 8 en vez de 4, con comentario de una línea.
- `tests/playtest.py`:
  - `MOVES`: añadido `(("DOWN",), 2, ("DOWN", "A"), 40)` tras el salto de la baliza.
  - `test_beacon_jump`: `e["px", 2], e["py", 2] = 950, 60` en la misma línea.
  - Nuevas pruebas tras `test_slide_tunnel`, registradas en `main()` en orden: `test_slide_gate` (no saltable; derrape cruza a x ≥ 2464), `test_spikes` (16 → 8 golpeando en ≤40 cuadros), `test_capsule_returns` (lee `spawn_type` de la ROM como `test_bass`, exige al menos una cápsula, y comprueba que solo las cápsulas vuelven tras `g.die()`).

**Decisiones**
- En `test_spikes` uso `hold(g, 1)` en el bucle (como pide el encargo) para no reavivar enemigos.
- `stand_at` ya baja la invulnerabilidad a 0, así que el golpe de las púas es inmediato tras poner `hp = 16`.

**Dudas**
- No puedo compilar ni ejecutar: los valores concretos de la compuerta (2358/2464) y las púas en x=1220 dependen del nivel nuevo; el coordinador lo verificará con la ROM. `SPAWN_COUNT` = 50 según `build/symbols.txt`, así que `ldx #SPAWN_COUNT-1` queda dentro de rango.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

