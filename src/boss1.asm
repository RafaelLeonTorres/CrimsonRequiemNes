; El centinela: 32x48, cuatro ataques (disparo, onda de choque, embestida y salto). A media vida se enfurece.
HIT_X     = 4                     ; caja que recibe daño
HIT_Y     = 4
HIT_W     = 24
HIT_H     = 44
TOUCH_X   = 5                     ; caja que lo hace, y cuánto
TOUCH_Y   = 8
TOUCH_W   = 22
TOUCH_H   = 40
TOUCH_DMG = 4
EASE_REST = 8             ; cuadros más de descanso en EASY y NORMAL
EASE_WARN = 16            ; y antes del primer disparo, que es lo que más pega
STAND     = BOSS_FLOOR - 48       ; y con los pies en el suelo
MAX_X     = MAX_CAM + 240 - 32

B_IDLE   = 2
B_SHOOT  = 3
B_SHOCK  = 4
B_WARN   = 5
B_CHARGE = 6
B_LEAP   = 7          ; salto hacia Aria: se pasa por debajo derrapando

; Ataques por turnos: en calma y furioso.
pattern:
    .byte B_SHOOT, B_SHOCK, B_WARN, B_SHOOT, B_WARN, B_SHOCK, B_SHOOT, B_SHOCK
    .byte B_LEAP, B_SHOOT, B_LEAP, B_WARN, B_SHOCK, B_LEAP, B_SHOOT, B_WARN
    .byte B_LEAP, B_SHOCK, B_SHOOT, B_LEAP, B_SHOCK, B_WARN, B_LEAP, B_SHOOT      ; furia con Aria cerca
PATTERN_LEN = 8
; alturas sobre boss_y: 36 bajo (se salta), 8 alto (no saltes), 22 medio (agáchate)
volley:
    .byte 36, 8, 36
    .byte 22, 36, 22

bank_start:
    lda dif
    cmp #2                ; HARD
    beq @life
    lda #32               ; en EASY y NORMAL, menos vida: es el primer combate y solo hay CRIMSON
    jsr boss_life
@life:
    lda #$0C              ; la arena se oscurece
    jsr boss_sky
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
    bmi @fall
    asl a
    tax
    lda steps-1,x
    pha
    lda steps-2,x
    pha
@done:
    rts
@fall:                    ; la furia y la caída pueden pillarlo en el aire
    jmp boss_gravity
steps:
    .word b_intro-1, b_idle-1, b_shoot-1, b_shock-1, b_warn-1, b_charge-1, b_leap-1

rest:
    lda #B_IDLE
    sta boss_state
    lda boss_rage
    beq @calm
    lda #24               ; furioso: menos pausa
    bne @set
@calm:
    lda #48
@set:
    ldx dif
    cpx #2                ; HARD
    beq @store
    adc #EASE_REST        ; C=0 tras el cpx
@store:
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
    jsr boss_turn
    lda boss_attack
    clc
    adc #1
    and #PATTERN_LEN-1
    sta boss_attack
    lda pattern,x
    sta boss_state
    cmp #B_SHOOT
    bne @shock
    lda #96
    ldx dif
    cpx #2                ; HARD
    beq @shoot
    lda #96+EASE_WARN
@shoot:
    sta boss_timer
    rts
@shock:
    cmp #B_SHOCK
    bne @warn
    lda #0
    sta boss_timer
    lda #<(-$0500)
    sta boss_vy
    lda #>(-$0500)
    sta boss_vy+1
    rts
@warn:
    cmp #B_LEAP           ; el salto avisa un poco más
    beq @leapwarn
    lda #40
    bne @setwarn
@leapwarn:
    lda #44
@setwarn:
    sta boss_timer
@done:
    rts

; Tres disparos, con las alturas de volley.
b_shoot:
    dec boss_timer
    bne @fire
    jmp rest
@fire:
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
    sta cy
    lda #$80              ; vx = 2.5
    sta tmp
    lda #2
    sta tmp+1
    lda #0
    sta tmp+2
    sta tmp+3
    lda boss_dir
    beq @right
    lda #<(-$0280)
    sta tmp
    lda #>(-$0280)
    sta tmp+1
    lda boss_x
    sec
    sbc #6
    sta cx
    lda boss_x+1
    sbc #0
    sta cx+1
    jmp @spawn
@right:
    lda boss_x
    clc
    adc #30
    sta cx
    lda boss_x+1
    adc #0
    sta cx+1
@spawn:
    lda #EB_ORB
    jsr ebullet_spawn
    lda #SFX_ENEMY_SHOT
    jmp play_sfx

b_shock:
    jsr boss_gravity
    bcc @done
    lda boss_timer
    bne @after
    lda #16
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
    lda #BOSS_FLOOR-16
    sta cy
    lda #0                ; solo la onda que va hacia Aria
    sta tmp
    sta tmp+2
    sta tmp+3
    lda boss_dir
    bne @left
    lda #2                ; derecha
    sta tmp+1
    lda boss_x
    clc
    adc #24
    sta cx
    lda boss_x+1
    adc #0
    sta cx+1
    jmp @wave
@left:
    lda #<(-2)            ; izquierda
    sta tmp+1
    lda boss_x
    sec
    sbc #8
    sta cx
    lda boss_x+1
    sbc #0
    sta cx+1
@wave:
    lda #EB_WAVE
    jsr ebullet_spawn
    lda #36
    sta boss_timer
    rts
@after:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_warn:
    dec boss_timer
    bne @done
    lda #B_CHARGE
    sta boss_state
@done:
    rts

b_charge:
    lda boss_dir
    bne @left
    lda boss_x
    clc
    adc #3
    sta boss_x
    lda boss_x+1
    adc #0
    sta boss_x+1
    lda boss_x
    cmp #<MAX_X
    lda boss_x+1
    sbc #>MAX_X
    bcc @done
    lda #<MAX_X
    sta boss_x
    lda #>MAX_X
    sta boss_x+1
    jmp @stop
@left:
    lda boss_x
    sec
    sbc #3
    sta boss_x
    lda boss_x+1
    sbc #0
    sta boss_x+1
    lda boss_x
    cmp #<BOSS_MIN_X
    lda boss_x+1
    sbc #>BOSS_MIN_X
    bcs @done
    lda #<BOSS_MIN_X
    sta boss_x
    lda #>BOSS_MIN_X
    sta boss_x+1
@stop:
    lda #12
    sta shake
    jmp rest
@done:
    rts

; 44..24 avisa agachado, 24 en el aire, 23..0 descansa.
b_leap:
    lda boss_timer
    cmp #24
    beq @air
    dec boss_timer
    bne @landed
    jmp rest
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
    cmp #<MAX_X
    lda boss_x+1
    sbc #>MAX_X
    bcc @fall
    lda #<MAX_X
    sta boss_x
    lda #>MAX_X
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

bullets:

bank_draw:
    ldy #MS_boss_slam     ; la furia alterna golpe y disparo
    lda boss_state
    bmi @rage
    cmp #B_SHOCK
    beq @draw
    ldy #MS_boss_shoot
    cmp #B_SHOOT
    beq @draw
    ldy #MS_boss_charge
    cmp #B_CHARGE
    beq @draw
    cmp #B_WARN
    beq @shake
    cmp #B_LEAP
    beq @leap
    ldy #MS_boss_idle
@draw:
    jmp paint
@leap:
    lda boss_timer
    cmp #24
    beq @draw             ; en el aire, la pose de la embestida
    ldy #MS_boss_slam
    bcc @draw
    bcs @shake
@rage:
    cmp #B_RAGE
    bne @fallen
    lda frame
    and #8
    beq @shake
    ldy #MS_boss_shoot
@shake:                   ; tiembla cuando avisa
    lda frame
    and #2
    beq @draw
    inc spr_x
    bne @draw
    inc spr_x+1
    jmp @draw
@fallen:
    ldy #MS_boss_idle
    jmp paint
