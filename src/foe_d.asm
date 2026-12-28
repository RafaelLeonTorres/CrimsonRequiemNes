; D, dron: flota persiguiendo a Aria; si la tiene debajo avisa, baja en picado y vuelve a subir.
; o_state: 0 patrulla, 1 avisa, 2 baja, 3 sube
D_HP  = 2
D_DMG = 3
D_ELEM = 0
D_DX  = 2
D_DY  = 3
D_W   = 12
D_H   = 10

upd_D:
    lda o_state,x
    beq @patrol
    jmp @other            ; la patrulla es larga: las ramas no llegarían
@patrol:
    lda o_xsub,x          ; 0 descanso, 1 avisa, 2 baja, 3 sube
    beq @try_dive
    sec
    sbc #1
    sta o_xsub,x
@patrol_code:
    inc o_timer,x
    lda o_timer,x
    lsr a
    lsr a
    and #31
    tay
    lda o_base,x
    clc
    adc sine,y
    sta o_y,x
    lda o_timer,x
    and #1
    beq @done
    lda px                ; persigue en horizontal a media velocidad
    sec
    sbc o_x,x
    sta tmp
    lda px+1
    sbc o_xh,x
    bmi @left
    bne @right
    lda tmp
    cmp #10
    bcc @done
@right:
    lda #0
    sta o_dir,x
    inc o_x,x
    bne @done
    inc o_xh,x
    rts
@left:
    lda #1
    sta o_dir,x
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
@done:
    rts
@try_dive:
    lda px
    sec
    sbc o_x,x             ; dx = px - o_x entre -47 y 47
    sta tmp
    lda px+1
    sbc o_xh,x
    bne @dx_neg
    lda tmp
    cmp #48
    bcs @keep
    jmp @vert
@dx_neg:
    cmp #$FF
    bne @keep
    lda tmp
    cmp #$D1
    bcc @keep
@vert:
    lda py+1
    bne @keep
    lda o_y,x
    clc
    adc #8
    sta tmp+1
    lda py
    cmp tmp+1             ; Aria por debajo del dron
    bcc @keep
    lda #1
    sta o_state,x
    lda #20
    sta o_xsub,x
    lda #SFX_ALERT
    jsr play_sfx
    rts
@keep:
    jmp @patrol_code
@other:
    cmp #1
    beq @warn
    cmp #2
    beq @down
    jmp @up
@warn:
    lda o_xsub,x
    sec
    sbc #1
    sta o_xsub,x
    bne @wait
    lda py+1
    bne @abort
    lda py
    clc
    adc #12               ; altura de destino
    cmp o_y,x
    bcc @abort            ; ya está por debajo: cancela
    sta o_xsub,x
    lda #2
    sta o_state,x
    rts
@abort:
    lda #0
    sta o_state,x
    lda #60
    sta o_xsub,x
@wait:
    rts
@down:
    lda o_y,x
    clc
    adc #3
    sta o_y,x
    lda o_dir,x           ; 0 derecha, 1 izquierda
    bne @down_left
    inc o_x,x
    bne @down_chk
    inc o_xh,x
    jmp @down_chk
@down_left:
    lda o_x,x
    bne @ddec
    dec o_xh,x
@ddec:
    dec o_x,x
@down_chk:
    lda o_y,x
    cmp o_xsub,x
    bcs @clamp
    lda o_x,x
    clc
    adc #8                ; punto (o_x + 8, o_y + 14)
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_y,x
    clc
    adc #14
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    ldx obj_i
    cmp #COL_AIR
    bne @solid
@drone_done:
    rts
@solid:
    cmp #COL_SOLID
    bne @drone_done
    lda #3
    sta o_state,x
    rts
@clamp:
    lda o_xsub,x
    sta o_y,x
    lda #3
    sta o_state,x
    rts
@up:
    dec o_y,x
    lda o_y,x
    cmp o_base,x
    beq @land
    bcc @land             ; o_y <= o_base: vuelve a patrullar
    rts
@land:
    lda o_base,x
    sta o_y,x
    lda #0
    sta o_state,x
    sta o_timer,x
    lda #60
    sta o_xsub,x
    rts

drw_D:
    lda o_state,x
    cmp #1                ; avisa antes de bajar: tiembla y cambia de color
    bne @pose
    lda #3
    sta spr_pal
    lda frame
    and #2
    beq @pose
    inc spr_x
    bne @pose
    inc spr_x+1
@pose:
    ldy #MS_D0
    lda frame
    and #4
    beq @draw
    iny
@draw:
    jmp paint

hit_D = foe_none
