; Nivel 11, Kyrie: capucha (N), cirio errante (O), murciélago de campana (Q, el del nivel 2) y corista (Y, el del nivel 10).
choir_t = level_vars+0            ; cuadros que le quedan al coro tomando aire
choir_low = level_vars+1          ; en el castillo el coro alterna: 1 = la última onda salió al pecho

; ---------------------------------------------------------- N, capucha: sentada respira; cuando Aria ya ha pasado se levanta y la sigue
; o_state: 0 sentada, 1 se levanta, 2 flota, 3 trapo. o_base: la y sentada. o_aux: cuadros en que aguanta que la miren
N_HP   = 2
N_DMG  = 0                        ; sentada y caída no hacen daño: el de flotando lo pone hood_touch
N_ELEM = 0
N_DX   = 2
N_DY   = 2
N_W    = 12
N_H    = 30
HOOD_HURT  = 2
HOOD_PAST  = 32                   ; el plan no lo dice: px que Aria le saca para darla por pasada
HOOD_FAR   = 112
HOOD_RISE  = 30
HOOD_RAG   = 60
HOOD_BRAVE = 60
HOOD_LIFT  = 16
HOOD_BACK  = 32

upd_N:
    lda o_state,x
    bne @up
    jsr foe_near
    cpy #0
    bne @done
    cmp #HOOD_PAST
    bcc @done
    cmp #HOOD_FAR+1
    bcs @done
    lda o_y,x
    sta o_base,x
    lda #0
    sta o_aux,x
    jmp hood_rise
@done:
    rts
@up:
    cmp #3
    bne @awake
    dec o_timer,x
    bne @done
    lda #HOOD_RISE+HOOD_BRAVE
    sta o_aux,x
    jmp hood_rise
@awake:
    jsr foe_face
    lda o_aux,x
    beq @shy
    dec o_aux,x
    jmp @move
@shy:
    tya                   ; 0 = Aria a su derecha: la mira si va hacia la izquierda
    cmp facing
    beq @move
    lda #3
    sta o_state,x
    lda #HOOD_RAG
    sta o_timer,x
    lda o_base,x
    sta o_y,x
    rts
@move:
    lda o_state,x
    cmp #1
    bne @float
    lda o_timer,x
    and #1
    beq @half
    dec o_y,x
@half:
    dec o_timer,x
    bne hood_touch
    inc o_state,x
    lda o_base,x
    sec
    sbc #HOOD_LIFT
    sta o_y,x
    bne hood_touch
@float:
    jsr foe_near
    cmp #0
    beq hood_touch
    lda #1
    jsr hood_slide
hood_touch:
    jsr player_box
    ldy obj_i
    jsr object_box
    ldx obj_i
    jsr boxes_overlap
    bcc @done
    lda #HOOD_HURT
    ldx #0
    jsr player_damage_by
    ldx obj_i
    lda o_dir,x           ; se aparta: hacia el lado contrario al que mira
    eor #1
    sta o_dir,x
    lda #HOOD_BACK
    jmp hood_slide
@done:
    rts

hood_rise:
    lda #1
    sta o_state,x
    lda #HOOD_RISE
    sta o_timer,x
    lda #SFX_ALERT_CHARGE
    jmp play_sfx

; A = px que se mueve hacia donde mira
hood_slide:
    ldy o_dir,x
    beq @right
    sta tmp
    lda o_x,x
    sec
    sbc tmp
    sta o_x,x
    bcs @done
    dec o_xh,x
@done:
    rts
@right:
    clc
    adc o_x,x
    sta o_x,x
    bcc @done
    inc o_xh,x
    rts

drw_N:
    lda o_state,x
    beq @sit
    cmp #2
    beq @float
    ldy #MS_N0            ; levantándose
    bcc @draw
    ldy #MS_N4
    bne @draw
@sit:
    ldy #MS_N0
    lda frame
    and #64               ; un píxel cada segundo, más o menos
    beq @draw
    iny
    bne @draw
@float:
    ldy #MS_N2
    lda frame
    and #16
    beq @draw
    iny
@draw:
    jmp paint
hit_N = foe_none

; ---------------------------------------------------------- O, cirio errante: anda, se encoge 24 cuadros y salta 48 px hacia Aria
; o_state: 0 anda, 1 encogido, 2 salta. o_timer: lo que queda encogido o, andando, hasta poder saltar otra vez
O_HP   = 2
O_DMG  = 2
O_ELEM = V_FIRE
O_DX   = 2
O_DY   = 2
O_W    = 12
O_H    = 14
CANDLE_NEAR   = 64        ; el plan no la dice
CANDLE_CROUCH = 24
CANDLE_REST   = 48
CANDLE_VX     = $018E     ; 31 cuadros en el aire: 48 px
CANDLE_VY     = $FC00

upd_O:
    lda o_state,x
    beq @walk
    cmp #1
    beq @crouch
    jsr foe_gravity
    jsr foe_blocked
    bcc @fly
    lda #0
    sta o_vxl,x
    sta o_vxh,x
@fly:
    jsr foe_move
    lda o_type,x
    beq @done             ; se ha caído del nivel
    jsr foe_floor
    bcc @done
    lda #0
    sta o_state,x
    sta o_vxl,x
    sta o_vxh,x
    lda #CANDLE_REST
    sta o_timer,x
@done:
    rts
@walk:
    lda o_timer,x
    beq @look
    dec o_timer,x
    jmp @step
@look:
    jsr foe_near
    cmp #CANDLE_NEAR+1
    bcs @step
    jsr foe_face
    inc o_state,x
    lda #CANDLE_CROUCH
    sta o_timer,x
    lda #SFX_ALERT_CHARGE
    jmp play_sfx
@step:
    lda #0
    ldy #1
    jmp foe_walk
@crouch:
    dec o_timer,x
    bne @done
    inc o_state,x
    jsr foe_face
    lda #<CANDLE_VY
    sta o_vyl,x
    lda #>CANDLE_VY
    sta o_vyh,x
    lda o_dir,x
    bne @left
    lda #<CANDLE_VX
    sta o_vxl,x
    lda #>CANDLE_VX
    sta o_vxh,x
    rts
@left:
    lda #<(-CANDLE_VX)
    sta o_vxl,x
    lda #>(-CANDLE_VX)
    sta o_vxh,x
    rts

drw_O:
    ldy #MS_O2
    lda o_state,x
    cmp #1
    beq @draw
    ldy #MS_O0
    lda frame
    and #8
    beq @draw
    iny
@draw:
    jmp paint
hit_O = foe_none

; ---------------------------------------------------------- Q, murciélago de campana: se balancea, cae 24 px y se va en zigzag
; o_state: 0 colgado, 1 se balancea, 2 cae, 3 zigzag
Q_HP   = 2
Q_DMG  = 2
Q_ELEM = 0
Q_DX   = 2
Q_DY   = 2
Q_W    = 12
Q_H    = 12
BAT_NEAR = 64         ; el plan no la dice: la misma que la del cuervo
BAT_WARN = 20
BAT_DROP = 12         ; cuadros a 2 px: 24 px
BAT_PAST = 48         ; px que la deja atrás antes de volver
BAT_AGAIN = 24        ; aviso de la vuelta

upd_Q:
    lda o_state,x
    beq @hang
    cmp #1
    beq @swing
    cmp #2
    beq @drop
    inc o_timer,x
    lda #1
    sta o_vyh,x
    lda o_timer,x
    clc
    adc #8                ; empieza a media onda: oscila 8 px arriba y abajo de donde cayó
    and #16               ; 16 cuadros subiendo y 16 bajando
    bne @move
    lda #$FF
    sta o_vyh,x
@move:
    jsr foe_move
    lda o_aux,x
    bne @done
    jsr foe_near          ; el del castillo vuelve una vez: Y = a qué lado queda ella
    cmp #BAT_PAST
    bcc @done
    tya
    cmp o_dir,x
    beq @done
    inc o_aux,x
    lda #1
    sta o_state,x
    lda #BAT_AGAIN
    sta o_timer,x
    lda #SFX_ALERT
    jmp play_sfx
@hang:
    jsr foe_face
    cmp #BAT_NEAR+1
    bcs @done
    inc o_state,x
    lda #BAT_WARN
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jmp play_sfx
@swing:
    dec o_timer,x
    bne @done
    inc o_state,x
    lda #BAT_DROP
    sta o_timer,x
@done:
    rts
@drop:
    inc o_y,x
    inc o_y,x
    dec o_timer,x
    bne @done
    inc o_state,x
    jsr foe_face          ; sale hacia el lado donde está ella
    lda #1
    ldy o_dir,x
    beq @speed
    lda #$FF
@speed:
    sta o_vxh,x
    rts

drw_Q:
    lda o_state,x
    beq @hanging
    cmp #1
    beq @swinging
    ldy #MS_Q0
    lda frame
    and #4
    beq @draw
    iny
@draw:
    jmp paint
@swinging:
    lda frame
    and #8
    beq @hanging
    inc spr_x
    bne @open
    inc spr_x+1
@open:
    ldy #MS_Q3
    jmp paint
@hanging:
    ldy #MS_Q2
    jmp paint

hit_Q = foe_none

; ---------------------------------------------------------- Y, corista: toman aire 30 cuadros y cantan juntos. Con tres, la onda cruza la pantalla; con dos, 96 px; con uno, 48
Y_HP   = 2
Y_DMG  = 2
Y_ELEM = 0
Y_DX   = 2
Y_DY   = 2
Y_W    = 12
Y_H    = 30
CHOIR_BREATH = 30
CHOIR_SING   = 20
WAVE_VEL     = $0280

upd_Y:
    lda o_state,x
    beq @face
    cmp #2
    bne @breath
    dec o_timer,x
    bne @done
    lda #0
    sta o_state,x
@done:
    rts
@breath:
    lda choir_t           ; se quedó congelado y el coro ya ha cantado
    bne @done
    sta o_state,x
    rts
@face:
    jmp foe_face

drw_Y:
    lda o_state,x
    clc
    adc #MS_Y0
    tay
    jmp paint
hit_Y = foe_none

; Cada dos compases, los que están a la vista toman aire.
choir_cue:
    lda mus_bar
    and #1
    ora mus_beat
    bne @done
    ldx #MAX_OBJ-1
@each:
    lda o_type,x
    cmp #OBJ_Y
    bne @next
    lda o_ice,x
    bne @next
    jsr choir_off
    bcs @next
    lda #1
    sta o_state,x
    lda #CHOIR_BREATH
    sta choir_t
@next:
    dex
    bpl @each
    lda choir_t
    beq @done
    lda #SFX_ALERT
    jmp play_sfx
@done:
    rts

; C=1 si su centro cae fuera de la pantalla: ahí no canta
choir_off:
    lda o_x,x
    clc
    adc #8
    sta tmp
    lda o_xh,x
    adc #0
    tay
    lda tmp
    sec
    sbc cam_x
    tya
    sbc cam_x+1
    cmp #1
    rts

; Se cuentan los que siguen en pie y canta la onda el que está más a la altura de Aria.
choir_sing:
    lda #0
    sta tmp+6             ; cuántos
    lda #$FF
    sta tmp+7             ; la menor diferencia de altura
    ldx #MAX_OBJ-1
@each:
    lda o_type,x
    cmp #OBJ_Y
    bne @next
    lda o_state,x
    cmp #1
    bne @next
    lda o_ice,x
    bne @next
    jsr choir_off         ; la pantalla se ha movido desde que tomó aire
    bcs @next
    inc tmp+6
    lda #2
    sta o_state,x
    lda #CHOIR_SING
    sta o_timer,x
    lda o_y,x             ; |sus pies - los de Aria|
    clc
    adc #Y_DY+Y_H-PH      ; una sola resta: el acarreo da el signo
    sec
    sbc py
    bcs @height
    eor #$FF
    adc #1
@height:
    cmp tmp+7
    bcs @next
    sta tmp+7
    stx obj_i
@next:
    dex
    bpl @each
    lda tmp+6
    bne @sing
    rts
@sing:
    cmp #3
    bcc @few
    lda #3
@few:
    tay
    lda wave_time-1,y
    pha
    ldx obj_i
    lda choir_low         ; una onda al pecho (agáchate) y la siguiente a los pies (salta)
    eor #1
    sta choir_low
    bne @chest
    lda #20
    bne @aim
@chest:
    lda #4
@aim:
    sta tmp
    lda #16
    ldy #<-8
    jsr foe_muzzle
    lda #<WAVE_VEL
    sta tmp
    lda #>WAVE_VEL
    sta tmp+1
    lda #0
    sta tmp+2
    sta tmp+3
    lda #WAVE
    jsr foe_shoot
    pla
    bcc @full
    sta e_time,y
@full:
    lda #SFX_BELL
    jmp play_sfx
wave_time: .byte 19, 38, 0        ; 48 px, 96 px y sin límite

WAVE = EB_OWN

bank_start:
bank_draw:
    rts

bank_tick:
    lda choir_t
    beq @cue
    dec choir_t
    bne @done
    jmp choir_sing
@cue:
    jmp choir_cue
@done:
    rts

; daño, elemento, dx, dy, ancho, alto, marcas, dibujo
bullets:
    .byte 2, 0, 1, 4, 6, 8, BF_FLIP, MS_chant0
