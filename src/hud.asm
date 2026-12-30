; HUD en las filas 0-3 (fijas: una interrupción cambia el scroll al terminar la 3):
; fila 1: vida, vidas y cristales; fila 2: la voz y su barra a la izquierda, y el jefe o el Surge a la derecha; fila 3: línea.

str_aria:     .text "ARIA"

; A = tile de la fuente normal -> A = el mismo carácter con fondo negro
hud_char:
    cmp #0
    bne @letter
    lda #HUD_BLACK
    rts
@letter:
    clc
    adc #HUD_FONT_OFS
    rts

; Solo con la pantalla apagada.
hud_init:
    lda #$20
    ldx #$00
    jsr ppu_addr
    lda #HUD_BLACK
    ldx #96
@black:
    sta PPUDATA
    dex
    bne @black
    lda #HUD_LINE
    ldx #32
@line:
    sta PPUDATA
    dex
    bne @line
    lda #$23              ; las 4 filas del HUD usan la paleta 3
    ldx #$C0
    jsr ppu_addr
    lda #$FF
    ldx #8
@attr:
    sta PPUDATA
    dex
    bne @attr
    ; El scroll cambia a mitad de la línea 31 y sus últimos píxeles salen de la
    ; otra nametable: allí también va la línea, con su paleta.
    lda #$24
    ldx #$60
    jsr ppu_addr
    lda #HUD_LINE
    ldx #32
@line2:
    sta PPUDATA
    dex
    bne @line2
    lda #$27
    ldx #$C0
    jsr ppu_addr
    lda #$FF
    ldx #8
@attr2:
    sta PPUDATA
    dex
    bne @attr2
    lda #$20
    ldx #$22
    jsr ppu_addr
    ldx #0
@name:
    lda str_aria,x
    jsr hud_char
    sta PPUDATA
    inx
    cpx #4
    bne @name
    lda #$20
    ldx #$32
    jsr ppu_addr
    lda #HUD_HEAD
    sta PPUDATA
    lda #CHAR_X
    jsr hud_char
    sta PPUDATA
    lda #$20
    ldx #$36
    jsr ppu_addr
    lda #HUD_CRYSTAL
    sta PPUDATA
    lda #CHAR_X
    jsr hud_char
    sta PPUDATA
    lda #HUD_D_ALL
    sta hud_dirty
@values:
    jsr hud_update
    jsr nmi_vram          ; con la pantalla apagada se escribe al momento
    lda hud_dirty
    bne @values
    rts

; Actualiza un elemento por cuadro, y nunca en un cuadro que ya sube una columna.
hud_update:
    lda col_pending
    bne @done
    lda hud_dirty
    ldx hint_t            ; el aviso del traje ocupa la segunda línea
    beq @pick
    and #~(HUD_D_STATUS|HUD_D_VOICE)
@pick:
    lsr a
    bcs @hp
    lsr a
    bcs @lives
    lsr a
    bcs @crystals
    lsr a
    bcs @to_status
    lsr a
    bcs @to_voice
    lsr a
    bcs @to_hint
@done:
    rts
@to_status:
    jmp hud_status
@to_voice:
    jmp hud_voice
@to_hint:
    jmp hud_hint
@hp:
    lda hud_dirty
    and #~HUD_D_HP
    sta hud_dirty
    lda #$20
    ldx #$27
    ldy #10
    jsr vram_open
    lda max_hp            ; 8 o 10 celdas de 2 puntos
    lsr a
    tay
    lda hp
    sta tmp
    ldx #10
@cell:
    dey
    bmi @none
    lda tmp
    beq @empty
    cmp #2
    bcc @half
    sbc #2
    sta tmp
    lda #HUD_HP_FULL
    bne @put
@half:
    lda #0
    sta tmp
    lda #HUD_HP_HALF
    bne @put
@none:
    lda #HUD_BLACK
    bne @put
@empty:
    lda #HUD_HP_EMPTY
@put:
    jsr vram_put
    dex
    bne @cell
    rts
@lives:
    lda hud_dirty
    and #~HUD_D_LIVES
    sta hud_dirty
    lda #$20
    ldx #$34
    ldy #1
    jsr vram_open
    lda lives
    clc
    adc #CHAR_0+HUD_FONT_OFS
    jmp vram_put
@crystals:
    lda hud_dirty
    and #~HUD_D_CRYSTALS
    sta hud_dirty
    lda #$20
    ldx #$38
    ldy #2
    jsr vram_open
    lda crystals
    jsr two_digits
    pha
    txa
    clc
    adc #CHAR_0+HUD_FONT_OFS
    jsr vram_put
    pla
    clc
    adc #CHAR_0+HUD_FONT_OFS
    jmp vram_put

; Fila 2, columnas 19 a 27: un icono y 8 celdas, del jefe o del Surge
hud_status:
    lda hud_dirty
    and #~HUD_D_STATUS
    sta hud_dirty
    lda #$20
    ldx #$53
    ldy #9
    jsr vram_open
    lda boss_state
    beq @no_boss
    cmp #B_DEAD
    bne @boss
@no_boss:
    lda surge_timer
    ora surge_timer+1
    bne @surge
    ldx #9
    jmp blanks
@boss:
    lda #HUD_BOSS
    jsr vram_put
    lda boss_hp
    sta tmp
    ldx #8
@cell:
    ldy #0                ; medias celdas que llena
@half:
    lda tmp
    beq @filled
    sec
    sbc boss_half
    bcs @left
    lda #0
@left:
    sta tmp
    iny
    cpy #2
    bne @half
@filled:
    lda boss_cells,y
    jsr vram_put
    dex
    bne @cell
    rts
@surge:
    lda #HUD_BLACK
    jsr vram_put
    lda surge_timer       ; celdas = (tiempo + 63) / 64
    clc
    adc #63
    sta tmp
    lda surge_timer+1
    adc #0
    sta tmp+1
    lda tmp
    asl a
    rol tmp+1
    asl a
    rol tmp+1             ; tmp+1 = tiempo / 64
    ldx #8
@c:
    lda tmp+1
    beq @c_empty
    dec tmp+1
    lda #HUD_SURGE
    bne @c_put
@c_empty:
    lda #HUD_HP_EMPTY
@c_put:
    jsr vram_put
    dex
    bne @c
    rts
boss_cells: .byte HUD_HP_EMPTY, HUD_BOSS_HALF, HUD_BOSS_FULL

; Fila 2, columnas 2 a 17: el nombre de la voz y su barra. Con una sola voz no hacen falta.
hud_voice:
    lda hud_dirty
    and #~HUD_D_VOICE
    sta hud_dirty
    lda #$20
    ldx #$42
    ldy #16
    jsr vram_open
    ldx #16
    lda suit
    beq @voice
    clc
    adc #6                ; los trajes van detrás de los guiones
    bne @index
@voice:
    lda voice_count
    cmp #2
    bcc blanks
    lda voice
@index:
    asl a
    asl a
    asl a
    tax
    ldy #8
@name:
    lda voice_names,x
    jsr hud_char
    jsr vram_put
    inx
    dey
    bne @name
    ldx #0
@cell:
    jsr energy_cell
    jsr vram_put
    inx
    cpx #8
    bne @cell
    rts

; X = celda, 0 a 7 (se conserva) -> A = su dibujo según la barra de voz. Cambia tmp.
energy_cell:
    txa
    asl a
    sta tmp
    lda energy
    sec
    sbc tmp
    beq @empty
    bcc @empty
    cmp #2
    bcs @full
    lda #HUD_VOICE_HALF
    rts
@full:
    lda #HUD_VOICE_FULL
    rts
@empty:
    lda #HUD_VOICE_EMPTY
    rts

; X = número de tiles negros
blanks:
    lda #HUD_BLACK
    jsr vram_put
    dex
    bne blanks
    rts

; A = 0..255 -> X = decenas (tope 9), A = unidades
two_digits:
    ldx #0
@ten:
    cmp #10
    bcc @done
    sbc #10
    inx
    cpx #10
    bcc @ten
    ldx #9
    lda #9
@done:
    rts
