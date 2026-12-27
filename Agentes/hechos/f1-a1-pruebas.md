<!-- pensar: 0 -->
# Encargo: pruebas de la fase 1 en `tests/playtest.py`

Lee y cambia SOLO `tests/playtest.py`. No abras nada más. Usa Edit (tres cambios). No toques las demás pruebas.

## 1. `test_movement` (ya existe): las velocidades cambiaron
Ahora Aria echa a correr a los 14 cuadros. Cambia solo la parte de velocidades para que quede así:

```python
    g.run(2, "RIGHT")
    check(0 < g.e["pvx", 2] < 0x140, "no hay aceleración")
    g.run(10, "RIGHT")
    walk = g.e["pvx", 2]
    g.run(18, "RIGHT")
    run = g.e["pvx", 2]
    check((walk, run) == (0x140, 0x220), f"velocidades andar/correr: {walk:#x}/{run:#x}")
    g.run(1)
    g.run(3, "RIGHT")
    check(g.e["pvx", 2] == 0x220, "soltar la dirección un cuadro corta la carrera")
```

Lo que sigue (frenada, parada y giro) se queda como está.

## 2. Funciones nuevas, justo antes de `# ---...--- casos límite (hallados en QA)`

Copia estas dos ayudas tal cual:

```python
def hold(g, frames, *buttons):
    """Mantiene los botones sin enemigos que estorben."""
    for _ in range(frames):
        g.clear_enemies()
        g.run(1, *buttons)


def stand_at(g, states, x):
    """Deja a Aria quieta en el suelo en x, con la cámara ya colocada."""
    e = g.e
    e.load(states["start"])
    cur = e["px", 2]
    while cur != x:
        cur = min(cur + 4, x) if cur < x else max(cur - 4, x)
        e["px", 2], e["py", 2], e["pvx", 2], e["pvy", 2] = cur, 100, 0, 0
        e["invuln"], e["hp"] = 60, 16
        hold(g, 1)
    hold(g, 60)
    e["invuln"] = 0
```

Después escribe tú estas tres pruebas con `check(cond, "mensaje en español")`. `e = g.e`. Un valor de 16 bits negativo se lee como >= 0x8000.

### `test_crouch(g, states)`
1. `stand_at` 170; `hold` 5 con "DOWN": `e["duck"] == 1` y `e["p_frame"] == 18`.
2. Guarda `e["px", 2]`; `hold` 30 con "DOWN", "RIGHT": x no cambia (agachada no camina).
3. `hold` 3 con "DOWN", "LEFT": `e["facing"] == 1` (sí puede girarse).
4. `hold` 3 sin botones: `e["duck"] == 0`.
5. Disparo: `stand_at` 170; `hold` 3 con "DOWN"; `hold` 1 con "DOWN", "B"; el byte `e.ram[e.symbols["s_y"]]` debe ser 166.
6. Bala a la altura del pecho. Para `held` en `()` y `("DOWN",)`: `stand_at` 170; `hold` 4 con `held`; coloca una bala quieta encima de Aria igual que hace `test_knockback` (mismos nombres, `e_y` = 152 y además `e_vyl` y `e_vyh` = 0); `e["invuln"] = 0`; `g.run(1, *held)`; anota si `e["hp"] < 16`. Resultado esperado: de pie sí, agachada no.

### `test_slide(g, states)`
1. `stand_at` 170; x0 = px; `hold` 2 con "DOWN"; `hold` 1 con "DOWN", "A": `e["pvx", 2] == 0x280`.
2. Sigue con "DOWN" cuadro a cuadro mientras `e["slide_timer"]` no sea 0 (máximo 80). La distancia recorrida px - x0 debe estar entre 60 y 72. Guárdala para el texto que devuelve la prueba.
3. Salto que cancela: `stand_at` 170; "DOWN" 2; "DOWN","A" 1; "DOWN" 6; "A" 4: `e["pvy", 2] >= 0x8000` y `e["duck"] == 0`.
4. Golpe: `stand_at` 170; "DOWN" 2; "DOWN","A" 1; "DOWN" 3; coloca una bala quieta como antes pero en px + 4 y con `e_y` = 168; `g.run(1)`; `e["hp"] < 16` y `e["slide_timer"] == 0`; `hold` 60 sin botones: `e["duck"] == 0` y `e["grounded"] == 1`.
5. Devuelve `f"derrape de {distancia} px"`.

### `test_slide_tunnel(g, states)`
El túnel del tramo 1 mide 16 px de alto y va de x=352 a x=480.
1. `stand_at` 300; `hold` 60 con "RIGHT": `e["px", 2] <= 347` (de pie choca con la piedra).
2. "DOWN" 2; "DOWN","A" 1; luego hasta 75 cuadros sin botones: se levanta (`duck` pasa a 0) y en ese cuadro 480 <= px <= 500.
3. Otra vez `stand_at` 300; "RIGHT" 60; "DOWN" 2; "DOWN","A" 1; sin botones 22; "A" 10: `e["duck"] == 1`, `e["py", 2] == 148` y 360 < px < 470 (bajo techo no puede levantarse ni saltar).
4. Después "LEFT" 2: `e["facing"] == 1` y `e["pvx", 2] >= 0x8000` (puede dar la vuelta dentro).

## 3. Registra las tres pruebas en la tupla de `main()`
Ponlas después de `test_pause`: `test_crouch, test_slide, test_slide_tunnel`. Mantén las líneas a menos de 120 caracteres.
