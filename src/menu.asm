; El menú de Start: congela la partida y deja elegir voz. La ventana son 6 columnas de bloques que se dibujan de una en
; una, por la misma vía que el scroll, encima de las del nivel. Tapa las filas de tiles 0 a 19 y cuelga del marcador.
; Filas: 1 a 6 las voces, 8 a 11 los trajes, 13 los botes, 15 la barra, 17 las notas y 19 la línea.
MENU_COLS = 6
M_SUIT  = 6               ; menu_sel: desde aquí, los trajes...
M_TANK  = 10              ; ...y al final el bote
ROW_TANK = 13
item_row:  .byte 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, ROW_TANK
item_name: .byte 0, 1, 2, 3, 4, 5, 7, 8, 9, 10

page_notes: .byte 2, 3, 4, 5, 6, 4, 3, 2          ; la melodía de la última página
page_label: .text "THE PAGE"

menu_enter:
    lda #ST_MENU
    sta state
    jsr pause_music
    lda #SFX_PAUSE
    jsr play_sfx
    lda #0
    sta menu_step
    sta filling
    lda voice
    sta menu_voice
    lda suit
    sta menu_suit
    beq @voice
    clc
    adc #M_SUIT-1
    bne @sel
@voice:
    lda voice
@sel:
    sta menu_sel
    jsr menu_help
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
    lda suit              ; si ha cambiado de traje, cómo se usa
    beq @resume
    cmp menu_suit
    beq @resume
    jsr hint_start
@resume:
    jmp resume_music
@open:
    jsr hud_update
    lda filling           ; llenando no se atienden botones
    beq @buttons
    jmp menu_fill
@buttons:
    ldx menu_sel
    lda pressed
    and #BTN_START
    bne @close
    lda pressed
    and #BTN_SELECT
    beq @a
    lda world             ; de un nivel ya vencido se sale al tablero
    cmp reach
    bcs @done
    lda hint_n            ; la primera pulsación lo avisa; la segunda sale
    cmp #HINT_LEAVE
    beq @leave
    lda #HINT_LEAVE
    jmp hint_show
@leave:
    jsr hint_stop
    jsr fade_out
    lda #SCR_BOARD
    jmp open_screen
@a:
    lda pressed
    and #BTN_A
    beq @move
    cpx #M_TANK
    bne @close
    jmp tank_use
@move:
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
    jmp hint_stop
@down:                    ; al siguiente que tenga, dando la vuelta; el bote está siempre
    inx
    cpx #M_TANK+1
    bcc @has_down
    ldx #0
@has_down:
    jsr menu_owned
    bcc @down
    bcs @pick
@up:
    dex
    bpl @has_up
    ldx #M_TANK
@has_up:
    jsr menu_owned
    bcc @up
@pick:
    cpx menu_sel
    beq @done
    txa
    pha
    lda #HUD_BLACK
    jsr menu_mark
    pla
    sta menu_sel
    tax
    cpx #M_TANK           ; en el bote, vuelve a llevar lo que llevaba al abrir el menú
    beq @before
    cpx #M_SUIT
    bcs @suit
    jsr voice_set
    jmp @cursor
@before:
    ldx menu_voice
    jsr voice_set
    lda menu_suit
    jmp @wear
@suit:
    ldx #V_CRIMSON
    jsr voice_set
    lda menu_sel
    sec
    sbc #M_SUIT-1
@wear:
    sta suit
    jsr voice_look
@cursor:
    lda #SFX_CURSOR
    jsr play_sfx
    lda #HUD_ARROW
    jsr menu_mark
    jsr menu_help
    jsr draw_all          ; los disparos de la voz anterior desaparecen
; Lo que hace lo señalado, en el marcador mientras dura el menú.
menu_help:
    ldx menu_sel
    lda menu_hints,x
    jmp hint_show
menu_hints:               ; las voces, los trajes (sus avisos de siempre) y el bote
    .byte HINT_MENU, HINT_MENU+1, HINT_MENU+2, HINT_MENU+3, HINT_MENU+4, HINT_MENU+5, 1, 2, 3, 4, HINT_MENU+6

; Select en la partida: la siguiente voz que se tiene, sin abrir el menú.
voice_next:
    lda voice_count
    cmp #2
    bcc @done
    ldx voice
    inx
    cpx voice_count
    bcc @set
    ldx #0
@set:
    jsr voice_set
    jsr hint_stop
    lda #SFX_CURSOR
    jmp play_sfx
@done:
    rts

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

; X = sitio del menú (se conserva) -> C=1 si lo tiene
menu_owned:
    cpx #M_TANK
    beq @yes
    cpx #M_SUIT
    bcs @suit
    cpx voice_count
    bcc @yes
    clc
    rts
@suit:
    lda suit_bits-M_SUIT,x
    and suits
    cmp #1
    rts
@yes:
    sec
    rts

tank_use:
    lda hp
    cmp max_hp
    bcs @no
    lda tanks
    beq @no
    dec tanks
    lda #1
    sta filling
    lda #FILL_TIME
    sta fill_t
    lda tanks
    clc
    adc #CHAR_0+HUD_FONT_OFS
    ldx #ROW_TANK
    ldy #4
    jmp menu_poke
@no:
    lda #SFX_WRONG
    jmp play_sfx

menu_fill:
    dec fill_t
    bne @done
    lda #FILL_TIME
    sta fill_t
    inc hp
    lda hud_dirty
    ora #HUD_D_HP
    sta hud_dirty
    lda hp
    cmp max_hp
    bcc @sound
    lda #0
    sta filling
@sound:
    lda #SFX_CRYSTAL
    jmp play_sfx
@done:
    rts

; A = dibujo: lo pone delante de la fila donde está la flecha, con la ventana ya abierta.
menu_mark:
    ldx menu_sel
    ldy item_row,x
    pha
    tya
    tax
    pla
    ldy #1
; A = dibujo, X = fila de la ventana, Y = columna de texto (0 a 11)
menu_poke:
    pha
    sty tmp
    lda menu_col          ; la ventana puede cruzar de una pantalla a la otra
    asl a
    clc
    adc tmp
    and #$3F
    sta tmp
    and #$1F
    sta tmp+1
    lda tmp
    and #$20
    lsr a
    lsr a
    lsr a
    ora #$20
    sta tmp
    txa
    clc
    adc #4                ; la ventana empieza en la fila 4 de la pantalla
    pha
    lsr a
    lsr a
    lsr a
    ora tmp
    sta tmp
    pla
    asl a
    asl a
    asl a
    asl a
    asl a
    ora tmp+1
    tax
    lda tmp
    ldy #1
    jsr vram_open
    pla
    jmp vram_put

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
    bne @text
    jmp @arrow
@text:
    sec
    sbc #2                ; los nombres, los botes, la barra y la página ocupan las columnas 2 a 9
    cmp #8
    bcs @done
    sta tmp+1
    stx tmp+2
    ldy #0                ; Y = voz o traje
@name:
    sty tmp+3
    ldx tmp+3
    jsr menu_owned
    lda #6                ; una voz o un traje que aún no tiene
    bcc @row
    lda item_name,x
@row:
    asl a
    asl a
    asl a
    clc
    adc tmp+1
    tay
    lda item_row,x
    clc
    adc tmp+2
    tax
    lda voice_names,y
    jsr hud_char
    sta col_buf_l,x
    ldy tmp+3
    iny
    cpy #M_TANK
    bne @name
    ldx tmp+2
    ldy tmp+1
    beq @icon
    dey
    beq @times
    dey
    bne @bar
    lda tanks
    clc
    adc #CHAR_0+HUD_FONT_OFS
    bne @tank
@icon:
    lda #HUD_TANK
    bne @tank
@times:
    lda #CHAR_X+HUD_FONT_OFS
@tank:
    sta col_buf_l+ROW_TANK,x
@bar:
    txa
    pha
    ldx tmp+1
    jsr energy_cell
    tay
    pla
    tax
    tya
    sta col_buf_l+15,x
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
    sta col_buf_l+17,x
    lda page_label,y
    jsr hud_char
    sta col_buf_l+16,x
@done:
    rts
@arrow:
    ldy menu_sel
    txa
    clc
    adc item_row,y
    tax
    lda #HUD_ARROW
    sta col_buf_l,x
    rts
