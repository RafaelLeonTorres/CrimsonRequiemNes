; La Centinela de Jade: vuela en ochos. Picado (se aparta), succión (se corre hacia fuera), media luna (se agacha o se salta) y,
; furiosa, dos tornados (se saltan o se esperan en el medio).
HIT_X     = 4                     ; en el aire
HIT_Y     = 0
HIT_W     = 24
HIT_H     = 56                    ; 8 px más que el dibujo: desde el suelo se le llega
TOUCH_X   = 8
TOUCH_Y   = 4
TOUCH_W   = 16
TOUCH_H   = 36
TOUCH_DMG = 4
STAND     = BOSS_FLOOR - 48
MAX_X     = MAX_CAM + 240 - 32

B_IDLE    = 2
B_RISE    = 3
B_MARK    = 4
B_DIVE    = 5
B_STUCK   = 6
B_DOWN    = 7
B_CENTER  = 8
B_OPEN    = 9
B_SUCK    = 10
B_WIND    = 11
B_BLADE   = 12
B_TWIST   = 13                    ; no es un estado: los tornados van por su cuenta mientras ella sigue

FLY_REST   = 56
FURY_REST  = 32
MARK_TIME  = 30
STUCK_TIME = 40
DOWN_TIME  = 80
OPEN_TIME  = 30
SUCK_TIME  = 90
WIND_TIME  = 24
WARN_TIME  = 30
PULL       = $C0                  ; lo que aspira, en 256avos de píxel por cuadro
MID_X      = 112                  ; el centro del ocho (boss_x en la arena) y su altura
MID_Y      = 40
HIGH_Y     = MID_Y                ; desde donde aspira
CHEST_Y    = BOSS_FLOOR - 30      ; la cuchilla al pecho y la de ras de suelo
LOW_Y      = BOSS_FLOOR - 16
EDGE       = 224                  ; el borde derecho, para algo de 16 px
TWIST_GAP  = 40 + 16              ; entre las x de los tornados cuando quedan a 40 px
EB_FEATHER = EB_OWN
EB_SLANT   = EB_OWN + 1
EB_BLADE   = EB_OWN + 2
EB_TWIST   = EB_OWN + 3
TOP        = $10000 - 56          ; y por encima de la pantalla

; las x de la arena son su byte bajo
.assert (MAX_CAM & $FF) == 0

phase      = level_vars+0         ; por dónde va el ocho
blade_low  = level_vars+1         ; 1: la próxima cuchilla va a ras de suelo
blade_x    = level_vars+2         ; borde del que sale: 0 o EDGE
blade_y    = level_vars+3
blade_slot = level_vars+4
blade_back = level_vars+5
warn       = level_vars+6         ; cuadros que faltan para que salgan los tornados
twist_l    = level_vars+7
twist_r    = level_vars+8
speed      = level_vars+9
streak_i   = level_vars+10
feather_i  = level_vars+11

; Ataques por turnos: en calma y en la segunda fase.
pattern:
    .byte B_RISE, B_CENTER, B_WIND, B_RISE, B_CENTER, B_RISE, B_WIND, B_RISE
    .byte B_TWIST, B_RISE, B_CENTER, B_WIND, B_TWIST, B_RISE, B_WIND, B_CENTER

bank_start:
    lda #V_WIND
    sta boss_elem
    lda #<(MAX_CAM+MID_X+88)
    sta boss_x
    lda #>MAX_CAM
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    lda #64                 ; el ocho empieza en su punta derecha
    sta phase
    rts

bank_tick:
    lda #0                  ; el viento del nivel calla: aquí solo aspira ella
    sta gust_dir
    lda boss_state
    beq @done
    bmi @off
    jsr @step
    jsr twisters
    jmp set_boxes
@off:
    cmp #B_RAGE             ; furiosa se queda en el aire; vencida, cae
    beq set_boxes
    jsr boss_gravity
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
    .word b_down-1, b_center-1, b_open-1, b_suck-1, b_wind-1, b_blade-1

; Las dos cajas según la postura.
set_boxes:
    ldx #7
    lda boss_state
    cmp #B_STUCK
    bne @copy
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
    .byte 4, 8, 24, 40, 5, 12, 22, 36       ; clavada

rest:
    lda #B_IDLE
    sta boss_state
    lda #FLY_REST
    ldx boss_rage
    beq @set
    lda #FURY_REST
@set:
    sta boss_timer
    rts

; ---------------------------------------------------------------- el vuelo

; A = fase -> A = |88 * seno|, C=1 si es negativo
wave:
    pha
    and #$7F
    cmp #65
    bcc @quarter
    eor #$7F
    clc
    adc #1                ; 128 - q
@quarter:
    tax
    pla
    asl a
    lda quarter,x
    rts
quarter:
    .byte 0, 2, 4, 6, 9, 11, 13, 15, 17, 19, 21, 23, 26, 28, 30, 32
    .byte 34, 36, 38, 39, 41, 43, 45, 47, 49, 51, 52, 54, 56, 57, 59, 61
    .byte 62, 64, 65, 67, 68, 69, 71, 72, 73, 74, 76, 77, 78, 79, 80, 81
    .byte 81, 82, 83, 84, 84, 85, 85, 86, 86, 87, 87, 87, 88, 88, 88, 88, 88

; A = dónde está, Y = dónde va -> A, acercándose `speed` como mucho
toward:
    sty tmp
    cmp tmp
    beq @there
    bcs @down
    adc speed
    cmp tmp
    bcc @done
@there:
    tya
@done:
    rts
@down:
    sbc speed
    bcc @there
    cmp tmp
    bcc @there
    rts

; Un cuadro del ocho: avanza y se arrima a su punto.
fly:
    inc phase
    lda #3
    sta speed
; Se arrima al punto del ocho sin avanzar en él.
follow:
    lda phase
    jsr wave
    bcc @right
    eor #$FF
    adc #0                ; C=1: complemento a dos
@right:
    clc
    adc #MID_X
    sta tmp+1
    lda phase
    asl a
    jsr wave
    php
    lsr a
    lsr a
    lsr a
    sta tmp+2
    lsr a
    clc
    adc tmp+2             ; 16 como mucho
    plp
    bcc @down
    eor #$FF
    adc #0
@down:
    clc
    adc #MID_Y
    sta tmp+2
; tmp+1 = x, tmp+2 = y. Primero sube y luego va de lado: así no barre el suelo. C=1 si ha llegado.
glide:
    lda boss_y+1
    beq @seen
    lda boss_y            ; aún por encima de la pantalla: baja
    clc
    adc speed
    sta boss_y
    bcc @no
    inc boss_y+1
@no:
    clc
    rts
@seen:
    lda boss_y
    ldy tmp+2
    jsr toward
    sta boss_y
    cmp #64
    bcs @no
    lda boss_x
    ldy tmp+1
    jsr toward
    sta boss_x
    cmp tmp+1
    bne @no
    lda boss_y
    cmp tmp+2
    bne @no
    sec
    rts

; ---------------------------------------------------------------- los estados

b_intro:
    lda #1
    sta speed
    jsr follow
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_idle:
    jsr boss_face
    jsr fly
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
    cmp #B_TWIST
    beq @twist
    sta boss_state
    cmp #B_RISE
    beq @rise
    cmp #B_WIND
    beq swing
@done:
    rts
@rise:
    lda #SFX_JUMP
    jmp play_sfx
@twist:
    lda #WARN_TIME+1      ; este mismo cuadro ya descuenta uno
    sta warn
    lda #SFX_WHIRL
    jsr play_sfx
    jmp rest

; Echa el ala atrás: la cuchilla saldrá del borde más lejano a Aria, alta y baja por turnos.
swing:
    lda #WIND_TIME
    sta boss_timer
    ldx #EDGE
    lda px
    cmp #128-PW/2
    bcc @side
    ldx #0
@side:
    stx blade_x
    lda blade_low
    eor #1
    sta blade_low
    cmp #1
    beq @chest            ; la primera, al pecho
    lda #LOW_Y
    sta blade_y
    lda #SFX_CHARGE
    jmp play_sfx
@chest:
    lda #CHEST_Y
    sta blade_y
    lda #SFX_ALERT
    jmp play_sfx

b_wind:
    jsr boss_face
    dec boss_timer
    bne @done
    lda blade_x
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda blade_y
    sta cy
    lda #0
    sta tmp
    sta tmp+2
    sta tmp+3
    sta blade_back
    ldx #3
    lda blade_x
    beq @speed
    ldx #<(-3)
@speed:
    stx tmp+1
    lda #EB_BLADE
    jsr ebullet_spawn
    bcc @none
    stx blade_slot
    lda #B_BLADE
    sta boss_state
    lda #SFX_BLADE
    jmp play_sfx
@none:
    jmp rest
@done:
    rts

; Sigue volando mientras la cuchilla va al otro borde y vuelve.
b_blade:
    jsr boss_face
    jsr fly
    ldx blade_slot
    lda e_type,x
    cmp #EB_BLADE
    bne @gone
    lda blade_back
    bne @return
    lda e_x,x
    ldy e_vxh,x
    bmi @left
    cmp #EDGE
    bcc @done
    bcs @turn
@left:
    cmp #3
    bcs @done
@turn:
    inc blade_back
    lda #0
    sec
    sbc e_vxh,x
    sta e_vxh,x
    rts
@return:
    lda e_x,x
    ldy e_vxh,x
    bmi @home_left
    cmp #EDGE
    bcc @done
    bcs @end
@home_left:
    cmp #3
    bcs @done
@end:
    lda #0
    sta e_type,x
@gone:
    jmp rest
@done:
    rts

b_center:
    jsr boss_face
    lda #3
    sta speed
    lda #MID_X
    sta tmp+1
    lda #HIGH_Y
    sta tmp+2
    jsr glide
    bcc @done
    lda #B_OPEN
    sta boss_state
    lda #OPEN_TIME
    sta boss_timer
    lda #SFX_ALERT
    jmp play_sfx
@done:
    rts

b_open:
    dec boss_timer
    bne @done
    lda #B_SUCK
    sta boss_state
    lda #SUCK_TIME
    sta boss_timer
    lda #SFX_GUST
    jmp play_sfx
@done:
    rts

b_suck:
    lda voice
    cmp #V_ICE
    beq @tick
    lda px
    cmp #128-PW/2-1
    bcc @right
    cmp #128-PW/2+2
    bcc @tick
    lda push
    sec
    sbc #PULL
    sta push
    bcs @tick
    dec push+1
    bcc @tick             ; siempre: dec no toca C
@right:
    lda push
    clc
    adc #PULL
    sta push
    bcc @tick
    inc push+1
@tick:
    dec boss_timer
    bne @done
    jsr blast
    jmp rest
@done:
    rts

; Seis plumas en abanico hacia abajo, a 2 px por cuadro: las dos del centro, rectas.
blast:
    lda #5
    sta feather_i
@each:
    ldy feather_i
    lda fan_xl,y
    sta tmp
    lda fan_xh,y
    sta tmp+1
    lda fan_yl,y
    sta tmp+2
    lda #1
    sta tmp+3
    lda boss_x
    clc
    adc fan_dx,y
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda boss_y
    clc
    adc #20
    sta cy
    lda fan_kind,y
    jsr ebullet_spawn
    dec feather_i
    bpl @each
    lda #SFX_BLADE
    jmp play_sfx
fan_xl:   .byte <(-$0180), <(-$010C), <(-$0025), <$0025, <$010C, <$0180
fan_xh:   .byte >(-$0180), >(-$010C), >(-$0025), >$0025, >$010C, >$0180
fan_yl:   .byte <$014D, <$01B4, <$01FF, <$01FF, <$01B4, <$014D
fan_dx:   .byte 8, 8, 12, 12, 8, 8
fan_kind: .byte EB_SLANT, EB_SLANT, EB_FEATHER, EB_FEATHER, EB_SLANT, EB_SLANT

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
    lda #SFX_ALERT_FALL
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

; ---------------------------------------------------------------- los tornados

; Uno en cada borde, tras el aviso; se deshacen al quedar a 40 px.
twisters:
    lda warn
    beq @live
    dec warn
    bne @done
    lda #0
    ldx #1
    jsr twister
    stx twist_l
    lda #EDGE
    ldx #<(-1)
    jsr twister
    stx twist_r
    lda #SFX_WHIRL
    jmp play_sfx
@live:
    ldx twist_l
    ldy twist_r
    lda e_type,x
    cmp #EB_TWIST
    bne @done
    lda e_type,y
    cmp #EB_TWIST
    bne @done
    lda e_x,y
    sec
    sbc e_x,x
    cmp #TWIST_GAP+1
    bcs @done
    lda #0
    sta e_type,x
    sta e_type,y
@done:
    rts

; A = x en la arena, X = velocidad (-1 o 1) -> X = su hueco
twister:
    sta cx
    stx tmp+1
    ldy #0
    cpx #$80
    bcc @positive
    dey
@positive:
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_FLOOR-32
    sta cy
    lda #0
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #EB_TWIST
    jmp ebullet_spawn

bullets:                  ; daño, elemento, caja, marcas, dibujo
    .byte 3, V_WIND, 1, 3, 6, 10, 0, MS_feather0
    .byte 3, V_WIND, 5, 4, 6, 9, BF_FLIP, MS_slant0
    .byte 3, V_WIND, 2, 3, 12, 10, BF_GHOST|BF_STAY|BF_ANIM, MS_moon0
    .byte 3, V_WIND, 3, 2, 10, 30, BF_GHOST|BF_STAY|BF_ANIM, MS_gyre0

; ---------------------------------------------------------------- el dibujo

; por estado, desde B_INTRO; 0 = aletea
poses:
    .byte 0, 0, MS_boss_dive, MS_boss_dive, MS_boss_dive, MS_boss_stuck
    .byte MS_boss_dive, 0, MS_boss_suck, MS_boss_suck, MS_boss_hi, 0

bank_draw:
    ldx boss_state
    bmi @flap
    beq @flap
    ldy poses-1,x
    cpx #B_SUCK
    beq @suck
    cpx #B_WIND
    beq @wing
    cpy #0
    bne @draw
@flap:
    ldy #MS_boss_fly0
    lda frame
    and #8
    beq @draw
    ldy #MS_boss_fly1
    bne @draw
@suck:
    lda frame
    and #8
    beq @draw
    ldy #MS_boss_fly0
    bne @draw
@wing:
    lda blade_y
    cmp #LOW_Y
    bne @draw
    ldy #MS_boss_lo
@draw:
    jsr paint
    lda warn
    beq @no_warn
    lda boss_state
    bmi @no_warn
    lda #0
    jsr floor_mark
    lda #EDGE
    jsr floor_mark
@no_warn:
    lda boss_state
    cmp #B_MARK
    beq @under
    cmp #B_DIVE
    beq @under
    cmp #B_WIND
    beq @blade
    cmp #B_SUCK
    beq @streaks
    rts
@under:
    lda boss_x
    clc
    adc #8
    jmp floor_mark
@blade:                     ; la cuchilla parpadea donde va a salir, a su altura
    lda frame
    and #4
    beq @done
    ldx blade_y
    lda blade_x
    ldy #MS_moon0
    jmp at
@streaks:                   ; rayas que entran desde los bordes
    lda #3
    sta streak_i
@streak:
    ldx streak_i
    lda frame               ; 4 px por cuadro
    asl a
    asl a
    clc
    adc streak_x,x
    and #127
    sta tmp
    lda streak_i
    lsr a
    lda tmp
    bcc @left
    lda #240
    sec
    sbc tmp
@left:
    ldx streak_i
    ldy streak_y,x
    sty tmp+1
    ldx tmp+1
    ldy #MS_wind0
    jsr at
    dec streak_i
    bpl @streak
@done:
    rts
streak_x: .byte 0, 50, 70, 110
streak_y: .byte 60, 96, 130, 160

; La marca del suelo en la x A de la arena, parpadeando.
floor_mark:
    sta tmp
    lda frame
    and #4
    beq @done
    lda tmp
    ldx #BOSS_FLOOR-16
    ldy #MS_boss_mark
    jmp at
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
