<!-- pensar: 0 -->
# Encargo: pruebas de la fase 2 en `tests/playtest.py`

Lee y cambia SOLO `tests/playtest.py`, con Edit. No toques las pruebas que ya existen. `check(cond, "mensaje en español")`; líneas de menos de 120 caracteres.

## 1. Ayuda nueva, después de `stand_at`
```python
def put_enemy(g, kind, x, y, hp=2, direction=1, **extra):
    """Coloca un objeto en el hueco 0 y devuelve una función que lee sus campos por nombre."""
    e = g.e
    fields = dict(o_type=kind, o_x=x & 255, o_xh=x >> 8, o_xsub=0, o_y=y, o_base=y, o_hp=hp, o_dir=direction,
                  o_timer=0, o_flash=0, o_spawn=0xFF, o_state=0)
    fields.update(extra)
    for name, value in fields.items():
        e[e.symbols[name]] = value
    return lambda name: e.ram[e.symbols[name]]
```
Ojo: `hold` borra los enemigos en cada cuadro. Con un enemigo puesto usa `g.run(1, ...)` en bucles propios.

En todas: `stand_at(g, states, 170)` primero (Aria queda en el suelo, `py` = 148, y el suelo está en y = 176).

## 2. Pruebas

### `test_drone_dive`
`read = put_enemy(g, DRONE, 185, 100)`. Aria no se mueve.
1. Hasta 60 cuadros sin botones: cuenta en cuántos `read("o_state") == 1` (aviso). Para cuando `o_state` pase a 2. El aviso debe durar entre 18 y 21 cuadros.
2. Hasta 60 cuadros más: Aria tiene que recibir daño (`e["hp"] < 16`).
3. Hasta 200 cuadros más (pon `e["invuln"] = 60` en cada uno): el dron vuelve a `o_state` = 0 con `o_y` entre 86 y 114.
Devuelve `f"aviso de {n} cuadros"`.

### `test_turret_warning`
`read = put_enemy(g, TURRET, 250, 160, hp=4)`. Hasta 60 cuadros sin botones: cuenta los cuadros con `read("o_xsub") > 0` hasta que aparezca una bala (algún byte de `e.ram[e.symbols["e_type"] + i]` con i < EBULLETS distinto de 0). Tiene que aparecer, y la cuenta debe estar entre 18 y 21.

### `test_walker_direction`
1. `e.load(states["start"])`: el andante que ya está en pantalla (`g.objects(WALKER)[0]`) tiene `o_dir` = 1 (Aria a su izquierda).
2. Aria vuelve hacia la izquierda desde lejos: `stand_at(g, states, 760)`; pon a 0 los `e.symbols["SPAWN_COUNT"]` bytes de `spawn_state` (los que borró `stand_at` pueden volver a salir) y después lleva `px` de 4 en 4 hacia abajo, un cuadro cada vez, con `py` = 60, `pvx` = `pvy` = 0 e `invuln` = 60 (no uses `hold`: borra enemigos). Para cuando `g.objects(WALKER)` no esté vacío o `px` baje de 420. Debe aparecer uno, y en ese momento su `o_dir` = 0 (camina hacia Aria, que está a su derecha).

### `test_guard_shield`
Un disparo normal es `g.run(2, "B")` y luego cuadros sin botones; el cargado, `g.run(75, "B")` y soltar.
1. De frente: `read = put_enemy(g, GUARD, 250, 144, hp=3, direction=1, o_state=1)`; disparo normal y 30 cuadros: `o_hp` = 3, `o_state` = 1 y ningún disparo vivo (`s_type` + 0..3 a cero).
2. Cargado: `stand_at` y `put_enemy` otra vez igual, 75 cuadros con "B" y 30 sin nada: `o_state` = 0 y `o_hp` = 3 (rompe el escudo sin quitar vida).
3. Sin escudo, otro disparo normal y 30 cuadros: `o_hp` = 2.
4. Por la espalda: `stand_at`; `put_enemy` igual pero `direction=0`; disparo normal y 22 cuadros: `o_hp` = 2 y `o_state` = 1.
En cada paso pon `e["invuln"] = 60` en los cuadros sueltos para que el contacto no estorbe.

### `test_loot_falls`
`read = put_enemy(g, CRYSTAL, 230, 60, hp=0, o_timer=240)`: 90 cuadros: `o_y` = 160 (apoyado en el suelo). 160 cuadros más: `o_type` = 0 (desaparece a los 4 segundos).

## 3. Registra las cinco en la tupla de `main()`, después de `test_items`.
