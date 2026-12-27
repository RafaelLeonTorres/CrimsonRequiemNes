; Pantallas sin scroll (título, tarjeta de nivel, fin, victoria) y pausa.

state_update:
    lda state
    asl a
    tax
    lda state_table+1,x
    pha
    lda state_table,x
    pha
    rts
state_table:
    .word title_update-1, intro_update-1, play_update-1, pause_update-1, end_update-1, end_update-1

intro_text:
    .byte $21, $4C
    .text "LEVEL 01", $FF
    .byte $21, $A6
    .text "THE AUTOMATON FOREST", $FF
    .byte 0
gameover_text:
    .byte $21, $8C
    .text "GAME OVER", $FF
    .byte $22, $4B
    .text "PRESS START", $FF
    .byte 0
victory_text:
    .byte $20, $AC
    .text "VICTORY!", $FF
    .byte $21, $06
    .text "THE CRIMSON SENTINEL", $FF
    .byte $21, $4B
    .text "HAS FALLEN", $FF
    .byte $22, $4A
    .text "CRYSTALS", $FF
    .byte $22, $C7
    .text "THANKS FOR PLAYING", $FF
    .byte $23, $2B
    .text "PRESS START", $FF
    .byte 0

; Prepara una pantalla fija: apagada, banco de título, sin scroll.
screen_begin:
    jsr screen_off
    lda #0
    sta chr_bank
    sta scroll_x
    sta scroll_nt
    jsr clear_nametables
    jmp hide_oam

load_text_palette:
    jsr attr_text
    lda #<pal_text
    sta ptr
    lda #>pal_text
    sta ptr+1
    jmp load_palette

title_enter:
    jsr screen_begin
    lda #$20
    ldx #$00
    jsr ppu_addr
    lda #<title_nametable
    sta ptr
    lda #>title_nametable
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
    lda #<pal_title
    sta ptr
    lda #>pal_title
    sta ptr+1
    jsr load_palette
    lda #MUS_TITLE
    jsr play_music
    lda #ST_TITLE
    sta state
    lda #0
    sta state_timer
    jmp show_faded

title_update:
    inc state_timer
    lda state_timer
    and #$1F
    bne @input
    lda #$23              ; fila 24, columna 10
    ldx #$0A
    ldy #11
    jsr vram_open
    ldx #0
@letter:
    lda state_timer
    and #$20
    bne @blank
    lda str_press,x
    bne @put
@blank:
    lda #0
@put:
    jsr vram_put
    inx
    cpx #11
    bne @letter
@input:
    lda pressed
    and #BTN_START
    beq @done
    lda frame             ; el momento de la pulsación siembra el azar
    ora #1
    sta rng_seed
    lda #SFX_START
    jsr play_sfx
    jsr fade_out
    jsr new_game
    jmp intro_enter
@done:
    rts
str_press:
    .text "PRESS START"

intro_enter:
    jsr screen_begin
    lda #<intro_text
    sta ptr
    lda #>intro_text
    sta ptr+1
    jsr draw_strings
    lda #$22              ; "x n" vidas
    ldx #$30
    jsr ppu_addr
    lda #CHAR_X
    sta PPUDATA
    lda #0
    sta PPUDATA
    lda lives
    clc
    adc #CHAR_0
    sta PPUDATA
    jsr load_text_palette
    lda #104
    ldx #120
    jsr draw_aria_portrait
    jsr stop_music
    lda #ST_INTRO
    sta state
    lda #150
    sta state_timer
    jmp show_faded

; Aria de pie en una pantalla fija: A = x, X = y.
draw_aria_portrait:
    sta spr_x
    stx spr_y
    lda #0
    sta spr_x+1
    sta spr_y+1
    sta spr_flip
    lda #$FF
    sta spr_pal
    jsr oam_fixed
    lda #<ms_aria_idle0
    sta ptr
    lda #>ms_aria_idle0
    sta ptr+1
    jmp draw_metasprite

intro_update:
    lda pressed
    and #BTN_START
    bne @go
    dec state_timer
    beq @go
    rts
@go:
    jsr fade_out
    jmp level_enter

gameover_enter:
    jsr fade_out
    jsr screen_begin
    lda #<gameover_text
    sta ptr
    lda #>gameover_text
    sta ptr+1
    jsr draw_strings
    jsr load_text_palette
    lda #MUS_GAMEOVER
    jsr play_music
    lda #ST_GAMEOVER
    sta state
    lda #90
    sta state_timer
    jmp show_faded

victory_enter:
    jsr screen_begin
    lda #<victory_text
    sta ptr
    lda #>victory_text
    sta ptr+1
    jsr draw_strings
    lda #$22              ; cristales recogidos en toda la partida
    ldx #$53
    jsr ppu_addr
    lda total_crystals
    jsr two_digits
    pha
    txa
    clc
    adc #CHAR_0
    sta PPUDATA
    pla
    clc
    adc #CHAR_0
    sta PPUDATA
    jsr load_text_palette
    lda #120
    ldx #104
    jsr draw_aria_portrait
    lda #MUS_VICTORY
    jsr play_music
    lda #ST_VICTORY
    sta state
    lda #180
    sta state_timer
    jmp show_faded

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

; Fin de juego y victoria: tras un momento, Start vuelve al título.
end_update:
    lda state_timer
    beq @wait
    dec state_timer
    rts
@wait:
    lda pressed
    and #BTN_START
    beq @done
    jsr fade_out
    jmp title_enter
@done:
    rts

pause_enter:
    lda #ST_PAUSE
    sta state
    jsr pause_music
    lda #SFX_PAUSE
    jsr play_sfx
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
    jmp hud_update

pause_update:
    jsr hud_update
    lda pressed
    and #BTN_START
    beq @done
    lda #ST_PLAY
    sta state
    jsr resume_music
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
@done:
    rts
