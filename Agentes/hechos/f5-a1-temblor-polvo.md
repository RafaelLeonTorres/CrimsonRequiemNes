<!-- pensar: 0 -->
# Encargo: temblor, polvo al caer y carga a ratos

Lee y cambia SOLO `src/play.asm` (`camera_scroll`) y `src/player.asm` (`player_move_y` y `player_shooting`), con Edit. No abras nada más. Otro agente cambia a la vez `src/sprites.asm` y `tools/audio.py`. El código que va aquí está probado: cópialo tal cual.

`defs.asm` ya está actualizado: variable nueva `view_x` (2 bytes), efecto `FX_DUST` = 4 y sonido `SFX_LAND`.

## 1. `src/play.asm`, `camera_scroll`
Hoy el temblor mueve el fondo pero no los sprites. La posición que se ve pasa a `view_x`, que usarán los dos. El cálculo de `cam_col` no cambia; desde el `lda cam_x` / `sta scroll_x` que viene después hasta el final de la rutina queda así:
```
    lda cam_x
    sta view_x
    lda cam_x+1
    sta view_x+1
    lda shake
    beq @done
    dec shake
    lda frame
    and #2
    beq @done
    lda view_x            ; temblor: 3 px hacia la izquierda
    sec
    sbc #3
    sta view_x
    bcs @done
    dec view_x+1
@done:
    lda view_x
    sta scroll_x
    lda view_x+1
    and #1
    sta scroll_nt
    rts
```

## 2. `src/player.asm`, `player_move_y`
En `@falling`, entre `bcc @air` y el `lda cy` que le sigue:
```
    lda grounded
    ora dead_timer
    ora arena_locked      ; en la arena la línea del suelo ya va llena de sprites
    bne @rest
    lda pvy+1             ; solo las caídas fuertes levantan polvo
    cmp #4
    bcc @rest
    lda cy
    pha
    lda cy+1
    pha
    jsr land_dust
    pla
    sta cy+1
    pla
    sta cy
@rest:
```
Y una rutina nueva justo después de `@pit:` / `jmp player_pit`, antes de `probe_x`:
```
; Dos nubes de polvo a los lados y un golpe sordo.
land_dust:
    lda cy
    and #$F0
    sec
    sbc #16
    sta cy
    lda px
    sec
    sbc #6
    sta cx
    lda px+1
    sbc #0
    sta cx+1
    lda #FX_DUST
    jsr fx_spawn
    lda #8
    jsr probe_x
    lda #FX_DUST
    jsr fx_spawn
    lda #SFX_LAND
    jmp play_sfx
```

## 3. `src/player.asm`, `player_shooting`
El sonido de carga ahora es corto y suena tres veces. Desde `@cue:` hasta el `jmp play_sfx` de `@charging` queda así:
```
@cue:
    lda charge
    cmp #CHARGE_FULL
    bcs @full
    cmp #CHARGE_SOUND
    bcc @done
    and #$0E              ; 20, 36 y 52: entre medias se oye la música
    cmp #4
    bne @done
    lda #SFX_CHARGE
    jmp play_sfx
@full:
    lda #SFX_READY
    jmp play_sfx
```
