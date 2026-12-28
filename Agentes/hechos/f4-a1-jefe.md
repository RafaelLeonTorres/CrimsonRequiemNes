<!-- pensar: 0 -->
# Encargo: segunda fase del jefe en `src/boss.asm`

Lee `src/boss.asm` y cambia SOLO ese archivo, con Edit, un cambio por apartado y en este orden. No abras nada más. El código que va aquí está probado: cópialo tal cual.

`defs.asm` ya está actualizado: `BOSS_HP` = 48, estados nuevos `B_LEAP` = 7 y `B_RAGE` = 8 (`B_DYING` pasa a 9 y `B_DEAD` a 10), y variables nuevas `boss_rage` (1 = segunda fase), `boss_xsub` y `boss_vx` (2 bytes, 8.8 con signo).

## 1. Tablas
- `boss_table`: entre `b_charge-1` y `b_dying-1` van `b_leap-1` y `b_rage-1`.
- `boss_pattern`: dos filas de 8, la segunda para la furia, y `BOSS_PATTERN_LEN` = 8. Debajo, la tabla `volley`:
```
boss_pattern:
    .byte B_SHOOT, B_SHOCK, B_WARN, B_SHOOT, B_WARN, B_SHOCK, B_SHOOT, B_SHOCK
    .byte B_LEAP, B_SHOOT, B_LEAP, B_WARN, B_SHOCK, B_LEAP, B_SHOOT, B_WARN
BOSS_PATTERN_LEN = 8
; alturas sobre boss_y: 36 bajo (se salta), 8 alto (no saltes), 22 medio (agáchate)
volley:
    .byte 36, 8, 36
    .byte 22, 36, 22
```
- Primera línea del archivo: ahora son cuatro ataques (disparo, onda de choque, embestida y salto) y a media vida se enfurece.

## 2. `boss_start`
- El bucle `@dark` que pinta el color de fondo sale a una rutina propia `boss_sky`, justo antes de `boss_start` (A = color; escribe `pal_target` y `pal_buf` en 28, 24, ..., 0, pone `pal_dirty` = 1 y `rts`). `boss_start` empieza con `lda #$0C` y `jsr boss_sky`; `arena_locked` y `boss_dir` siguen valiendo 1.
- Pon a 0 también `boss_rage`, `boss_xsub`, `boss_vx` y `boss_vx+1`, donde ya se pone a 0 `boss_flash`.

## 3. `boss_idle_start`
La pausa depende de `boss_rage` y no de la vida: 24 si es 1, 48 si es 0.

## 4. `b_idle`
Desde `ldx boss_attack` hasta `stx boss_attack` (incluida la etiqueta `@keep`) queda así, y sigue con `cmp #B_SHOOT` como ahora:
```
    lda boss_rage         ; la segunda fila es la de la furia
    asl a
    asl a
    asl a
    ora boss_attack
    tax
    lda boss_attack
    clc
    adc #1
    and #BOSS_PATTERN_LEN-1
    sta boss_attack
    lda boss_pattern,x
    sta boss_state
```
En `@warn`, `boss_timer` = 44 si A es `B_LEAP` y 40 si no.

## 5. `b_shoot`
Sustituye desde `lda boss_timer` / `cmp #72` hasta `@shot:` / `clc` / `adc boss_y` por:
```
    ldx #0
    lda boss_timer
    cmp #72
    beq @shot
    inx
    cmp #48
    beq @shot
    inx
    cmp #24
    beq @shot
    rts
@shot:
    lda boss_attack       ; las dos series se alternan
    lsr a
    bcc @first
    inx
    inx
    inx
@first:
    lda volley,x
    clc
    adc boss_y
```
Cambia el comentario de la rutina: tres disparos, con las alturas de `volley`.

## 6. `b_shock`: una sola onda
Al caer lanza solo la onda que va hacia `boss_dir` (hoy lanza las dos): si `boss_dir` = 1, la izquierda; si es 0, la derecha. Conserva la posición y la velocidad de cada una y deja un solo `jsr ebullet_spawn`.

## 7. `b_leap` y `b_rage`, nuevas, entre `b_charge` y `b_dying`
```
; 44..24 avisa agachado, 24 en el aire, 23..0 descansa.
b_leap:
    lda boss_timer
    cmp #24
    beq @air
    dec boss_timer
    bne @landed
    jmp boss_idle_start
@landed:
    lda boss_timer
    cmp #24
    bne @done
    jsr boss_face
    lda #<(-$0500)
    sta boss_vy
    lda #>(-$0500)
    sta boss_vy+1
    lda #0
    sta boss_xsub
    lda px                ; tmp = centro de Aria - centro del jefe
    sec
    sbc boss_x
    sta tmp
    lda px+1
    sbc boss_x+1
    sta tmp+1
    lda tmp
    sec
    sbc #11
    sta tmp
    bcs @sign
    dec tmp+1
@sign:
    lda boss_dir
    beq @range
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
    sta tmp+1
@range:
    lda tmp+1
    bne @cap
    lda tmp
    cmp #128
    bcc @speed
@cap:
    lda #128
@speed:                   ; vx = distancia * 6 / 256: cae donde estaba Aria
    sta tmp
    lda #0
    sta tmp+1
    asl tmp
    rol tmp+1
    lda tmp
    ldx tmp+1
    asl a
    rol tmp+1
    clc
    adc tmp
    sta boss_vx
    txa
    adc tmp+1
    sta boss_vx+1
    lda boss_dir
    beq @done
    lda #0
    sec
    sbc boss_vx
    sta boss_vx
    lda #0
    sbc boss_vx+1
    sta boss_vx+1
@done:
    rts
@air:
    ldx #0
    lda boss_vx+1
    bpl @move
    dex
@move:
    lda boss_xsub
    clc
    adc boss_vx
    sta boss_xsub
    lda boss_x
    adc boss_vx+1
    sta boss_x
    txa
    adc boss_x+1
    sta boss_x+1
    lda boss_x
    cmp #<BOSS_MIN_X
    lda boss_x+1
    sbc #>BOSS_MIN_X
    bcs @max
    lda #<BOSS_MIN_X
    sta boss_x
    lda #>BOSS_MIN_X
    sta boss_x+1
@max:
    lda boss_x
    cmp #<BOSS_MAX_X
    lda boss_x+1
    sbc #>BOSS_MAX_X
    bcc @fall
    lda #<BOSS_MAX_X
    sta boss_x
    lda #>BOSS_MAX_X
    sta boss_x+1
@fall:
    jsr boss_gravity
    bcc @done
    lda #12
    sta shake
    lda #23
    sta boss_timer
    lda #SFX_SLAM
    jmp play_sfx

b_rage:
    jsr boss_gravity      ; puede empezar en el aire
    lda #2
    sta shake
    dec boss_timer
    beq @over
    ldy #$0C
    lda boss_timer
    and #4
    beq @sky
    ldy #$06
@sky:
    tya
    jmp boss_sky
@over:
    lda #$06              ; el cielo se queda rojo
    jsr boss_sky
    jmp boss_idle_start
```

## 8. Daño
- `boss_box`: el límite `cmp #B_DYING` pasa a `cmp #B_RAGE`: enfureciéndose no recibe daño.
- El bucle que borra las 5 balas en `boss_damage` sale a una rutina `clear_ebullets` al final del archivo (`lda #0`, `ldx #4`, bucle, `rts`), y `@die` la llama.
- `boss_damage`, después de `sta boss_hp` (sigue vivo), en lugar de `lda #SFX_HIT` / `jmp play_sfx`:
```
    ldx boss_rage
    bne @hit
    cmp #BOSS_HP/2+1
    bcs @hit
    inc boss_rage         ; a media vida se enfurece
    stx boss_attack
    jsr clear_ebullets
    lda #B_RAGE
    sta boss_state
    lda #60
    sta boss_timer
    lda #SFX_BLAST
    jmp play_sfx
@hit:
    lda #SFX_HIT
    jmp play_sfx
```

Relee el archivo una vez al terminar y comprueba que no queda ninguna etiqueta `@` repetida dentro de una misma rutina.
