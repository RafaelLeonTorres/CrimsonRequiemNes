; La Centinela de Ámbar: rayo por columnas (se cambia de columna), disparo de cañón (se agacha) y suelo cargado (se salta).
HIT_X     = 4                     ; de pie
HIT_Y     = 4
HIT_W     = 24
HIT_H     = 44
TOUCH_X   = 5
TOUCH_Y   = 8
TOUCH_W   = 22
TOUCH_H   = 40
TOUCH_DMG = 4
STAND     = BOSS_FLOOR - 48
MAX_X     = MAX_CAM + 240 - 32

B_IDLE   = 2
B_SKY    = 3
B_STRIKE = 4
B_AIM    = 5
B_SHOT   = 6
B_HUM    = 7
B_FLOOR  = 8
B_GAP    = 9

SKY_TIME    = 36
STRIKE_TIME = 12
AIM_TIME    = 24
SHOT_TIME   = 24
HUM_TIME    = 48
FLOOR_TIME  = 24
GAP_TIME    = 22
ZAP_DMG     = 3
EB_SHOCK    = EB_OWN

; las x de la arena son su byte bajo
.assert (MAX_CAM & $FF) == 0

cols    = level_vars+0            ; 0 caen en las columnas pares, 1 en las impares
again   = level_vars+1            ; falta la segunda descarga
lit     = level_vars+2            ; paletas encendidas: 1 la 0, 2 la 1
amber_i = level_vars+3

; Ataques por turnos: en calma y en la segunda fase.
pattern:
    .byte B_SKY, B_AIM, B_HUM, B_SKY, B_AIM, B_HUM, B_AIM, B_SKY
    .byte B_HUM, B_SKY, B_AIM, B_HUM, B_SKY, B_HUM, B_AIM, B_SKY
; por estado, desde B_SKY
durations: .byte SKY_TIME, 0, AIM_TIME, 0, HUM_TIME
sounds:    .byte SFX_STORM, 0, SFX_CHARGE, 0, SFX_STEAM

bank_start:
    lda #V_THUNDER
    sta boss_elem
    lda #<(MAX_X-16)
    sta boss_x
    lda #>(MAX_X-16)
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    rts

bank_tick:
    lda boss_state
    beq @done
    bmi @off
    jsr @step
    jmp set_boxes
@off:
    lda #0                  ; la furia o la caída apagan el suelo
    jsr lights
    jmp set_boxes
@step:
    asl a
    tax
    lda steps-1,x
    pha
    lda steps-2,x
    pha
@done:
    rts
steps:
    .word b_intro-1, b_idle-1, b_sky-1, b_strike-1, b_aim-1, b_shot-1, b_hum-1, b_floor-1, b_gap-1

; Las dos cajas según la postura.
set_boxes:
    ldx #7
    lda boss_state
    bmi @copy
    cmp #B_HUM
    bcc @copy
    ldx #15
@copy:
    ldy #7
@each:
    lda boxes,x
    sta boss_hit,y
    dex
    dey
    bpl @each
    rts
boxes:
    .byte HIT_X, HIT_Y, HIT_W, HIT_H, TOUCH_X, TOUCH_Y, TOUCH_W, TOUCH_H
    .byte 4, 12, 24, 36, 5, 16, 22, 32      ; agachada

rest:
    lda #0
    jsr lights
    lda #B_IDLE
    sta boss_state
    lda boss_rage
    beq @calm
    lda #24                 ; furiosa: menos pausa
    bne @set
@calm:
    lda #48
@set:
    sta boss_timer
    rts

b_intro:
    jsr boss_gravity
    bcc @done
    lda boss_timer
    cmp #90
    bne @wait
    lda #20
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
@wait:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_idle:
    jsr boss_face
    jsr walk
    dec boss_timer
    bne @done
    lda boss_rage
    asl a
    asl a
    asl a
    ora boss_attack
    tax
    lda boss_attack
    clc
    adc #1
    and #7
    sta boss_attack
    lda pattern,x
    sta boss_state
    tax
    lda durations-B_SKY,x
    sta boss_timer
    lda sounds-B_SKY,x
    jsr play_sfx
    lda boss_state
    cmp #B_HUM
    bne @sky
    lda boss_rage
    sta again
    rts
@sky:
    cmp #B_SKY
    beq choose
@done:
    rts

; El rayo cae donde está Aria, salvo que la jefa le tape la única salida.
choose:
    jsr aria_col
    tax
    and #1
    sta cols
    lda boss_x
    clc
    adc #16
    jsr column
    cpx #0
    bne @right
    cmp #1
    beq @other
@done:
    rts
@right:
    cpx #4
    bne @done
    cmp #3
    bne @done
@other:
    lda #1
    sta cols
    rts

aria_col:
    lda px
    clc
    adc #PW/2
; A = x de la arena -> A = su columna de 48 px
column:
    ldy #$FF
    sec
@next:
    iny
    sbc #48
    bcs @next
    tya
    rts

; Un píxel cada dos cuadros: entre 88 y 120 de Aria, sin salir de 8 a 200.
walk:
    lda frame
    and #1
    bne @done
    lda boss_x
    clc
    adc #16
    sta tmp
    lda px
    clc
    adc #PW/2
    sec
    sbc tmp                 ; C=1: Aria a la derecha
    ror tmp+1               ; el bit 7 guarda de qué lado está
    bit tmp+1
    bmi @abs
    eor #$FF
    clc
    adc #1
@abs:
    cmp #88
    bcc @away
    cmp #121
    bcc @done
    bit tmp+1
    bmi @plus
    bpl @minus
@away:
    bit tmp+1
    bpl @plus
@minus:
    lda boss_x
    cmp #9
    bcc @done
    dec boss_x
    rts
@plus:
    lda boss_x
    cmp #200
    bcs @done
    inc boss_x
@done:
    rts

; A = paletas del suelo encendidas: 1 las columnas pares, 2 las impares. Solo toca la paleta si cambia.
lights:
    cmp lit
    beq @same
    sta lit
    ldx #1                  ; los tres colores de la paleta 0
    lsr a
    jsr @one
    ldx #5                  ; y los de la 1
    lda lit
    lsr a
    lsr a
    jsr @one
    lda #1
    sta pal_dirty
@same:
    rts
@one:
    bcs @on
    ldy #3
@off:
    lda pal_target,x
    sta pal_buf,x
    inx
    dey
    bne @off
    rts
@on:
    ldy #0
@bright:
    lda lit_colors,y
    sta pal_buf,x
    inx
    iny
    cpy #3
    bne @bright
    rts
lit_colors: .byte $08, $28, $38

b_sky:
    lda boss_timer
    and #8
    bne @dark
    ldx cols
    inx
    txa
    bne @set
@dark:
    lda #0
@set:
    jsr lights
    dec boss_timer
    bne @done
    lda #B_STRIKE
    ldx #STRIKE_TIME
    jmp charge_up
@done:
    rts

; A = estado, X = cuadros: cae la descarga
charge_up:
    sta boss_state
    stx boss_timer
    lda #8
    sta shake
    lda #SFX_ZAP
    jmp play_sfx

zap:
    lda #ZAP_DMG
    ldx #V_THUNDER
    jmp player_damage_by

b_strike:
    ldx cols
    inx
    txa
    jsr lights
    jsr aria_col
    and #1
    cmp cols
    bne @safe
    jsr zap
@safe:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_aim:
    dec boss_timer
    bne @done
    lda #B_SHOT
    sta boss_state
    lda #SHOT_TIME
    sta boss_timer
    jsr muzzle
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #143
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #>$0400
    ldx boss_dir
    beq @speed
    lda #>(-$0400)
@speed:
    sta tmp+1
    lda #EB_SHOCK
    jsr ebullet_spawn
    lda #SFX_BLAST
    jmp play_sfx
@done:
    rts

; A = x de la boca del cañón
muzzle:
    lda boss_dir
    beq @right
    lda boss_x
    sec
    sbc #8
    bcs @done
    lda #0
@done:
    rts
@right:
    lda boss_x
    clc
    adc #24
    rts

b_shot:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_hum:
    lda boss_timer
    and #8
    bne @dark
    lda #3
    bne @set
@dark:
    lda #0
@set:
    jsr lights
    dec boss_timer
    bne @done
    lda #B_FLOOR
    ldx #FLOOR_TIME
    jmp charge_up
@done:
    rts

b_floor:
    lda #3
    jsr lights
    lda grounded
    beq @air
    jsr zap
@air:
    dec boss_timer
    bne @done
    lda again
    beq @rest
    lda #0
    sta again
    lda #B_GAP
    sta boss_state
    lda #GAP_TIME
    sta boss_timer
    rts
@rest:
    jmp rest
@done:
    rts

b_gap:
    lda #0
    jsr lights
    dec boss_timer
    bne @done
    lda #B_FLOOR
    ldx #FLOOR_TIME
    jmp charge_up
@done:
    rts

bullets:                  ; daño, elemento, caja, marcas, dibujo
    .byte ZAP_DMG, V_THUNDER, 1, 4, 14, 6, BF_ANIM, MS_shock0

; por estado, desde B_INTRO
poses:
    .byte MS_boss_idle, MS_boss_idle, MS_boss_sky, MS_boss_sky, MS_boss_aim, MS_boss_aim
    .byte MS_boss_hum, MS_boss_hum, MS_boss_hum

bank_draw:
    ldy #MS_boss_idle
    ldx boss_state
    bmi @draw
    beq @draw
    ldy poses-1,x
@draw:
    jsr paint
    lda boss_state
    cmp #B_AIM
    bne @ray
    lda frame
    and #4
    beq @done
    jsr muzzle
    ldx #140
    ldy #MS_flare0
    jmp at
@ray:
    cmp #B_STRIKE
    bne @floor
    lda cols
    sta amber_i
@column:
    lda amber_i             ; 48 * columna + 20
    asl a
    asl a
    asl a
    asl a
    sta tmp
    asl a
    clc
    adc tmp
    adc #20
    ldx #32
    ldy #MS_boss_ray
    jsr at
    inc amber_i
    inc amber_i
    lda amber_i
    cmp #5
    bcc @column
    rts
@floor:
    cmp #B_FLOOR
    bne @done
    lda #4
    sta amber_i
@spark:
    lda amber_i
    asl a
    asl a
    asl a
    asl a
    sta tmp
    asl a
    clc
    adc tmp
    adc #8
    sta tmp
    lda frame
    and #31
    clc
    adc tmp
    ldx #160
    ldy #MS_glint0
    jsr at
    dec amber_i
    bpl @spark
@done:
    rts

; Pinta Y en la x A de la arena, altura X.
at:
    sta cx
    stx cy
    lda #>MAX_CAM
    sta cx+1
    lda #0
    sta cy+1
    tya
    pha
    jsr screen_pos
    pla
    tay
    jmp paint
