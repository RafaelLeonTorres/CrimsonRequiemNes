<!-- pensar: 0 -->
# Encargo: pantallas del segundo mundo, continuar y jefe final

Lee y cambia SOLO `src/screens.asm` y `src/boss.asm`, con Edit. No abras nada más. Otro agente cambia a la vez `src/level.asm`, `src/play.asm`, `src/player.asm` y `src/objects.asm`.

Ya está hecho: `defs.asm` tiene `world` (0 bosque, 1 catedral). `new_game` lo pone a 0. `level_enter` carga el mundo actual.

Los textos usan `.text` y acaban en `$FF`; delante van los dos bytes de la dirección en la nametable; la pantalla son 32 columnas y la fila f, columna c es $2000 + f*32 + c. La lista de textos de una pantalla acaba en 0. Solo hay letras mayúsculas, cifras, `!` y espacio.

## 1. `src/screens.asm`: tarjeta de nivel
`intro_enter` muestra el texto del mundo actual. El de ahora (LEVEL 01 / THE AUTOMATON FOREST) para `world` = 0 y otro para `world` = 1: `LEVEL 02` en la misma posición y `THE IRON CATHEDRAL` centrado en la misma fila (18 letras: columna 7, o sea `$21, $A7`).

## 2. `src/screens.asm`: nivel superado
`victory_enter` se usa para los dos jefes:
- `world` = 0: textos nuevos `clear_text`: `LEVEL CLEAR` (11 letras) en la fila 5 columna 10 (`$20, $AA`), `THE IRON CATHEDRAL` en la fila 8 columna 7 (`$21, $07`), `AWAITS` en la fila 10 columna 13 (`$21, $4D`), y `CRYSTALS` y `PRESS START` donde los pone `victory_text`.
- `world` = 1: `victory_text` como ahora, pero con `THE BLACK SENTINEL` (18 letras, columna 7: `$21, $07`) en lugar de `THE CRIMSON SENTINEL`.
Lo demás (cristales, retrato, música, estado y espera) es igual para los dos.

## 3. `src/screens.asm`: continuar
- `gameover_text`: debajo de GAME OVER, en lugar de PRESS START: `START  CONTINUE` (15 caracteres, columna 8, fila 18: `$22, $48`) y `SELECT TITLE` (12 caracteres, columna 8, fila 20: `$22, $88`).
- `end_update`, pasado el tiempo de espera:
  - En `ST_GAMEOVER`: Start continúa; Select vuelve al título.
  - En `ST_VICTORY`: Start pasa al mundo siguiente si `world` = 0 (`inc world`, `checkpoint` = 0, `jsr fade_out`, `jmp intro_enter`; vidas y cristales se conservan) y vuelve al título si `world` = 1.
- Continuar: `lives` = `START_LIVES`, `crystals` = 0, `jsr fade_out` y `jmp intro_enter`. El mundo, la baliza y lo recogido se conservan. Pon el motivo en una línea.
- Actualiza el comentario de `end_update`.

## 4. `src/boss.asm`: el jefe del segundo mundo
Es el mismo jefe, negro y enfurecido desde el principio:
- `boss_start`: `boss_rage` = `world`: quítalo del bloque que pone variables a 0 y escríbelo aparte (`lda world` / `sta boss_rage`). El color del cielo es $0C si `world` = 0 y $06 si es 1. Si `world` = 1, además `lda #$00` / `sta pal_target+30` / `sta pal_buf+30` después de pintar el cielo: su rojo pasa a gris.
- `boss_pattern`: tercera fila de 8 para él: `B_LEAP, B_SHOOT, B_LEAP, B_SHOCK, B_WARN, B_LEAP, B_SHOOT, B_WARN`. En `b_idle`, la fila es `boss_rage` + `world` (0, 1 o 2): suma `world` a `boss_rage` antes de multiplicar por 8.
