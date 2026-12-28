; El menú de Start: congela la partida y deja elegir voz. La ventana son 6 columnas de bloques que se dibujan de una en
; una, por la misma vía que el scroll, encima de las del nivel. Tapa las filas de tiles 0 a 19 y cuelga del marcador.
MENU_COLS = 6

page_notes: .byte 2, 3, 4, 5, 6, 4, 3, 2          ; la melodía de la última página

menu_enter:
    lda #ST_MENU
    sta state
    jsr pause_music
    lda #SFX_PAUSE
    jsr play_sfx
    lda #0
    sta menu_step
    lda px                ; al otro lado de donde está Aria; en columna par, por los atributos
    sec
    sbc cam_x
    ldx #10
    cmp #128
    bcc @side
    ldx #2
@side:
    txa
    clc
    adc cam_col
    and #$FE
    sta menu_col
    rts

menu_update:
    lda menu_step
    cmp #MENU_COLS
    beq @open
    bcs @closing
    jsr menu_column
    inc menu_step
    lda menu_step
    cmp #MENU_COLS
    bne @done
    jmp menu_cover
@closing:                 ; el nivel vuelve a su sitio
    sbc #MENU_COLS+1
    clc
    adc menu_col
    jsr prepare_column
    lda #1
    sta col_pending
    inc menu_step
    lda menu_step
    cmp #MENU_COLS*2+1
    bne @done
    lda #ST_PLAY
    sta state
    jmp resume_music
@open:
    jsr hud_update
    ldx voice
    lda pressed
    and #BTN_START|BTN_A
    bne @close
    lda pressed
    lsr a
    lsr a
    lsr a                 ; C = abajo
    bcs @down
    lsr a                 ; C = arriba
    bcs @up
@done:
    rts
@close:
    inc menu_step
    rts
@down:
    inx
    cpx voice_count
    bcc @pick
    ldx #0
    beq @pick
@up:
    dex
    bpl @pick
    ldx voice_count
    dex
@pick:
    cpx voice
    beq @done
    txa
    pha
    lda #HUD_BLACK
    jsr menu_mark
    pla
    tax
    jsr voice_set
    lda #SFX_CURSOR
    jsr play_sfx
    lda #HUD_ARROW
    jsr menu_mark
    jsr draw_all          ; los disparos de la voz anterior desaparecen
; Lo que quede bajo la ventana pasa detrás del fondo.
menu_cover:
    lda menu_col
    sec
    sbc cam_col
    asl a
    asl a
    asl a
    asl a
    sta tmp
    lda cam_x
    and #15
    sta tmp+1
    lda tmp
    sec
    sbc tmp+1
    sec
    sbc #7
    bcs @edge
    lda #0
@edge:
    sta tmp               ; borde izquierdo en pantalla, menos un sprite
    ldx #4
@each:
    lda oam+3,x
    sec
    sbc tmp
    bcc @next
    cmp #MENU_COLS*16+7
    bcs @next
    lda oam+2,x
    ora #$20
    sta oam+2,x
@next:
    inx
    inx
    inx
    inx
    bne @each
    rts

; A = dibujo: lo pone delante del nombre de la voz actual, con la ventana ya abierta.
menu_mark:
    pha
    lda voice             ; cada voz, dos filas (64 tiles) más abajo; la primera, en la fila 5
    lsr a
    lsr a
    ora #$20
    sta tmp
    lda menu_col
    and #$10
    lsr a
    lsr a
    ora tmp
    sta tmp
    lda menu_col
    and #$0F
    asl a
    clc
    adc #$A1
    sta tmp+1
    lda voice
    and #3
    tax
    lda rows64,x
    clc
    adc tmp+1
    tax
    lda tmp
    adc #0
    ldy #1
    jsr vram_open
    pla
    jmp vram_put
rows64: .byte 0, 64, 128, 192

; Prepara la columna menu_step de la ventana: parte de la del nivel, para no tocar lo que hay debajo.
menu_column:
    lda menu_step
    clc
    adc menu_col
    jsr prepare_column
    ldx #18
    lda #HUD_BLACK
@black:
    sta col_buf_l,x
    sta col_buf_r,x
    dex
    bpl @black
    lda #HUD_LINE
    sta col_buf_l+19
    sta col_buf_r+19
    lda #$FF
    ldx #4
@attr:
    sta col_attr,x
    dex
    bpl @attr
    lda menu_step
    asl a
    ldx #0
    jsr menu_strip
    lda menu_step
    asl a
    ora #1
    ldx #col_buf_r-col_buf_l
    jsr menu_strip
    lda #1
    sta col_pending
    rts

; A = columna de texto de la ventana (0 a 11), X = su sitio en col_buf_l
menu_strip:
    cmp #1
    beq @arrow
    sec
    sbc #2                ; los nombres, la barra y la página ocupan las columnas 2 a 9
    cmp #8
    bcs @done
    sta tmp+1
    tay
    lda #0
    sta tmp+2
@name:
    lda tmp+2
    cmp voice_count
    bcc @known
    tya
    pha
    lda tmp+1
    ora #6*8              ; una voz que aún no tiene
    tay
    jsr @letter
    pla
    tay
    jmp @step
@known:
    jsr @letter
@step:
    inx
    inx
    tya
    clc
    adc #8
    tay
    inc tmp+2
    lda tmp+2
    cmp #6
    bne @name
    txa
    pha
    ldx tmp+1
    jsr energy_cell
    tay
    pla
    tax
    tya
    sta col_buf_l+1,x     ; fila 13
    ldy tmp+1
    lda page_bit,y
    and pages
    bne @note
    lda #CHAR_DASH+HUD_FONT_OFS
    bne @page
@note:
    lda page_notes,y
    clc
    adc #CHAR_0+HUD_FONT_OFS
@page:
    sta col_buf_l+3,x     ; fila 15
@done:
    rts
@letter:
    lda voice_names,y
    jsr hud_char
    sta col_buf_l+1,x
    rts
@arrow:
    txa
    clc
    adc voice
    adc voice
    tax
    lda #HUD_ARROW
    sta col_buf_l+1,x
    rts
