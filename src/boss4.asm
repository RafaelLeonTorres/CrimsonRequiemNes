; La Centinela de Jade: picado (se aparta), vendaval con plumas (se agacha o se salta) y remolinos (se saltan).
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

B_IDLE    = 2
B_RISE    = 3
B_MARK    = 4
B_DIVE    = 5
B_STUCK   = 6
B_GALE    = 7
B_FEATHER = 8
B_SPIN    = 9
B_GYRE    = 10
B_DOWN    = 11

MARK_TIME  = 30
STUCK_TIME = 40
DOWN_TIME  = 80
GALE_TIME  = 30
SPIN_TIME  = 30
EB_FEATHER = EB_OWN
EB_GYRE    = EB_OWN + 1
TOP        = $10000 - 56          ; y por encima de la pantalla

; las x de la arena son su byte bajo
.assert (MAX_CAM & $FF) == 0

gale_order = level_vars+0         ; 1: la primera pluma es la baja
gyre_side  = level_vars+1         ; borde del primer remolino: 0 izquierda, 1 derecha
jade_i     = level_vars+2
streak_i   = level_vars+3
streak_d   = level_vars+4

; Ataques por turnos: en calma y en la segunda fase.
pattern:
    .byte B_RISE, B_GALE, B_SPIN, B_RISE, B_SPIN, B_GALE, B_RISE, B_SPIN
    .byte B_SPIN, B_RISE, B_GALE, B_RISE, B_SPIN, B_RISE, B_GALE, B_SPIN
; por estado, desde B_RISE
durations: .byte 0, 0, 0, 0, GALE_TIME, 0, SPIN_TIME
sounds:    .byte SFX_JUMP, 0, 0, 0, SFX_GUST, 0, SFX_WHIRL

bank_start:
    lda #V_WIND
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
    lda #0                  ; solo sopla mientras un ataque lo pide
    sta gust_dir
    lda boss_state
    beq @done
    bmi @fall
    jsr @step
    jmp set_boxes
@fall:
    jsr boss_gravity        ; si la furia lo pilla en el aire, baja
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
    .word b_intro-1, b_idle-1, b_rise-1, b_mark-1, b_dive-1, b_stuck-1
    .word b_gale-1, b_feather-1, b_spin-1, b_gyre-1, b_down-1

; Las dos cajas según la postura.
set_boxes:
    ldx #7
    lda boss_state
    bmi @copy
    cmp #B_STUCK
    bne @air
    ldx #23
    bne @copy
@air:
    cmp #B_DOWN
    beq @high
    cmp #B_RISE
    bcc @copy
    cmp #B_STUCK
    bcs @copy
@high:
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
    .byte 4, 0, 24, 48, 8, 4, 16, 44        ; en el aire
    .byte 4, 8, 24, 40, 5, 12, 22, 36       ; clavada

rest:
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
    lda durations-B_RISE,x
    sta boss_timer
    lda sounds-B_RISE,x
    jsr play_sfx
    lda boss_state
    cmp #B_SPIN
    bne @done
    ldx #0                  ; el primer remolino sale del borde más lejano a Aria
    lda px
    cmp #115
    bcs @side
    inx
@side:
    stx gyre_side
@done:
    rts

; Un especial de ICE la derriba en el aire: C=1.
shot_down:
    lda boss_flash
    cmp #21                 ; el golpe es de este cuadro
    bne @no
    lda boss_by
    cmp #V_ICE*2+1
    bne @no
    lda #0
    sta boss_vy
    sta boss_vy+1
    sta boss_ysub
    lda #B_DOWN
    sta boss_state
    sec
    rts
@no:
    clc
    rts

b_rise:
    jsr shot_down
    bcs @done
    lda boss_y
    sec
    sbc #4
    sta boss_y
    lda boss_y+1
    sbc #0
    sta boss_y+1
    bpl @done
    lda boss_y
    cmp #<TOP
    beq @top
    bcs @done
@top:
    lda #<TOP
    sta boss_y
    lda px                  ; encima de Aria: px + 5 - 16
    sec
    sbc #11
    bcs @left
    lda #0
@left:
    cmp #<MAX_X
    bcc @set
    lda #<MAX_X
@set:
    sta boss_x
    lda #B_MARK
    sta boss_state
    lda #MARK_TIME
    sta boss_timer
    lda #SFX_ALERT
    jmp play_sfx
@done:
    rts

b_mark:
    dec boss_timer
    bne @done
    lda #B_DIVE
    sta boss_state
@done:
    rts

b_dive:
    jsr shot_down
    bcs dive_done
    lda boss_y
    clc
    adc #6
    sta boss_y
    lda boss_y+1
    adc #0
    sta boss_y+1
    bne dive_done
    lda boss_y
    cmp #STAND
    bcc dive_done
    lda #STAND
    sta boss_y
    lda #STUCK_TIME
; A = cuadros que se queda clavada
stick:
    sta boss_timer
    lda #B_STUCK
    sta boss_state
    lda #12
    sta shake
    lda #SFX_SLAM
    jmp play_sfx
dive_done:
    rts

b_stuck:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_down:
    jsr boss_gravity
    bcc @done
    lda #DOWN_TIME
    jmp stick
@done:
    rts

; El viento sopla desde ella hacia donde mira.
blow:
    lda boss_dir
    clc
    adc #1
    sta gust_dir
    rts

b_gale:
    jsr blow
    dec boss_timer
    bne @done
    lda #B_FEATHER
    sta boss_state
    lda #96
    sta boss_timer
    lda gale_order
    eor #1
    sta gale_order
@done:
    rts

b_feather:
    jsr blow
    dec boss_timer
    beq @rest
    lda boss_timer
    ldx gale_order
    cmp #95
    beq feather
    cmp #47
    bne @done
    txa
    eor #1
    tax
    jmp feather
@rest:
    jmp rest
@done:
    rts

; X = 1 la baja, 0 la alta
feather:
    lda #148
    cpx #0
    beq @height
    lda #160
@height:
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #>MAX_CAM
    sta cx+1
    lda boss_dir
    beq @right
    lda boss_x
    sec
    sbc #8
    bcs @left
    lda #0
@left:
    sta cx
    lda #>(-$0300)
    bne @spawn
@right:
    lda boss_x
    clc
    adc #24
    sta cx
    lda #>$0300
@spawn:
    sta tmp+1
    lda #EB_FEATHER
    jsr ebullet_spawn
    lda #SFX_BLADE
    jmp play_sfx

b_spin:
    dec boss_timer
    bne @done
    lda #B_GYRE
    sta boss_state
    lda #48
    ldx boss_rage
    beq @set
    lda #98
@set:
    sta boss_timer
@done:
    rts

b_gyre:
    dec boss_timer
    beq @rest
    lda boss_timer
    cmp #97                 ; solo llega a verlo furiosa
    beq @first
    cmp #47
    bne @done
    lda boss_rage
    bne @second
    lda boss_x              ; en calma sale de ella
    clc
    adc #8
    ldx boss_dir
    jmp gyre
@first:
    ldx gyre_side
    jmp @edge
@second:
    lda gyre_side
    eor #1
    tax
@edge:
    lda #0                  ; del borde izquierdo hacia la derecha
    cpx #0
    beq @go
    lda #224
@go:
    jmp gyre
@rest:
    jmp rest
@done:
    rts

; A = x, X = 0 hacia la derecha o 1 hacia la izquierda
gyre:
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_FLOOR-32
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #>$0200
    cpx #0
    beq @speed
    lda #>(-$0200)
@speed:
    sta tmp+1
    lda #EB_GYRE
    jsr ebullet_spawn
    lda #SFX_WHIRL
    jmp play_sfx

bullets:                  ; daño, elemento, caja, marcas, dibujo
    .byte 3, V_WIND, 2, 5, 12, 5, BF_FLIP, MS_feather0
    .byte 3, V_WIND, 2, 2, 12, 30, BF_GROUND|BF_ANIM, MS_gyre0

; por estado, desde B_INTRO
poses:
    .byte MS_boss_idle, MS_boss_idle, MS_boss_dive, MS_boss_dive, MS_boss_dive, MS_boss_stuck
    .byte MS_boss_gale, MS_boss_gale, MS_boss_spin0, MS_boss_spin0, MS_boss_dive

bank_draw:
    ldy #MS_boss_idle
    ldx boss_state
    bmi @draw
    beq @draw
    ldy poses-1,x
    cpx #B_SPIN
    beq @spin
    cpx #B_GYRE
    bne @draw
@spin:
    lda frame
    and #4
    beq @draw
    ldy #MS_boss_spin1
@draw:
    jsr paint
    lda boss_state
    cmp #B_MARK
    beq @under
    cmp #B_DIVE
    beq @under
    cmp #B_SPIN
    beq @first
    cmp #B_GYRE
    bne @wind
    lda boss_timer          ; entre 48 y 77 avisa el segundo remolino
    sec
    sbc #48
    cmp #30
    bcs @wind
    lda boss_rage
    beq @wind
    lda gyre_side
    eor #1
    jmp @side
@first:
    lda boss_rage
    beq @wind
    lda gyre_side
@side:
    tax
    beq @at                 ; A = 0: el borde izquierdo
    lda #224
    bne @at
@under:
    lda boss_x
    clc
    adc #8
@at:
    jsr mark
@wind:
    lda gust_dir
    beq @done
    sta streak_d
    lda #3
    sta streak_i
@streak:
    lda #0
    sta spr_x+1
    sta spr_y+1
    lda #$20
    sta spr_flip
    lda #$FF
    sta spr_pal
    ldx streak_i
    lda frame               ; 4 px por cuadro
    asl a
    asl a
    clc
    adc streak_x,x
    ldy streak_d
    dey
    beq @right
    eor #$FF
@right:
    sta spr_x
    lda streak_y,x
    sta spr_y
    ldy #MS_wind0
    jsr paint
    dec streak_i
    bpl @streak
@done:
    rts
streak_x: .byte 0, 150, 60, 210
streak_y: .byte 60, 96, 140, 186

; La marca del suelo en la x A de la arena, parpadeando.
mark:
    sta cx
    lda frame
    and #4
    beq @done
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_FLOOR-16
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    ldy #MS_boss_mark
    jmp paint
@done:
    rts
