<!-- pensar: 0 -->
# Encargo: pruebas de la fase 5 en `tests/playtest.py`

Lee y cambia SOLO `tests/playtest.py`, con Edit. `check(cond, "mensaje en español")`; líneas de menos de 120 caracteres.

## 1. `test_charge_sound`
La carga ahora suena a ratos: al llegar `charge` a 20, 36 y 52, seis cuadros cada vez. Cámbiala por:
- `e.load(states["start"])` y `g.clear_enemies()`.
- 50 cuadros con "B", uno a uno, guardando en una lista `e["sfx_on"]` de cada cuadro.
- Cuenta los arranques: posiciones donde vale 1 y la anterior valía 0, sin contar los 10 primeros cuadros (ahí suena el disparo). Tienen que ser 2, y entre los dos tiene que haber al menos 5 cuadros con 0.

## 2. `test_landing` (nueva, después de `test_jump`)
- `stand_at(g, states, 170)`; en reposo no hay efectos: los 6 bytes de `f_type` valen 0.
- Salto completo: `hold(g, 20, "A")` y luego `hold(g, 1)` hasta que `grounded` sea 1 (máximo 60). `hold(g, 1)`: hay exactamente 2 efectos de tipo 4 (`f_type`) y ninguno más, y suena el golpe: `e.ram[e.symbols["sfx_on"] + 1]` (canal de ruido) vale 1.
- `hold(g, 30)`: no queda ninguno.
- Escalón bajo: `e["py", 2] = 140`, `e["pvy", 2] = 0` y `e["grounded"] = 0`; 12 veces `hold(g, 1)`: en ninguna suena el canal de ruido, y al final `grounded` = 1 y ningún efecto.

## 3. `test_shake` (nueva, después de `test_boss_left_edge`)
- `e = arena(g, states)`; pon `e["shake"] = 20` y lee durante 8 cuadros (`g.run(1)`) el par (`e["scroll_x"]`, x en pantalla del primer sprite de Aria, que es `e.ram[0x200 + 4 + 3]`), con `e["invuln"] = 0` y `e["hp"] = 16` en cada cuadro.
- Agrupa las x por valor de `scroll_x` en un diccionario de conjuntos: las claves tienen que ser exactamente 0 (en reposo) y 253 (3 px a la izquierda), con una sola x cada una, y la x de 253 tiene que ser 3 más que la de 0.

Regístralas en la tupla de `main()` en su sitio.
