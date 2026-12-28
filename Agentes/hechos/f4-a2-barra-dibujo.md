<!-- pensar: 0 -->
# Encargo: barra y dibujo del jefe de la fase 4

Lee `src/hud.asm`, `src/sprites.asm` (solo `draw_boss`, busca la etiqueta) y, para consultar nombres, `src/defs.asm`. Cambia SOLO `src/hud.asm`, `src/sprites.asm`, `README.md` y `docs/ASSETS.md`, con Edit. Otro agente cambia a la vez `src/boss.asm`: no lo abras.

`defs.asm` ya está actualizado: `BOSS_HP` = 48 y estados nuevos `B_LEAP` = 7 (salto) y `B_RAGE` = 8 (cambio de fase); `B_DYING` = 9 y `B_DEAD` = 10.

## 1. `src/hud.asm`, `hud_status`
La barra pasa de 12 celdas de 2 puntos a 16 celdas de 3 puntos (llena con 3 o más, media con 1 o 2, vacía con 0), así que la fila pasa de 22 a 25 tiles:
- `ldy #25` en `vram_open` y el comentario.
- Sin jefe: 25 negros. Pausa: 8 negros, PAUSE y 12 negros. Surge: 6 + 8 + 11 negros.
- Jefe: 9 letras + 16 celdas = 25 justos: termina con `rts`, sin llamar a `blanks` (con X = 0 escribiría 256).

## 2. `src/sprites.asm`, `draw_boss`
1. Las tres primeras ramas a `@done` quedarán lejos: pon `@hidden:` / `rts` justo antes de `@visible:` y que salten ahí (la última pasa a ser `beq @visible`). El final, `jsr draw_metasprite` / `@done:` / `rts`, queda en `jmp draw_metasprite`.
2. Las poses: desde `@warn:` hasta `@frame:` queda así (probado, cópialo tal cual):
```
@warn:
    cmp #B_WARN
    bne @leap
    ldx #3
    bne @shake
@leap:
    cmp #B_LEAP
    bne @rage
    ldx #2
    lda boss_timer
    cmp #24
    bcc @frame
    bne @shake
    inx                   ; en el aire
    bne @frame
@rage:
    cmp #B_RAGE
    bne @charge
    ldx #2
    lda frame
    and #8
    beq @shake
    dex
@shake:
    lda frame             ; tiembla cuando avisa
    and #2
    beq @frame
    inc spr_x
    bne @frame
    inc spr_x+1
    jmp @frame
@charge:
    cmp #B_CHARGE
    bne @frame
    ldx #3
@frame:
```

## 3. `README.md`
- Tabla de enemigos, The Crimson Sentinel: aguante 48. Disparo a tres alturas, onda de choque por el suelo y embestida. A media vida se enfurece: el cielo se vuelve rojo, ataca con menos pausa y salta hacia Aria.
- "Consejos para el jefe": añade que el disparo a media altura se esquiva agachándose y que el salto se esquiva derrapando por debajo. No quites lo que ya dice.

## 4. `docs/ASSETS.md`
Si algún texto dice que la barra o el jefe tienen 24 puntos, corrígelo a 48. Si no hay ninguno, no lo toques.
