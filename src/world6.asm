; Nivel 6: el acueducto inundado. Cangrejo (N), anguila (O), medusa (Q), almeja (X), rana de cuerda (Y) y buzo (Z); al final, el agua electrificada.

; ---------------------------------------------------------- N, cangrejo de hierro: tan bajo que se le dispara agachada. De frente se cierra; solo THUNDER lo atraviesa
; o_state: 0 anda, 1 cerrado. o_timer: cuadros que le quedan cerrado
N_HP   = 3
N_DMG  = 2
N_ELEM = V_WATER
N_DX   = 3
N_DY   = 8
N_W    = 18
N_H    = 8
CRAB_SHUT = 48

upd_N:
    lda o_state,x
    bne @shut
    lda #$80
    ldy #0
    jmp foe_walk
@shut:
    dec o_timer,x
    bne @done
    dec o_state,x
@done:
    rts

drw_N:
    ldy #MS_N2
    lda o_state,x
    bne @paint
    ldy #MS_N0
    lda o_x,x
    and #4
    beq @paint
    iny
@paint:
    jmp paint

hit_N:
    lda shot_k
    lsr a
    cmp #V_THUNDER
    beq @pass
    lda o_state,y
    bne @shut
    lda s_dir,x
    cmp o_dir,y
    bne @shut
@pass:                    ; por la espalda, o la chispa
    clc
    rts
@shut:
    lda #1
    sta o_state,y
    lda #CRAB_SHUT
    sta o_timer,y
bounce:
    jsr clink
    jsr shot_spend
    sec
    rts

; ---------------------------------------------------------- O, anguila: nada de lado a lado ondulando, y da la vuelta donde se acaba el agua
; o_timer: su paso por la onda
O_HP   = 2
O_DMG  = 2
O_ELEM = V_WATER
O_DX   = 2
O_DY   = 3
O_W    = 28
O_H    = 10

upd_O:
    inc o_timer,x
    lda o_timer,x
    lsr a
    and #31
    tay
    lda sine,y
    cmp #$80
    ror a
    clc
    adc o_base,x
    sta o_y,x
    lda o_x,x
    and #15
    bne @swim             ; solo mira cuando está alineada con los bloques
    lda #6
    sta tmp
    lda #32
    ldy #<-1
    jsr foe_muzzle
    jsr kind_at
    jsr is_water
    ldx obj_i
    bcs @swim
    lda o_dir,x
    eor #1
    sta o_dir,x
@swim:
    lda o_dir,x
    bne @left
    inc o_x,x
    bne @done
    inc o_xh,x
@done:
    rts
@left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
    rts

drw_O:
    ldy #MS_O0
    lda o_timer,x
    and #8
    beq @paint
    iny
@paint:
    jmp paint
hit_O = foe_none

; ---------------------------------------------------------- Q, medusa: sube y baja despacio entre el fondo y la superficie
; o_state: 0 sube, 1 baja. o_aux: 0 si está recién puesta
Q_HP   = 2
Q_DMG  = 2
Q_ELEM = V_WATER
Q_DX   = 2
Q_DY   = 1
Q_W    = 12
Q_H    = 15

upd_Q:
    lda o_aux,x
    bne @tick
    inc o_aux,x
    lda o_x,x             ; dos seguidas van a destiempo
    and #16
    beq @tick
    inc o_state,x
@tick:
    lda frame
    lsr a
    bcs @done
    lda o_y,x
    and #15
    bne @go               ; solo mira cuando está alineada con los bloques
    ldy o_state,x
    lda float_dy,y
    sta tmp
    lda #8
    tay
    jsr foe_muzzle
    jsr kind_at
    jsr is_water
    ldx obj_i
    bcs @go
    lda o_state,x
    eor #1
    sta o_state,x
@go:
    lda o_state,x
    bne @down
    dec o_y,x
@done:
    rts
@down:
    inc o_y,x
    rts
float_dy: .byte <-1, 16

drw_Q:
    ldy #MS_Q0
    lda o_state,x
    bne @paint
    lda o_y,x             ; al subir se encoge a cada brazada
    and #8
    beq @paint
    iny
@paint:
    jmp paint
hit_Q = foe_none

; ---------------------------------------------------------- X, almeja: cerrada no recibe daño. Tiembla, se abre un segundo y escupe una perla
; o_state: 0 cerrada, 1 tiembla, 2 abierta. o_timer: cuadros que le quedan de descanso o en ese estado
X_HP   = 3
X_DMG  = 2
X_ELEM = V_WATER
X_DX   = 1
X_DY   = 5
X_W    = 14
X_H    = 11
CLAM_NEAR = 80
CLAM_WARN = 24
CLAM_OPEN = 60
CLAM_SPIT = 48                    ; lo que le queda abierta al escupir
CLAM_REST = 60

upd_X:
    lda o_timer,x
    beq @ready
    dec o_timer,x
    ldy o_state,x
    beq @done
    lda o_timer,x
    beq @next
    cpy #2
    bne @done
    cmp #CLAM_SPIT
    bne @done
    lda #<-10
    sta tmp
    lda #8
    ldy #0
    jsr foe_muzzle
    lda #0
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #1
    sta tmp+1
    lda #PEARL
    jsr foe_shoot
    lda #SFX_DROP
    jmp play_sfx
@ready:                   ; cerrada y descansada
    jsr foe_face
    cmp #CLAM_NEAR
    bcs @done
    lda #SFX_ALERT
    jsr play_sfx
@next:
    ldy o_state,x
    lda clam_next,y
    sta o_state,x
    lda clam_time,y
    sta o_timer,x
@done:
    rts
clam_next: .byte 1, 2, 0          ; al acabar cada estado, cuál viene y cuánto dura
clam_time: .byte CLAM_WARN, CLAM_OPEN, CLAM_REST

drw_X:
    ldy #MS_X0
    lda o_state,x
    beq @paint
    lsr a
    beq @shake
    iny
    bne @paint
@shake:
    lda frame
    and #2
    beq @paint
    inc spr_x
    bne @paint
    inc spr_x+1
@paint:
    jmp paint

hit_X:
    lda o_state,y
    cmp #2
    beq @pass
    jmp bounce
@pass:
    clc
    rts

; ---------------------------------------------------------- Y, rana de cuerda: dos saltos cortos y, tras croar, uno largo que se pasa por debajo derrapando
; o_state: 0 en el suelo, 1 croa, 2 en el aire. o_timer: cuadros que le quedan de descanso o de aviso. o_aux: saltos cortos que lleva
Y_HP   = 3
Y_DMG  = 2
Y_ELEM = V_WATER
Y_DX   = 2
Y_DY   = 4
Y_W    = 12
Y_H    = 12
FROG_NEAR  = 96
FROG_REST  = 24
FROG_CROAK = 20
HOP_X  = $0100
HOP_Y  = -$0280
LEAP_X = $0200
LEAP_Y = -$0480

upd_Y:
    lda o_state,x
    beq @ground
    lsr a
    bne @air
    dec o_timer,x
    bne @done
    ldy #1                ; salta de verdad
    bne @jump
@ground:
    lda o_timer,x
    beq @ready
    dec o_timer,x
@done:
    rts
@ready:
    jsr foe_face
    cmp #FROG_NEAR
    bcs @done
    lda o_aux,x
    cmp #2
    bcc @hop
    lda #0
    sta o_aux,x
    inc o_state,x
    lda #FROG_CROAK
    sta o_timer,x
    lda #SFX_ALERT_CHARGE
    jmp play_sfx
@hop:
    inc o_aux,x
    ldy #0
@jump:                    ; Y = 0 el corto, 1 el largo
    lda #2
    sta o_state,x
    lda jump_yl,y
    sta o_vyl,x
    lda jump_yh,y
    sta o_vyh,x
    lda jump_x,y
    ldy o_dir,x
    beq @speed
    eor #$FF
    clc
    adc #1
@speed:
    sta o_vxh,x
    lda o_aux,x           ; el corto no la saca de su muelle: si no va a caer en suelo firme, salta en el sitio
    beq @done
    lda #17
    sta tmp
    lda #28
    ldy #<-12
    jsr foe_muzzle
    jsr foe_class
    cmp #COL_AIR
    beq @still
    rts
@air:
    jsr foe_blocked
    bcc @fly
    jsr @still
@fly:
    jsr foe_gravity
    jsr foe_move
    jsr foe_floor
    bcc @done
    lda #0
    sta o_state,x
    lda #FROG_REST
    sta o_timer,x
@still:
    lda #0
    sta o_vxh,x
    rts
jump_x:  .byte >HOP_X, >LEAP_X
jump_yl: .byte <HOP_Y, <LEAP_Y
jump_yh: .byte >HOP_Y, >LEAP_Y

drw_Y:
    lda o_state,x
    beq @sit
    eor #3                ; en el aire, Y1; croando, Y2
@sit:
    clc
    adc #MS_Y0
    tay
    jmp paint
hit_Y = foe_none

; ---------------------------------------------------------- Z, buzo: camina por el fondo, levanta el ancla y la lanza a 48 px; el ancla vuelve
; o_state: 0 camina, 1 la levanta, 2 la tiene fuera. o_timer: cuadros que le quedan en 1 o en 2, o de descanso. o_aux: el hueco del ancla; caminando, si toca mirar
Z_HP   = 4
Z_DMG  = 2
Z_ELEM = 0
Z_DX   = 2
Z_DY   = 0
Z_W    = 12
Z_H    = 32
DIVER_NEAR = 64
DIVER_LIFT = 30
DIVER_OUT  = 48                   ; 24 cuadros de ida y 24 de vuelta, a 2 px
DIVER_REST = 60

upd_Z:
    lda o_state,x
    bne @busy
    lda o_timer,x
    beq @look
    dec o_timer,x
    lda #$80
    ldy #0
    jmp foe_walk
@look:
    lda o_aux,x           ; un cuadro mira y el siguiente anda: las dos cosas a la vez gastan demasiado
    eor #1
    sta o_aux,x
    lsr a
    bcs @eyes
    lda #0
    ldy #1
    jmp foe_walk
@eyes:
    jsr foe_near
    cmp #DIVER_NEAR
    bcs @done
    tya
    eor o_dir,x
    bne @done             ; le da la espalda
    lda py                ; a su altura, medio cuerpo arriba o abajo
    sec
    sbc o_y,x
    clc
    adc #19
    cmp #39
    bcs @done
    lda #DIVER_LIFT
    sta o_timer,x
    inc o_state,x
    lda #SFX_ALERT
    jmp play_sfx
@busy:
    lsr a
    beq @lift
    lda o_timer,x
    cmp #DIVER_OUT
    beq @blade
    cmp #DIVER_OUT/2
    bne @tick
    ldy o_aux,x           ; el ancla da la vuelta, si sigue ahí
    lda e_type,y
    cmp #ANCHOR
    bne @tick
    lda #0
    sec
    sbc e_vxh,y
    sta e_vxh,y
    lda #DIVER_OUT/2
    sta e_time,y
@tick:
    dec o_timer,x
    bne @done
    lda #0
    sta o_state,x
    lda #DIVER_REST
    sta o_timer,x
@done:
    rts
@lift:
    dec o_timer,x
    bne @done
    lda #2
    sta tmp
    lda #8
    ldy #<-8
    jsr foe_muzzle
    lda #0
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #2
    sta tmp+1
    lda #ANCHOR
    jsr foe_shoot
    lda #1
    bcc @wait             ; sin hueco para el ancla: lo intenta otra vez
    lda #DIVER_OUT/2+2     ; si matan al buzo no pasa de aquí
    sta e_time,y
    tya
    sta o_aux,x
    inc o_state,x
    lda #DIVER_OUT
@wait:
    sta o_timer,x
    rts
@blade:                   ; suena un cuadro después de lanzarla, por lo mismo
    dec o_timer,x
    lda #SFX_BLADE
    jmp play_sfx

drw_Z:
    lda o_state,x
    beq @walk
    lsr a
    beq @lift
    ldy #MS_Z3
    jsr paint
    ldx obj_i
    lda o_timer,x         ; la cadena, a medio camino del ancla
    cmp #DIVER_OUT/2
    bcc @chain
    lda #DIVER_OUT
    sbc o_timer,x
@chain:
    sta tmp
    lda #4
    ldy #MS_chain0
    bne @beside
@lift:
    ldy #MS_Z2
    jsr paint
    lda #<-8              ; el ancla, por encima del casco
    sta tmp
    lda #<-14
    ldy #MS_anchor0
@beside:                  ; Y = dibujo, A = lo que baja, tmp = lo que se adelanta
    pha
    ldx obj_i
    lda o_dir,x
    beq @right
    lda #0
    sec
    sbc tmp
    sta tmp
@right:
    ldx #0
    lda tmp
    bpl @plus
    dex
@plus:
    clc
    adc spr_x
    sta spr_x
    txa
    adc spr_x+1
    sta spr_x+1
    pla
    clc
    adc spr_y
    sta spr_y
    jmp paint
@walk:
    ldy #MS_Z0
    lda o_x,x
    and #8
    beq @paint
    iny
@paint:
    jmp paint
hit_Z = foe_none

; ---------------------------------------------------------- el agua electrificada: brilla mientras pica, y parpadea medio segundo antes
LIVE_FROM  = 84                   ; columnas de la cámara en las que nada más usa ese color
LIVE_TO    = 110
LIVE_WARN  = 30
LIVE_COLOR = $38
CABLE_X    = 104*16+4             ; la punta del cable roto
CABLE_Y    = 104

bank_start:
    rts

bank_tick:
    ldx pal_target+11
    lda cam_col
    cmp #LIVE_FROM
    bcc @color
    cmp #LIVE_TO
    bcs @color
    lda live_timer
    cmp #LIVE_ON
    bcc @on
    cmp #LIVE_CYCLE-LIVE_WARN
    bcc @color
    and #4
    bne @color
@on:
    ldx #LIVE_COLOR
    lda live_timer
    and #15
    bne @color
    lda #<CABLE_X
    sta cx
    lda #>CABLE_X
    sta cx+1
    lda #CABLE_Y
    sta cy
    lda #FX_SPARK
    jsr fx_spawn
    lda live_timer
    bne @bright
    lda #SFX_ZAP
    jsr play_sfx
@bright:
    ldx #LIVE_COLOR
@color:
    cpx pal_buf+11
    beq @done
    stx pal_buf+11
    lda #1
    sta pal_dirty
@done:
    rts

bank_draw:
    rts

PEARL  = EB_OWN
ANCHOR = EB_OWN+1
bullets:
    .byte 2, V_WATER, 1, 5, 6, 5, 0, MS_pearl0
    .byte 3, 0, 2, 1, 12, 14, BF_GHOST|BF_STAY, MS_anchor0
