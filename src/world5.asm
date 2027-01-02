; Nivel 5: las agujas de la tormenta. Operario (N), nubarrón (O), bobinas (Q), chispa (X), paraguas (Y) y búho (Z); al final, la vagoneta y los rayos.

; ---------------------------------------------------------- N, operario de cable: recorre su cable y suelta la llave sobre quien pase por debajo
; o_state: 0 recorre el cable, 1 alza el brazo. o_timer: cuadros que le quedan de descanso o de aviso
N_HP   = 2
N_DMG  = 2
N_ELEM = 0
N_DX   = 2
N_DY   = 4
N_W    = 10
N_H    = 28
WORKER_NEAR = 24
WORKER_ARM  = 24
WORKER_REST = 60

upd_N:
    lda o_state,x
    bne @arm
    lda frame
    lsr a
    bcs @still
    lda #16
    jsr cable_step
@still:
    lda o_timer,x
    beq @look
    dec o_timer,x
@done:
    rts
@look:
    jsr foe_near
    cmp #WORKER_NEAR
    bcs @done
    lda py+1
    bne @done
    lda py                ; la tiene por debajo si py > o_y + 32
    sec
    sbc #33
    bcc @done
    cmp o_y,x
    bcc @done
    inc o_state,x
    lda #WORKER_ARM
    sta o_timer,x
    lda #SFX_ALERT
    jmp play_sfx
@arm:
    dec o_timer,x
    bne @done
    dec o_state,x
    lda #WORKER_REST
    sta o_timer,x
    lda #24
    sta tmp
    lda #4
    tay
    jsr foe_muzzle
    lda #0
    sta tmp
    sta tmp+1
    sta tmp+2
    sta tmp+3
    lda #WRENCH
    jsr foe_shoot
    lda #SFX_DROP
    jmp play_sfx

drw_N:
    ldy #MS_N2
    lda o_state,x
    bne @paint
    ldy #MS_N0
    lda o_x,x
    and #8
    beq @paint
    iny
@paint:
    jmp paint
hit_N = foe_none

; ---------------------------------------------------------- O, nubarrón: se pone encima de Aria, se oscurece y descarga un rayo
; o_state: 0 la sigue, 1 se oscurece y descarga. o_timer: cuadros que le quedan de descanso o de descarga
O_HP   = 3
O_DMG  = 2
O_ELEM = V_THUNDER
O_DX   = 3
O_DY   = 2
O_W    = 26
O_H    = 12
CLOUD_NEAR = 112
CLOUD_OVER = 64
CLOUD_TOP  = 24
CLOUD_DARK = 42
CLOUD_REST = 90
CLOUD_HIGH = 56           ; con Aria más arriba (py) va por encima de la tormenta
CLOUD_LOW  = 96           ; donde se queda entonces, para no tapar las cornisas

upd_O:
    lda o_state,x
    beq @follow
    dec o_timer,x
    bne @done
    dec o_state,x
    lda #CLOUD_REST
    sta o_timer,x
@done:
    rts
@follow:
    lda py+1              ; por encima de la tormenta no la sigue ni descarga: se queda abajo
    bmi @below
    lda py
    cmp #CLOUD_HIGH
    bcs @near
@below:
    lda o_y,x
    cmp #CLOUD_LOW
    bcs @done
    inc o_y,x
    rts
@near:
    jsr foe_near
    cmp #CLOUD_NEAR
    bcs @done
    lda py+1
    bne @top
    lda py
    sec
    sbc #CLOUD_OVER
    bcc @top
    cmp #CLOUD_TOP
    bcs @height
@top:
    lda #CLOUD_TOP
@height:
    cmp o_y,x
    beq @side
    bcc @up
    inc o_y,x
    bne @side
@up:
    dec o_y,x
@side:
    lda px                ; tmp = lo que le falta para quedar centrada: px - 11 - o_x
    sec
    sbc #11
    sta tmp
    lda px+1
    sbc #0
    sta tmp+1
    lda tmp
    sec
    sbc o_x,x
    sta tmp
    lda tmp+1
    sbc o_xh,x
    bmi @left
    ora tmp
    beq @over
    inc o_x,x
    bne @over
    inc o_xh,x
    bne @over
@left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
@over:
    lda o_timer,x
    beq @ready
    dec o_timer,x
@wait:
    rts
@ready:
    lda tmp
    clc
    adc #3
    cmp #7                ; a 3 px o menos
    bcs @wait
    inc o_state,x
    lda #CLOUD_DARK
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jsr play_sfx
    lda #16
    sta tmp
    tay
    jsr foe_muzzle
    lda o_y,x
    clc
    adc #12
    jsr ray_at
    ldx obj_i
    rts

drw_O:
    ldy #MS_O0
    lda o_state,x
    beq @paint
    lda o_timer,x
    cmp #RAY_TIME+1
    bcc @dark
    lda frame
    and #4
    beq @paint
@dark:
    iny
@paint:
    jmp paint
hit_O = foe_none

; ---------------------------------------------------------- Q, barrera de bobinas: entre las dos, un arco que va y viene. Solo se rompe la de abajo
; o_state: 0 apagada, 1 chispea, 2 encendida. o_timer: cuadros en ese estado. o_aux: 0 si está recién puesta
Q_HP   = 4
Q_DMG  = 2
Q_ELEM = V_THUNDER
Q_DX   = 1
Q_DY   = 65
Q_W    = 14
Q_H    = 15
COIL_OFF  = 70
COIL_WARN = 20
COIL_ON   = 60
COIL_HURT = 3
COIL_HEAR = 128

upd_Q:
    lda o_aux,x
    bne @count
    inc o_aux,x
    lda o_x,x             ; dos barreras seguidas van a destiempo
    and #16
    beq @count
    inc o_state,x
@count:
    inc o_timer,x
    ldy o_state,x
    lda o_timer,x
    cmp coil_len,y
    bcc @same
    lda #0
    sta o_timer,x
    iny
    cpy #3
    bcc @set
    ldy #0
@set:
    tya
    sta o_state,x
    beq @done
    jsr foe_near
    cmp #COIL_HEAR
    bcs @done
    ldy o_state,x
    lda coil_sound-1,y
    jmp play_sfx
@same:
    lda o_state,x
    cmp #2
    bne @done
    lda #4
    sta tmp
    lda #16
    sta tmp+1
    lda #8
    sta tmp+2
    lda #48
    sta tmp+3
    lda #COIL_HURT
    ldy #16
    jmp foe_strike
@done:
    rts
coil_len:   .byte COIL_OFF, COIL_WARN, COIL_ON
coil_sound: .byte SFX_ALERT, SFX_ZAP

drw_Q:
    ldy #MS_Q0
    lda spr_x+1           ; a medio salir de la pantalla, solo las bobinas: recortar el arco cuesta demasiado
    bne @paint
    lda spr_x
    cmp #256-15
    bcs @paint
    lda o_state,x
    beq @paint
    cmp #2
    bne @flicker
    ldy #MS_Q2
@flicker:
    lda frame
    and #4
    beq @paint
    iny
@paint:
    jmp paint
hit_Q = foe_none

; ---------------------------------------------------------- X, chispa errante: da vueltas pegada a sus bloques, como las agujas del reloj
; o_state: el lado por el que va: 0 arriba, 1 derecha, 2 abajo, 3 izquierda. o_aux: 0 si está recién puesta
X_HP   = 2
X_DMG  = 2
X_ELEM = V_THUNDER
X_DX   = 2
X_DY   = 2
X_W    = 12
X_H    = 12

upd_X:
    lda o_aux,x
    bne @turn
    inc o_aux,x
    lda o_y,x             ; aparece de pie según su caja, 2 px por debajo de su celda
    and #$F0
    sta o_y,x
@turn:
    lda o_x,x
    ora o_y,x
    and #15
    bne @go               ; solo mira cuando está alineada con los bloques
    ldy o_state,x
    lda ring_dy,y
    sta tmp
    lda ring_dx,y
    tay                   ; foe_muzzle lee A o Y según adónde mire
    jsr foe_muzzle
    jsr coll_at
    ldx obj_i
    cmp #COL_SOLID
    beq @go
    inc o_state,x         ; ha pasado la esquina
    lda o_state,x
    and #3
    sta o_state,x
@go:
    ldy o_state,x
    beq @right
    dey
    beq @down
    dey
    beq @left
    dec o_y,x
    rts
@right:
    inc o_x,x
    bne @done
    inc o_xh,x
@done:
    rts
@down:
    inc o_y,x
    rts
@left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
    rts
ring_dx: .byte 8, <-8, 8, 24     ; el centro del bloque que tiene al lado
ring_dy: .byte 24, 8, <-8, 8

drw_X:
    ldy #MS_X0
    lda frame
    and #4
    beq @paint
    iny
@paint:
    jmp paint
hit_X = foe_none

; ---------------------------------------------------------- Y, paraguas: baja meciéndose, se cierra encima de Aria y cae en picado. El torbellino de WIND se lo lleva
; o_state: 0 recién puesto, 1 espera arriba, 2 baja abierto, 3 cerrado, 4 cae, 5 clavado, 6 sube, 7 se lo lleva el viento
; o_timer: cuadros en ese estado o que le quedan. o_vx: la x en la que nació
Y_HP   = 2
Y_DMG  = 2
Y_ELEM = 0
Y_DX   = 2
Y_DY   = 1
Y_W    = 12
Y_H    = 30
BROLLY_NEAR  = 72
BROLLY_ABOVE = 48
BROLLY_SHUT  = 20
BROLLY_STUCK = 45
BROLLY_DIVE  = 4
BROLLY_HIDE  = 240        ; fuera de la pantalla
BROLLY_SKY   = 16
BROLLY_LOW   = 144        ; con la punta en el suelo de la fila 11

upd_Y:
    lda o_state,x
    asl a
    tay
    lda brolly_do+1,y
    pha
    lda brolly_do,y
    pha
    rts
brolly_do: .word brolly_new-1, brolly_wait-1, brolly_float-1, brolly_still-1, brolly_dive-1, brolly_still-1, brolly_rise-1, brolly_blown-1

brolly_new:
    lda o_x,x
    sta o_vxl,x
    lda o_xh,x
    sta o_vxh,x
brolly_home:
    lda o_vxl,x
    sta o_x,x
    lda o_vxh,x
    sta o_xh,x
    lda #BROLLY_HIDE
    sta o_y,x
    lda #1
    sta o_state,x
    rts

brolly_wait:
    jsr foe_near
    cmp #BROLLY_NEAR
    bcs brolly_done
    lda #BROLLY_SKY
    sta o_y,x
    lda #0
    sta o_timer,x
brolly_next:
    inc o_state,x
brolly_done:
    rts

brolly_still:             ; cerrado en el aire o clavado en el suelo
    dec o_timer,x
    beq brolly_next
    rts

brolly_float:
    inc o_timer,x
    lda o_timer,x
    and #3
    beq @swing
    inc o_y,x             ; 0,75 px por cuadro
@swing:
    lda o_timer,x
    lsr a
    and #31
    tay
    lda sine,y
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
    lda o_y,x
    cmp #BROLLY_LOW
    bcs @shut
    adc #31+BROLLY_ABOVE
    cmp py
    bcc brolly_done
    lda py+1
    bne brolly_done
@shut:
    lda #BROLLY_SHUT
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jsr play_sfx
    jmp brolly_next

brolly_dive:
    lda o_y,x
    clc
    adc #BROLLY_DIVE
    sta o_y,x
    cmp #208
    bcs brolly_out
    lda #32
    sta tmp
    lda #8
    tay
    jsr foe_muzzle
    jsr coll_at
    ldx obj_i
    cmp #COL_AIR
    bne @stuck
    rts
@stuck:
    lda o_y,x
    and #$F0              ; la punta, justo en el borde del bloque
    sta o_y,x
    lda #BROLLY_STUCK
    sta o_timer,x
    lda #SFX_SLAM
    jsr play_sfx
    jmp brolly_next
brolly_out:
    jmp foe_gone

brolly_rise:
    dec o_y,x
    dec o_y,x
    lda o_y,x
    cmp #BROLLY_SKY+1
    bcs @done
    jmp brolly_home
@done:
    rts

brolly_blown:
    lda o_y,x
    sec
    sbc #3
    sta o_y,x
    cmp #BROLLY_SKY
    bcc brolly_out
    lda o_dir,x
    bne @left
    lda o_x,x
    clc
    adc #3
    sta o_x,x
    bcc @done
    inc o_xh,x
@done:
    rts
@left:
    lda o_x,x
    sec
    sbc #3
    sta o_x,x
    bcs @done
    dec o_xh,x
    rts

hit_Y:
    lda shot_k
    cmp #V_WIND*2+1       ; el torbellino
    beq @blow
    clc
    rts
@blow:
    lda o_x,y             ; se aleja de Aria
    cmp px
    lda o_xh,y
    sbc px+1
    lda #0
    rol a
    eor #1
    sta o_dir,y
    lda #7
    sta o_state,y
    sec
    rts

drw_Y:
    ldy #MS_Y0
    lda o_state,x
    cmp #3
    bcc @paint
    cmp #6
    bcc @closed
    beq @paint
    lda frame             ; el viento lo abre y lo cierra
    and #4
    beq @paint
@closed:
    iny
@paint:
    jmp paint

; ---------------------------------------------------------- Z, búho vigía: mira a un lado y a otro; si ve a Aria, cae un rayo donde la vio
; o_state: 0 vigila, 1 llama al rayo. o_timer: cuadros que lleva mirando a ese lado, o que le quedan. o_aux: lo que le queda de descanso
Z_HP   = 3
Z_DMG  = 2
Z_ELEM = V_THUNDER
Z_DX   = 2
Z_DY   = 1
Z_W    = 12
Z_H    = 15
OWL_LOOK = 60
OWL_NEAR = 112
OWL_CALL = 42
OWL_REST = 60
OWL_SKY  = 24

upd_Z:
    lda o_state,x
    bne @call
    inc o_timer,x
    lda o_timer,x
    cmp #OWL_LOOK
    bcc @look
    lda #0
    sta o_timer,x
    lda o_dir,x
    eor #1
    sta o_dir,x
@look:
    lda o_aux,x
    beq @see
    dec o_aux,x
@done:
    rts
@see:
    lda py+1
    bne @done
    jsr foe_near
    cmp #OWL_NEAR
    bcs @done
    tya
    eor o_dir,x
    bne @done             ; le da la espalda
    inc o_state,x
    lda #OWL_CALL
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jsr play_sfx
    lda px
    clc
    adc #PW/2
    sta cx
    lda px+1
    adc #0
    sta cx+1
    lda py
    clc
    adc #PH/2
    sta cy
    lda #0
    sta cy+1
    lda #OWL_SKY
    jsr ray_at
    ldx obj_i
    rts
@call:
    dec o_timer,x
    bne @done
    dec o_state,x
    lda #OWL_REST
    sta o_aux,x
    rts

drw_Z:
    ldy #MS_Z1
    lda o_state,x
    bne @paint
    ldy #MS_Z0
    lda o_timer,x
    cmp #OWL_LOOK-6       ; está a punto de volverse: de frente
    bcc @paint
    ldy #MS_Z2
@paint:
    jmp paint
hit_Z = foe_none

; ---------------------------------------------------------- M, vagoneta: va y viene por su cable a 1 px por cuadro y espera en cada punta
M_HP   = 0
M_DMG  = 0
M_ELEM = 0
M_DX   = 0
M_DY   = 0
M_W    = 32
M_H    = 4
M_WAIT = 45

upd_M:
    lda #1
    sta o_solid,x
    lda o_timer,x
    beq @go
    dec o_timer,x
@done:
    rts
@go:
    lda #M_W
    jsr cable_step
    bcc @done
    lda #M_WAIT
    sta o_timer,x
    rts

; A = ancho del que cuelga: anda 1 px por el cable que tiene 8 px por debajo de su y. Si se le acaba, se vuelve y C=1.
cable_step:
    ldy o_dir,x
    bne @left
    clc
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    jmp @look
@left:
    lda o_x,x
    sec
    sbc #1
    sta cx
    lda o_xh,x
    sbc #0
@look:
    sta cx+1
    lda o_y,x
    clc
    adc #8
    sta cy
    lda #0
    sta cy+1
    jsr coll_at           ; X = el bloque
    cpx #BLOCK_cable
    beq @go
    ldx obj_i
    lda o_dir,x
    eor #1
    sta o_dir,x
    sec
    rts
@go:
    ldx obj_i
    lda o_dir,x
    bne @back
    inc o_x,x
    bne @done
    inc o_xh,x
@done:
    clc
    rts
@back:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
    clc
    rts

drw_M:
    ldy #MS_M0
    jmp paint
hit_M = foe_none

; ---------------------------------------------------------- los rayos: el del pararrayos, el del nubarrón y el del búho son el mismo
RAYS     = 4
RAY_WARN = 30                    ; cuadros que chispea el suelo antes de caer
RAY_TIME = 12                    ; los que dura
RAY_DMG  = 3
ROD_TIME  = 90                    ; cada cuánto cae en cada pararrayos
ROD_SKY   = 24                    ; por debajo del marcador
ray_t    = level_vars+0          ; cuadros que le quedan, contando el aviso; 0 = hueco libre
ray_x    = level_vars+4          ; su borde izquierdo
ray_xh   = level_vars+8
ray_top  = level_vars+12
ray_end  = level_vars+16         ; el suelo donde da
ray_i    = level_vars+20
ray_y    = level_vars+21
rod_clock = level_vars+22

; Un rayo de 16 px centrado en cx: avisa RAY_WARN cuadros y cae hasta el primer suelo que haya por debajo de cy, desde la altura A
; o desde el techo que haya entre ella y cy.
; C=1 si había hueco. Cambia X, Y, tmp+6 y tmp+7.
ray_at:
    sta tmp+6
    ldy #RAYS-1
@find:
    lda ray_t,y
    beq @free
    dey
    bpl @find
    clc
    rts
@free:
    sty ray_i
    lda #RAY_WARN+RAY_TIME+1
    sta ray_t,y
    lda cx
    sec
    sbc #8
    sta ray_x,y
    lda cx+1
    sbc #0
    sta ray_xh,y
    lda cx                ; la columna se lee aquí mismo: coll_at en cada fila cuesta el triple
    and #$F0
    sta lvl_ptr
    lda cx+1
    ora #>level_ram
    sta lvl_ptr+1
    lda cy
    lsr a
    lsr a
    lsr a
    lsr a
    cmp #13
    bcc @row
    lda #13               ; por debajo del nivel
@row:
    sta tmp+7
    tay
@up:
    dey
    bmi @sky
    tya
    jsr ray_px
    cmp tmp+6
    bcc @sky
    lda (lvl_ptr),y
    tax
    lda mt_coll,x
    beq @up
    iny
    tya
    jsr ray_px
    sta tmp+6
@sky:
    ldy ray_i
    lda tmp+6
    sta ray_top,y
    ldy tmp+7
@down:
    cpy #13
    bcs @floor
    lda (lvl_ptr),y
    tax
    lda mt_coll,x
    bne @floor
    iny
    bne @down
@floor:
    tya
    ldy ray_i
    jsr ray_px
    sta ray_end,y
    sec
    rts
ray_px:                   ; A = fila -> su altura
    asl a
    asl a
    asl a
    asl a
    rts

bank_start:
    rts

bank_tick:
    ldx #RAYS-1
@each:
    stx ray_i
    lda ray_t,x
    beq @next
    dec ray_t,x
    cmp #RAY_TIME+1
    bcc @hit
    bne @next
    lda #SFX_BOLT
    jsr play_sfx
@hit:
    lda ray_x,x
    sta b_x
    lda ray_xh,x
    sta b_x+1
    lda ray_top,x
    sta b_y
    lda #0
    sta b_y+1
    lda #16
    sta b_w
    lda ray_end,x
    sec
    sbc ray_top,x
    sta b_h
    jsr player_box
    jsr boxes_overlap
    bcc @next
    lda #RAY_DMG
    ldx #V_THUNDER
    jsr player_damage_by
@next:
    ldx ray_i
    dex
    bpl @each

    ldy rod_clock         ; una columna de la pantalla por cuadro: dos pararrayos no caen nunca en el mismo
    iny
    cpy #ROD_TIME
    bcc @tick
    ldy #0
@tick:
    sty rod_clock
    cpy #17
    bcs @done
    tya
    adc cam_col
    cmp #176              ; los de la cumbre son del jefe
    bcs @done
    sta tmp
    lsr a
    lsr a
    lsr a
    lsr a
    sta cx+1
    ora #>level_ram
    sta tmp+1
    lda tmp
    asl a
    asl a
    asl a
    asl a
    sta tmp
    ora #8
    sta cx
    ldy #12
@row:
    lda (tmp),y
    cmp #BLOCK_rod_top
    beq @rod
    dey
    bpl @row
@done:
    rts
@rod:
    tya
    asl a
    asl a
    asl a
    asl a
    sta cy
    lda #0
    sta cy+1
    lda #ROD_SKY
    jmp ray_at

; Mientras avisa, una chispa en el suelo donde va a dar; al caer, un zigzag de 8 px que barre los 16.
bank_draw:
    ldx #RAYS-1
@each:
    stx ray_i
    lda ray_t,x
    beq @next
    lda ray_end,x
    sec
    sbc #16
    sta ray_y
    lda ray_t,x
    cmp #RAY_TIME+1
    bcc @ray
    and #4
    beq @next
    lda #4
    ldy #MS_glint0
    jsr @paint
    jmp @next
@ray:
    lda ray_y            ; 0 a 3: por dónde va el zigzag a esa altura
    lsr a
    lsr a
    lsr a
    lsr a
    and #3
    tay
    lda ray_side,y
    ldy #MS_ray0
    jsr @paint
    ldx ray_i
    lda ray_y
    sec
    sbc #16
    bcc @next
    sta ray_y
    cmp ray_top,x
    bcs @ray
@next:
    ldx ray_i
    dex
    bpl @each
    rts
; A = px desde su borde, con el bit 6 si va reflejado; Y = dibujo
@paint:
    sty tmp
    ldx ray_i
    pha
    and #$40
    sta spr_flip
    pla
    and #$0F
    clc
    adc ray_x,x
    sta spr_x
    lda ray_xh,x
    adc #0
    sta spr_x+1
    lda spr_x
    sec
    sbc view_x
    sta spr_x
    lda spr_x+1
    sbc view_x+1
    sta spr_x+1
    lda ray_y
    sta spr_y
    lda #0
    sta spr_y+1
    lda #$FF
    sta spr_pal
    ldy tmp
    jmp paint
ray_side: .byte $40, $48, 8, 0   ; de abajo arriba

WRENCH = EB_OWN
bullets:
    .byte 2, 0, 1, 2, 6, 12, BF_FALL|BF_ANIM, MS_wrench0
