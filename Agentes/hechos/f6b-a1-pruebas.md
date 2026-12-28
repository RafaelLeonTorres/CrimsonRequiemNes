<!-- pensar: 0 -->
# Encargo: pruebas de la fase 6 en `tests/playtest.py`

Lee y cambia SOLO `tests/playtest.py`, con Edit. `check(cond, "mensaje en español")`; líneas de menos de 120 caracteres.

Qué cambia en el juego: tras el primer jefe, la pantalla VICTORY (estado 5) dice LEVEL CLEAR y Start lleva al segundo mundo (`world` = 1). Tras el jefe del segundo mundo, Start vuelve al título. En GAME OVER, Start continúa desde la última baliza y Select vuelve al título.

## 1. Ayuda nueva, antes de `test_level_completable`
```python
def wait_play(g):
    """Pasa la tarjeta de nivel y deja a Aria lista para jugar."""
    for _ in range(600):
        g.run(1)
        if g.e["state"] == PLAY:
            return
    raise AssertionError(f"no empieza el nivel (estado {g.e['state']})")
```

## 2. `test_level_completable` pasa a ser una ayuda
Conviértela en `explore(g, start)`: mismo código, pero parte de `g.e.load(start)`, y al llegar al jefe hace el `check` de las 3 balizas y devuelve `(g.e.save(), tried)`, sin la foto ni `states`. Después:
```python
def test_level_completable(g, states):
    """Recorre el nivel sin enemigos: la geometría debe poder pasarse sin recibir daño."""
    states["arena"], tried = explore(g, states["start"])
    g.run(100)
    g.shot("10_boss")
    return f"{tried} movimientos probados, 3 checkpoints"
```

## 3. `test_death_and_gameover`, el final
Donde hoy pulsa START y espera el título: guarda el estado, pon `crystals` = 7, pulsa START y `wait_play(g)`: `lives` = 3, `crystals` = 0, `checkpoint` = 2 y `px` > 2000. Carga el estado guardado, `g.e.press("SELECT", 90)`: estado TITLE.

## 4. `test_boss`, el final
Desde `g.e.press("START", 90)` hasta antes de `return note`: la victoria del primer mundo lleva al segundo. Antes de pulsar START pon `lives` = 5 y `crystals` = 7. Después `wait_play(g)`; `world` = 1, `checkpoint` = 0, `chr_bank` = 3, `boss_state` = 0, `lives` = 5 y `crystals` = 7 (se conservan); `g.run(60)` para que acabe el fundido; `states["world2"] = g.e.save()`; foto `"14_world2"`.

## 5. Tres pruebas nuevas, después de `test_boss`
`test_second_world`: `states["arena2"], tried = explore(g, states["world2"])`; `chr_bank` = 2 cuando el jefe ha salido (`g.run(100)` antes de mirarlo); foto `"15_boss2"`; devuelve la cuenta como la primera.

Cópiala tal cual (está probada):
```python
def test_second_world_retry(g, states):
    """En la catedral se reaparece y se continúa en su propia baliza."""
    e = g.e
    e.load(states["world2"])
    e["lives"] = 2
    g.die(checkpoint=2)
    x = e["px", 2]
    check(e["world"] == 1 and e["lives"] == 1 and 1500 < x < 1600, f"baliza 2: mundo {e['world']}, px={x}")
    hold(g, 40)
    check(e["grounded"] == 1 and e["hp"] == 16, "la baliza 2 no deja a Aria a salvo en el suelo")
    g.die()
    check(e["state"] == GAMEOVER, f"sin vidas no hay GAME OVER (estado {e['state']})")
    g.run(120)
    e.press("START", 10)
    wait_play(g)
    got = [e[k] for k in ("world", "checkpoint", "lives")]
    check(got == [1, 2, 3] and e["px", 2] == x, f"continuar en la catedral: {got}, px={e['px', 2]}")
```

`test_ending`: `g.e.load(states["arena2"])`; `check(g.e["boss_rage"] == 1, ...)`; `fight(g, cheat=True)`; estado VICTORY; `g.run(300)`; foto `"16_ending"`; `g.e.press("START", 90)`: estado TITLE; `g.e.press("START", 10)` y `wait_play(g)`: aquí va la comprobación de partida nueva que hoy está en `test_boss` (`fresh`), con `world` añadido a la lista y 0 como valor esperado.

Regístralas en la tupla de `main()` en su sitio.
