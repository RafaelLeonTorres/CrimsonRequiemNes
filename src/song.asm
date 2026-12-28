; La melodía que guarda la partida: REMEMBER THIS SONG, su dibujo en GAME OVER y CONTINUE (SING IT BACK).
; Son ocho notas de 3 bits: 14 de partida (nivel, dificultad y fragmentos) y 10 de comprobación.
NOTE_TIME = 22

song_text:
    .byte $20, $A7
    .text "REMEMBER THIS SONG", $FF
    .byte $23, $2B
    .text "PRESS START", $FF
    .byte 0
over_text:
    .byte $20, $AC
    .text "GAME OVER", $FF
    .byte $23, $08
    .text "START CONTINUE", $FF
    .byte $23, $48
    .text "SELECT TITLE", $FF
    .byte 0
sing_text:
    .byte $20, $AA
    .text "SING IT BACK", $FF
    .byte $22, $C4
    .text "UP DOWN: CHANGE THE NOTE", $FF
    .byte $23, $0B
    .text "START: SING", $FF
    .byte $23, $4A
    .text "SELECT: TITLE", $FF
    .byte 0
dif_names:
    .text "NORMALEASY  HARD  "
note_x:   .byte 40, 64, 88, 112, 136, 160, 184, 208
dies_irae: .byte 3, 2, 3, 1, 2, 0, 1, 1

; El nivel se ha acabado: world pasa al siguiente y se enseña su melodía.
next_world:
    inc world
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
    jsr stop_music
    lda world
    bne song_enter
    jmp intro_enter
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
    lda #$22              ; LEVEL 04 - EASY
    ldx #$C8
    ldy #17
    jsr vram_open
    ldx #0
@word:
    lda text_level1+2,x
    jsr vram_put
    inx
    cpx #6
    bne @word
    ldx world
    inx
    txa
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
    ldx #7
@digit:
    jsr song_digit
    dex
    bpl @digit
    jsr nmi_vram
    jmp scene_draw

; Escribe el número de la nota X. Conserva X.
song_digit:
    stx tmp
    txa
    asl a
    adc tmp
    adc #$45
    tax
    lda #$22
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
    jmp intro_enter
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
    cpx #8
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
    ldx #7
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
    lda #116
    cpx sg_pos
    bne @height
    lda sg_wait
    beq @quiet
    ldy #2
    lda #114
    bne @height
@quiet:
    lda #116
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
    cmp #116              ; el do va con su línea, debajo del pentagrama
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
    lda sg_pick
    bne @done
    sta spr_pal
    ldx sg_sel
    lda note_x,x
    ldx #154
    ldy #song.MS_arrow
    jmp figure
@done:
    rts

; --- CONTINUE
sing_enter:
    jsr new_game
    ldx #7
    lda #0
    sta sg_sel
    sta sg_pick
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
    lda sg_pick
    beq @notes
    jmp sing_pick
@notes:
    lda sg_pos
    cmp #8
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
    cpx #8
    bcs @done
@select:
    stx sg_sel
    lda #SFX_CURSOR
    jmp play_sfx

; Ya la ha cantado: si no vale, se queda en pantalla para corregirla
sing_judge:
    lda #$FF
    sta sg_pos
    ldx #7
@secret:
    lda song,x
    cmp dies_irae,x
    bne @read
    dex
    bpl @secret
    inc all_voices        ; el Dies irae: la partida entera con las seis voces
    jsr sing_good
    jmp mode_enter
@read:
    jsr song_read
    bcs @good
    lda #SFX_WRONG
    jmp play_sfx
@good:
    lda world
    cmp #LEVEL_COUNT
    bcs @finished
    jsr sing_good
    jmp intro_enter
@finished:                ; con el juego acabado se elige por dónde empezar
    lda #1
    sta sg_pick
    bne sing_level
sing_good:
    lda #SFX_START
    jsr play_sfx
    jmp fade_out

sing_pick:
    ldx sg_pick
    lda pressed
    and #BTN_START|BTN_A
    beq @move
    dex
    stx world
    jsr sing_good
    jmp intro_enter
@move:
    lda pressed
    and #BTN_UP|BTN_RIGHT
    beq @down
    inx
    cpx #LEVEL_COUNT+1
    bcc @set
@down:
    lda pressed
    and #BTN_DOWN|BTN_LEFT
    beq pick_done
    dex
    beq pick_done
@set:
    stx sg_pick
sing_level:                ; el nivel, en el sitio del texto que explica cómo cambiar las notas
    lda #$22
    ldx #$C4
    ldy #24
    jsr vram_open
    ldx #0
@word:
    lda pick_text,x
    jsr vram_put
    inx
    cpx #18
    bne @word
    lda sg_pick
    jsr put_two
    ldx #4
@blank:
    lda #0
    jsr vram_put
    dex
    bne @blank
    lda #SFX_CURSOR
    jmp play_sfx
pick_done:
    rts
pick_text:
    .text "   START AT LEVEL "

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
; song = la melodía de world, dif y pages
song_make:
    lda world
    asl a
    asl a
    ora dif
    sta tmp+2
    lda pages
    asl a
    rol tmp+2
    asl a
    rol tmp+2
    sta tmp+1
    lda #0
    sta tmp
    jsr song_rest
    lda tmp+1
    ora tmp+4
    sta tmp+1
    lda tmp+3
    sta tmp
    jsr song_mask
    ldx #0
@note:
    ldy #3
    lda #0
@bit:
    asl tmp
    rol tmp+1
    rol tmp+2
    rol a
    dey
    bne @bit
    sta song,x
    inx
    cpx #8
    bne @note
    rts

; C = 1 si song vale, y entonces deja puestos world, reach, dif y pages
song_read:
    ldx #0
@note:
    lda song,x
    asl a
    asl a
    asl a
    asl a
    asl a
    ldy #3
@bit:
    asl a
    rol tmp
    rol tmp+1
    rol tmp+2
    dey
    bne @bit
    inx
    cpx #8
    bne @note
    jsr song_mask
    jsr song_rest
    lda tmp+3
    ora tmp+4
    bne @bad
    lsr tmp+2
    ror tmp+1             ; tmp+1 = fragmentos; tmp+2 = nivel*4 + dificultad
    lsr tmp+2
    ror tmp+1
    lda tmp+2
    and #3
    cmp #3
    beq @bad
    tay
    lda tmp+2
    lsr a
    lsr a
    beq @bad
    cmp #LEVEL_COUNT      ; shortcut: con los diez niveles, solo hay que rechazar los mayores que 10
    bcc @level
    cmp #10
    bne @bad
@level:
    tax
    sta tmp+3
    cpx #8
    bcs @good
    lda tmp+1             ; no puede llevar el fragmento de un nivel al que no ha llegado
@shift:
    lsr a
    dex
    bne @shift
    tax
    bne @bad
@good:
    sty dif
    lda tmp+1
    sta pages
    lda tmp+3
    sta world
    sta reach
    sec
    rts
@bad:
    clc
    rts

; Para que dos partidas parecidas no den melodías parecidas
song_mask:
    lda tmp
    eor #$F0
    sta tmp
    lda tmp+1
    eor #$43
    sta tmp+1
    lda tmp+2
    eor #$2A
    sta tmp+2
    rts

; tmp+3, tmp+4 = resto de dividir los 24 bits de tmp entre el polinomio $4F9
song_rest:
    lda tmp
    sta tmp+5
    lda tmp+1
    sta tmp+6
    lda tmp+2
    sta tmp+7
    lda #0
    sta tmp+3
    sta tmp+4
    ldx #24
@bit:
    asl tmp+5
    rol tmp+6
    rol tmp+7
    rol tmp+3
    rol tmp+4
    lda tmp+4
    and #4
    beq @next
    eor tmp+4
    sta tmp+4
    lda tmp+3
    eor #$F9
    sta tmp+3
@next:
    dex
    bne @bit
    rts
