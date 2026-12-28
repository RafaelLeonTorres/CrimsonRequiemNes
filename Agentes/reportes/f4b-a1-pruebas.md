codigo=0 cortado=false turnos=7 segundos=185 error=false

Los cambios están aplicados y releídos. Reporte:

**Archivo**: solo `tests/playtest.py`.

**Decisiones**:
- Añadida la constante `B_IDLE = 2` junto a `B_INTRO` (línea 18) y ampliada la exigencia de `test_boss` con `B_LEAP` y `B_RAGE`.
- `test_boss_rage`, `leap` y `test_boss_leap`/`test_boss_volley` colocadas entre `test_boss_left_edge` y `test_dying_boss_falls`, siguiendo el encargo al pie de la letra (`pal_buf` leído vía `e.ram[e.symbols[...]]`; en `leap` se mantiene `hp`/`invuln` antes de cada cuadro hasta ver `B_LEAP` con `boss_timer` = 24).
- En `test_boss_leap` el segundo caso espera a `boss_y < 100`, derrapa (`DOWN`, luego `DOWN+A`) y comprueba `hp == 16` y `px > boss_x` tras 40 cuadros.
- `test_boss_volley` reutiliza los campos de bala de `test_knockback` (sin `e_vyl/e_vyh`, como pide) y compara de pie vs agachada.
- Registradas en `main()` en orden: `test_boss_left_edge, test_boss_rage, test_boss_leap, test_boss_volley, test_dying_boss_falls`.

**Dudas**: no puedo compilar ni ejecutar; asumo (por el encargo) que la furia dura ~70 cuadros y que el salto del jefe baja por encima de Aria en menos de 30 cuadros. Líneas todas por debajo de 120 caracteres.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

