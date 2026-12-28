; W, andante: medio píxel por cuadro; da la vuelta ante una pared, unas púas o un hueco.
W_HP  = 2
W_DMG = 3
W_ELEM = 0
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
