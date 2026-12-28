codigo=0 cortado=false turnos=21 segundos=441 error=false

Hecho. Resumen del trabajo:

**src/hud.asm** (`hud_status`)
- Comentario y `vram_open`: fila de 22 → 25 tiles (`ldy #25`).
- Sin jefe: 25 negros. Pausa: 8 + PAUSE(5) + 12. Surge: SURGE(6) + 8 celdas + 11 negros.
- Barra del jefe: 16 celdas de 3 puntos (`cmp #3`, `sbc #3`: llena ≥3, media 1-2, vacía 0). Termina con `rts` tras 9 letras + 16 celdas = 25 justos, sin llamar a `blanks`.

**src/sprites.asm** (`draw_boss`)
- Añadido `@hidden:` / `rts` justo antes de `@visible:`; las tres primeras ramas ocultan saltan ahí.
- Bloque de poses desde `@warn:` hasta `@frame:` copiado tal cual (nuevas ramas `@leap` con B_LEAP y `@rage` con B_RAGE, y `@shake` compartido). El bloque queda enlazado: `@shock` → `bne @warn`, y `@charge` conserva su `cmp #B_CHARGE` tras el salto de `@rage`.
- Final: `jsr draw_metasprite` / `@done:` / `rts` sustituido por `jmp draw_metasprite` (elimina la etiqueta `@done`, ya sin usos).

**README.md**
- Tabla: aguante 48 y descripción nueva (disparo a tres alturas, enfurecimiento a media vida con cielo rojo, menos pausa y salto).
- Consejos: añadidos el agacharse para el disparo a media altura y el derrape por debajo del salto; se mantiene lo demás.

**docs/ASSETS.md**: sin cambios (no menciona 24 puntos en barra ni jefe; el "24×32" es del arte de Aria).

Dudas: ninguna. No compilé ni probé (soy agente local); el coordinador debe construir la ROM y pasar el playtest, sobre todo por las ramas cercanas en `draw_boss` y el contador de 25 tiles del HUD.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

