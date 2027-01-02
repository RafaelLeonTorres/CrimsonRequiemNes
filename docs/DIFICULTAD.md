# Dificultad de los 14 jefes (DIF-01)

`python tests/dificultad.py` la vuelve a medir. Victorias del robot que falla el 50 % de las veces, 10 semillas (0 a 9), y duración media del combate. «Débil» es con la voz a la que el jefe es débil.

El robot no es una persona: sirve para comparar jefes entre sí y antes con después. Con 10 semillas, una o dos victorias de diferencia son ruido. La prueba con personas está en [QA_JUGADORES.md](QA_JUGADORES.md).

## Antes de las mejoras

| Jefe | EASY CRIMSON | EASY débil | NORMAL CRIMSON | NORMAL débil | HARD CRIMSON | HARD débil |
|---|---|---|---|---|---|---|
| 1 | 8/10 · 26 s | — | 1/10 · 18 s | — | 0/10 · 14 s | — |
| 2 | 7/10 · 18 s | 10/10 · 8 s | 2/10 · 14 s | 10/10 · 10 s | 0/10 · 10 s | 6/10 · 14 s |
| 3 | 8/10 · 21 s | 10/10 · 13 s | 2/10 · 18 s | 9/10 · 17 s | 0/10 · 10 s | 4/10 · 18 s |
| 4 | 6/10 · 46 s | 10/10 · 30 s | 1/10 · 35 s | 8/10 · 38 s | 0/10 · 21 s | 4/10 · 31 s |
| 5 | 8/10 · 23 s | 10/10 · 20 s | 1/10 · 20 s | 8/10 · 25 s | 0/10 · 12 s | 5/10 · 23 s |
| 6 | 10/10 · 21 s | 10/10 · 5 s | 2/10 · 21 s | 10/10 · 8 s | 0/10 · 14 s | 10/10 · 9 s |
| 7 | 7/10 · 21 s | 10/10 · 9 s | 1/10 · 19 s | 10/10 · 14 s | 1/10 · 12 s | 8/10 · 14 s |
| 8 | 10/10 · 26 s | — | 0/10 · 20 s | — | 0/10 · 15 s | — |
| 9 | 10/10 · 22 s | — | 1/10 · 19 s | — | 0/10 · 15 s | — |
| 10 | 8/10 · 64 s | — | 0/10 · 48 s | — | 0/10 · 31 s | — |
| 11 | 8/10 · 33 s | — | 2/10 · 30 s | — | 0/10 · 18 s | — |
| 12 | 8/10 · 29 s | 10/10 · 15 s | 1/10 · 30 s | 9/10 · 24 s | 0/10 · 16 s | 5/10 · 25 s |
| 13 | 10/10 · 15 s | 10/10 · 4 s | 3/10 · 15 s | 10/10 · 10 s | 1/10 · 11 s | 10/10 · 10 s |
| 14 | 10/10 · 52 s | — | 2/10 · 43 s | — | 0/10 · 24 s | — |

## Después (jefe 1 con 32 de vida y orden de ataques según la distancia en 1, 2, 5 y 6)

| Jefe | EASY CRIMSON | EASY débil | NORMAL CRIMSON | NORMAL débil | HARD CRIMSON | HARD débil |
|---|---|---|---|---|---|---|
| 1 | 9/10 · 17 s | — | 4/10 · 18 s | — | 0/10 · 14 s | — |
| 2 | 6/10 · 18 s | 10/10 · 8 s | 1/10 · 14 s | 10/10 · 10 s | 0/10 · 10 s | 6/10 · 14 s |
| 3 | 8/10 · 21 s | 10/10 · 13 s | 2/10 · 18 s | 9/10 · 17 s | 0/10 · 10 s | 4/10 · 18 s |
| 4 | 6/10 · 46 s | 10/10 · 30 s | 1/10 · 35 s | 8/10 · 38 s | 0/10 · 21 s | 4/10 · 31 s |
| 5 | 8/10 · 22 s | 10/10 · 20 s | 1/10 · 20 s | 9/10 · 24 s | 0/10 · 10 s | 7/10 · 21 s |
| 6 | 10/10 · 22 s | 10/10 · 5 s | 3/10 · 22 s | 10/10 · 9 s | 1/10 · 15 s | 10/10 · 9 s |
| 7 | 7/10 · 21 s | 10/10 · 9 s | 1/10 · 19 s | 10/10 · 14 s | 1/10 · 12 s | 8/10 · 14 s |
| 8 | 10/10 · 26 s | — | 0/10 · 20 s | — | 0/10 · 15 s | — |
| 9 | 10/10 · 22 s | — | 1/10 · 19 s | — | 0/10 · 15 s | — |
| 10 | 8/10 · 64 s | — | 0/10 · 48 s | — | 0/10 · 31 s | — |
| 11 | 8/10 · 33 s | — | 2/10 · 30 s | — | 0/10 · 18 s | — |
| 12 | 8/10 · 29 s | 10/10 · 15 s | 1/10 · 30 s | 9/10 · 24 s | 0/10 · 16 s | 5/10 · 25 s |
| 13 | 10/10 · 15 s | 10/10 · 4 s | 3/10 · 15 s | 10/10 · 10 s | 1/10 · 11 s | 10/10 · 10 s |
| 14 | 10/10 · 52 s | — | 2/10 · 43 s | — | 0/10 · 24 s | — |
