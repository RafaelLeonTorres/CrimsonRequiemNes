; E, guardián: su escudo para lo que llega de frente. Lo rompe cualquier especial.
; o_state: 0 con escudo, 1 sin él
E_HP  = 3
E_DMG = 3
E_ELEM = 0
E_DX  = 4
E_DY  = 2
E_W   = 16
E_H   = 30

upd_E:
    lda o_x,x
    clc
    adc #7
    sta tmp
    lda o_xh,x
    adc #0
    sta tmp+1
    lda px
    sec
    sbc tmp                 ; lado de Aria: 0 derecha, 1 izquierda
    lda px+1
    sbc tmp+1
    bcs @side_right
    lda #1
    jmp @side_set
@side_right:
    lda #0
@side_set:
    cmp o_dir,x
    beq @walk
    inc o_timer,x           ; tarda 30 cuadros en girarse, y no camina
    lda o_timer,x
    cmp #30
    bne @guard_done
    lda #0
    sta o_timer,x
    lda o_dir,x
    eor #1
    sta o_dir,x
@guard_done:
    rts
@walk:
    lda #0
    sta o_timer,x
    lda o_state,x           ; con escudo avanza más despacio
    bne @bare
    lda #$60
    bne @sub
@bare:
    lda #$C0
@sub:
    clc
    adc o_xsub,x
    sta o_xsub,x
    bcc @guard_done         ; aún no le toca dar el paso
    lda o_dir,x
    bne @probe_left
    lda #20
    bne @probe
@probe_left:
    lda #3
@probe:
    clc
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_y,x
    clc
    adc #24                 ; altura del pecho: tiene que estar despejada
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    ldx obj_i
    cmp #COL_AIR
    bne @guard_done
    lda o_y,x
    clc
    adc #32                 ; tiene suelo delante: no se tira a los fosos
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    ldx obj_i
    cmp #COL_AIR
    beq @guard_done
    cmp #COL_SOLID
    beq @step
    cmp #COL_PLATFORM
    bne @guard_done
@step:
    lda o_dir,x
    bne @left
    inc o_x,x
    bne @guard_done
    inc o_xh,x
    rts
@left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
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
    lda s_dir,x
    cmp o_dir,y           ; el disparo que llega por la espalda sí le da
    beq @pass
    lda s_type,x
    cmp #SHOT_CHARGE
    beq @break
    lda voice             ; la chispa de THUNDER lo atraviesa
    cmp #V_THUNDER
    beq @pass
    lda #SFX_CLINK
    jsr play_sfx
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
