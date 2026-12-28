codigo=0 cortado=false turnos=9 segundos=352 error=false

Hecho. Cambios solo en `tests/playtest.py`:

- Añadida la ayuda `put_enemy` justo después de `stand_at`, tal cual el encargo.
- Nuevas pruebas, todas con `stand_at(g, states, 170)` primero y bucles propios con `g.run(1, ...)` (sin `hold`, que borra enemigos): `test_drone_dive` (aviso de 18–21 cuadros, daño en el picado, regreso a patrulla con `o_y` entre 86 y 114), `test_turret_warning` (apunte por `o_xsub` antes de la bala), `test_walker_direction` (orientación del andante inicial y del que aparece al acercarse desde 760, con `spawn_state` a 0), `test_guard_shield` (escudo de frente, cargado que lo rompe sin daño, disparo sin escudo, y por la espalda) y `test_loot_falls` (cristal que cae a y=160 y desaparece).
- Las cinco registradas en la tupla de `main()` después de `test_items`.

Dudas: no he podido compilar ni ejecutar (el coordinador lo hace); los umbrales de tiempos y el `o_state` del guardián tras el disparo por la espalda siguen lo indicado en el encargo.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

