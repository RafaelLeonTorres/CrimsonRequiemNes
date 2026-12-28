<!-- pensar: 0 -->
# Encargo: cápsulas, púas y pruebas de la fase 3

Lee y cambia SOLO `src/play.asm`, `src/player.asm` (solo `player_hazards`, busca la etiqueta) y `tests/playtest.py`, con Edit. No abras nada más. El nivel ya es nuevo: tiene más alturas y una compuerta que solo se cruza derrapando.

## 1. `src/play.asm`, `reset_actors`
Al morir, lo recogido (`spawn_state` = 3) no vuelve. Ahora las cápsulas de corazón sí vuelven: en el bucle `@spawn`, si el estado es 3 pero `spawn_type,x` es `OBJ_HEALTH`, también se pone a 0. Actualiza el comentario.
`spawn_type` es una tabla de ROM con `SPAWN_COUNT` entradas (menos de 128): para x >= `SPAWN_COUNT` no la leas; ahí el estado siempre es 0, así que basta con que el bucle empiece en `SPAWN_COUNT-1` en vez de 127.

## 2. `src/player.asm`, `player_hazards`
Las púas quitan 8 (media vida) en vez de 4.

## 3. `tests/playtest.py`
1. `MOVES`: añade un derrape después de `(("A",), 16, ("RIGHT",), 24)`: `(("DOWN",), 2, ("DOWN", "A"), 40)`.
2. `test_beacon_jump`: el suelo está más alto en x = 950. En la misma línea donde se pone `e["px", 2] = 950`, pon también `e["py", 2] = 60`.
3. Pruebas nuevas después de `test_slide_tunnel`, registradas en `main()` en el mismo orden:

`test_slide_gate`: la compuerta va de x = 2368 a x = 2464 y no se puede saltar.
- `stand_at(g, states, 2330)`; `hold` 40 con "RIGHT"; después tres veces: `hold` 30 con "RIGHT", "A" y `hold` 20 con "RIGHT". `e["px", 2] <= 2358`.
- `hold` 2 con "DOWN"; `hold` 1 con "DOWN", "A"; `hold` 80 sin botones. `e["px", 2] >= 2464`.

`test_spikes`: `stand_at(g, states, 1220)` deja a Aria sobre las púas, ya golpeada una vez; pon `e["hp"] = 16` y avanza `hold(g, 1)` hasta que `hp` cambie (máximo 40): `e["hp"] == 8`.

`test_capsule_returns`: lo recogido no vuelve al morir, salvo las cápsulas.
- `e.load(states["start"])`. La tabla de tipos se lee de la ROM igual que hace `test_bass` con la canción: `rom[inicio:inicio + n]` con `inicio = 16 + e.symbols["spawn_type"] - 0x8000` y `n = e.symbols["SPAWN_COUNT"]`.
- Pon a 3 los `n` bytes de `spawn_state`; `g.die()`.
- Para cada i: si el tipo es 6 (cápsula), `spawn_state` + i es distinto de 3; si no, es 3. Tiene que haber al menos una cápsula.
