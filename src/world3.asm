; Nivel 3: la cripta helada. Andante y guardián helados (W, E), carámbano (N), cantor (O), mano de hielo (Q) y sudario (X).

BREATH = EB_OWN

; ---------------------------------------------------------- W, andante helado: el de siempre (foe_w), con más vida
W_HP  = 3
W_DMG = 3
W_ELEM = V_ICE
W_DX  = 2
W_DY  = 3
W_W   = 12
W_H   = 13

upd_W:
    lda o_xsub,x          ; medio píxel por cuadro
    clc
    adc #$80
    sta o_xsub,x
    bcc @done
    lda o_dir,x
    bne @left
    inc o_x,x
    bne @check
    inc o_xh,x
    jmp @check
@left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
@check:
    lda #14
    ldy o_dir,x
    beq @front
    lda #1
@front:
    clc
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_y,x
    clc
    adc #8
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    cmp #COL_AIR          ; pared o púas delante: media vuelta
    bne @turn
    ldx obj_i
    lda o_y,x
    clc
    adc #16
    sta cy
    jsr coll_at
    cmp #COL_SOLID        ; sin suelo delante: media vuelta
    beq @done
    cmp #COL_PLATFORM
    beq @done
@turn:
    ldx obj_i
    lda o_dir,x
    eor #1
    sta o_dir,x
@done:
    rts

drw_W:
    ldy #MS_W0
    lda frame
    and #8
    beq @draw
    iny
@draw:
    jmp paint

hit_W = foe_none

; ---------------------------------------------------------- E, guardián helado: su escudo de hielo lo rompe FIRE o un cargado
; o_state: 0 con escudo, 1 sin él. o_aux: bit 0 pared delante, bit 1 sin suelo delante. o_timer: el giro
E_HP  = 3
E_DMG = 3
E_ELEM = V_ICE
E_DX  = 4
E_DY  = 2
E_W   = 16
E_H   = 30
E_TURN = 15               ; en cuadros impares: 30 cuadros

; una cosa por cuadro, para no pasar de 1500 ciclos: pared, paso, suelo, paso
upd_E:
    lda frame
    lsr a
    bcs @move
    lsr a
    bcs @floor
    lda #24               ; altura del pecho: tiene que estar despejada
    jsr @probe
    tay                   ; COL_AIR es 0
    lda o_aux,x
    and #2
    cpy #COL_AIR
    beq @store
    ora #1
    bne @store
@floor:
    lda #32               ; tiene suelo delante: no se tira a los fosos
    jsr @probe
    tay
    lda o_aux,x
    and #1
    cpy #COL_SOLID
    beq @store
    cpy #COL_PLATFORM
    beq @store
    ora #2
@store:
    sta o_aux,x
    rts
@probe:
    clc
    adc o_y,x
    sta cy
    lda #0
    sta cy+1
    lda o_dir,x
    beq @right
    lda #1
    bne @at
@right:
    lda #22
@at:
    clc
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    jsr coll_at
    ldx obj_i
    rts
@move:
    lda o_x,x
    clc
    adc #7
    sta tmp
    lda o_xh,x
    adc #0
    sta tmp+1
    lda px
    sec
    sbc tmp
    lda px+1
    sbc tmp+1
    lda #0
    bcs @side             ; lado de Aria: 0 derecha, 1 izquierda
    lda #1
@side:
    cmp o_dir,x
    beq @walk
    inc o_timer,x         ; tarda 30 cuadros en girarse, y no camina
    lda o_timer,x
    cmp #E_TURN
    bcc @done
    lda #0
    sta o_timer,x
    lda o_dir,x
    eor #1
    sta o_dir,x
    lda #3                ; no anda hasta haber mirado delante
    sta o_aux,x
@done:
    rts
@walk:
    lda #0
    sta o_timer,x
    lda o_aux,x
    bne @done
    ldy #0                ; Y.A = lo que avanza en dos cuadros: 0,75 px con escudo, 1,5 sin él
    lda o_state,x
    bne @bare
    lda #$C0
    bne @add
@bare:
    iny
    lda #$80
@add:
    clc
    adc o_xsub,x
    sta o_xsub,x
    tya
    adc #0
    ldy o_dir,x
    bne @left
    clc
    adc o_x,x
    sta o_x,x
    bcc @done
    inc o_xh,x
    rts
@left:
    sta tmp
    lda o_x,x
    sec
    sbc tmp
    sta o_x,x
    bcs @done
    dec o_xh,x
    rts

drw_E:
    lda o_state,x
    asl a
    adc #MS_E0
    tay
    lda o_x,x             ; los pies siguen al movimiento
    and #4
    beq @draw
    iny
@draw:
    jmp paint

hit_E:
    lda o_state,y
    bne @pass
    lda s_type,x          ; los dos que lo rompen, vengan por donde vengan
    cmp #SHOT_CHARGE
    beq @break
    lda shot_k
    cmp #V_FIRE*2
    beq @break
    lda s_dir,x
    cmp o_dir,y           ; lo demás, por la espalda, sí le da
    beq @pass
    jsr clink
    jmp @spend
@break:
    lda #1
    sta o_state,y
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
    lda #FX_BOOM
    jsr fx_spawn          ; cambia X
    lda #SFX_EXPLODE
    jsr play_sfx
    ldx shot_i
@spend:
    jsr shot_spend
    sec
    rts
@pass:
    clc
    rts

; ---------------------------------------------------------- N, carámbano: tiembla, cae a plomo y se rompe
; o_state: 0 colgado, 1 tiembla, 2 cae
N_HP   = 1
N_DMG  = 3
N_ELEM = V_ICE
N_DX   = 4
N_DY   = 0
N_W    = 8
N_H    = 16
ICICLE_NEAR = 32          ; el plan no la dice: la misma que la del cepo
ICICLE_WARN = 20

upd_N:
    lda o_state,x
    beq @hang
    cmp #1
    beq @shake
    jsr foe_gravity
    jsr foe_move
    lda o_type,x
    beq @done             ; al vacío
    jsr foe_floor
    bcc @done
    lda o_x,x
    sta cx
    lda o_xh,x
    sta cx+1
    lda o_y,x
    sta cy
    lda #0
    sta cy+1
    lda #FX_SPARK
    jsr fx_spawn
    ldx obj_i
    lda #SFX_SHARD
    jsr play_sfx
    jmp foe_gone          ; no vuelve hasta que su sitio salga de la pantalla
@hang:
    lda py+1
    bne @done
    lda py
    cmp o_y,x             ; solo si pasa por debajo
    bcc @done
    jsr foe_near
    cmp #ICICLE_NEAR+1
    bcs @done
    inc o_state,x
    lda #ICICLE_WARN
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jmp play_sfx
@shake:
    dec o_timer,x
    bne @done
    inc o_state,x
@done:
    rts

drw_N:
    ldy #MS_N0
    lda o_state,x
    cmp #1
    bne @draw
    lda frame
    and #2
    beq @draw
    inc spr_x
    bne @draw
    inc spr_x+1
@draw:
    jmp paint

hit_N = foe_none

; ---------------------------------------------------------- O, cantor helado: toma aire y sopla una nube que se pasa agachada
; o_state: 0 calla, 1 toma aire, 2 sopla. o_timer: cuadros en ese estado
O_HP   = 4
O_DMG  = 2
O_ELEM = V_ICE
O_DX   = 1
O_DY   = 0
O_W    = 14
O_H    = 32
SONG_REST  = 60
SONG_BREATH = 30
SONG_BLOW  = 30           ; lo que dura la nube

upd_O:
    lda o_state,x
    cmp #2
    beq @count            ; soplando ya no se vuelve
    jsr foe_face
@count:
    inc o_timer,x
    ldy o_state,x
    lda o_timer,x
    cmp song_len,y
    bcc @done
    lda #0
    sta o_timer,x
    inc o_state,x
    lda o_state,x
    cmp #2
    beq @blow
    bcs @again
    lda #SFX_ALERT
    jmp play_sfx
@again:
    lda #0
    sta o_state,x
@done:
    rts
@blow:
    lda #SFX_FREEZE
    jsr play_sfx
    ldy o_dir,x           ; dos bocanadas de 20 px que juntas cubren 48 desde su borde
    lda puff_near,y
    jsr @puff
    ldy o_dir,x
    lda puff_far,y
@puff:
    ldy #0
    cmp #$80
    bcc @positive
    dey
@positive:
    clc
    adc o_x,x
    sta cx
    tya
    adc o_xh,x
    sta cx+1
    lda o_y,x
    clc
    adc #6                ; de 150 a 162 con los pies en 176: libra los 14 px de abajo
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+1
    sta tmp+2
    sta tmp+3
    lda #BREATH
    jsr ebullet_spawn
    bcc @full
    lda #SONG_BLOW
    sta e_time,x
@full:
    ldx obj_i
    rts

song_len:  .byte SONG_REST, SONG_BREATH, SONG_BLOW
puff_near: .byte 16, <-20     ; mirando a la derecha y a la izquierda
puff_far:  .byte 44, <-48

drw_O:
    lda o_state,x
    clc
    adc #MS_O0
    tay
    jmp paint

hit_O = foe_none

; ---------------------------------------------------------- Q, mano de hielo: el suelo cruje bajo Aria y sale
; o_state: 0 recién puesta, 1 escondida, 2 cruje, 3 fuera. o_vxl/o_vxh: su sitio
Q_HP   = 2
Q_DMG  = 0                ; escondida no toca: el daño lo da upd_Q cuando está fuera
Q_ELEM = V_ICE
Q_DX   = 0
Q_DY   = 0
Q_W    = 16
Q_H    = 16
HAND_DMG   = 2
HAND_NEAR  = 48           ; el plan no dice estas tres
HAND_OUT   = 45
HAND_REST  = 30
HAND_WARN  = 30
HAND_RISE  = 8            ; cuadros que tarda en asomar entera

upd_Q:
    lda o_state,x
    beq @init
    cmp #2
    beq @crunch
    bcs @out
    lda o_timer,x
    beq @watch
    dec o_timer,x
    rts
@init:
    lda o_x,x
    sta o_vxl,x
    lda o_xh,x
    sta o_vxh,x
    inc o_state,x
@done:
    rts
@watch:
    lda o_y,x
    sec
    sbc #PH-16            ; los pies de Aria, en su mismo suelo
    cmp py
    bne @done
    jsr foe_near
    cmp #HAND_NEAR+1
    bcs @done
    lda #2                ; centrada en ella; si por un lado no cabe, enrasada con el otro
    sta o_aux,x
@try:
    ldy o_aux,x
    lda px
    clc
    adc hand_lo,y
    sta o_x,x
    lda px+1
    adc hand_hi,y
    sta o_xh,x
    jsr hand_fits
    bcs @found
    dec o_aux,x
    bpl @try
    jmp hand_home
@found:
    inc o_state,x
    lda #HAND_WARN
    sta o_timer,x
    lda #SFX_ALERT_CHARGE
    jmp play_sfx
@crunch:
    dec o_timer,x
    bne @done
    inc o_state,x
    lda #HAND_OUT
    sta o_timer,x
    lda #SFX_SHARD
    jmp play_sfx
@out:
    lda #0
    sta tmp
    sta tmp+1
    lda #16
    sta tmp+2
    sta tmp+3
    tay
    lda #HAND_DMG
    jsr foe_strike
    dec o_timer,x
    bne @done
    lda #1
    sta o_state,x
    lda #HAND_REST
    sta o_timer,x
hand_home:
    lda o_vxl,x
    sta o_x,x
    lda o_vxh,x
    sta o_xh,x
    rts

hand_lo: .byte 0, <-6, <-3      ; respecto a px: se prueban del último al primero
hand_hi: .byte 0, $FF, $FF

; C=1 si sus dos bordes tienen suelo a su altura y nada macizo encima
hand_fits:
    lda #0
    jsr @edge
    bcc @no
    lda #15
@edge:
    clc
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda #0
    sta cy+1
    lda o_y,x
    clc
    adc #8
    sta cy
    jsr coll_at
    ldx obj_i
    cmp #COL_AIR
    bne @no
    lda o_y,x
    clc
    adc #16
    sta cy
    jsr coll_at
    ldx obj_i
    cmp #COL_SOLID
    beq @yes
@no:
    clc
    rts
@yes:
    sec
    rts

drw_Q:
    lda o_state,x
    cmp #2
    bcc @hidden
    bne @out
    lda frame             ; el hielo que salta a los lados de sus pies
    and #4
    beq @crack
    lda #$40
    eor spr_flip
    sta spr_flip
@crack:
    ldy #MS_Q2
    jmp paint
@out:
    ldy #MS_Q0
    lda o_timer,x
    cmp #HAND_OUT-HAND_RISE+1
    bcc @draw
    iny
@draw:
    jmp paint
@hidden:
    rts

; escondida no hay a quién dar
hit_Q:
    lda o_state,y
    cmp #3
    beq @pass
    sec
    rts
@pass:
    clc
    rts

; ---------------------------------------------------------- X, sudario: atraviesa paredes, pero solo si Aria le da la espalda
; o_state: 0 dormido, 1 despierto
X_HP   = 2
X_DMG  = 2
X_ELEM = V_ICE
X_DX   = 0
X_DY   = 0
X_W    = 16
X_H    = 27
SHROUD_NEAR  = 48
SHROUD_SPEED = $C0        ; 0,75 px por cuadro

upd_X:
    jsr foe_face          ; A = distancia, Y = lado de Aria
    sta tmp
    lda o_state,x
    bne @awake
    lda tmp
    cmp #SHROUD_NEAR
    bcc @done             ; apareció encima: espera a que se aleje
    inc o_state,x
@awake:
    cpy facing            ; le da la espalda si mira hacia el mismo lado en que ella está de él
    bne @done
    lda tmp
    beq @vertical
    cpy #0
    bne @left
    lda o_xsub,x
    clc
    adc #SHROUD_SPEED
    sta o_xsub,x
    bcc @vertical
    inc o_x,x
    bne @vertical
    inc o_xh,x
    jmp @vertical
@left:
    lda o_xsub,x
    sec
    sbc #SHROUD_SPEED
    sta o_xsub,x
    bcs @vertical
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
@vertical:
    lda py                ; centro con centro: py + 14 - 13
    clc
    adc #1
    tay
    lda py+1
    adc #0
    beq @target
    ldy #0                ; ella, por encima de la pantalla
@target:
    tya
    cmp o_y,x
    beq @done
    bcc @up
    lda o_ysub,x
    clc
    adc #SHROUD_SPEED
    sta o_ysub,x
    bcc @done
    inc o_y,x
@done:
    rts
@up:
    lda o_ysub,x
    sec
    sbc #SHROUD_SPEED
    sta o_ysub,x
    bcs @done
    dec o_y,x
    rts

drw_X:
    ldy #MS_X2            ; si lo mira, se tapa la cara
    lda facing
    cmp o_dir,x
    bne @draw
    ldy #MS_X0
    lda frame
    and #16
    beq @draw
    iny
@draw:
    jmp paint

hit_X = foe_none

bank_start:
bank_tick:
bank_draw:
    rts

; daño, elemento, dx, dy, ancho, alto, marcas, dibujo
bullets:
    .byte 2, V_ICE, 0, 0, 20, 12, BF_STAY|BF_ANIM, MS_breath0
