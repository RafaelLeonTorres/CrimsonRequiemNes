; El nivel en la RAM del cartucho: carga, colisiones y subida de columnas a las nametables.
; Cada columna ocupa 16 bytes de level_ram: 13 bloques y 3 libres.

; Pone el banco del nivel actual y copia a la RAM su mapa, sus bloques y sus objetos.
level_load:
    lda world             ; el nivel n está en el banco n
    ldx loan
    beq @own
    dex                   ; o el que haya prestado
    txa
@own:
    jsr bank_b
    ldx #0
@tables:                  ; 1 KB seguido, de mt_tl a spawn_param
    lda level_tables,x
    sta mt_tl,x
    lda level_tables+$100,x
    sta mt_tl+$100,x
    lda level_tables+$200,x
    sta mt_tl+$200,x
    lda level_tables+$300,x
    sta mt_tl+$300,x
    inx
    bne @tables
    ldx #MAX_TILES-1
@kinds:
    lda level_kinds,x
    sta mt_kind,x
    dex
    bpl @kinds
    ldx #MAX_SPAWNS-1
@hard:
    lda spawn_type,x
    bpl @normal
    and #$7F              ; este solo sale en HARD: en las demás cuenta como recogido
    ldy dif
    cpy #2
    beq @wanted
    lda #3
    sta spawn_state,x
    lda #0
@wanted:
    sta spawn_type,x
@normal:
    dex
    bpl @hard
    lda #<level_map
    sta ptr
    lda #>level_map
    sta ptr+1
    lda #0
    sta col_ptr
    lda #>level_ram
    sta col_ptr+1
    ldx #LEVEL_WIDTH
@column:
    ldy #12
@block:
    lda (ptr),y
    sta (col_ptr),y
    dey
    bpl @block
    lda ptr
    clc
    adc #13
    sta ptr
    bcc @same
    inc ptr+1
@same:
    lda col_ptr
    clc
    adc #16
    sta col_ptr
    bcc @next
    inc col_ptr+1
@next:
    dex
    bne @column
    lda level_bg
    jsr chr_background
    lda level_foes
    jsr chr_foes
    lda level_spawns
    sta spawn_end
    rts

; A = columna -> col_ptr
column_ptr:
    pha
    asl a
    asl a
    asl a
    asl a
    sta col_ptr
    pla
    lsr a
    lsr a
    lsr a
    lsr a
    ora #>level_ram
    sta col_ptr+1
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
    sta lvl_ptr           ; la fila; columna*16 es cx sin sus 4 bits bajos
    lda cx+1
    cmp #>LEVEL_PX        ; los negativos también quedan fuera
    bcs @solid
    ora #>level_ram
    sta lvl_ptr+1
    lda cx
    and #$F0
    ora lvl_ptr
    sta lvl_ptr
    ldy #0
    lda (lvl_ptr),y
    tax
    lda mt_coll,x
    rts
@air:
    lda #COL_AIR
    rts
@solid:
    lda #COL_SOLID
    rts

; Prepara en col_buf/col_attr la columna A del nivel.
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
    lda pc_col
    jsr column_ptr
    ldx #0                ; X = fila de tiles, pc_row = fila de bloques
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
    jsr column_ptr        ; las dos columnas del bloque de 32 px: la derecha, 16 bytes después
    ldx #0                ; atributo 0..6
@attr:
    txa
    asl a
    sta pc_row            ; fila superior del bloque
    lda #0
    cpx #6                ; el último bloque solo tiene fila superior
    beq @upper
    lda pc_row
    ora #$11
    tay
    lda (col_ptr),y       ; inferior derecha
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
    lda pc_row
    ora #$10
    tay
    lda (col_ptr),y       ; superior derecha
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

; Como mucho una columna por cuadro: las que entran en pantalla y, después, las que han cambiado.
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
@send:
    jsr prepare_column
    lda #1
    sta col_pending
    rts
@next:
    inx
    cpx #6
    bne @candidate
    ldx queue_out
    cpx queue_in
    beq @done
    inx
    txa
    and #MAX_QUEUE-1
    sta queue_out
    dex
    lda col_queue,x
    pha
    and #31
    tay
    pla
    cmp col_slot,y        ; pudo salir de las nametables mientras esperaba
    beq @send
@done:
    rts
stream_offsets:
    .byte 16, 0, 17, $FF, 18, $FE
