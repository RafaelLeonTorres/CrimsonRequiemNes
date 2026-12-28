codigo=0 cortado=false turnos=15 segundos=397 error=false

Hecho. Resumen del cambio en `tests/playtest.py`:

- **Ayuda `wait_play`** añadida antes de las pruebas de recorrido, tal cual el encargo.
- **`test_level_completable` → `explore(g, start)`**: mismo cuerpo, arranca de `g.e.load(start)`, y al ver el jefe comprueba las 3 balizas y devuelve `(save(), tried)` sin foto ni `states`. Nueva `test_level_completable` que la llama con `states["start"]`, guarda `states["arena"]`, corre 100 cuadros y toma `10_boss`.
- **`test_death_and_gameover`**: tras GAME OVER guarda el estado, pone `crystals`=7, START + `wait_play` y comprueba `lives`=3, `crystals`=0, `checkpoint`=2 y `px`>2000; recarga y SELECT lleva al título.
- **`test_boss`**: tras la victoria del mundo 1 pone `lives`=5 y `crystals`=7, START + `wait_play`; comprueba `world`=1, `checkpoint`=0, `chr_bank`=3, `boss_state`=0 y que se conservan vidas/cristales; fundido de 60 cuadros, `states["world2"]` y foto `14_world2`. La comprobación `fresh` sale de aquí.
- **Tres pruebas nuevas** tras `test_boss`: `test_second_world` (explore desde `world2`, `chr_bank`=2 tras 100 cuadros, foto `15_boss2`), `test_second_world_retry` (copiada tal cual) y `test_ending` (`boss_rage`=1, fight con cheat, VICTORY, foto `16_ending`, START al título y partida nueva con `world`=0).
- **Registro en `main()`**: las tres nuevas entre `test_boss` y `test_double_ko`.

Dudas: no puedo compilar ni ejecutar; el coordinador debe verificar que la ROM ya implementa el flujo de mundos (否则 estas pruebas fallarán). Todas las líneas quedan por debajo de 120 caracteres.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

