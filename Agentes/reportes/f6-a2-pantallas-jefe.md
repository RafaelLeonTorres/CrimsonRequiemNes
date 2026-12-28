codigo=0 cortado=false turnos=26 segundos=583 error=false

Hecho. Resumen del trabajo:

**src/screens.asm**
- `intro_text2` (LEVEL 02 / THE IRON CATHEDRAL en `$21,$4C` y `$21,$A7`); `intro_enter` elige la lista según `world` con X/Y temporales antes de guardar en `ptr`.
- Textos nuevos: `clear_text` (LEVEL CLEAR, THE IRON CATHEDRAL, AWAITS, CRYSTALS, PRESS START) y `victory_text1` (igual que `victory_text` pero THE BLACK SENTINEL en `$21,$07`). `victory_text` queda como estaba. `victory_enter` elige la lista según `world`; cristales, retrato, música y temporizadores sin cambios.
- `gameover_text`: START  CONTINUE (`$22,$48`) y SELECT TITLE (`$22,$88`).
- `end_update`: Start en GAME OVER continúa (`lives` = START_LIVES, `crystals` = 0, fade, `jmp intro_enter`; el mundo y la baliza se conservan); Start en VICTORY pasa al mundo 1 (`inc world`, checkpoint a 0 por LDA#0+STA, fade, `jmp intro_enter`) o va al título si ya era 1; Select solo en GAME OVER vuelve al título. Comentario actualizado.

**src/boss.asm**
- Tercera fila en `boss_pattern`: B_LEAP, B_SHOOT, B_LEAP, B_SHOCK, B_WARN, B_LEAP, B_SHOOT, B_WARN.
- `boss_start`: cielo `$0C`/`$06` según `world`; si es 1, tras `boss_sky` pone a 0 `pal_target+30` y `pal_buf+30`. `boss_rage` = `world` fuera del bloque de ceros.
- `b_idle`: fila = (`boss_rage` + `world`) * 8 (suma antes de los tres `asl`).

Dudas: no toqué el salto en Select durante la espera de VICTORY (no se pide); Select solo actúa tras el timer y en GAME OVER. No compilé ni probé; el coordinador debe construir y pasar pruebas.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

