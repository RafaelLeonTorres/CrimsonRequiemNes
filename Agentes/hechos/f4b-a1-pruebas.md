<!-- pensar: 0 -->
# Encargo: pruebas de la fase 4 en `tests/playtest.py`

Lee y cambia SOLO `tests/playtest.py`, con Edit. No toques las pruebas que ya existen, salvo lo que se dice en 1. `check(cond, "mensaje en español")`; líneas de menos de 120 caracteres.

Datos: la arena empieza en x = 2816 y `arena(g, states)` deja al jefe en el suelo, sin atacar, con Aria viva. `boss_y` = 128 en el suelo. Estados: ver las constantes `B_…` del principio. En cada cuadro suelto pon `e["hp"] = 16` si la prueba no mide daño.

## 1. `test_boss`
El conjunto de ataques que exige pasa a incluir también `B_LEAP` y `B_RAGE`.

## 2. `test_boss_rage` (nueva, después de `test_boss_left_edge`)
- `e = arena(g, states)`; `e["boss_hp"] = 25`; `put_shot(e, 0, 1, e["boss_x", 2] + 6, e["boss_y", 2] + 16)`; `g.run(3)`: `boss_state` = `B_RAGE`, `boss_rage` = 1, `boss_hp` = 24.
- Durante la furia no recibe daño: otro `put_shot` igual y `g.run(3)`: `boss_hp` sigue en 24.
- `g.run(70)`: `boss_state` ya no es `B_RAGE` y el cielo es rojo: `e.ram[e.symbols["pal_buf"]]` = 6.
- Su primer ataque es el salto: hasta 60 cuadros más, `boss_state` llega a `B_LEAP`.

## 3. Ayuda `leap(g, states, distance)`, antes de la prueba 4
Prepara el salto con Aria en el suelo a `distance` px a la izquierda del jefe:
- `e = arena(g, states)`; `boss_rage` = 1, `boss_attack` = 0, `boss_state` = `B_IDLE` (añade la constante `B_IDLE = 2`), `boss_timer` = 1; `boss_x` (2 bytes) = 2990.
- Aria: `px` = 2990 - distance, `py` = 148, `pvx` = `pvy` = 0, `facing` = 0, `invuln` = 0, `hp` = 16.
- Avanza cuadro a cuadro hasta que `boss_state` sea `B_LEAP` y `boss_timer` = 24 (máximo 60), manteniendo `hp` = 16 e `invuln` = 0. Devuelve `e`.

## 4. `test_boss_leap` (nueva, después de la anterior)
- Quieta: `e = leap(g, states, 100)`; hasta 70 cuadros sin botones: recibe daño (`hp` < 16).
- Derrapando por debajo: `e = leap(g, states, 100)`; espera a que `boss_y` < 100 (máximo 30 cuadros); `g.run(2, "DOWN")`, `g.run(1, "DOWN", "A")` y hasta 40 cuadros sin botones: `hp` sigue en 16 y al final `px` > `boss_x`.

## 5. `test_boss_volley` (nueva, después de la anterior)
El disparo a media altura golpea de pie y no agachada:
- Para cada caso (de pie: sin botones; agachada: "DOWN"): `e = arena(g, states)`; borra las 5 balas (`e_type`); coloca a Aria en `px` = 2850, `py` = 148, `hp` = 16, `invuln` = 0; `boss_state` = `B_IDLE` y `boss_timer` = 250; `g.run(10, *botones)`; pon una bala con los campos que usa `test_knockback`: `e_type` 1, `e_x`/`e_xh` = 2900, `e_y` = 150, `e_vxl` = 0, `e_vxh` = 254; `g.run(40, *botones)`.
- De pie `hp` < 16; agachada `hp` = 16.

Regístralas en la tupla de `main()` en su sitio.
