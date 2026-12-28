; Acceso al nivel, colisiones y subida de columnas a las nametables.
; Cada mundo es un mapa de punteros a columnas de 13 metatiles.

; X = fila (0..12), Y = columna -> A = metatile. No toca X ni Y.
mt_at:
    lda (map_lo),y
    sta lvl_ptr
    lda (map_hi),y
    sta lvl_ptr+1
    sty ov_t+1
    txa
    tay
    lda (lvl_ptr),y
    ldy ov_t+1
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
    ldy pc_col
    lda (map_lo),y
    sta col_ptr
    lda (map_hi),y
    sta col_ptr+1
    ldx #0                ; X = fila de tiles, pc_row = fila de metatiles
    stx pc_row
@rows:
    ldy pc_row
    lda (col_ptr),y
    tay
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
    inc pc_row
    cpx #26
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
    tay                   ; las dos columnas del bloque de 32 px
    lda (map_lo),y
    sta col_ptr
    lda (map_hi),y
    sta col_ptr+1
    iny
    lda (map_lo),y
    sta col_ptr2
    lda (map_hi),y
    sta col_ptr2+1
    ldx #0                ; atributo 0..6
@attr:
    txa
    asl a
    sta pc_row            ; fila superior del bloque
    lda #0
    cpx #6                ; el último bloque solo tiene fila superior
    beq @upper
    ldy pc_row
    iny
    lda (col_ptr2),y      ; inferior derecha
    tay
    lda mt_pal,y
    asl a
    asl a
    sta pc_i
    ldy pc_row
    iny
    lda (col_ptr),y       ; inferior izquierda
    tay
    lda mt_pal,y
    ora pc_i
    asl a
    asl a
@upper:
    sta pc_i
    ldy pc_row
    lda (col_ptr2),y      ; superior derecha
    tay
    lda mt_pal,y
    ora pc_i
    asl a
    asl a
    sta pc_i
    ldy pc_row
    lda (col_ptr),y       ; superior izquierda
    tay
    lda mt_pal,y
    ora pc_i
    sta col_attr,x
    inx
    cpx #7
    bne @attr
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
