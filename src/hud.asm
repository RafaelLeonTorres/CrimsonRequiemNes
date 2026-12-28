; HUD en las filas 0-3 (fijas: una interrupción cambia el scroll al terminar la 3):
; fila 1: vida, vidas y cristales; fila 2: pausa, barra del jefe o Surge; fila 3: línea.

str_aria:     .text "ARIA"
str_pause:    .text "PAUSE"
str_sentinel: .text "SENTINEL "
str_surge:    .text "SURGE "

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
    ldx #$31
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
    lsr a
    bcs @hp
    lsr a
    bcs @lives
    lsr a
    bcs @crystals
    lsr a
    bcs @to_status
@done:
    rts
@to_status:
    jmp hud_status
@hp:
    lda hud_dirty
    and #~HUD_D_HP
    sta hud_dirty
    lda #$20
    ldx #$27
    ldy #8
    jsr vram_open
    lda hp
    sta tmp
    ldx #8
@cell:
    lda tmp
    beq @empty
    cmp #2
    bcc @half
    sec
    sbc #2
    sta tmp
    lda #HUD_HP_FULL
    bne @put
@half:
    lda #0
    sta tmp
    lda #HUD_HP_HALF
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
    ldx #$33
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

; 25 tiles en la fila 2, columna 2
hud_status:
    lda hud_dirty
    and #~HUD_D_STATUS
    sta hud_dirty
    lda #$20
    ldx #$42
    ldy #25
    jsr vram_open
    lda state
    cmp #ST_PAUSE
    beq @pause
    lda boss_state
    beq @no_boss
    cmp #B_DEAD
    bne @boss
@no_boss:
    lda surge_timer
    ora surge_timer+1
    bne @surge
    ldx #25
    jmp blanks
@pause:
    ldx #8
    jsr blanks
    ldx #0
@p:
    lda str_pause,x
    jsr hud_char
    jsr vram_put
    inx
    cpx #5
    bne @p
    ldx #12
    jmp blanks
@boss:
    ldx #0
@s:
    lda str_sentinel,x
    jsr hud_char
    jsr vram_put
    inx
    cpx #9
    bne @s
    lda boss_hp
    sta tmp
    ldx #16               ; 3 puntos por celda
@b:
    lda tmp
    beq @b_empty
    cmp #3
    bcc @b_half
    sec
    sbc #3
    sta tmp
    lda #HUD_BOSS_FULL
    bne @b_put
@b_half:
    lda #0
    sta tmp
    lda #HUD_BOSS_HALF
    bne @b_put
@b_empty:
    lda #HUD_HP_EMPTY
@b_put:
    jsr vram_put
    dex
    bne @b
    rts                   ; 9 letras + 16 celdas = 25 justos
@surge:
    ldx #0
@u:
    lda str_surge,x
    jsr hud_char
    jsr vram_put
    inx
    cpx #6
    bne @u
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
    ldx #11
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
