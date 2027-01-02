; Nivel 7: la fundición. Andante de escoria (W), brasa (N), prensa (O), cucharón (Q), caldera (X) y salamandra (Y); al final, el molde y el brillo de la lava.

press_clock = level_vars+0        ; de 0 a PRESS_CYCLE-1: lo siguen todas las prensas
mold_t      = level_vars+1        ; cuadros desde el último andante del molde

; ---------------------------------------------------------- W, andante de escoria: al morir deja una llama, salvo que lo venza WATER
W_HP   = 3
W_DMG  = 2
W_ELEM = V_FIRE
W_DX   = 3
W_DY   = 1
W_W    = 10
W_H    = 31
SLAG_TIME = 10                    ; 40 cuadros

upd_W:
    lda #$80
    ldy #0
    jmp foe_walk

drw_W:
    ldy #MS_W0
    lda o_x,x
    and #8
    beq @paint
    iny
@paint:
    jmp paint

hit_W:
    lda shot_k
    cmp #V_ICE*2+1        ; la escarcha nunca mata
    beq @done
    cmp #V_WATER*2
    bcs @done
    jsr foe_power
    cmp o_hp,y
    bcc @done
    lda o_x,y
    clc
    adc #8
    sta cx
    lda o_xh,y
    adc #0
    sta cx+1
    lda o_y,y
    clc
    adc #24
    sta cy
    lda #0
    sta cy+1
    lda #BLOCK_flame_top
    ldx #SLAG_TIME
    jsr block_temp
@done:
    clc
    rts

; ---------------------------------------------------------- N, brasa: salta 48 px fuera de la lava cada 90 cuadros; antes, una burbuja. Si su lava ya es roca, no sale
; o_state: 0 bajo la lava, 1 burbuja, 2 en el aire. o_timer: cuadros que le quedan en 0 o en 1. o_aux: 0 si está recién puesta
N_HP   = 1
N_DMG  = 2
N_ELEM = V_FIRE
N_DX   = 3
N_DY   = 3
N_W    = 10
N_H    = 10
EMBER_WAIT = 26
EMBER_WARN = 24
EMBER_JUMP = -$0500
HIDDEN     = 240

upd_N:
    lda o_state,x
    beq @under
    lsr a
    bne @air
    dec o_timer,x
    bne @done
    inc o_state,x
    lda #<EMBER_JUMP
    sta o_vyl,x
    lda #>EMBER_JUMP
    sta o_vyh,x
    lda #SFX_FLAME
    jmp play_sfx
@air:
    jsr foe_gravity
    jsr foe_move
    lda o_vyh,x
    bmi @done
    lda o_y,x
    cmp o_base,x
    bcc @done
    lda #0
    sta o_state,x
@rest:
    lda #EMBER_WAIT
@hide:
    sta o_timer,x
    lda #HIDDEN
    sta o_y,x
@done:
    rts
@under:
    lda o_aux,x
    bne @wait
    inc o_aux,x
    lda o_x,x             ; las de columnas pares e impares van a destiempo
    and #16
    beq @phase
    lda #45
@phase:
    clc
    adc #1
    bne @hide
@wait:
    dec o_timer,x
    bne @done
    lda o_base,x
    sta o_y,x
    lda #N_DY+N_H+4       ; el bloque del que sale
    sta tmp
    lda #8
    tay
    jsr foe_muzzle
    jsr kind_at
    ldx obj_i
    cmp #K_LAVA
    bne @rest
    inc o_state,x
    lda #EMBER_WARN
    sta o_timer,x
    rts

drw_N:
    lda o_state,x
    lsr a
    beq @bubble
    ldy #MS_N0
    lda frame
    and #4
    beq @paint
    iny
@paint:
    jmp paint
@bubble:                  ; crece a la mitad del aviso
    ldy #MS_bubble1
    lda o_timer,x
    cmp #EMBER_WARN/2
    bcs @paint
    ldy #MS_bubble0
    bne @paint
hit_N = foe_none

; ---------------------------------------------------------- O, prensa: dos columnas de bloques, sin sprites. Espera, tiembla, cae a 8 px por cuadro, aplasta y sube a 4
; o_state: filas que ha bajado. o_vxl: su fila de arriba en reposo. o_vyl: las filas que baja. o_vxh: 1 si el temblor la tuerce. o_base: su turno. o_aux: 0 si está recién puesta
O_HP   = 0
O_DMG  = 0                        ; quieta no hace daño; al moverse, foe_strike
O_ELEM = 0
O_DX   = 0
O_DY   = 0
O_W    = 32
O_H    = 32
PRESS_DMG   = 8
PRESS_CYCLE = 144                 ; tres turnos de 48, lo que tarda Aria en ir de una a otra; así, además, ninguna sube mientras otra cae
PRESS_SHAKE = 72                  ; desde cuándo tiembla, cae y sube
PRESS_FALL  = 96
PRESS_RISE  = 124
PRESS_NEAR  = 120                 ; a menos de esto se oye

upd_O:
    lda o_aux,x
    bne @run
    jmp press_new
@run:
    lda press_clock
    sec
    sbc o_base,x
    bcs @time
    adc #PRESS_CYCLE
@time:                    ; -> Y = filas que ha bajado, tmp+4 = 1 si está torcida
    ldy #0
    sty tmp+4
    cmp #PRESS_FALL
    bcs @moves
    cmp #PRESS_SHAKE
    bcc @set
    and #4
    beq @set
    inc tmp+4
    bne @set
@moves:
    cmp #PRESS_RISE
    bcs @rises
    sbc #PRESS_FALL-1     ; con C=0, A - PRESS_FALL
    lsr a
    clc
    adc #1
    cmp o_vyl,x
    bcc @row
    lda o_vyl,x
    bcs @row
@rises:
    sbc #PRESS_RISE
    lsr a
    lsr a
    sta tmp
    clc
    lda o_vyl,x
    sbc tmp               ; con C=0, una más
    bcc @set
@row:
    tay
@set:
    lda tmp+4
    cmp o_vxh,x
    bne @change
    tya
    cmp o_state,x
    beq @strike
    cmp o_vyl,x
    bne @change
    jsr foe_near          ; ha llegado abajo; cambia Y
    cmp #PRESS_NEAR
    bcs @far
    lda #SFX_SLAM
    jsr play_sfx
@far:
    ldy o_vyl,x
@change:
    lda tmp+4
    sta o_vxh,x
    lda o_state,x         ; solo cambian las filas que hay entre la de antes y la de ahora
    sty tmp+2
    cmp tmp+2
    bcs @last
    sta tmp+2
    tya
@last:
    sec
    adc o_vxl,x
    adc #1
    sta tmp+4
    lda tmp+2
    adc o_vxl,x
    sta tmp+2
    tya
    sta o_state,x
    adc o_vxl,x
    asl a
    asl a
    asl a
    asl a
    sta o_y,x
    jsr press_paint
@strike:
    lda o_state,x
    beq @done
    lda #2
    sta tmp
    lda #0
    sta tmp+1
    lda #28
    sta tmp+2
    lda #32
    sta tmp+3
    tay
    lda #PRESS_DMG
    jmp foe_strike
@done:
    rts

; Busca el techo y el suelo de su columna y la pinta arriba. La fila de su letra puede ser cualquiera de las de en medio.
press_new:
    inc o_aux,x
    jsr press_column
    lda o_y,x
    lsr a
    lsr a
    lsr a
    lsr a
    tay
@up:
    dey
    bmi @top
    jsr press_solid
    bne @up
@top:
    iny
    ldx obj_i
    tya
    sta o_vxl,x
    sty tmp+2
@down:
    iny
    jsr press_solid
    bne @down
    ldx obj_i
    sty tmp+4
    tya
    sec
    sbc #2
    sec
    sbc o_vxl,x
    sta o_vyl,x
    lda o_x,x             ; el turno va por columnas: a 64 px, 48 cuadros después
    asl a
    rol a
    rol a
    and #3
    tay
    lda press_turn,y
    sta o_base,x
    jmp press_paint
press_turn: .byte 0, 48, 96, 0

; Y = fila -> Z=1 si el bloque de la columna lvl_ptr es sólido. Cambia X.
press_solid:
    lda (lvl_ptr),y
    tax
    lda mt_coll,x
    cmp #COL_SOLID
    rts

; X = prensa -> lvl_ptr = su columna izquierda
press_column:
    lda o_x,x
    sta lvl_ptr
    lda o_xh,x
    clc
    adc #>level_ram
    sta lvl_ptr+1
    rts

; La pinta en la RAM desde la fila tmp+2 hasta la de encima de tmp+4 y pide que suban sus dos columnas.
press_paint:
    lda o_vxl,x
    clc
    adc o_state,x
    sta tmp+3
    lda o_vxh,x
    sta tmp+5
    jsr press_column
    ldx #0
    jsr @column
    lda lvl_ptr
    clc
    adc #16
    sta lvl_ptr
    bcc @right
    inc lvl_ptr+1
@right:
    ldx #1
    jsr @column
    ldx obj_i
    rts
@column:
    ldy tmp+2
@row:
    cpy tmp+3
    bcc @rod
    beq @top
    tya
    clc
    sbc tmp+3
    beq @bottom
    lda press_shaft,x
    bne @put
@rod:
    lda press_rod,x
    bne @put
@top:
    lda press_top,x
    bne @put
@bottom:
    lda press_low,x
    ldy tmp+5
    beq @still
    lda press_shaken,x
@still:
    ldy tmp+3
    iny
@put:
    sta (lvl_ptr),y
    iny
    cpy tmp+4
    bne @row
    ldy #0
    lda (lvl_ptr),y       ; la fila 0 se queda como está: solo pide que suba la columna
    jmp block_put
press_shaft:  .byte BLOCK_shaft_l, BLOCK_shaft_r
press_rod:    .byte BLOCK_rod_l, BLOCK_rod_r
press_top:    .byte BLOCK_press_tl, BLOCK_press_tr
press_low:    .byte BLOCK_press_bl, BLOCK_press_br
press_shaken: .byte BLOCK_shake_l, BLOCK_shake_r

drw_O:
    rts
hit_O = foe_none

; ---------------------------------------------------------- Q, cucharón: corre por su raíl hasta ponerse encima de Aria, se inclina y vuelca. El suelo queda al rojo un segundo
; o_state: 0 corre, 1 se inclina, 2 vuelca. o_timer: cuadros que le quedan en 1 o en 2, o de descanso
Q_HP   = 4
Q_DMG  = 2
Q_ELEM = 0
Q_DX   = 1
Q_DY   = 5
Q_W    = 14
Q_H    = 27
LADLE_NEAR = 3
LADLE_TILT = 30
LADLE_POUR = 24                   ; tres goterones, uno cada 8 cuadros
LADLE_LAND = 4                    ; lo que le queda volcando cuando llega el primero, si el suelo está 6 filas bajo el raíl
LADLE_REST = 50
LADLE_HEAT = 15                   ; 60 cuadros

upd_Q:
    lda o_state,x
    bne @busy
    lda o_timer,x
    beq @look
    dec o_timer,x
@look:
    jsr foe_near
    cmp #LADLE_NEAR
    bcs @run
    lda o_timer,x
    bne @done
    lda #LADLE_TILT
    sta o_timer,x
    inc o_state,x
    lda #SFX_ALERT_FALL
    jmp play_sfx
@run:
    tya
    sta o_dir,x
    jmp rail_step
@busy:
    lsr a
    bne @pour
    dec o_timer,x
    bne @done
    inc o_state,x
    lda #LADLE_POUR
    sta o_timer,x
@done:
    rts
@pour:
    lda o_timer,x
    cmp #LADLE_LAND
    bne @drop
    jsr ladle_heat
@drop:
    lda o_timer,x
    and #7
    bne @tick
    lda #20
    sta tmp
    lda #3
    ldy #<-3
    jsr foe_muzzle
    lda #0
    sta tmp
    sta tmp+1
    sta tmp+2
    lda #2
    sta tmp+3
    lda #POUR
    jsr foe_shoot
    lda #SFX_DROP
    jsr play_sfx
@tick:
    dec o_timer,x
    bne @done
    lda #0
    sta o_state,x
    lda #LADLE_REST
    sta o_timer,x
    rts

; El primer suelo bajo la colada se pone al rojo; si antes hay lava, nada.
ladle_heat:
    lda #40
    sta tmp
    lda #11
    ldy #5
    jsr foe_muzzle
@down:
    jsr coll_at
    cmp #COL_SOLID
    beq @floor
    lda mt_kind,x
    cmp #K_LAVA
    beq @none
    lda cy
    clc
    adc #16
    sta cy
    cmp #208
    bcc @down
@none:
    ldx obj_i
    rts
@floor:
    lda #BLOCK_hot
    ldx #LADLE_HEAT
    jsr block_temp
    lda #SFX_STEAM
    jsr play_sfx
    ldx obj_i
    rts

; Un píxel por el raíl hacia donde mira; donde se acaba, se queda.
rail_step:
    lda #8
    sta tmp
    lda #16
    ldy #<-1
    jsr foe_muzzle
    jsr coll_at           ; X = el bloque
    txa
    ldx obj_i
    cmp #BLOCK_rail
    bne crawl_done
; Un píxel hacia donde mira
crawl:
    lda o_dir,x
    bne crawl_left
    inc o_x,x
    bne crawl_done
    inc o_xh,x
crawl_done:
    rts
crawl_left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
    rts

drw_Q:
    ldy #MS_Q0
    lda o_state,x
    beq @paint
    iny
@paint:
    jmp paint
hit_Q = foe_none

; ---------------------------------------------------------- X, caldera: al tercer golpe silba un segundo y revienta a 40 px a la redonda. Un golpe de WATER la apaga
; o_state: 0 anda, 1 silba. o_timer: cuadros que le quedan silbando. o_aux: golpes que lleva
X_HP   = 5
X_DMG  = 2
X_ELEM = V_FIRE
X_DX   = 2
X_DY   = 5
X_W    = 12
X_H    = 27
BOILER_HITS = 3
BOILER_HISS = 60
BLAST_DMG   = 4

upd_X:
    lda o_state,x
    bne @hiss
    lda #$60
    ldy #0
    jmp foe_walk
@hiss:
    dec o_timer,x
    bne @done
    lda #<-32
    sta tmp
    lda #<-24
    sta tmp+1
    lda #80
    sta tmp+2
    sta tmp+3
    lda #BLAST_DMG
    ldy #16
    jsr foe_strike
    lda #12
    sta shake
    lda #SFX_EXPLODE
    jsr play_sfx
    lda #2
@boom:
    pha
    tay
    lda boom_dy,y
    sta tmp
    lda boom_dx,y
    tay
    jsr foe_muzzle
    lda #FX_BOOM
    jsr fx_spawn
    ldx obj_i
    pla
    sec
    sbc #1
    bpl @boom
    jmp foe_gone
@done:
    rts
boom_dx: .byte 0, <-24, 24
boom_dy: .byte 4, 16, 16

drw_X:
    lda o_state,x
    beq @walk
    ldy #MS_X2
    lda frame
    and #4
    beq @paint
    ldy #MS_X0
    bne @paint
@walk:
    ldy #MS_X0
    lda o_x,x
    and #4
    beq @paint
    iny
@paint:
    jmp paint

hit_X:
    lda shot_k
    cmp #V_WATER*2
    bcs @quench
    lsr a
    cmp #V_FIRE           ; a esta voz le rebota
    beq @pass
    lda o_aux,y
    clc
    adc #1
    sta o_aux,y
    cmp #BOILER_HITS
    bne @pass
    lda #1
    sta o_state,y
    lda #BOILER_HISS
    sta o_timer,y
    lda #SFX_STEAM
    jsr play_sfx
@pass:
    clc
    rts
@quench:
    lda #0
    sta o_aux,y
    sta o_state,y
    clc
    rts

; ---------------------------------------------------------- Y, salamandra: va por el techo; en un rincón baja por la pared y vuelve a subir. Con Aria debajo abre la boca y escupe
; o_state: 0 anda, 1 con la boca abierta. o_timer: cuadros que le quedan así, o de descanso. o_aux: 0 recién puesta, 1 por el techo, 2 baja, 3 sube
; o_dir: hacia dónde va por el techo; en la pared, de qué lado la tiene
Y_HP   = 2
Y_DMG  = 2
Y_ELEM = V_FIRE
Y_DX   = 2
Y_DY   = 2
Y_W    = 12
Y_H    = 12
NEWT_NEAR = 16
NEWT_GAPE = 24
NEWT_REST = 60
ABOVE  = 0                        ; los puntos que mira newt_at
AHEAD  = 1
CORNER = 2
BELOW  = 3
SKIRT  = 4

upd_Y:
    lda o_aux,x
    bne @act
    inc o_aux,x
    lda o_y,x             ; aparece 2 px por debajo de su celda
    and #$F0
    sta o_y,x
    ldy #ABOVE
    jsr newt_at
    beq @act
    inc o_aux,x           ; sin techo: está en una pared, a un lado o al otro
    ldy #AHEAD
    jsr newt_at
    beq @act
    jsr newt_turn
@act:
    lda o_state,x
    bne @gape
    lda o_timer,x
    beq @look
    dec o_timer,x
    bne @move
@look:
    jsr foe_near
    cmp #NEWT_NEAR
    bcs @move
    lda py
    cmp o_y,x
    bcc @move
    inc o_state,x
    lda #NEWT_GAPE
    sta o_timer,x
    lda #SFX_ALERT
    jmp play_sfx
@gape:
    dec o_timer,x
    bne @done
    dec o_state,x
    lda #NEWT_REST
    sta o_timer,x
    lda #8
    sta tmp
    lda #9
    ldy #<-1
    jsr foe_muzzle
    lda #0
    sta tmp
    sta tmp+1
    sta tmp+2
    lda #1
    sta tmp+3
    lda #SPIT
    jsr foe_shoot
    lda #SFX_DROP
    jmp play_sfx
@move:
    lda frame
    lsr a
    bcs @done             ; medio píxel por cuadro
    ldy o_aux,x
    dey
    beq @ceiling
    lda o_y,x             ; solo mira cuando está alineada con los bloques
    and #15
    beq @edge
    dey
    beq @lower
@raise:
    dec o_y,x
    rts
@lower:
    inc o_y,x
@done:
    rts
@edge:
    dey
    bne @climbs
    ldy #BELOW
    jsr newt_at
    beq @up               ; suelo
    ldy #SKIRT
    jsr newt_at
    beq @lower
@up:                      ; o se acaba la pared
    lda #3
    sta o_aux,x
    rts
@climbs:
    ldy #ABOVE
    jsr newt_at
    beq @onto
    ldy #CORNER
    jsr newt_at
    beq @raise
    bne @wall
@onto:
    lda #1
    sta o_aux,x
    jmp newt_turn
@ceiling:
    lda o_x,x
    and #15
    bne @along
    ldy #AHEAD
    jsr newt_at
    beq @wall
    ldy #CORNER
    jsr newt_at
    bne newt_turn
@along:
    jmp crawl
@wall:
    lda #2
    sta o_aux,x
    rts

newt_turn:
    lda o_dir,x
    eor #1
    sta o_dir,x
    rts

; Y = punto -> Z=1 si es sólido
newt_at:
    lda point_dy,y
    sta tmp
    lda point_l,y
    sta tmp+1
    lda point_r,y
    ldy tmp+1
    jsr foe_muzzle
    jsr foe_class
    cmp #COL_SOLID
    rts
point_r:  .byte 8, 24, 24, 8, 24
point_l:  .byte 8, <-8, <-8, 8, <-8
point_dy: .byte <-8, 8, <-8, 24, 24

drw_Y:
    lda o_aux,x
    cmp #2                ; C=1 en la pared
    lda #MS_Y0
    bcc @pose
    lda #MS_Y3
@pose:
    ldy o_state,x
    beq @walk
    clc
    adc #2
    tay
    jmp paint
@walk:
    sta tmp
    lda o_x,x
    eor o_y,x
    and #4
    cmp #4
    lda tmp
    adc #0
    tay
    jmp paint
hit_Y = foe_none

; ---------------------------------------------------------- la cadena de moldes del tramo 7 y el brillo de la lava
MOLD_COL  = 7*16+7                ; el último molde y, dos columnas más allá, el quemador
BURNER    = level_ram+(7*16+9)*16+8
MOLD_TIME = 180
MOLD_WARN = 32
MOLD_MAX  = 2                     ; con tantos andantes vivos no suelta otro
GLOW      = $28

bank_start:
    rts

bank_tick:
    inc press_clock
    lda press_clock
    cmp #PRESS_CYCLE
    bcc @glow
    lda #0
    sta press_clock
@glow:
    lda frame             ; el naranja de la lava cambia cada 16 cuadros
    and #15
    bne @mold
    ldx pal_target+3
    lda frame
    and #16
    beq @color
    ldx #GLOW
@color:
    stx pal_buf+3
    lda #1
    sta pal_dirty
@mold:
    lda cam_col
    cmp #MOLD_COL-15
    bcc @done
    cmp #MOLD_COL+1
    bcs @done
    lda BURNER
    cmp #BLOCK_flame
    bne @done             ; apagado
    lda #<(MOLD_COL*16)
    sta cx
    lda #>(MOLD_COL*16)
    sta cx+1
    lda #128
    sta cy
    inc mold_t
    lda mold_t
    cmp #MOLD_TIME
    bcs @cast
    cmp #MOLD_TIME-MOLD_WARN
    bcc @done
    and #7
    bne @done
    lda cx
    adc #3                ; con C=1, +4
    sta cx
    lda #FX_SPARK
    jmp fx_spawn
@cast:
    ldx #0
    stx mold_t
    ldy #MAX_OBJ-1
@count:
    lda o_type,y
    cmp #OBJ_W
    bne @other
    inx
@other:
    dey
    bpl @count
    cpx #MOLD_MAX
    bcs @done
    ldx #0
    lda #OBJ_W
    jsr foe_spawn
    bcc @done
    lda #1
    sta o_dir,y
@done:
    rts

bank_draw:
    rts

POUR = EB_OWN
SPIT = EB_OWN+1
bullets:
    .byte 3, V_FIRE, 1, 2, 14, 12, BF_FALL, MS_pour0
    .byte 2, V_FIRE, 1, 4, 6, 8, BF_FALL, MS_spit0
