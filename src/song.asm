; La melodía que guarda la partida: REMEMBER THIS SONG, su dibujo en GAME OVER y CONTINUE (SING IT BACK).
; Son diez notas de 3 bits: 20 bits de partida (reach, dificultad y botes, fragmentos y trajes) y 10 de comprobación.
NOTE_TIME = 22
NOTES     = 10
SONG_POLY = $733                    ; grado 10: ni cambiar una nota ni trocar dos da otra partida (tests/story.py)
CHECK_POLY = SONG_POLY & $3FF       ; el polinomio de la comprobación, sin su bit 10
SAVE_MAX  = LEVEL_COUNT             ; el mayor reach que puede llevar una contraseña

song_text:
    .ctext $20A7, "REMEMBER THIS SONG"
    .ctext $234B, "PRESS START"
    .byte 0
over_text:
    .ctext $20AC, "GAME OVER"
    .byte $23, $28
    .text "START CONTINUE", $FF
    .byte $23, $68
    .text "SELECT STAGES", $FF
    .byte 0
sing_text:
    .ctext $20AA, "SING IT BACK"
    .ctext $22E4, "UP DOWN: CHANGE THE NOTE"
    .ctext $232B, "START: SING"
    .ctext $236A, "SELECT: TITLE"
    .byte 0
dif_names:
    .text "NORMALEASY  HARD  "
; dos pentagramas de cinco notas: con diez en uno, diez sprites caerían en la misma línea
note_x:    .byte 40, 80, 120, 160, 200, 40, 80, 120, 160, 200
note_base: .byte 84, 84, 84, 84, 84, 148, 148, 148, 148, 148
digit_hi:  .byte $21, $21, $21, $21, $21, $22, $22, $22, $22, $22
digit_lo:  .byte $A5, $AA, $AF, $B4, $B9, $A5, $AA, $AF, $B4, $B9
dies_irae: .byte 3, 2, 3, 1, 2, 0, 1, 1, 3, 3

; El nivel se ha acabado. La primera vez sube reach; después, su melodía y, con Start, el tablero.
next_world:
    lda world
    cmp reach
    bne @song
    inc reach
    inc unveil
@song:
    lda #0
    sta checkpoint
    jsr clear_spawns
    jsr stop_music
song_enter:
    lda #<song_text
    ldx #>song_text
    jsr song_saved
    lda #ST_SONG
    sta state
    lda #30
    sta sg_wait
    jmp show_faded

; A, X = textos. Deja puesta, con la pantalla apagada, la melodía de la partida en curso.
song_saved:
    pha
    txa
    pha
    jsr song_make
    pla
    tax
    pla
    jsr song_screen
    lda #$22              ; LEVEL 04 - EASY: el nivel más alto al que se ha llegado; del 11 al 14, STAGE 1 a 4
    ldx #$E8
    ldy #17
    jsr vram_open
    ldx reach
    cpx open_levels
    bcc @reached
    ldx open_levels
    dex
@reached:
    stx sg_i
    ldy #0
    cpx #10
    bcc @word
    ldy #6
@word:
    ldx #6
@letter:
    lda level_word,y
    jsr vram_put
    iny
    dex
    bne @letter
    lda sg_i
    cmp #10
    bcc @level
    sbc #9
    bne @number
@level:
    adc #1
@number:
    jsr put_two
    lda #0
    jsr vram_put
    lda #CHAR_DASH
    jsr vram_put
    lda #0
    jsr vram_put
    lda dif
    asl a
    adc dif
    asl a
    tax
    ldy #6
@name:
    lda dif_names,x
    jsr vram_put
    inx
    dey
    bne @name
    jmp nmi_vram          ; con la pantalla apagada se escribe al momento
level_word:
    .text "LEVEL STAGE "

; A, X = textos. El pentagrama con las notas de song.
song_screen:
    pha
    txa
    pha
    lda #SC_song
    jsr scene_load
    pla
    sta ptr+1
    pla
    sta ptr
    jsr draw_strings
    lda #$FF
    sta sg_pos
    lda #0
    sta sg_wait
    ldx #NOTES-1
@digit:
    jsr song_digit
    stx sg_i
    jsr nmi_vram          ; de uno en uno: los diez no caben en la cola
    ldx sg_i
    dex
    bpl @digit
    jmp scene_draw

; Escribe el número de la nota X. Conserva X.
song_digit:
    stx tmp
    lda digit_hi,x
    pha
    lda digit_lo,x
    tax
    pla
    ldy #1
    jsr vram_open
    ldx tmp
    lda song,x
    clc
    adc #CHAR_0+1
    jmp vram_put

song_update:
    jsr song_frame
    lda pressed
    bmi song_again        ; A: otra vez
    and #BTN_START
    beq song_done
    jsr fade_out
    lda #SCR_BOARD
    ldx finale
    beq @go
    lda #0
    sta finale
    lda #SCR_TITLE
@go:
    jmp open_screen
song_again:
    lda #$FF
    sta sg_pos
    lda #1
    sta sg_wait
song_done:
    rts

; Un cuadro: si está cantando (sg_wait > 0), pasa a la nota siguiente cuando toca.
song_frame:
    lda sg_wait
    beq @draw
    dec sg_wait
    bne @draw
    inc sg_pos
    ldx sg_pos
    cpx #NOTES
    bcs @draw
    lda #NOTE_TIME
    sta sg_wait
    jsr song_note
@draw:
    jmp scene_frame

; Suena la nota X
song_note:
    lda song,x
    clc
    adc #SFX_NOTE1
    jmp play_sfx

; Las notas en el pentagrama: la que suena, en rojo; en CONTINUE, grises las que faltan
tick_song:
    ldx #NOTES-1
@note:
    stx sg_i
    ldy #0
    lda state
    cmp #ST_SING
    bne @sounding
    cpx sg_sel
    bcc @sounding
    beq @sounding
    ldy #3
@sounding:
    lda note_base,x
    cpx sg_pos
    bne @height
    lda sg_wait
    beq @quiet
    ldy #2
    lda note_base,x
    sec
    sbc #2
    bne @height
@quiet:
    lda note_base,x
@height:
    sty spr_pal
    sta tmp
    lda song,x
    asl a
    asl a
    eor #$FF
    sec
    adc tmp
    ldy #song.MS_note
    cmp note_base,x       ; el do va con su línea, debajo del pentagrama
    bcc @paint
    iny
@paint:
    pha
    lda note_x,x
    tax
    pla
    stx tmp
    tax
    lda tmp
    jsr figure
    ldx sg_i
    dex
    bpl @note
    lda state
    cmp #ST_SING
    bne @done
    sta spr_pal
    ldx sg_sel
    lda note_base,x       ; debajo de su número
    clc
    adc #30
    pha
    lda note_x,x
    tay
    pla
    tax
    tya
    ldy #song.MS_arrow
    jmp figure
@done:
    rts

; --- CONTINUE
sing_enter:
    jsr new_game
    ldx #NOTES-1
    lda #0
    sta sg_sel
@clear:
    sta song,x
    dex
    bpl @clear
    jsr stop_music
    lda #ST_SING
    sta state
    lda #<sing_text
    ldx #>sing_text
    jsr song_screen
    jmp show_faded

sing_update:
    jsr song_frame
    lda sg_wait
    bne @done             ; mientras canta no se toca
    lda sg_pos
    cmp #NOTES
    beq sing_judge
    lda pressed
    and #BTN_START
    beq @back
    jmp song_again
@back:
    lda pressed
    and #BTN_SELECT|BTN_B
    beq @move
    jsr fade_out
    jmp title_enter
@move:
    ldx sg_sel
    lda pressed
    bmi @right            ; A pasa a la nota siguiente
    lsr a
    bcs @right
    lsr a
    bcs @left
    lsr a
    bcs @down
    lsr a
    bcc @done
    lda #1
    bne @change
@down:
    lda #7
@change:
    clc
    adc song,x
    and #7
    sta song,x
    jsr song_digit
    jmp song_note
@left:
    dex
    bpl @select
@done:
    rts
@right:
    inx
    cpx #NOTES
    bcs @done
@select:
    stx sg_sel
    lda #SFX_CURSOR
    jmp play_sfx

; Ya la ha cantado: si no vale, se queda en pantalla para corregirla
sing_judge:
    lda #$FF
    sta sg_pos
    ldx #NOTES-1
@secret:
    lda song,x
    cmp dies_irae,x
    bne @read
    dex
    bpl @secret
    inc all_voices        ; el Dies irae: la partida entera con las seis voces y los cuatro trajes
    lda #$0F
    sta suits
    jsr sing_good
    jmp mode_enter
@read:
    jsr song_read
    bcs @good
    lda #SFX_WRONG
    jmp play_sfx
@good:
    jsr sing_good
    lda #SCR_BOARD
    jmp open_screen
sing_good:
    lda #SFX_START
    jsr play_sfx
    jmp fade_out

; A = número: sus dos cifras, a la cola de vídeo
put_two:
    jsr two_digits
    pha
    txa
    clc
    adc #CHAR_0
    jsr vram_put
    pla
    clc
    adc #CHAR_0
    jmp vram_put

; --- la cuenta
; La partida son 20 bits en tmp (bajo) a tmp+2: reach (4), dif*10 + botes (5), fragmentos (8) y trajes sin BREEZE (3).
; Las notas son esos 20 bits y su resto de 10, con el resto mezclado por encima de la partida (todo lineal: ver tests/story.py)
; y una máscara, de la más alta a la más baja. song = la melodía de reach, dif, tanks, pages y suits
song_make:
    lda dif
    asl a
    asl a
    adc dif
    asl a                 ; dif*10
    adc tanks
    sta tmp+3
    lda reach             ; tmp+2: reach; luego dif*10 + botes...
    sta tmp+2
    lda pages
    sta tmp+1
    lda suits
    lsr a
    and #7
    sta tmp
    ; montaje: reach<<16 | (dif*10+botes)<<11 | fragmentos<<3 | trajes
    lda tmp+1             ; fragmentos<<3
    lsr a
    lsr a
    lsr a
    lsr a
    lsr a
    sta tmp+4             ; sus 3 bits altos
    lda tmp+1
    asl a
    asl a
    asl a
    ora tmp
    sta tmp
    lda tmp+3             ; (dif*10+botes)<<3, con los fragmentos debajo
    asl a
    asl a
    asl a
    ora tmp+4
    sta tmp+1
    lda tmp+2             ; reach<<0 sobre el byte alto: bits 16 a 19
    sta tmp+2
    jsr song_rest         ; tmp+4, tmp+5 = resto
    jsr song_spread       ; la partida, mezclada con el resto
    ; los 30 bits: partida<<10 | resto, en tmp a tmp+3
    lda tmp+2
    sta tmp+3
    lda tmp+1
    sta tmp+2
    lda tmp
    sta tmp+1
    lda #0
    sta tmp
    asl tmp+1             ; <<8 ya está; faltan 2
    rol tmp+2
    rol tmp+3
    asl tmp+1
    rol tmp+2
    rol tmp+3
    lda tmp+4
    sta tmp
    lda tmp+5
    ora tmp+1
    sta tmp+1
    jsr song_mask
    ldx #NOTES-1
@note:                    ; de la última, los 3 bits bajos, a la primera
    lda tmp
    and #7
    sta song,x
    ldy #3
@shift:
    lsr tmp+3
    ror tmp+2
    ror tmp+1
    ror tmp
    dey
    bne @shift
    dex
    bpl @note
    rts

; C = 1 si song vale, y entonces deja puestos reach, dif, tanks, pages y suits (y world = 0)
song_read:
    lda #0
    sta tmp
    sta tmp+1
    sta tmp+2
    sta tmp+3
    ldx #0
@note:
    ldy #3
@shift:
    asl tmp
    rol tmp+1
    rol tmp+2
    rol tmp+3
    dey
    bne @shift
    lda song,x
    ora tmp
    sta tmp
    inx
    cpx #NOTES
    bne @note
    jsr song_mask
    lda tmp               ; resto recibido: los 10 bits bajos
    sta tmp+6
    lda tmp+1
    and #3
    sta tmp+7
    ldy #2                ; la partida: los 20 de arriba
@down:
    lsr tmp+3
    ror tmp+2
    ror tmp+1
    dey
    bne @down
    lda tmp+1
    sta tmp
    lda tmp+2
    sta tmp+1
    lda tmp+3
    and #$0F
    sta tmp+2
    lda tmp+6
    sta tmp+4
    lda tmp+7
    sta tmp+5
    jsr song_spread       ; deshace la mezcla
    jsr song_rest
    lda tmp+4
    cmp tmp+6
    bne @bad
    lda tmp+5
    cmp tmp+7
    bne @bad
    lda tmp+2             ; reach
    beq @bad
    cmp #SAVE_MAX+1
    bcs @bad
    sta tmp+6
    lda tmp+1             ; dif*10 + botes
    lsr a
    lsr a
    lsr a
    cmp #30
    bcs @bad
    ldy #0
@dif:
    cmp #10
    bcc @tanks
    sbc #10
    iny
    bne @dif
@tanks:
    sta tmp+7             ; botes
    sty tmp+5             ; dificultad
    lda tmp+1
    and #7
    sta tmp+4
    lda tmp
    lsr a
    lsr a
    lsr a
    sta tmp+3
    lda tmp+4
    asl a
    asl a
    asl a
    asl a
    asl a
    ora tmp+3
    sta tmp+3             ; fragmentos
    lda tmp+6             ; ninguno de un nivel al que no ha llegado
    cmp #8
    bcs @suits
    tax
    lda tmp+3
@pages:
    lsr a
    dex
    bne @pages
    tax
    bne @bad
@suits:
    lda tmp
    and #7
    tax                   ; LEAP pide haber llegado al nivel 3; TIDE, al 5; WING, al 7
    lda tmp+6
    cmp suit_reach,x
    bcc @bad
    txa
    asl a
    ora #1
    sta suits
    lda tmp+3
    sta pages
    lda tmp+5
    sta dif
    jsr song_tanks
    lda tmp+6
    sta reach
    lda #0
    sta world
    sec
    rts
@bad:
    clc
    rts
; el reach mínimo de cada juego de trajes (bit 0 LEAP, 1 TIDE, 2 WING)
suit_reach: .byte 0, 2, 4, 4, 6, 6, 6, 6

; Los botes de la contraseña: las de cuando cabían 9 siguen valiendo, recortadas.
song_tanks:
    lda tmp+7
    cmp #MAX_TANKS+1
    bcc @few
    lda #MAX_TANKS
@few:
    sta tanks
    rts

; tmp+4, tmp+5 = resto de dividir por el polinomio la partida (tmp a tmp+2, 20 bits) seguida de diez ceros. Conserva tmp a tmp+3 y tmp+6, tmp+7.
song_rest:
    lda tmp
    pha
    lda tmp+1
    pha
    lda tmp+2
    pha
    ldy #4                ; los 20 bits, al tope de los 24
@top:
    asl tmp
    rol tmp+1
    rol tmp+2
    dey
    bne @top
    sty tmp+4             ; Y = 0
    sty tmp+5
    ldx #20
@bit:
    asl tmp
    rol tmp+1
    rol tmp+2             ; C = el bit que entra
    lda tmp+5
    and #2                ; el bit 9 del resto
    beq @low
    lda #1
@low:
    bcc @in
    eor #1
@in:
    asl tmp+4
    rol tmp+5
    cmp #0
    beq @next
    lda tmp+4
    eor #<CHECK_POLY
    sta tmp+4
    lda tmp+5
    eor #>CHECK_POLY
    sta tmp+5
@next:
    lda tmp+5
    and #3
    sta tmp+5
    dex
    bne @bit
    pla
    sta tmp+2
    pla
    sta tmp+1
    pla
    sta tmp
    rts

; partida ^= resto | resto << 10 (en 20 bits). Es su propia inversa.
song_spread:
    lda tmp+4
    eor tmp
    sta tmp
    lda tmp+5
    eor tmp+1
    sta tmp+1
    lda tmp+4             ; resto << 10: sus bits 0 a 5 caen en tmp+1 (2 a 7), el resto en tmp+2
    asl a
    asl a
    eor tmp+1
    sta tmp+1
    lda tmp+5
    sta tmp+3
    lda tmp+4
    asl a
    rol tmp+3
    asl a
    rol tmp+3
    lda tmp+3
    eor tmp+2
    and #$0F
    sta tmp+2
    rts

; Para que la partida de todo a cero no suene a cero
song_mask:
    ldx #3
@byte:
    lda tmp,x
    eor mask,x
    sta tmp,x
    dex
    bpl @byte
    rts
mask: .byte $F0, $43, $2A, $15
