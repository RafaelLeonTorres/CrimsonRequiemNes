; Nivel 8: la galería de los relojes. Rueda dentada (N), soldado de cuerda (O), cuco (Q), caja de sorpresas (X),
; ratón (Y) y bailarina (Z); las M son engranajes y agujas. Casi todo se mueve con el reloj de la música: mus_bar y mus_frame.

; ---------------------------------------------------------- el reloj de dos compases
; A = desfase (0 o 96) -> A = cuadro dentro de un ciclo de dos compases, de 0 a 191
two_bars:
    sta tmp
    lda mus_bar
    lsr a
    lda mus_frame
    bcc @first
    clc
    adc #96
@first:
    clc
    adc tmp               ; C=1 solo si pasa de 255
    bcs @wrap
    cmp #192
    bcc @done
@wrap:
    sbc #192              ; aquí C=1
@done:
    rts

; X = enemigo -> A = 96 en las columnas impares: dos seguidos van a destiempo
odd_column:
    lda o_x,x
    and #16
    beq @done
    lda #96
@done:
    rts

; ---------------------------------------------------------- N, rueda dentada: rueda, rebota en las paredes y salta los escalones de un bloque
; o_state: 0 en el suelo, 1 en el aire
N_HP   = 3
N_DMG  = 2
N_ELEM = 0
N_DX   = 1
N_DY   = 1
N_W    = 14
N_H    = 15
WHEEL_HOP = -$0340                ; sube 21 px: un escalón y algo más

upd_N:
    lda #0
    sta o_vxl,x
    sta o_vxh,x
    jsr foe_blocked
    bcc @clear
    lda cy                ; ¿es un escalón? se mira un bloque más arriba
    sec
    sbc #16
    sta cy
    jsr foe_wall
    bcs @turn
    lda o_state,x
    bne @fall             ; subiendo: no avanza hasta librar el canto
    lda #<WHEEL_HOP
    sta o_vyl,x
    lda #>WHEEL_HOP
    sta o_vyh,x
    inc o_state,x
    bne @move
@clear:
    lda o_state,x
    bne @roll
    jsr foe_ledge
    bcc @roll
    jsr wheel_under       ; un bloque más abajo se puede caer; más, no
    bcc @roll
@turn:
    lda o_dir,x
    eor #1
    sta o_dir,x
    jmp @fall
@roll:
    ldy o_dir,x
    lda roll_l,y
    sta o_vxl,x
    lda roll_h,y
    sta o_vxh,x
@fall:
    jsr foe_gravity
@move:
    jsr foe_move
    lda o_type,x
    beq @done             ; se ha caído del nivel
    jsr foe_floor
    lda #0
    rol a
    eor #1
    sta o_state,x
@done:
    rts
roll_l: .byte $80, $80
roll_h: .byte $01, $FE

; cx delante y cy en sus pies -> C=1 si dos bloques más abajo tampoco hay suelo
wheel_under:
    lda cy
    clc
    adc #16
    sta cy
    jsr foe_class
    cmp #COL_SOLID
    beq @floor
    cmp #COL_PLATFORM
    beq @floor
    sec
    rts
@floor:
    clc
    rts

drw_N:
    ldy #MS_N0
    lda o_x,x
    and #8
    beq @paint
    iny
@paint:
    jmp paint
hit_N = foe_none

; ---------------------------------------------------------- O, soldado de cuerda: avanza a tirones, con un escudo de hielo o de agua delante
; o_aux: 0 recién puesto, 1 con escudo, 2 sin él
O_HP   = 3
O_DMG  = 2
O_ELEM = V_ICE                    ; en las columnas impares, V_WATER
O_DX   = 2
O_DY   = 2
O_W    = 12
O_H    = 30
MARCH  = 12                       ; cuadros que anda de cada medio compás

upd_O:
    lda o_aux,x
    bne @march
    inc o_aux,x
    lda o_x,x
    and #16
    beq @march
    lda #V_WATER
    sta o_elem,x
@march:
    lda mus_frame
    cmp #48
    bcc @half
    sbc #48
@half:
    cmp #MARCH
    bcs @done
    lda #$80
    ldy #1
    jmp foe_walk
@done:
    rts

drw_O:
    lda o_aux,x
    cmp #2
    ldy #MS_O4
    bcs @step
    ldy #MS_O0
    lda o_elem,x
    cmp #V_WATER
    bne @step
    ldy #MS_O2
@step:
    lda o_x,x
    and #4
    beq @paint
    iny
@paint:
    jmp paint

; El escudo para de frente todo menos la voz que vence a su elemento, que lo rompe.
hit_O:
    lda o_aux,y
    cmp #2
    bcs @pass
    lda o_elem,y
    cmp #V_WATER
    lda #V_FIRE
    bcc @weak
    lda #V_THUNDER
@weak:
    sta tmp
    lda shot_k
    lsr a
    cmp tmp
    beq @break
    lda s_dir,x
    cmp o_dir,y           ; por la espalda no lo cubre
    beq @pass
    cpx #BODY
    beq @clink
    jsr shot_spend
@clink:
    jsr clink
    ldy hit_i
    ldx shot_i
    sec
    rts
@pass:
    clc
    rts
@break:
    lda #2
    sta o_aux,y
    lda #0
    sta o_elem,y
    lda #8
    sta o_flash,y
    lda o_x,y
    sta cx
    lda o_xh,y
    sta cx+1
    lda o_y,y
    clc
    adc #8
    sta cy
    lda #0
    sta cy+1
    cpx #BODY
    beq @boom
    jsr shot_spend
@boom:
    lda #FX_BOOM
    jsr fx_spawn
    lda #SFX_SHARD
    jsr play_sfx
    ldy hit_i
    ldx shot_i
    sec
    rts

; ---------------------------------------------------------- Q, cuco: cada cuatro compases se asoma 30 cuadros, sale 48 px y vuelve a su casilla, que está a su derecha
; o_state: 0 dentro, 1 asomado o fuera. o_vx: la x de su celda. o_aux: 0 recién puesto
Q_HP   = 2
Q_DMG  = 2
Q_ELEM = 0
Q_DX   = 1
Q_DY   = 2
Q_W    = 14
Q_H    = 12
CUCKOO_PEEK = 30
CUCKOO_BACK = 70                  ; desde aquí vuelve
CUCKOO_HIDE = 240
CUCKOO_HEAR = 160

upd_Q:
    lda o_aux,x
    bne @clock
    inc o_aux,x
    lda o_x,x
    sta o_vxl,x
    lda o_xh,x
    sta o_vxh,x
@clock:
    lda #1
    sta o_dir,x
    lda mus_bar
    and #3
    bne @inside
    lda o_state,x
    bne @out
    lda mus_frame
    cmp #CUCKOO_PEEK
    bcs @inside           ; ha llegado tarde: espera a la siguiente
    inc o_state,x
    jsr foe_near
    cmp #CUCKOO_HEAR
    bcs @out
    lda #SFX_ALERT_CHARGE
    jsr play_sfx
@out:                     ; tmp+1 = px a la izquierda de su celda, con signo
    lda o_base,x
    sta o_y,x
    lda mus_frame
    cmp #CUCKOO_PEEK
    bcs @fly
    lda #<-8              ; asomado, medio metido
    bne @place
@fly:
    cmp #CUCKOO_PEEK+24
    bcs @far
    sbc #CUCKOO_PEEK-1    ; C=0: resta CUCKOO_PEEK
    asl a
    jmp @place
@far:
    cmp #CUCKOO_BACK
    bcs @back
    lda #48
    bne @place
@back:
    sbc #CUCKOO_BACK      ; C=1
    asl a
    eor #$FF
    clc
    adc #48+1
@place:
    ldy #0
    sty tmp+2
    sta tmp+1
    cmp #$80
    bcc @positive
    dec tmp+2
@positive:
    lda o_vxl,x
    sec
    sbc tmp+1
    sta o_x,x
    lda o_vxh,x
    sbc tmp+2
    sta o_xh,x
    rts
@inside:
    lda #0
    sta o_state,x
    lda #CUCKOO_HIDE
    sta o_y,x
    lda o_vxl,x
    sta o_x,x
    lda o_vxh,x
    sta o_xh,x
    rts

drw_Q:
    lda o_state,x
    beq @done
    ldy #MS_Q0
    lda mus_frame
    cmp #CUCKOO_PEEK
    bcc @paint
    and #4
    beq @paint
    iny
@paint:
    jmp paint
@done:
    rts
hit_Q = foe_none

; ---------------------------------------------------------- X, caja de sorpresas: la tapa tiembla 30 cuadros y, al empezar el compás, la cabeza salta 48 px
; o_y: lo alto de la cabeza; o_base: lo alto de la caja cerrada. o_state: 0 quieta, 1 tiembla, 2 abierta. o_aux: 0 recién puesta
X_HP   = 3
X_DMG  = 0                        ; cerrada es un bloque: solo daña la cabeza, con foe_strike
X_ELEM = 0
X_DX   = 0
X_DY   = 0
X_W    = 16
X_H    = 56                       ; abierta, los disparos a la altura de Aria dan en el muelle
JACK_WARN = 162                   ; del ciclo de 192
JACK_UP   = 48                    ; cuadros arriba
JACK_HURT = 2

upd_X:
    lda o_aux,x
    bne @run
    inc o_aux,x
    lda o_y,x             ; su caja es tan alta que ha aparecido 40 px arriba
    clc
    adc #X_H-16
    sta o_y,x
    sta o_base,x
@run:
    jsr odd_column
    jsr two_bars
    tay                   ; -> Y = cuadro del ciclo
    lda #1
    sta o_solid,x
    cpy #60
    bcs @closed
    lda #0
    sta o_solid,x
    cpy #6                ; sube 8 px por cuadro, aguanta y baja 4
    bcs @high
    tya
    asl a
    asl a
    asl a
    adc #8                ; C=0
    bne @head
@high:
    cpy #JACK_UP
    bcs @down
    lda #48
    bne @head
@down:
    sty tmp
    lda #59
    sec
    sbc tmp
    asl a
    asl a
@head:
    sta tmp+3             ; lo que ha salido
    lda o_base,x
    sec
    sbc tmp+3
    sta o_y,x
    lda o_state,x
    cmp #2
    beq @strike
    lda #2
    sta o_state,x
    jsr foe_near
    cmp #128
    bcs @strike
    lda #SFX_SPRING
    jsr play_sfx
@strike:
    lda o_base,x
    sec
    sbc o_y,x
    beq @done
    sta tmp+3
    lda #0
    sta tmp
    sta tmp+1
    lda #16
    sta tmp+2
    tay
    lda #JACK_HURT
    jmp foe_strike
@closed:
    lda o_base,x
    sta o_y,x
    cpy #JACK_WARN
    bcc @still
    lda o_state,x
    bne @done
    inc o_state,x
    jsr foe_near
    cmp #128
    bcs @done
    lda #SFX_ALERT_CHARGE
    jmp play_sfx
@still:
    lda #0
    sta o_state,x
@done:
    rts

drw_X:
    lda o_base,x
    sec
    sbc o_y,x             ; A = lo que ha salido
    cmp #12
    bcc @closed
    ldy #MS_X2
    cmp #28
    bcc @open
    iny
    cmp #44
    bcc @open
    iny
@open:                    ; los dibujos abiertos miden 32, 48 y 64: acaban donde la caja
    sta tmp
    tya
    sec
    sbc #MS_X2-1
    asl a
    asl a
    asl a
    asl a
    sta tmp+1             ; 16, 32 o 48 por encima de la caja
    lda tmp
    sec
    sbc tmp+1             ; (o_base - o_y) - alto, con signo
    sty tmp+2
    ldy #0
    cmp #$80
    bcc @add
    dey
@add:
    clc
    adc spr_y
    sta spr_y
    tya
    adc spr_y+1
    sta spr_y+1
    ldy tmp+2
    jmp paint
@closed:
    ldy #MS_X0
    lda o_state,x
    beq @paint
    lda frame
    and #2
    beq @paint
    iny                   ; tiembla la tapa
@paint:
    jmp paint

hit_X:
    lda o_base,y
    cmp o_y,y
    bne @open
    cpx #BODY
    beq @clink
    jsr shot_spend
@clink:
    jsr clink
    ldy hit_i
    ldx shot_i
    sec
    rts
@open:
    clc
    rts

; ---------------------------------------------------------- Y, ratón de cuerda: corre 3 segundos y se para 1 a darse cuerda
; o_state: 0 quieto hasta que Aria llega, 1 corre, 2 se da cuerda. o_timer: cuadros que le quedan
Y_HP   = 1
Y_DMG  = 2
Y_ELEM = 0
Y_DX   = 0
Y_DY   = 8
Y_W    = 16
Y_H    = 8                        ; dibuja 12 de alto; la caja deja pasar el disparo de pie, como al cangrejo
MOUSE_NEAR = 112
MOUSE_RUN  = 180
MOUSE_WIND = 60

upd_Y:
    lda o_state,x
    beq @wait
    dec o_timer,x
    bne @go
    eor #3                ; 1 <-> 2
    sta o_state,x
    ldy #MOUSE_RUN
    cmp #1
    beq @set
    ldy #MOUSE_WIND
@set:
    tya
    sta o_timer,x
    rts
@go:
    cmp #1
    bne @done
    lda #$80
    ldy #2
    jmp foe_walk
@wait:
    jsr foe_face
    cmp #MOUSE_NEAR
    bcs @done
    lda #2                ; antes de arrancar chirría dándose cuerda
    sta o_state,x
    lda #MOUSE_WIND/2
    sta o_timer,x
    lda #SFX_GEAR
    jmp play_sfx
@done:
    rts

drw_Y:
    ldy #MS_Y0
    lda o_state,x
    cmp #1
    bne @winding
    lda o_x,x
    and #4
    beq @paint
    iny
    bne @paint
@winding:
    cmp #2
    bne @paint
    lda frame             ; la llave da vueltas
    and #8
    beq @paint
    ldy #MS_Y2
@paint:
    jmp paint
hit_Y = foe_none

; ---------------------------------------------------------- Z, bailarina: girando devuelve los disparos; cada dos compases se para 40 cuadros
; o_state: 0 gira, 1 parada
Z_HP   = 3
Z_DMG  = 2
Z_ELEM = 0
Z_DX   = 1
Z_DY   = 1
Z_W    = 14
Z_H    = 31
DANCE_STOP = 40

upd_Z:
    lda #0
    jsr two_bars
    ldy #0
    cmp #DANCE_STOP
    bcs @set
    iny
@set:
    tya
    sta o_state,x
    rts

drw_Z:
    ldy #MS_Z2
    lda o_state,x
    bne @paint
    ldy #MS_Z0
    lda frame
    and #4
    beq @paint
    iny
@paint:
    jmp paint

hit_Z:
    lda o_state,y
    ora o_ice,y
    bne @pass
    jmp foe_reflect
@pass:
    clc
    rts

; ---------------------------------------------------------- M, engranajes y agujas: todo su movimiento sale del reloj, y vuelven siempre al mismo sitio
; o_aux: su número en el mapa. o_state: 0 recién puesta. o_vx y o_base: su celda
M_HP   = 0
M_DMG  = 0
M_ELEM = 0
M_DX   = 0
M_DY   = 0
M_W    = 32
M_H    = 8
PATH_SIDE = 0                     ; va 64 px a la derecha y vuelve
PATH_LIFT = 1                     ; sube 32 px y vuelve
PATH_HAND = 2                     ; aguja: un cuarto de vuelta por compás, a 48 px de su celda

upd_M:
    lda #1
    sta o_solid,x
    lda o_state,x
    bne @move
    inc o_state,x
    lda o_x,x
    sta o_vxl,x
    lda o_xh,x
    sta o_vxh,x
@move:
    ldy o_aux,x
    dey
    lda path_kind,y
    cmp #PATH_HAND
    beq @hand
    lda path_phase,y
    jsr two_bars
    cmp #96               ; ida y vuelta: 0..95..0
    bcc @up
    eor #$FF              ; 255 - t; y 191 - t = 255 - t - 64
    sec
    sbc #64
@up:
    sec
    sbc #16               ; 16 cuadros quieta en cada punta
    bcs @moving
    lda #0
@moving:
    cmp #64
    bcc @offset
    lda #64
@offset:
    ldy o_aux,x
    dey
    pha
    lda path_kind,y
    beq @side
    pla
    lsr a
    sta tmp
    lda o_base,x
    sec
    sbc tmp
    sta o_y,x
    rts
@side:
    pla
    clc
    adc o_vxl,x
    sta o_x,x
    lda o_vxh,x
    adc #0
    sta o_xh,x
    rts
@hand:                    ; A = paso de la aguja: 0 a 127, 32 por compás
    lda mus_bar
    clc
    adc path_phase,y
    and #3
    asl a
    asl a
    asl a
    asl a
    asl a
    sta tmp
    lda mus_frame
    sec
    sbc #64
    bcc @rest
    cmp #32
    bcc @add
    lda #32
@add:
    clc
    adc tmp
    sta tmp
@rest:
    lda tmp
    and #31
    tay                   ; Y = dentro del cuadrante, tmp+1 = el complementario
    sta tmp+1
    lda #32
    sec
    sbc tmp+1
    sta tmp+1
    lda hand_sin,y        ; tmp+2 = R sen, tmp+3 = R cos
    sta tmp+2
    ldy tmp+1
    lda hand_sin,y
    sta tmp+3
    lda tmp               ; cuadrante: 0 arriba a la derecha, y en el sentido del reloj
    and #96
    beq @q0
    cmp #64
    beq @q2
    bcs @q3
    lda tmp+3             ; q1: dx = cos, dy = sen
    ldy tmp+2
    jmp @set
@q0:                      ; dx = sen, dy = -cos
    lda #0
    sec
    sbc tmp+3
    tay
    lda tmp+2
    jmp @set
@q2:                      ; dx = -sen, dy = cos
    ldy tmp+3
    lda #0
    sec
    sbc tmp+2
    jmp @set
@q3:                      ; dx = -cos, dy = -sen
    lda #0
    sec
    sbc tmp+2
    tay
    lda #0
    sec
    sbc tmp+3
@set:                     ; A = dx e Y = dy, con signo
    sta tmp+1
    tya
    clc
    adc o_base,x
    sta o_y,x
    ldy o_aux,x
    lda tmp+1
    clc
    adc path_dx-1,y
    ldy #0
    cmp #$80
    bcc @positive
    dey
@positive:
    clc
    adc o_vxl,x
    sta o_x,x
    tya
    adc o_vxh,x
    sta o_xh,x
    rts
; las M del mapa, en orden: tramo 0, las tres del 2, la del 4, las dos agujas del 7 y la del 8
path_kind:  .byte PATH_SIDE, PATH_LIFT, PATH_LIFT, PATH_LIFT, PATH_LIFT, PATH_HAND, PATH_HAND, PATH_LIFT
path_phase: .byte 0, 0, 96, 96, 0, 0, 2, 96
path_dx:    .byte 0, 0, 0, 0, 0, 0, <-16, 0            ; la segunda aguja está una columna más allá
hand_sin:   .byte 0, 2, 5, 7, 9, 12, 14, 16, 18, 21, 23, 25, 27, 29, 30, 32, 34, 36, 37, 39, 40, 41, 42, 43, 44, 45, 46, 47, 47, 47, 48, 48, 48

drw_M:
    ldy o_aux,x
    lda path_kind-1,y
    cmp #PATH_HAND
    ldy #MS_M2
    bcs @paint
    ldy #MS_M0
    lda o_x,x
    eor o_y,x
    and #4
    beq @paint
    iny
@paint:                   ; el dibujo mide 24 y la caja 32: tres sprites por línea en vez de cuatro
    lda spr_x
    clc
    adc #4
    sta spr_x
    bcc @centred
    inc spr_x+1
@centred:
    jmp paint
hit_M = foe_none

; ---------------------------------------------------------- en la antesala, el tictac se acelera
TICK_FROM = 160                   ; columnas del tramo 10
TICK_TO   = 176

bank_start:
    rts

bank_tick:
    lda cam_col
    cmp #TICK_FROM-8
    bcc @done
    cmp #TICK_TO-4
    bcs @done
    ldy #31               ; cada 32 cuadros y, pasada la baliza, cada 16
    cmp #TICK_FROM
    bcc @slow
    ldy #15
@slow:
    tya
    and frame
    bne @done
    lda #SFX_GEAR
    jmp play_sfx
@done:
    rts

bank_draw:
    rts
bullets:
