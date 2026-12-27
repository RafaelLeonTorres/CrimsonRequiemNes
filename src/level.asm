; Acceso al nivel, colisiones y subida de columnas a las nametables.
; level_data: 13 filas de 256 bytes (id de metatile), alineado a página.

; X = fila (0..12), Y = columna -> A = metatile. No toca X ni Y.
mt_at:
    txa
    clc
    adc #>level_data
    sta lvl_ptr+1
    lda (lvl_ptr),y
    rts

; Clase de colisión del punto (cx, cy) en coordenadas del nivel. Cambia X e Y.
coll_at:
    lda cy+1
    bne @air              ; por encima (negativo) o muy por debajo
    lda cy
    cmp #208
    bcs @air
    lsr a
    lsr a
    lsr a
    lsr a
    tax
    lda cx+1
    bmi @solid
    cmp #16
    bcs @solid
    asl a
    asl a
    asl a
    asl a
    sta ov_t
    lda cx
    lsr a
    lsr a
    lsr a
    lsr a
    ora ov_t
    cmp #LEVEL_WIDTH
    bcs @solid
    tay
    jsr mt_at
    tax
    lda mt_coll,x
    rts
@air:
    lda #COL_AIR
    rts
@solid:
    lda #COL_SOLID
    rts

; Prepara en col_buf/col_attr la columna de metatiles A.
prepare_column:
    sta pc_col
    and #$0F
    asl a
    ora #$80              ; fila de tiles 4
    sta col_addr_lo
    lda pc_col
    and #$10
    lsr a
    lsr a
    ora #$20
    sta col_addr_hi
    ldx #0
    stx pc_i
@rows:
    ldy pc_col
    jsr mt_at
    tay
    stx pc_row
    ldx pc_i
    lda mt_tl,y
    sta col_buf_l,x
    lda mt_tr,y
    sta col_buf_r,x
    inx
    lda mt_bl,y
    sta col_buf_l,x
    lda mt_br,y
    sta col_buf_r,x
    inx
    stx pc_i
    ldx pc_row
    inx
    cpx #13
    bne @rows
    lda pc_col
    and #$0F
    lsr a
    clc
    adc #$C8              ; atributos desde la fila 1
    sta col_attr_lo
    lda pc_col
    and #$10
    lsr a
    lsr a
    ora #$23
    sta col_attr_hi
    lda pc_col
    and #$FE
    sta pc_col            ; columna izquierda del bloque de 32 px
    lda #0
    sta pc_i              ; atributo 0..6
@attr:
    lda pc_i
    asl a
    tax                   ; fila superior de metatiles
    inx
    ldy pc_col
    iny
    jsr pal_at            ; inferior derecha
    asl a
    asl a
    sta pc_row
    dey
    jsr pal_at            ; inferior izquierda
    ora pc_row
    asl a
    asl a
    sta pc_row
    dex
    iny
    jsr pal_at            ; superior derecha
    ora pc_row
    asl a
    asl a
    sta pc_row
    dey
    jsr pal_at            ; superior izquierda
    ora pc_row
    ldx pc_i
    sta col_attr,x
    inc pc_i
    lda pc_i
    cmp #7
    bne @attr
    rts

; X = fila, Y = columna -> A = paleta del metatile (0 fuera del nivel). Conserva X e Y.
pal_at:
    cpx #13
    bcs @out
    jsr mt_at
    sty ov_t
    tay
    lda mt_pal,y
    ldy ov_t
    rts
@out:
    lda #0
    rts

; Dibuja las 32 columnas alrededor de la cámara (pantalla apagada).
draw_level_full:
    lda cam_col
    sec
    sbc #8
    bcs @start
    lda #0
@start:
    sta lv_col
    lda #32
    sta lv_n
@loop:
    lda lv_col
    and #31
    tay
    lda lv_col
    sta col_slot,y
    jsr prepare_column
    jsr nmi_column
    inc lv_col
    dec lv_n
    bne @loop
    rts

; Como mucho una columna por cuadro, las visibles primero.
level_stream:
    lda col_pending
    bne @done
    ldx #0
@candidate:
    lda cam_col
    clc
    adc stream_offsets,x
    cmp #LEVEL_WIDTH      ; los negativos dan la vuelta y quedan fuera
    bcs @next
    sta lv_col
    and #31
    tay
    lda col_slot,y
    cmp lv_col
    beq @next
    lda lv_col
    sta col_slot,y
    jsr prepare_column
    lda #1
    sta col_pending
    rts
@next:
    inx
    cpx #6
    bne @candidate
@done:
    rts
stream_offsets:
    .byte 16, 0, 17, $FF, 18, $FE
