; Pantallas sin scroll: título, dificultad, tarjeta de nivel, fin y victoria.

gameover_text:
    .ctext $218C, "GAME OVER"
    .byte $22, $48
    .text "START  CONTINUE", $FF
    .byte $22, $88
    .text "SELECT STAGES", $FF
    .byte 0
made_text:                ; el primer Centinela estaba vacío: se hizo para ella
    .ctext $22C6, "IT WAS MADE FOR YOU."
    .byte 0
cells_text:
    .ctext $22C6, "TWO MORE LIFE CELLS"
    .byte 0
charge_text:
    .ctext $22C9, "FASTER CHARGE"
    .byte 0
own_text:
    .ctext $22C8, "ARIA'S OWN VOICE"
    .byte 0
open_text:
    .ctext $22C7, "THE ORGAN IS OPEN"
    .byte 0
clear_text:
    .ctext $20AA, "LEVEL CLEAR"
    .ctext $224A, "CRYSTALS"
    .ctext $232B, "PRESS START"
    .byte 0

; Prepara una pantalla fija: apagada, banco de título, sin scroll.
screen_begin:
    jsr screen_off
    lda #BANK_PLAY        ; las escenas ponen otro
    jsr bank_a
    lda #CHR_TITLE
    jsr chr_background
    lda #0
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
    lda #BANK_TEXT
    jsr bank_a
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
    lda #BANK_PLAY
    jsr bank_a
    lda #<pal_title
    sta ptr
    lda #>pal_title
    sta ptr+1
    jsr load_palette
    lda mus_now           ; puede venir sonando desde la última escena de la intro
    cmp #MUS_TITLE
    beq @playing
    lda #MUS_TITLE
    jsr play_music
@playing:
    lda #ST_TITLE
    sta state
    lda #0
    sta title_idle
    sta title_pick
    jsr title_cursor
    jmp show_faded

title_idle = level_vars   ; cuadros/4 sin tocar nada
title_pick = level_vars+1 ; 0 NEW GAME, 1 CONTINUE
title_update:
    lda pressed
    bne @input
    lda frame
    and #3
    bne @done
    inc title_idle
    lda title_idle
    cmp #225              ; 15 segundos: se repite la historia
    bne @done
    jsr fade_out
    jmp intro_story
@input:
    ldx #0
    stx title_idle
    and #BTN_START|BTN_A
    bne @choose
    lda pressed
    and #BTN_UP|BTN_DOWN|BTN_SELECT
    beq @done
    lda title_pick
    eor #1
    sta title_pick
    lda #SFX_CURSOR
    jsr play_sfx
    jmp title_cursor
@done:
    rts
@choose:
    lda frame             ; el momento de la pulsación siembra el azar
    ora #1
    sta rng_seed
    lda #SFX_START
    jsr play_sfx
    jsr fade_out
    lda title_pick
    bne @continue
    jsr new_game
    jmp mode_enter
@continue:
    jmp sing_enter

title_cursor:             ; el cristal, junto a la opción señalada
    lda title_pick
    asl a
    asl a
    asl a
    asl a
    adc #TITLE_MENU*8-4
    ldx #TITLE_CURSOR
; Un cristal en x = X, y = A, y ningún otro sprite
cursor_at:
    sta spr_y
    stx spr_x
    jsr hide_oam
    jsr oam_fixed
    lda #0
    sta spr_x+1
    sta spr_y+1
    sta spr_flip
    lda #$FF
    sta spr_pal
    lda #<ms_crystal0
    sta ptr
    lda #>ms_crystal0
    sta ptr+1
    jmp draw_metasprite

; La dificultad: arriba y abajo mueven el cristal; Start o A eligen.
mode_text:
    .ctext $210B, "DIFFICULTY"
    .byte $21, $8D
    .text "EASY", $FF
    .byte $21, $CD
    .text "NORMAL", $FF
    .byte $22, $0D
    .text "HARD", $FF
    .byte 0
mode_order: .byte 1, 0, 2         ; de arriba abajo, el valor de dif
mode_hints:
    .text "HALF DAMAGE. PITS DO NOT KILL"
    .text "       THE WAY IT WAS        "
    .text "  MORE FOES THAT HIT HARDER  "
HINT_LEN = 29

mode_enter:
    jsr screen_begin
    lda #<mode_text
    sta ptr
    lda #>mode_text
    sta ptr+1
    jsr draw_strings
    jsr load_text_palette
    lda #ST_MODE
    sta state
    lda #1
    sta state_timer       ; opción señalada
    jsr mode_show
    jsr nmi_vram          ; con la pantalla apagada se escribe al momento
    jmp show_faded

; El cristal junto a la opción y, abajo, qué significa
mode_show:
    lda state_timer
    asl a
    asl a
    asl a
    asl a
    adc #92
    ldx #88
    jsr cursor_at
    lda #$22
    ldx #$A2
    ldy #HINT_LEN
    jsr vram_open
    ldx state_timer
    lda mode_rows,x
    tax
    ldy #HINT_LEN
@letter:
    lda mode_hints,x
    jsr vram_put
    inx
    dey
    bne @letter
    rts
mode_rows: .byte 0, HINT_LEN, HINT_LEN*2

mode_update:
    ldx state_timer
    lda pressed
    and #BTN_START|BTN_A
    bne @choose
    lda pressed
    lsr a
    lsr a
    lsr a                 ; C = abajo
    bcs @down
    lsr a                 ; C = arriba
    bcc @done
    dex
    bpl @move
@done:
    rts
@down:
    inx
    cpx #3
    bcs @done
@move:
    stx state_timer
    lda #SFX_CURSOR
    jsr play_sfx
    jmp mode_show
@choose:
    lda mode_order,x
    sta dif
    lda #SFX_START
    jsr play_sfx
    jsr fade_out
    lda #SCR_BOARD
    jmp open_screen

intro_enter:
    lda #0
    sta boss_part         ; se entra en un nivel (o se sigue tras GAME OVER): su jefe, desde el principio
    jsr screen_begin
    lda world             ; la sala de pruebas no tiene rótulo: sale el del 1
    cmp #LEVEL_TEXTS
    bcc @known
    lda #0
@known:
    asl a
    tax
    lda level_text,x
    sta ptr
    lda level_text+1,x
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
    lda aria_page
    sta chr_r+2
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
    lda reach
    beq @plain
    lda #<over_text       ; con algún nivel vencido, con la melodía
    ldx #>over_text
    jsr song_saved
    jmp @music
@plain:
    jsr screen_begin
    lda #<gameover_text
    sta ptr
    lda #>gameover_text
    sta ptr+1
    jsr draw_strings
    jsr load_text_palette
@music:
    lda #MUS_GAMEOVER
    jsr play_music
    lda #ST_GAMEOVER
    sta state
    lda #90
    sta state_timer
    jmp show_faded

victory_enter:
    lda world             ; al repetir un nivel ya no hay voz que liberar
    cmp reach
    bne @clear
    cmp #0
    beq @clear
    cmp #6
    bcs @clear
    jmp voice_story
@clear:
    jsr screen_begin
    lda #<clear_text
    sta ptr
    lda #>clear_text
    sta ptr+1
    jsr draw_strings
    lda world             ; lo que se gana y no es una voz, la primera vez: en el 7 la vida, en el 8 la carga, en el 9 su propia voz y en el 10 el órgano
    cmp reach
    bne @count
    ldx #<made_text
    ldy #>made_text
    cmp #0
    beq @gift
    ldx #<cells_text
    ldy #>cells_text
    cmp #6
    beq @gift
    ldx #<charge_text
    ldy #>charge_text
    cmp #7
    beq @gift
    ldx #<own_text
    ldy #>own_text
    cmp #8
    beq @gift
    ldx #<open_text
    ldy #>open_text
    cmp #9                ; el 10 abre el mapa del nivel oculto
    bne @count
@gift:
    stx ptr
    sty ptr+1
    jsr draw_strings
@count:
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

; Fin de juego y victoria: Start continúa o sigue; en GAME OVER, Select va al tablero.
end_update:
    lda state_timer
    beq @wait
    dec state_timer
    rts
@wait:
    lda pressed
    and #BTN_START
    beq @select
    lda state
    cmp #ST_VICTORY
    beq @victory
    jsr continue_life
    jsr fade_out
    jmp intro_enter
@victory:
    jsr fade_out
    lda world             ; vencido el Maestro por primera vez: adónde ha ido, y después lo que sigue
    cmp #9
    bne @next
    cmp reach
    bne @next
    lda #MUS_INTRO
    jsr play_music
    lda #SC_bridge1
    ldx #SC_bridge1+1
    ldy #SCR_NEXT
    jmp story_play
@next:
    jmp next_world
@board:
    jsr continue_life
    jsr fade_out
    lda #SCR_BOARD
    jmp open_screen
@select:
    lda state
    cmp #ST_GAMEOVER      ; Select solo tiene efecto en GAME OVER
    bne @done
    lda pressed
    and #BTN_SELECT
    bne @board
@done:
    rts

continue_life:            ; solo se pierden vidas y cristales del intento
    lda #START_LIVES
    sta lives
    lda #0
    sta crystals
    rts
