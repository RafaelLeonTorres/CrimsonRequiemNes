; The Metronome: no se mueve del sitio. Cambia de elemento cada 4 compases y ataca a compás: el péndulo (se pasa agachada),
; dos ruedas que rebotan y la campanada con sus ondas (se saltan). Furioso, las agujas del reloj del fondo barren media arena por turnos.
HIT_X     = 4
HIT_Y     = 4
HIT_W     = 24
HIT_H     = 44
TOUCH_X   = 5
TOUCH_Y   = 8
TOUCH_W   = 22
TOUCH_H   = 40
TOUCH_DMG = 4
STAND     = BOSS_FLOOR - 48
HOME_X    = 200                   ; en la arena: no se mueve de ahí

B_IDLE    = 2
B_SHADOW  = 3         ; la sombra del péndulo cruza un compás antes
B_PEND    = 4         ; y el péndulo
B_SPIN    = 5         ; las ruedas giran en el sitio
B_WHEELS  = 6
B_RAISE   = 7         ; el mazo en alto
B_SLAM    = 8
B_HANDS   = 9         ; las agujas del fondo

REST       = 30       ; cuadros de reposo, como poco; luego espera al compás
REST_FURY  = 24
SPIN_TIME  = 30
RAISE_TIME = 36
SLAM_TIME  = 40
WHEEL_NEXT = 64       ; entre la primera rueda y la segunda
WARN_TIME  = 48       ; la campana antes de cambiar de elemento
SHADOW_END = 80       ; cuadros que tarda en cruzar, a 3 px
HANDS_TURNS = 4
HAND_RISE  = 16       ; del compás: la aguja asoma desde el principio y empieza a caer aquí
HAND_HIT   = 40       ; golpea hasta HAND_END
HAND_END   = 52
HAND_DMG   = 6
PIVOT_X    = 128
DIM        = $07

; las x de la arena son su byte bajo
.assert (MAX_CAM & $FF) == 0

seen_bar  = level_vars+0      ; el último compás visto
new_bar   = level_vars+1      ; 1 = este cuadro empieza un compás
warned    = level_vars+2      ; ya ha sonado la campana de este cambio
shown     = level_vars+3      ; el elemento cuyos colores se ven
sh_x      = level_vars+4      ; la sombra
half      = level_vars+5      ; la mitad que barre la aguja: 0 izquierda, 1 derecha, $FF ninguna
next_half = level_vars+6      ; la que se ilumina
turns     = level_vars+7
lights    = level_vars+8      ; la mitad encendida que se ve, + 1
wheel2    = level_vars+9      ; cuadros para la segunda rueda
seg_x     = level_vars+10
seg_y     = level_vars+11
seg_n     = level_vars+12

pattern:
    .byte B_SHADOW, B_SPIN, B_RAISE, B_SPIN, B_SHADOW, B_RAISE, B_SPIN, B_RAISE
    .byte B_HANDS, B_SHADOW, B_SPIN, B_RAISE, B_HANDS, B_RAISE, B_SHADOW, B_SPIN

EB_BOB   = EB_OWN
EB_WHEEL = EB_OWN + 1
EB_RING  = EB_OWN + 2

bank_start:
    lda #$FF
    sta seen_bar
    sta shown
    sta half
    sta next_half
    lda #V_FIRE
    sta boss_elem
    lda #$0C              ; el hueco del reloj, azul verdoso: contra el negro no se vería su contorno
    jsr boss_sky
    ldx #2
@metal:
    lda metal,x
    sta pal_target+25,x
    sta pal_buf+25,x
    dex
    bpl @metal
    lda #HOME_X
    sta boss_x
    lda #>MAX_CAM
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    lda #64               ; con 48 ganaba quien se quedaba quieto disparando
    jsr boss_life
    jsr paint_elem
    jmp paint_dial
metal: .byte $0F, $17, $28

; ---------------------------------------------------------- los colores
; la rueda: FIRE, ICE, WIND, THUNDER, WATER
elem_mid:  .byte $16, $2C, $1A, $18, $12
elem_high: .byte $27, $30, $3A, $38, $31

; A = elemento, 1 a 5 -> el color de su cuerpo
paint_elem:
    lda boss_elem
    cmp shown
    beq @done
    sta shown
    tax
    lda elem_mid-1,x
    sta pal_target+30
    sta pal_buf+30
    lda elem_high-1,x
    sta pal_target+31
    sta pal_buf+31
    lda #1
    sta pal_dirty
@done:
    rts

; La esfera del fondo: la mitad izquierda va en bg0 y la derecha en bg2. Se enciende next_half.
paint_dial:
    ldx #2
@both:
    lda dim,x
    ldy next_half
    bne @left
    lda lit,x
@left:
    sta pal_target+1,x
    sta pal_buf+1,x
    lda dim,x
    ldy next_half
    cpy #1
    bne @right
    lda lit,x
@right:
    sta pal_target+9,x
    sta pal_buf+9,x
    dex
    bpl @both
    lda #1
    sta pal_dirty
    rts
dim: .byte DIM, DIM, $17
lit: .byte $28, $28, $38

; Cada 4 compases, el siguiente de la rueda; los 48 cuadros de antes suena la campana y parpadea el color que viene.
element:
    lda mus_bar
    lsr a
    lsr a
    ldx #0
@mod:
    cmp #5
    bcc @have
    sbc #5
    bcs @mod
@have:
    tax
    inx
    stx boss_elem         ; 1 a 5
    lda mus_bar
    and #3
    cmp #3
    bne @plain
    lda mus_tempo         ; el compás dura 16 pasos
    asl a
    asl a
    asl a
    asl a
    sec
    sbc #WARN_TIME
    cmp mus_frame
    beq @warn
    bcs @plain
@warn:
    lda warned
    bne @blink
    inc warned
    lda #SFX_BELL
    jsr play_sfx
@blink:
    lda frame
    and #8
    bne @next
    jmp paint_elem
@next:                    ; el color que viene, sin cambiar aún de elemento
    lda boss_elem
    pha
    cmp #5
    bcc @add
    lda #0
@add:
    clc
    adc #1
    sta boss_elem
    jsr paint_elem
    pla
    sta boss_elem
    rts
@plain:
    lda #0
    sta warned
    jmp paint_elem

; ---------------------------------------------------------- el cuadro
bank_tick:
    lda boss_state
    beq @done
    cmp #B_DYING
    bcs @fall
    lda #0
    sta new_bar
    lda mus_bar
    cmp seen_bar
    beq @same
    sta seen_bar
    inc new_bar
@same:
    jsr element
    lda boss_state
    bpl @live
    lda #0                ; la rueda que faltaba por salir ya no sale
    sta wheel2
    lda #$FF              ; el cambio de fase apaga la esfera
    sta half
    sta next_half
    jsr light
@fall:
    jmp boss_gravity
@live:
    jsr bounce
    lda boss_state
    jsr @step
    jmp light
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
    .word b_intro-1, b_idle-1, b_shadow-1, b_pend-1, b_spin-1, b_wheels-1, b_raise-1, b_slam-1, b_hands-1

; la esfera cambia solo cuando cambia la mitad
light:
    ldx next_half
    inx
    cpx lights
    beq @done
    stx lights
    jmp paint_dial
@done:
    rts

; La segunda rueda y las dos paredes: las ruedas rebotan en la izquierda y se paran al volver a él.
bounce:
    lda wheel2
    beq @walls
    dec wheel2
    bne @walls
    jsr wheel
@walls:
    ldx #MAX_BULLET-1
@each:
    lda e_type,x
    cmp #EB_WHEEL
    bne @next
    lda e_vxh,x
    bpl @right
    lda e_x,x
    cmp #6
    bcs @next
    lda #<$0180
    sta e_vxl,x
    lda #>$0180
    sta e_vxh,x
    lda #SFX_CLINK
    jsr play_sfx
    jmp @next
@right:
    lda e_x,x
    cmp #HOME_X-8
    bcc @next
    lda #0
    sta e_type,x
@next:
    dex
    bpl @each
    rts

; A = tipo, cx = x en la arena, cy puesto, A2 = vx en tmp: la lanza. C=1 y X = su hueco.
throw:
    ldx #0
    stx tmp+2
    stx tmp+3
    stx cy+1
    ldx #>MAX_CAM
    stx cx+1
    jmp ebullet_spawn

wheel:
    lda #<(-$0180)
    sta tmp
    lda #>(-$0180)
    sta tmp+1
    lda #HOME_X-24
    sta cx
    lda #BOSS_FLOOR-16
    sta cy
    lda #EB_WHEEL
    jsr throw
    lda #SFX_GEAR
    jmp play_sfx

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

rest:
    lda #B_IDLE
    sta boss_state
    lda #REST
    ldx boss_rage
    beq @set
    lda #REST_FURY
@set:
    sta boss_timer
    rts

; Se balancea; pasado el reposo, el siguiente ataque empieza con el compás.
b_idle:
    lda #$FF
    sta half
    sta next_half
    lda boss_timer
    beq @ready
    dec boss_timer
    rts
@ready:
    lda new_bar
    beq @done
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
    cmp #B_SHADOW
    bne @other
    lda #0
    sta boss_timer
    lda #248
    sta sh_x
    lda #SFX_ALERT_FALL
    jmp play_sfx
@other:
    cmp #B_SPIN
    bne @raise
    lda #SPIN_TIME
    sta boss_timer
    lda #SFX_WHIRL
    jmp play_sfx
@raise:
    cmp #B_RAISE
    bne @hands
    lda #RAISE_TIME
    sta boss_timer
    jmp alert
@hands:                   ; la primera mitad que se enciende es en la que está Aria: hay que irse al empezar el compás que viene
    lda px
    clc
    adc #PW/2
    asl a
    lda #0
    rol a
    sta next_half
    lda #0
    sta turns
@done:
    rts

alert:
    lda #SFX_ALERT
    jmp play_sfx

; La sombra cruza el suelo a 3 px por cuadro; al compás siguiente, el péndulo hace el mismo camino.
b_shadow:
    lda sh_x
    sec
    sbc #3
    bcs @move
    lda #0
@move:
    sta sh_x
    lda new_bar
    beq @done
    lda #B_PEND
    sta boss_state
    lda #SHADOW_END+8
    sta boss_timer
    lda #<(-$0300)
    sta tmp
    lda #>(-$0300)
    sta tmp+1
    lda #240
    sta cx
    lda #BOSS_FLOOR-34    ; su caja llega a 20 px del suelo: agachada se pasa
    sta cy
    lda #EB_BOB
    jsr throw
    lda #SFX_BLADE
    jmp play_sfx
@done:
    rts

b_pend:
b_slam:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_spin:
    dec boss_timer
    bne @done
    lda #B_WHEELS
    sta boss_state
    lda #WHEEL_NEXT
    sta wheel2
    jmp wheel
@done:
    rts

; Hasta que no queda ninguna.
b_wheels:
    lda wheel2
    bne @done
    ldx #MAX_BULLET-1
@each:
    lda e_type,x
    cmp #EB_WHEEL
    beq @done
    dex
    bpl @each
    jmp rest
@done:
    rts

b_raise:
    dec boss_timer
    bne @done
    lda #B_SLAM
    sta boss_state
    lda #SLAM_TIME
    sta boss_timer
    lda #16
    sta shake
    lda #SFX_BELL
    jsr play_sfx
    lda #<(-$0280)        ; una onda a cada lado
    sta tmp
    lda #>(-$0280)
    sta tmp+1
    lda #HOME_X-16
    sta cx
    lda #BOSS_FLOOR-16
    sta cy
    lda #EB_RING
    jsr throw
    lda #<$0280
    sta tmp
    lda #>$0280
    sta tmp+1
    lda #HOME_X+32
    sta cx
    lda #EB_RING
    jmp throw
@done:
    rts

; Un compás por mitad: la encendida es la que barre el siguiente.
b_hands:
    lda new_bar
    beq @sweep
    lda next_half
    sta half
    inc turns
    lda turns
    cmp #HANDS_TURNS
    bcc @other
    beq @last
    lda #$FF
    sta half
    sta next_half
    jmp rest
@last:
    lda #$FF
    sta next_half
    bne @warn
@other:
    lda half
    eor #1
    sta next_half
@warn:
    jsr alert
@sweep:
    lda half
    bmi @done
    lda mus_frame
    cmp #HAND_HIT
    bcc @done
    cmp #HAND_HIT+2       ; a 50 Hz la música salta cuadros: el golpe puede caer en el siguiente
    bcs @late
    lda shake
    bne @late
    lda #12
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
@late:
    lda mus_frame
    cmp #HAND_END
    bcs @done
    lda px
    clc
    adc #PW/2
    asl a                 ; C = en qué mitad está
    lda #0
    rol a
    cmp half
    bne @done
    lda #HAND_DMG
    ldx boss_elem
    jsr player_damage_by
@done:
    rts

; ---------------------------------------------------------- el dibujo
bank_draw:
    ldy #MS_boss_idle
    lda boss_state
    bmi @draw
    cmp #B_IDLE
    bcc @draw             ; al entrar no hay postura: poses empieza en el reposo
    bne @pose
    lda mus_beat          ; el péndulo va con los tiempos del compás
    lsr a
    lsr a
    lsr a
    bcc @draw
    ldy #MS_boss_tick
    lsr a
    bcc @draw
    ldy #MS_boss_tock
    bne @draw
@pose:
    tax
    ldy poses-3,x
    cpx #B_SPIN
    beq @shake
    cpx #B_RAISE
    bne @draw
@shake:                   ; tiembla cuando avisa
    lda frame
    and #2
    beq @draw
    inc spr_x
    bne @draw
    inc spr_x+1
@draw:
    jsr paint
    lda boss_state
    cmp #B_SHADOW
    beq @shadow
    cmp #B_PEND
    beq @rod
    cmp #B_SPIN
    beq @wheels
    cmp #B_HANDS
    beq @hand
    rts
@shadow:
    lda sh_x
    sta cx
    lda #BOSS_FLOOR-16
    ldy #MS_shadow
    jmp at
@wheels:
    lda frame
    and #4
    lsr a
    lsr a
    clc
    adc #MS_wheel0
    tay
    sty seg_n
    lda #HOME_X-24
    sta cx
    lda #BOSS_FLOOR-16
    jsr at
    lda #HOME_X-6
    sta cx
    lda #BOSS_FLOOR-16
    ldy seg_n
    jmp at
@rod:
    jmp rod
@hand:
    jmp hand
poses: .byte MS_boss_point, MS_boss_point, MS_boss_gears, MS_boss_idle, MS_boss_raise, MS_boss_slam, MS_boss_point

; cx = x en la arena, A = y, Y = dibujo
at:
    sta cy
    lda #>MAX_CAM
    sta cx+1
    lda #0
    sta cy+1
    sty tmp+7
    jsr screen_pos
    ldy tmp+7
    jmp paint

; La varilla del péndulo, de cinco eslabones que suben desde la bola hacia el centro del techo.
rod:
    ldx #MAX_BULLET-1
@find:
    lda e_type,x
    cmp #EB_BOB
    beq @found
    dex
    bpl @find
    rts
@found:
    lda e_x,x
    clc
    adc #4
    sta seg_x
    lda #PIVOT_X
    sec
    sbc e_x,x             ; un octavo de lo que le falta, con signo
    ror a                 ; el signo es el contrario del acarreo
    eor #$80
    cmp #$80
    ror a
    cmp #$80
    ror a
    sta seg_y
    lda #5
    sta seg_n
@link:
    lda seg_x
    clc
    adc seg_y
    sta seg_x
    sta cx
    lda seg_n
    asl a
    asl a
    asl a
    asl a
    sta tmp
    lda #BOSS_FLOOR-34-96
    clc
    adc tmp
    ldy #MS_link
    jsr at
    dec seg_n
    bne @link
    rts

; La aguja: seis eslabones desde el centro del suelo. Vertical mientras avisa y luego cae hacia su lado.
hand_dx: .byte 0, 3, 6, 9, 11, 13, 15, 16, 16
hand_dy: .byte 16, 16, 15, 13, 11, 9, 6, 3, 0
hand:
    lda half
    bmi @done
    lda mus_frame
    cmp #HAND_END
    bcs @done
    ldx #0
    sec
    sbc #HAND_RISE
    bcc @angle
@third:                   ; un paso cada 3 cuadros, 8 como mucho
    cpx #8
    bcs @angle
    sbc #3
    bcc @angle
    inx
    bne @third
@angle:
    stx seg_n
    lda #PIVOT_X-4
    sta seg_x
    lda #BOSS_FLOOR-10
    sta seg_y
    lda #6
    sta tmp+6
@link:
    ldx seg_n
    lda half
    bne @right
    lda seg_x
    sec
    sbc hand_dx,x
    jmp @set
@right:
    lda seg_x
    clc
    adc hand_dx,x
@set:
    sta seg_x
    sta cx
    lda seg_y
    sec
    sbc hand_dy,x
    sta seg_y
    ldy #MS_link
    lda tmp+6
    pha
    lda seg_y
    jsr at
    pla
    sta tmp+6
    dec tmp+6
    bne @link
    lda seg_x             ; la punta
    sec
    sbc #4
    sta cx
    lda seg_y
    ldy #MS_tip
    jmp at
@done:
    rts

bullets:
    .byte 5, 0, 1, 2, 14, 12, BF_GHOST|BF_STAY, MS_bob
    .byte 4, 0, 2, 2, 12, 14, BF_GHOST|BF_STAY|BF_ANIM, MS_wheel0
    .byte 4, 0, 2, 4, 12, 12, BF_GHOST|BF_STAY|BF_ANIM, MS_ring0
