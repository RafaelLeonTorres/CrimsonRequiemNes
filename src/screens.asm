; Pantallas sin scroll: título, dificultad, tarjeta de nivel, fin y victoria.

intro_text:
    .byte $21, $4C
    .text "LEVEL 01", $FF
    .byte $21, $A6
    .text "THE AUTOMATON FOREST", $FF
    .byte 0
intro_text2:
    .byte $21, $4C
    .text "LEVEL 02", $FF
    .byte $21, $A7
    .text "THE IRON CATHEDRAL", $FF
    .byte 0
gameover_text:
    .byte $21, $8C
    .text "GAME OVER", $FF
    .byte $22, $48
    .text "START  CONTINUE", $FF
    .byte $22, $88
    .text "SELECT TITLE", $FF
    .byte 0
voice_text:
    .byte $21, $04
    .text "THE VOICE OF FIRE IS FREE", $FF
    .byte $22, $47
    .text "TAP: A SHORT FLAME", $FF
    .byte $22, $86
    .text "HOLD: A BURNING DASH", $FF
    .byte $22, $C6
    .text "ICE CANNOT HOLD YOU", $FF
    .byte $23, $26
    .text "START CHANGES VOICE", $FF
    .byte 0
clear_text:
    .byte $20, $AA
    .text "LEVEL CLEAR", $FF
    .byte $21, $07
    .text "THE IRON CATHEDRAL", $FF
    .byte $21, $4D
    .text "AWAITS", $FF
    .byte $22, $4A
    .text "CRYSTALS", $FF
    .byte $23, $2B
    .text "PRESS START", $FF
    .byte 0

; Prepara una pantalla fija: apagada, banco de título, sin scroll.
screen_begin:
    jsr screen_off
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
    jmp mode_enter
@done:
    rts
str_press:
    .text "PRESS START"

; La dificultad: arriba y abajo mueven el cristal; Start o A eligen.
mode_text:
    .byte $21, $0B
    .text "DIFFICULTY", $FF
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
    jsr hide_oam
    jsr oam_fixed
    lda #0
    sta spr_x+1
    sta spr_y+1
    sta spr_flip
    lda #$FF
    sta spr_pal
    lda #88
    sta spr_x
    lda state_timer
    asl a
    asl a
    asl a
    asl a
    clc
    adc #92
    sta spr_y
    lda #<ms_crystal0
    sta ptr
    lda #>ms_crystal0
    sta ptr+1
    jsr draw_metasprite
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

intro_enter:
    jsr screen_begin
    ldx #<intro_text
    ldy #>intro_text
    lda world
    beq @draw
    ldx #<intro_text2     ; el nombre del mundo actual
    ldy #>intro_text2
@draw:
    stx ptr
    sty ptr+1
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
    ldx #<clear_text      ; el primer mundo anuncia la catedral; el segundo, el final
    ldy #>clear_text
    lda world
    beq @draw
    ldx #<voice_text
    ldy #>voice_text
@draw:
    stx ptr
    sty ptr+1
    jsr draw_strings
    lda world
    bne @portrait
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
@portrait:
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

; Fin de juego y victoria: Start continúa o pasa de mundo; Select vuelve al título.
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
    lda #START_LIVES      ; continuar: solo se pierden vidas y cristales del intento
    sta lives
    lda #0
    sta crystals
    jsr fade_out
    jmp intro_enter
@victory:
    inc world             ; el siguiente mundo empieza desde su principio
    lda world
    cmp reach
    bcc @known
    sta reach
@known:
    cmp #LEVEL_COUNT      ; shortcut: aún no hay más mundos; el juego vuelve al primero con lo ganado
    bcc @next
    lda #0
    sta world
@next:
    lda #0
    sta checkpoint
    jsr clear_spawns
    jsr fade_out
    jmp intro_enter
@title:
    jsr fade_out
    jmp title_enter
@select:
    lda state
    cmp #ST_GAMEOVER      ; Select solo tiene efecto en GAME OVER
    bne @done
    lda pressed
    and #BTN_SELECT
    bne @title
@done:
    rts
