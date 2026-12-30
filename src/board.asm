; El tablero de jefes (ST_BOARD) y el mapa del nivel oculto (ST_MAP). Los dibujos y sus tablas, en tools/hub.py.
; Se entra con open_screen y SCR_BOARD: con los diez jefes vencidos sale el mapa.

TENTH        = 9          ; el décimo: el nivel 10 y su sitio en el tablero
UNVEIL_AT    = 40         ; cuadros hasta destapar, hasta apagar el destello y hasta dar el mando
FLASH_END    = UNVEIL_AT+10
UNVEIL_END   = 70
TILE_AT      = $2000
QUEUE_HALF   = 56         ; con esto aún cabe la entrada más larga, de 25 bytes

.enum level_vars
bd_attr:  .res 64         ; copia de los atributos de la pantalla
bd_cur:   .res 1          ; casilla señalada, 0 a 8; 9, el décimo
bd_anim:  .res 1          ; 1 = destapando
bd_timer: .res 1
bd_done:  .res 1          ; ya se ha destapado
bd_i:     .res 1
bd_col:   .res 1          ; rectángulo que se está dibujando
bd_row:   .res 1
bd_w:     .res 1
bd_h:     .res 1
bd_stride: .res 1         ; bytes de una fila a la siguiente en los datos
bd_pal:   .res 1
bd_bx:    .res 1
bd_by:    .res 1
bd_end:   .res 1
bd_to:    .res 1
mp_pos:   .res 1          ; paso de Aria: la etapa e está en e*MAP_STEPS
mp_goal:  .res 1
mp_lit:   .res 1          ; dibujos del pentagrama ya encendidos
mp_done:  .res 1          ; etapas vencidas, 0 a 4
.ende

cell_level: .byte 3, 1, 5, 6, 8, 2, 0, 4, 7       ; el nivel (desde 0) de cada casilla
level_cell: .byte 6, 1, 5, 0, 7, 2, 3, 8, 4
cell_x:     .byte 0, 1, 2, 0, 1, 2, 0, 1, 2
cell_y:     .byte 0, 0, 0, 1, 1, 1, 2, 2, 2
square:     .byte 0, 1, 4

; Antes de encolar más: si la cola va por la mitad, se sube (apagada, ya; encendida, en el siguiente cuadro)
board_room:
    lda vram_len
    cmp #QUEUE_HALF
    bcs board_flush
    rts
board_flush:
    lda ppu_busy
    beq @wait
    jmp nmi_vram
@wait:
    jmp wait_frame

; ptr -> datos; bd_col, bd_row, bd_w, bd_h y bd_stride: un rectángulo de dibujos, una fila cada vez
draw_rect:
    lda bd_row            ; dirección = TILE_AT + fila*32 + columna
    lsr a
    lsr a
    lsr a
    clc
    adc #>TILE_AT
    pha
    lda bd_row
    asl a
    asl a
    asl a
    asl a
    asl a
    ora bd_col
    tax
    pla
    ldy bd_w
    jsr vram_open
    ldy #0
@tile:
    lda (ptr),y
    jsr vram_put
    iny
    cpy bd_w
    bne @tile
    jsr board_room
    lda ptr
    clc
    adc bd_stride
    sta ptr
    bcc @same
    inc ptr+1
@same:
    inc bd_row
    dec bd_h
    bne draw_rect
    rts

; X = columna, Y = fila, A = paleta: la de ese bloque de 16x16, en la copia
set_attr:
    sta bd_pal
    stx bd_bx
    sty bd_by
    tya
    asl a
    asl a
    and #$F8
    sta tmp
    txa
    lsr a
    ora tmp
    pha                   ; el byte: fila/2*8 + columna/2
    lda bd_by
    and #1
    asl a
    sta tmp
    lda bd_bx
    and #1
    ora tmp
    tax                   ; 0 a 3: su cuarto
    lda quarter_mask,x
    eor #$FF
    sta tmp+1
    lda bd_pal
    and #3
    tay
    lda pal_fill,y
    and quarter_mask,x
    sta tmp
    pla
    tax
    lda bd_attr,x
    and tmp+1
    ora tmp
    sta bd_attr,x
    ldx bd_bx
    ldy bd_by
    rts
quarter_mask: .byte $03, $0C, $30, $C0
pal_fill:     .byte $00, $55, $AA, $FF

; La copia entera de los atributos, a la pantalla
put_attrs:
    lda #0
    sta bd_i
@next:
    lda #$23
    ldx bd_i
    pha
    txa
    ora #$C0
    tax
    pla
    ldy #8
    jsr vram_open
    ldx bd_i
    ldy #8
@byte:
    lda bd_attr,x
    jsr vram_put
    inx
    dey
    bne @byte
    stx bd_i
    jsr board_room
    lda bd_i
    cmp #64
    bne @next
    rts

; X = casilla -> A = 0 tapada, 1 vencida, 2 la que toca
cell_state:
    lda cell_level,x
    cmp open_levels
    bcs @veil
    cmp reach
    beq @lit
    bcs @veil
    lda #1
    rts
@lit:
    lda bd_anim           ; aún no se ha destapado
    beq @show
    lda bd_done
    beq @veil
@show:
    lda #2
    rts
@veil:
    lda #0
    rts

; X = casilla: A = la columna y Y = la fila de su cara
cell_origin:
    lda cell_y,x
    asl a
    asl a
    asl a
    clc
    adc #4
    tay
    lda cell_x,x
    asl a
    asl a
    asl a
    clc
    adc #6
    rts

; ptr = A*16 + (X = bajo, Y = alto de la tabla)
face_ptr:
    stx ptr
    sty ptr+1
    asl a
    asl a
    asl a
    asl a
    bcc @low
    inc ptr+1
@low:
    clc
    adc ptr
    sta ptr
    bcc @done
    inc ptr+1
@done:
    rts

; bd_i = casilla: su cara, su marco y sus paletas
draw_cell:
    ldx bd_i
    jsr cell_state
    sta bd_to
    cmp #0
    bne @face
    lda #<board_veil
    sta ptr
    lda #>board_veil
    sta ptr+1
    jmp @tiles
@face:
    cmp #1
    bne @lit
    ldx #<board_done
    ldy #>board_done
    bne @of
@lit:
    ldx bd_i
    lda cell_level,x
    jsr face_palette
    ldx #<board_faces
    ldy #>board_faces
@of:
    stx ptr
    sty ptr+1
    ldx bd_i
    lda cell_level,x
    ldx ptr
    ldy ptr+1
    jsr face_ptr
@tiles:
    ldx bd_i
    jsr cell_origin
    sta bd_col
    sty bd_row
    lda #4
    sta bd_w
    sta bd_h
    sta bd_stride
    jsr draw_rect
    ldx bd_i              ; el marco: rojo en las destapadas, gris en las tapadas
    jsr cell_origin
    sec
    sbc #1
    sta tmp+2
    dey
    sty tmp+3
    lda bd_to
    bne @red
    lda #<board_ring_grey
    ldx #>board_ring_grey
    bne @ring
@red:
    lda #<board_ring_red
    ldx #>board_ring_red
@ring:
    sta ptr
    stx ptr+1
    lda tmp+2
    sta bd_col
    pha
    lda tmp+3
    sta bd_row
    pha
    lda #6
    sta bd_w
    sta bd_stride
    lda #1
    sta bd_h
    jsr draw_rect         ; arriba: ptr queda en la fila 1 de los datos
    pla
    pha
    clc
    adc #1
    sta bd_row
    lda #1
    sta bd_w
    lda #4
    sta bd_h
    jsr draw_rect         ; izquierda: ptr queda en la fila 5
    lda ptr               ; abajo
    sta ptr2
    lda ptr+1
    sta ptr2+1
    pla
    pha
    clc
    adc #5
    sta bd_row
    pla
    tay
    pla
    sta bd_col
    pha
    tya
    pha
    lda #6
    sta bd_w
    lda #1
    sta bd_h
    jsr draw_rect
    lda ptr2              ; derecha: columna 5 de las filas 1 a 4
    sec
    sbc #19
    sta ptr
    lda ptr2+1
    sbc #0
    sta ptr+1
    pla
    clc
    adc #1
    sta bd_row
    pla
    clc
    adc #5
    sta bd_col
    lda #1
    sta bd_w
    lda #4
    sta bd_h
    jsr draw_rect
    ; las paletas: 4 x 4 bloques de 16x16; los 2 x 2 del centro, la cara
    ldx bd_i
    lda cell_y,x
    asl a
    asl a
    adc #1
    sta tmp+3
    lda cell_x,x
    asl a
    asl a
    adc #2
    sta tmp+2
    lda #15
    sta bd_end
@block:
    ldy #3                ; el marco de las tapadas, en la paleta de las letras
    lda bd_to
    beq @around
    ldy #1
@around:
    lda bd_end
    and #3
    beq @set
    cmp #3
    beq @set
    lda bd_end
    lsr a
    lsr a
    beq @set
    cmp #3
    beq @set
    ldy #0                ; la cara: paño, vencida o encendida
    lda bd_to
    beq @set
    ldy bd_to
@set:
    tya
    pha
    lda bd_end
    and #3
    clc
    adc tmp+2
    tax
    lda bd_end
    lsr a
    lsr a
    clc
    adc tmp+3
    tay
    lda tmp+2
    sta tmp+4
    lda tmp+3
    sta tmp+5
    pla
    jsr set_attr
    lda tmp+4
    sta tmp+2
    lda tmp+5
    sta tmp+3
    dec bd_end
    bpl @block
    rts

; A = nivel: su cara encendida pasa a la paleta 2
face_palette:
    sta tmp
    asl a
    adc tmp
    tax
    ldy #0
@color:
    lda board_face_pals,x
    sta pal_target+9,y
    inx
    iny
    cpy #3
    bne @color
    rts

; El décimo, en el centro: el marco grande con el órgano y el Maestro
draw_tenth:
    ldx #2
@color:
    lda pal_board+9,x     ; la paleta 2 del archivo es la suya
    sta pal_target+9,x
    sta pal_buf+9,x
    dex
    bpl @color
    lda #1
    sta pal_dirty
    ldx #6
    ldy #5
@block:
    lda #2
    jsr set_attr
    inx
    cpx #10
    bne @block
    ldx #6
    iny
    cpy #9
    bne @block
    lda #<board_big
    sta ptr
    lda #>board_big
    sta ptr+1
    lda #11
    sta bd_col
    lda #9
    sta bd_row
    lda #10
    sta bd_w
    sta bd_h
    sta bd_stride
    jsr draw_rect
    jmp put_attrs

; Quita el décimo: sillares y, debajo, la casilla del centro
hide_tenth:
    lda #9
    sta bd_row
@row:
    lda bd_row
    and #3
    asl a
    asl a
    sta tmp+7             ; la fila del dibujo de sillares
    lda bd_row
    lsr a
    lsr a
    lsr a
    clc
    adc #>TILE_AT
    pha
    lda bd_row
    asl a
    asl a
    asl a
    asl a
    asl a
    ora #11
    tax
    pla
    ldy #10
    jsr vram_open
    ldx #11
@tile:
    txa
    and #3
    ora tmp+7
    tay
    lda board_sillar,y
    jsr vram_put
    inx
    cpx #21
    bne @tile
    jsr board_room
    inc bd_row
    lda bd_row
    cmp #19
    bne @row
    lda #4
    sta bd_i
    jsr draw_cell
    jmp put_attrs

; El nombre del señalado y, debajo, los botes y los trajes
draw_names:
    lda bd_cur
    cmp #TENTH
    beq @name
    tax
    lda cell_level,x
@name:
    jsr name_at
    lda #$23
    ldx #$45
    jsr put_name
    lda bd_cur
    cmp #TENTH
    bne @counts
    lda #<board_silent
    sta ptr
    lda #>board_silent
    sta ptr+1
    jmp @second
@counts:
    ldx #21               ; se monta en la copia: TANKS n  SUITS n
@copy:
    lda board_counts,x
    sta bd_attr_text,x
    dex
    bpl @copy
    lda tanks
    clc
    adc #CHAR_0
    sta bd_attr_text+COUNT_TANKS
    ldx #CHAR_0
    lda suits
@suit:
    lsr a
    bcc @zero
    inx
@zero:
    cmp #0
    bne @suit
    stx bd_attr_text+COUNT_SUITS
    lda #<bd_attr_text
    sta ptr
    lda #>bd_attr_text
    sta ptr+1
@second:
    lda #$23
    ldx #$85
    jmp put_name
bd_attr_text = level_vars+100

; A = número de nombre (0 a 9): ptr = board_names + A*22
name_at:
    tax
    lda #<board_names
    sta ptr
    lda #>board_names
    sta ptr+1
@next:
    dex
    bmi @done
    lda ptr
    clc
    adc #22
    sta ptr
    bcc @next
    inc ptr+1
    bne @next
@done:
    rts

; A, X = dirección; ptr -> 22 letras
put_name:
    ldy #22
    jsr vram_open
    ldy #0
@letter:
    lda (ptr),y
    jsr vram_put
    iny
    cpy #22
    bne @letter
    jmp board_room

; --- la entrada
board_enter:
    lda reach
    cmp #10
    bcc board_show
    jmp map_enter
; El tablero aunque ya toque el mapa (SELECT)
board_show:
    jsr screen_off
    jsr hide_oam
    lda reach             ; la página de la cara encendida; sin ella, vale la primera
    cmp #TENTH
    bcc @page
    lda #0
@page:
    asl a                 ; la mitad común y la de esa cara, de 2 KB cada una
    clc
    adc #CHR_BOARD+2
    sta chr_r+1
    lda #CHR_BOARD
    sta chr_r
    lda #CHR_BOARD_SPR
    jsr chr_foes
    ldx #127
    lda #0
    sta scroll_x
    sta scroll_nt
@vars:
    sta level_vars,x
    dex
    bpl @vars
    jsr clear_nametables
    lda #>TILE_AT         ; los sillares
    ldx #0
    jsr ppu_addr
    stx bd_row
@row:
    lda bd_row
    and #3
    asl a
    asl a
    sta tmp
    ldx #0
@tile:
    txa
    and #3
    ora tmp
    tay
    lda board_sillar,y
    sta PPUDATA
    inx
    cpx #32
    bne @tile
    inc bd_row
    lda bd_row
    cmp #30
    bne @row
    ldx #63               ; todo en la paleta de las letras
    lda #$FF
@fill:
    sta bd_attr,x
    dex
    bpl @fill
    ldx #0                ; huecos negros para el título y para lo de abajo
@clear:
    lda black_boxes,x
    beq @cells
    sta tmp
    lda black_boxes+1,x
    sta tmp+1
    lda black_boxes+2,x
    tay
    stx tmp+2
    lda tmp
    ldx tmp+1
    jsr ppu_addr
    lda #0
@blank:
    sta PPUDATA
    dey
    bne @blank
    ldx tmp+2
    inx
    inx
    inx
    bne @clear
@cells:
    lda #<pal_board
    sta ptr
    lda #>pal_board
    sta ptr+1
    jsr load_palette
    ldx #0                ; el destape: solo si lo vencido destapa algo
    lda unveil
    stx unveil
    beq @draw
    lda reach
    cmp #TENTH
    beq @veiled
    bcs @draw
    cmp open_levels
    bcs @draw
@veiled:
    inc bd_anim
@draw:
    lda #0
    sta bd_i
@cell:
    jsr draw_cell
    inc bd_i
    lda bd_i
    cmp #9
    bne @cell
    lda #<board_title
    sta ptr
    lda #>board_title
    sta ptr+1
    jsr draw_strings
    jsr start_cursor
    lda bd_cur
    cmp #TENTH
    bne @plain
    jsr draw_tenth
@plain:
    jsr draw_names
    jsr put_attrs
    lda #ST_BOARD
    sta state
    lda mus_now
    cmp #BOARD_SONG
    beq @same
    lda #BOARD_SONG
    jsr play_music
@same:
    jsr board_sprites
    jmp show_faded

black_boxes:              ; dirección y largo de cada tira; 0 acaba
    .byte $20, $28, 16, $20, $48, 16
    .byte $23, $25, 22, $23, $45, 22, $23, $65, 22, $23, $85, 22
    .byte 0

; El cursor empieza en el nivel más nuevo (y con los nueve vencidos, en el décimo, si ya está destapado)
start_cursor:
    lda reach
    cmp #TENTH
    bcc @level
    lda bd_anim
    bne @level
    lda #TENTH
    sta bd_cur
    rts
@level:
    lda reach
    cmp open_levels
    bcc @show
    lda open_levels
    sec
    sbc #1
@show:
    ldx bd_anim           ; mientras se destapa, el recién vencido
    beq @set
    lda reach
    sec
    sbc #1
@set:
    cmp #9
    bcc @cell
    lda #8
@cell:
    tax
    lda level_cell,x
    sta bd_cur
    rts

; --- un cuadro
board_update:
    lda bd_anim
    bne @anim
    jmp board_input
@anim:
    lda pressed
    and #BTN_A|BTN_B|BTN_START|BTN_SELECT
    beq @clock
    lda #UNVEIL_END       ; se salta
    sta bd_timer
@clock:
    inc bd_timer
    lda bd_done
    bne @after
    lda bd_timer
    cmp #UNVEIL_AT
    bcc @wait
    jsr uncover
    lda #UNVEIL_AT
    cmp bd_timer
    bcc @wait
    sta bd_timer
@wait:
    jmp board_sprites
@after:
    lda bd_timer
    cmp #FLASH_END
    bcc @wait
    ldx bd_cur            ; fin del destello
    lda #0
    jsr flash
    lda bd_timer
    cmp #UNVEIL_END
    bcc @wait
    lda #0
    sta bd_anim
    jsr start_cursor
    jsr draw_names
    jmp board_sprites

; Destapa lo nuevo, con un destello y un sonido
uncover:
    inc bd_done
    lda reach
    cmp #TENTH
    bcc @cell
    lda #TENTH
    sta bd_cur
    jsr draw_tenth
    jmp @sound
@cell:
    tax
    lda level_cell,x
    sta bd_cur
    sta bd_i
    jsr draw_cell
    jsr put_attrs
    lda #1
    jsr flash
@sound:
    lda #SFX_POWER
    jmp play_sfx

; A = 1: la cara nueva, en blanco; 0: con sus colores (la paleta 2)
flash:
    cmp #0
    beq @colors
    lda #$30
    sta pal_buf+9
    sta pal_buf+10
    sta pal_buf+11
    bne @dirty
@colors:
    ldx #2
@color:
    lda pal_target+9,x
    sta pal_buf+9,x
    dex
    bpl @color
@dirty:
    lda #1
    sta pal_dirty
    rts

board_input:
    lda pressed
    and #BTN_A|BTN_START
    bne @choose
    lda pressed
    and #BTN_SELECT
    beq @move
    lda reach
    cmp #10
    bcc @done
    jsr fade_out
    jmp map_enter
@move:
    lda pressed
    and #BTN_UP|BTN_DOWN|BTN_LEFT|BTN_RIGHT
    beq @done
    jsr board_move
@done:
    jmp board_sprites
@choose:
    lda bd_cur
    cmp #TENTH
    beq @level
    tax
    lda cell_level,x
@level:
    ; sigue en enter_level
; A = nivel: entra si existe
enter_level:
    cmp #LEVEL_COUNT
    bcs @no
    sta world
    lda #0
    sta checkpoint
    sta loan
    sta sealed
    sta sealed+1
    sta at_door
    jsr clear_spawns      ; lo recogido la otra vez vuelve a estar
    lda #SFX_START
    jsr play_sfx
    jsr fade_out
    lda #SCR_CARD
    jmp open_screen
@no:
    lda #SFX_WRONG
    jmp play_sfx

; La cruceta: a la casilla destapada más cercana en esa dirección; sin ninguna, no se mueve.
; tmp+1, tmp+2 = desde dónde; tmp+3 = la mejor distancia; tmp+4 = la mejor casilla
board_move:
    lda #1
    sta tmp+1
    sta tmp+2
    ldx bd_cur
    cpx #TENTH
    beq @search
    lda cell_x,x
    sta tmp+1
    lda cell_y,x
    sta tmp+2
@search:
    lda #$FF
    sta tmp+3
    ldx #8
@next:
    stx tmp+5
    jsr cell_state
    cmp #0
    beq @skip
    cpx bd_cur
    beq @skip
    ldx tmp+5
    lda cell_x,x          ; tmp = dx, tmp+6 = dy
    sec
    sbc tmp+1
    sta tmp
    lda cell_y,x
    sec
    sbc tmp+2
    sta tmp+6
    lda pressed
    and #BTN_RIGHT
    beq @left
    lda tmp
    bmi @skip
    beq @skip
    bne @measure
@left:
    lda pressed
    and #BTN_LEFT
    beq @down
    lda tmp
    bpl @skip
    bmi @measure
@down:
    lda pressed
    and #BTN_DOWN
    beq @up
    lda tmp+6
    bmi @skip
    bne @measure
    lda bd_cur            ; bajando del décimo vale la del centro
    cmp #TENTH
    beq @measure
    bne @skip
@up:
    lda tmp+6
    bpl @skip
@measure:
    lda tmp
    bpl @dx
    eor #$FF
    clc
    adc #1
@dx:
    tay
    lda square,y
    sta tmp+7
    lda tmp+6
    bpl @dy
    eor #$FF
    clc
    adc #1
@dy:
    tay
    lda square,y
    clc
    adc tmp+7
    cmp tmp+3
    bcs @skip
    sta tmp+3
    stx tmp+4
@skip:
    ldx tmp+5
    dex
    bpl @next
    lda tmp+3
    cmp #$FF
    beq @nothing
    lda tmp+4
    ldx bd_cur
    sta bd_cur
    cpx #TENTH
    bne @moved
    jsr hide_tenth
    jmp @moved
@nothing:
    lda pressed           ; encima de la fila de arriba está el décimo
    and #BTN_UP
    beq @done
    lda reach
    cmp #TENTH
    bcc @done
    lda bd_cur
    cmp #TENTH
    beq @done
    lda #TENTH
    sta bd_cur
    jsr draw_tenth
@moved:
    lda #SFX_CURSOR
    jsr play_sfx
    jmp draw_names
@done:
    rts

; Las cuatro esquinas del cursor
board_sprites:
    jsr hide_oam
    lda bd_anim
    beq @show
    rts
@show:
    ldx bd_cur
    cpx #TENTH
    bne @cell
    lda #88               ; el marco grande: de (88,72) a (167,151)
    sta tmp
    lda #72
    sta tmp+1
    lda #72
    sta tmp+2
    sta tmp+3
    bne @draw
@cell:
    jsr cell_origin       ; la cara, en dibujos: 8 px menos para la esquina
    asl a
    asl a
    asl a
    sec
    sbc #8
    sta tmp
    tya
    asl a
    asl a
    asl a
    sec
    sbc #8
    sta tmp+1
    lda #40
    sta tmp+2
    sta tmp+3
@draw:
    ldx #3
@corner:
    txa
    asl a
    asl a
    tay
    txa
    and #1
    beq @x
    lda tmp+2
@x:
    clc
    adc tmp
    sta oam+7,y
    txa
    and #2
    bne @low
    lda tmp+1
    sec
    sbc #1
    sta oam+4,y
    lda #CURSOR_TOP
    bne @tile
@low:
    lda tmp+1             ; los dibujos de abajo van en la mitad baja de su celda
    clc
    adc tmp+3
    sec
    sbc #9
    sta oam+4,y
    lda #CURSOR_LOW
@tile:
    sta oam+5,y
    txa
    and #1
    beq @flip
    lda #$40
@flip:
    ora #1                ; paleta sp1
    sta oam+6,y
    dex
    bpl @corner
    rts

; ---------------------------------------------------------------- el mapa del nivel oculto
map_enter:
    jsr screen_off
    jsr hide_oam
    lda #CHR_MAP
    jsr chr_background
    ldx #127
    lda #0
    sta scroll_x
    sta scroll_nt
@vars:
    sta level_vars,x
    dex
    bpl @vars
    lda #>TILE_AT
    ldx #0
    jsr ppu_addr
    lda #<map_nametable
    sta ptr
    lda #>map_nametable
    sta ptr+1
    ldx #4
    ldy #0
@copy:
    lda (ptr),y
    sta PPUDATA
    iny
    bne @copy
    inc ptr+1
    dex
    bne @copy
    ldx #63
@attr:
    lda map_nametable+960,x
    sta bd_attr,x
    dex
    bpl @attr
    lda #<pal_map
    sta ptr
    lda #>pal_map
    sta ptr+1
    jsr load_palette
    lda reach
    sec
    sbc #10
    cmp #4
    bcc @done
    lda #4
@done:
    sta mp_done
    cmp #4                ; la señalada: la que toca; con las cuatro, la última
    bcc @sel
    lda #3
@sel:
    jsr stage_pos
    sta mp_goal
    sta mp_pos
    ldx unveil            ; recién vencida una etapa: Aria viene andando desde ella
    ldy #0
    sty unveil
    cpx #0
    beq @lit
    lda mp_done
    beq @lit
    cmp #4
    bcs @lit
    lda mp_pos
    sec
    sbc #MAP_STEPS
    sta mp_pos
@lit:
    jsr map_light_all
    ldx #0
@mark:
    stx bd_i
    jsr draw_mark
    ldx bd_i
    inx
    cpx #4
    bne @mark
    jsr put_attrs
    jsr map_name
    lda #ST_MAP
    sta state
    lda mus_now
    cmp #MAP_SONG
    beq @same
    lda #MAP_SONG
    cmp #MUS_KEEP
    beq @same
    jsr play_music
@same:
    jsr map_aria
    jmp show_faded

; A = etapa -> A = su paso
stage_pos:
    tax
    lda #0
@next:
    dex
    bmi @done
    clc
    adc #MAP_STEPS
    bne @next
@done:
    rts

; Enciende lo que queda del pentagrama hasta donde está Aria; A dibujos como mucho
map_light:
    sta bd_end
@next:
    ldx mp_lit
    cpx #MAP_LIT
    bcs @done
    lda mp_pos
    cmp map_lit_t,x
    bcc @done
    lda map_lit_hi,x
    pha
    lda map_lit_lo,x
    tax
    pla
    ldy #1
    jsr vram_open
    ldx mp_lit
    lda map_lit_tile,x
    jsr vram_put
    inc mp_lit
    dec bd_end
    bne @next
@done:
    rts
map_light_all:
    lda #8
    jsr map_light
    jsr board_room
    lda bd_end
    beq map_light_all
    rts

; X = etapa (= bd_i): su aro, según esté vencida, sea la que toca o siga cerrada
draw_mark:
    ldy #0                ; 0 vencida
    cpx mp_done
    bcc @state
    ldy #16               ; 16 la que toca
    cpx mp_done
    beq @state
    ldy #32               ; 32 cerrada: se queda en la paleta de las letras (3)
    bne @locked
@state:
    lda map_mark_mask,x   ; a la de las etapas (2): sin su bit bajo
    eor #$FF
    sta tmp
    lda map_mark_attr,x
    tax
    lda bd_attr,x
    and tmp
    sta bd_attr,x
@locked:
    ldx bd_i
    txa
    asl a
    asl a
    sty tmp
    clc
    adc tmp
    sta bd_to             ; sus cuatro dibujos en map_marks
    lda map_mark_lo,x
    sta tmp+1
    lda map_mark_hi,x
    sta tmp+2
    jsr @row
    lda tmp+1
    clc
    adc #32
    sta tmp+1
    bcc @row
    inc tmp+2
@row:
    lda tmp+2
    ldx tmp+1
    ldy #2
    jsr vram_open
    ldx bd_to
    lda map_marks,x
    jsr vram_put
    inx
    lda map_marks,x
    jsr vram_put
    inx
    stx bd_to
    jmp board_room

map_name:
    lda mp_goal
    ldx #0
@stage:
    cmp #MAP_STEPS
    bcc @found
    sbc #MAP_STEPS
    inx
    bne @stage
@found:
    lda #<map_names
    sta ptr
    lda #>map_names
    sta ptr+1
@next:
    dex
    bmi @put
    lda ptr
    clc
    adc #22
    sta ptr
    bcc @next
    inc ptr+1
    bne @next
@put:
    lda #$23
    ldx #$85
    jmp put_name

; Aria en su paso del camino: andando si va a alguna parte
map_aria:
    jsr hide_oam
    jsr oam_fixed
    lda #0
    sta spr_x+1
    sta spr_y+1
    sta spr_flip
    lda #$FF
    sta spr_pal
    ldx mp_pos
    lda map_way_x,x
    sta spr_x
    lda map_way_y,x
    sta spr_y
    ldy #P_idle0
    cpx mp_goal
    beq @pose
    bcc @walk
    lda #$40              ; vuelve hacia la izquierda
    sta spr_flip
@walk:
    lda frame
    lsr a
    lsr a
    lsr a
    and #3
    clc
    adc #P_walk0
    tay
@pose:
    lda aria_page,y
    sta chr_r+2
    tya
    asl a
    tay
    lda aria_frames,y
    sta ptr
    lda aria_frames+1,y
    sta ptr+1
    jsr draw_metasprite
    lda #0
    sta spr_flip
    rts

map_update:
    lda mp_done           ; el aro de la que toca late
    cmp #4
    bcs @walking
    lda frame
    and #31
    bne @walking
    ldx #$27
    lda frame
    and #32
    beq @pulse
    ldx #$37              ; naranja claro
@pulse:
    stx pal_target+10
    stx pal_buf+10
    lda #1
    sta pal_dirty
@walking:
    lda mp_pos
    cmp mp_goal
    beq map_input
    lda pressed           ; cualquier botón la pone allí
    and #BTN_A|BTN_B|BTN_START|BTN_SELECT
    beq @step
    lda mp_goal
    sta mp_pos
    jsr map_light_all
    jmp map_aria
@step:
    lda mp_pos
    cmp mp_goal
    bcs @back
    inc mp_pos
    lda #4
    jsr map_light
    jmp map_aria
@back:
    dec mp_pos
    jmp map_aria

map_input:
    lda pressed
    and #BTN_A|BTN_START
    bne @choose
    lda pressed
    and #BTN_SELECT
    beq @move
    jsr fade_out
    jmp board_show
@move:
    lda pressed
    and #BTN_RIGHT|BTN_UP
    bne @next
    lda pressed
    and #BTN_LEFT|BTN_DOWN
    beq @done
    lda mp_goal
    beq @done
    sec
    sbc #MAP_STEPS
    jmp @go
@next:
    lda mp_done           ; hasta la que toca
    cmp #4
    bcc @last
    lda #3
@last:
    jsr stage_pos
    cmp mp_goal
    beq @done
    lda mp_goal
    clc
    adc #MAP_STEPS
@go:
    sta mp_goal
    lda #SFX_CURSOR
    jsr play_sfx
    jsr map_name
@done:
    jmp map_aria
@choose:
    lda mp_goal           ; el nivel 11 es la etapa 0
    ldx #10
@stage:
    cmp #MAP_STEPS
    bcc @found
    sbc #MAP_STEPS
    inx
    bne @stage
@found:
    txa
    cpx #LEVEL_COUNT
    bcs @none
    jmp enter_level       ; no vuelve: el rótulo está en otro banco
@none:
    jsr enter_level       ; no existe: solo suena
    jmp map_aria
