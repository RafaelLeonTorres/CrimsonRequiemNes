; Los dos finales. Se entra con open_screen y SCR_ENDING, con la pantalla apagada, al caer el jefe de la última etapa.
; Las escenas las lleva el motor de scene.asm (banco de la historia); aquí, lo que se mueve en ellas y el teclado.
; Como los dos bancos son de $A000, el motor entra por tick_end1... (system.asm), que ponen este y devuelven el suyo.

; en story_vars, a cero al poner cada escena
ev_i     = story_vars+0      ; índice de bucle: draw_metasprite cambia X e Y
ev_q     = story_vars+1      ; sc_t / 4
ev_k     = story_vars+2      ; radio de una onda o de un vuelo
ev_x     = story_vars+3
ev_y     = story_vars+4
ev_tx    = story_vars+5      ; forma del hueco
ev_tpl   = story_vars+8      ; dibujos leídos de la pantalla: 48 como mucho

; el teclado
kx       = story_vars+40     ; 8.8, esquina izquierda de Aria
ky       = story_vars+42     ; 8.8
kvx      = story_vars+44
kvy      = story_vars+46
kflip    = story_vars+48
kground  = story_vars+49
klast    = story_vars+50     ; tecla que tiene debajo; $FF = en el aire
kstep    = story_vars+51     ; notas acertadas, de 0 a 8
krun     = story_vars+52     ; cuadros andando hacia el mismo lado
kwait    = story_vars+53     ; tras la octava, lo que falta para seguir
kflash   = story_vars+54     ; cuadros que la tecla pisada sigue encendida
kflash_k = story_vars+55
kanim    = story_vars+56
.assert kanim < $0800, "el teclado no cabe en las variables de la escena"

KEY_FLOOR = 160              ; y de Aria de pie sobre las teclas (sus pies, en la 192)
KEY_MAXX  = 232
ATTR_STAFF = $D0             ; atributos de $23xx: dos filas de 8, una columna de 32 px por nota
ATTR_KEYS  = $F0
ATTR_LIT   = $55

ending_enter:
    lda #1
    sta finale            ; la melodía de la partida volverá al título
    lda pages
    cmp #$FF
    beq @secret
    lda #MUS_ENDING
    jsr play_music
    lda #SC_end1
    ldx #SC_page1+1
    ldy #SCR_NEXT
    jmp ending_story
@secret:
    lda #MUS_REQUIEM
    jsr play_music
    lda #SC_page2
    ldx #SC_page7+1
    ldy #SCR_NEXT
    jmp ending_story

; Un cuadro de la escena sc_now
ending_tick:
    lda sc_t+1
    sta tmp
    lda sc_t
    lsr tmp
    ror a
    lsr tmp
    ror a
    sta ev_q
    lda sc_now
    sec
    sbc #SC_end1
    asl a
    tax
    lda end_ticks+1,x
    pha
    lda end_ticks,x
    pha
    rts
end_ticks:
    .word e_end1-1, e_end2-1, e_end3-1, e_end4-1, e_end5-1, e_page1-1
    .word e_page2-1, e_page3-1, e_page4-1, e_page5-1, e_page6-1, e_page7-1

; --- lo que comparten

; Y = figura, A = x, X = y. spr_flip = $40 la refleja.
efig:
    jsr efig_at
    lda sc_ms
    sta ptr2
    lda sc_ms+1
    sta ptr2+1
    tya
    asl a
    tay
    lda (ptr2),y
    sta ptr
    iny
    lda (ptr2),y
    sta ptr+1
efig_paint:
    jsr draw_metasprite
    lda #0
    sta spr_flip
    rts
efig_at:
    sta spr_x
    stx spr_y
    lda #0
    sta spr_y+1
    rts

; Y = pose de Aria (P_x), A = x, X = y
earia:
    jsr efig_at
    lda aria_page,y
    sta chr_r+2
    tya
    asl a
    tay
    lda aria_frames,y
    sta ptr
    lda aria_frames+1,y
    sta ptr+1
    jmp efig_paint

; Aria quieta, respirando: A = x, X = y
earia_idle:
    pha
    lda sc_t
    and #32
    beq @pose
    lda #P_idle1-P_idle0
@pose:
    clc
    adc #P_idle0
    tay
    pla
    jmp earia

; A = color, X = sitio en la paleta. Como scene_color.
ecolor:
    sta pal_target,x
    pha
    lda sc_t
    ora sc_t+1
    beq @later
    pla
    sta pal_buf,x
    lda #1
    sta pal_dirty
    rts
@later:
    pla
    rts

; A = efecto, solo la primera vez que ev_q vale Y
ecue:
    cpy ev_q
    bne @no
    tax
    lda sc_t
    and #3
    bne @no
    txa
    jmp play_sfx
@no:
    rts

; A = |v| (0 a 63), X = signo ($80 = negativo). Devuelve A = (v * ev_k) / 16 con su signo.
escale:
    sta tmp
    stx tmp+3
    lda #0
    ldy #8
    ldx ev_k
    stx tmp+1
@bit:
    lsr tmp+1
    bcc @skip
    clc
    adc tmp
@skip:
    ror a
    ror tmp+2
    dey
    bne @bit
    ldy #4                ; A:tmp+2 = producto; entre 16
@shift:
    lsr a
    ror tmp+2
    dey
    bne @shift
    lda tmp+2
    bit tmp+3
    bpl @done
    eor #$FF
    clc
    adc #1
@done:
    rts

; A = desplazamiento con signo (|v| < 64), X = 0 para x, 1 para y
espoke_dx:
    cmp #0
    bpl @plus
    eor #$FF
    clc
    adc #1
    ldx #$80
    jmp escale
@plus:
    ldx #0
    jmp escale

; --- 1: el Motor calla. Los muertos andan 128 cuadros, se paran y se les apaga el ojo; los tubos se enfrían.
e_end1:
    lda ev_q
    cmp #20
    bne @cool2
    lda #$07
    ldx #2
    jsr ecolor
    lda #$17
    ldx #3
    jsr ecolor
@cool2:
    lda ev_q
    cmp #34
    bne @sfx
    lda #$0C
    ldx #1
    jsr ecolor
    lda #$00
    ldx #2
    jsr ecolor
    lda #$10
    ldx #3
    jsr ecolor
@sfx:
    lda #SFX_STEAM
    ldy #16
    jsr ecue
    lda #SFX_GEAR
    ldy #32
    jsr ecue
    lda #40
    ldx #128
    jsr earia_idle

    lda #1
    sta ev_i
@guard:
    lda ev_q              ; lo andado, 32 puntos
    cmp #32
    bcc @moving
    lda #32
@moving:
    sta tmp
    ldx ev_i
    lda e1_x,x
    sec
    sbc tmp
    sta ev_x
    ldy #end1.MS_guard0d
    lda ev_q
    cmp #44
    bcs @paint
    ldy #end1.MS_guard0
    lda ev_q
    cmp #32
    bcs @paint
    lsr a
    lsr a
    and #1
    beq @paint
    ldy #end1.MS_guard1
@paint:
    lda ev_q
    cmp #44
    bcc @eyed
    lda ev_i
    beq @eyed
    ldy #end1.MS_guard1d
@eyed:
    lda ev_x
    ldx #128
    jsr efig
    dec ev_i
    bpl @guard

    lda ev_q              ; el vapor: cada tubo deja de echarlo a su hora
    lsr a
    lsr a
    lsr a
    sta ev_k
    lda #3
    sta ev_i
@puff:
    ldx ev_i
    lda ev_k
    cmp e1_stop,x
    bcs @next
    lda sc_t
    lsr a
    clc
    adc e1_phase,x
    and #31
    lsr a
    sta tmp
    lda e1_puff_y,x
    sec
    sbc tmp
    tay
    lda e1_puff_x,x
    pha
    tya
    tax
    pla
    ldy #end1.MS_puff
    jsr efig
@next:
    dec ev_i
    bpl @puff
    rts
e1_x:      .byte 128, 200
e1_puff_x: .byte 8, 40, 200, 232
e1_puff_y: .byte 52, 38, 38, 52
e1_phase:  .byte 8, 0, 20, 12
e1_stop:   .byte 3, 4, 2, 5

; --- 2: las cantoras despiertan. Un orbe de su color baja a cada lecho y ella se pone en pie.
WAKE_FIRST = 100              ; cuadro en que llega el primero
WAKE_EVERY = 72
e_end2:
    lda sc_t
    ora sc_t+1
    bne @run
    jsr e2_templates
@run:
    lda #192              ; Aria mira hacia ellas
    ldx #128
    pha
    lda #$40
    sta spr_flip
    pla
    jsr earia_idle
    lda #4
    sta ev_i
@next:
    ldx ev_i
    lda sc_t              ; lo que lleva cayendo su orbe = sc_t - (llegada - 64)
    sec
    sbc e2_from_lo,x
    sta ev_y
    lda sc_t+1
    sbc e2_from_hi,x
    bcc @skip
    bne @skip
    lda ev_y
    cmp #64
    bcc @falls
    bne @skip
    jsr e2_wake
    jmp @skip
@falls:
    lsr a
    clc
    adc ev_y
    adc #24
    tax
    ldy ev_i
    lda e2_orb_x,y
    pha
    lda e2_orb,y
    tay
    pla
    jsr efig
@skip:
    dec ev_i
    bpl @next
    rts

; las dos plantillas de pie (color 1 y color 2), de la pantalla a la RAM; y se borran de la pantalla
e2_templates:
    ldx #0                ; 0-7: la de color 1, en la columna 6; 8-15: la de color 2, en la 8
    ldy #0
@row:
    lda #$20
    jsr e2_at
    lda PPUDATA
    lda PPUDATA
    sta ev_tpl,x
    lda PPUDATA
    sta ev_tpl+1,x
    lda PPUDATA
    sta ev_tpl+8,x
    lda PPUDATA
    sta ev_tpl+9,x
    jsr e2_at
    lda #0
    sta PPUDATA
    sta PPUDATA
    sta PPUDATA
    sta PPUDATA
    inx
    inx
    iny
    cpy #4
    bne @row
    rts
; la fila Y desde la columna 6
e2_at:
    tya
    asl a
    asl a
    asl a
    asl a
    asl a
    ora #6
    bit PPUSTATUS
    pha
    lda #$20
    sta PPUADDR
    pla
    sta PPUADDR
    rts
; A = alta, Y = fila de dibujos (0 a 7). Conserva X e Y.
ppu_at_rows:
    bit PPUSTATUS
    sta PPUADDR
    tya
    asl a
    asl a
    asl a
    asl a
    asl a
    sta PPUADDR
    rts

; la cantora ev_i se pone en pie: sus colores, su nota y los dibujos (filas 14 a 17)
e2_wake:
    ldx ev_i
    lda e2_slot,x
    tay
    lda e2_rgb,x
    pha
    tya
    tax
    pla
    jsr ecolor
    ldx ev_i
    lda e2_skin,x
    tax
    lda #$37
    jsr ecolor
    lda ev_i
    clc
    adc #SFX_NOTE1
    jsr play_sfx
    ldx ev_i
    lda e2_tpl,x
    sta ev_x              ; la plantilla: 0 u 8
    lda #0
    sta ev_k
@row:
    ldx ev_i
    ldy ev_k
    lda e2_row_lo,y
    clc
    adc e2_col,x
    sta tmp
    cpy #2
    bcs @wide
    inc tmp               ; arriba solo las dos del centro: a los lados están las velas
    ldx tmp
    lda e2_row_hi,y
    ldy #2
    jsr vram_open
    jsr e2_pair
    jmp @done
@wide:
    ldx tmp
    lda e2_row_hi,y
    ldy #4
    jsr vram_open
    lda #0
    jsr vram_put
    jsr e2_pair
    lda #0
    jsr vram_put
@done:
    inc ev_k
    lda ev_k
    cmp #4
    bne @row
    rts
e2_pair:
    lda ev_k
    asl a
    clc
    adc ev_x
    tax
    lda ev_tpl,x
    jsr vram_put
    lda ev_tpl+1,x
    jmp vram_put
e2_row_lo: .byte <$21C0, <$21E0, <$2200, <$2220
e2_row_hi: .byte >$21C0, >$21E0, >$2200, >$2220
e2_col:    .byte 4, 8, 12, 16, 20
e2_tpl:    .byte 0, 0, 0, 8, 8
e2_slot:   .byte 1, 5, 9, 2, 6
e2_skin:   .byte 3, 7, 11, 3, 7
e2_rgb:    .byte $27, $21, $2A, $38, $12
e2_orb:    .byte end2.MS_orb_a, end2.MS_orb_b, end2.MS_orb_c, end2.MS_orb_d, end2.MS_orb_e
e2_orb_x:  .byte 44, 76, 108, 140, 172
e2_from_lo: .byte <(WAKE_FIRST-64), <(WAKE_FIRST-64+WAKE_EVERY), <(WAKE_FIRST-64+2*WAKE_EVERY), <(WAKE_FIRST-64+3*WAKE_EVERY), <(WAKE_FIRST-64+4*WAKE_EVERY)
e2_from_hi: .byte >(WAKE_FIRST-64), >(WAKE_FIRST-64+WAKE_EVERY), >(WAKE_FIRST-64+2*WAKE_EVERY), >(WAKE_FIRST-64+3*WAKE_EVERY), >(WAKE_FIRST-64+4*WAKE_EVERY)

; --- 3: Aria, gris, sube ante el rosetón; canta y recupera su color, y salen de ella ondas de notas de los seis
RISE_AT = 40
SING_AT = RISE_AT+64
e_end3:
    lda sc_t
    ora sc_t+1
    bne @run
    lda #$00              ; vacía: vestido y pelo, grises
    ldx #18
    jsr ecolor
@run:
    lda sc_t+1
    bne @sings
    lda sc_t
    cmp #SING_AT
    bcs @sings
    sec
    sbc #RISE_AT
    bcs @rising
    lda #0
@rising:                  ; 0 a 63: de (200, 128) a (116, 66)
    sta ev_y
    lsr a
    sta tmp
    lsr a
    lsr a
    clc
    adc tmp
    adc ev_y
    lsr a                 ; (t + t/2 + t/8) / 2... x baja 84 puntos en 64 cuadros
    adc tmp
    sta tmp
    lda #200
    sec
    sbc tmp
    sta ev_x
    lda ev_y
    sec
    sbc #1
    bcs @up
    lda #0
@up:
    sta tmp
    lda #128
    sec
    sbc tmp
    tax
    lda #$40
    sta spr_flip
    ldy #P_jump
    lda ev_y
    bne @fly
    ldy #P_idle0
@fly:
    lda ev_x
    jmp earia
@sings:
    lda sc_t
    cmp #SING_AT
    bne @draw
    lda sc_t+1
    bne @draw
    lda #$16
    ldx #18
    jsr ecolor
    lda #SFX_POWER
    jsr play_sfx
@draw:
    lda #116
    ldx #66
    jsr earia_idle
    lda #9
    sta ev_i
@note:
    lda ev_i              ; dos ondas: las pares salen 32 cuadros después
    and #1
    beq @wave
    lda #32
@wave:
    sta tmp
    lda sc_t
    sec
    sbc #SING_AT
    sec
    sbc tmp
    and #63
    sta ev_k
    cmp #10               ; dentro de ella no se ve
    bcc @next
    ldx ev_i
    lda e3_dx,x
    jsr espoke_dx
    clc
    adc #124
    sta ev_x
    ldx ev_i
    lda e3_dy,x
    jsr espoke_dx
    clc
    adc #74
    sta ev_y
    lda ev_i
    cmp #6
    bcc @color
    sbc #6
@color:
    clc
    adc #end3.MS_n_a
    tay
    ldx ev_y
    lda ev_x
    jsr efig
@next:
    dec ev_i
    bpl @note
    rts
; diez direcciones de una elipse, en 1/16 de punto por cuadro
e3_dx: .byte 24, 19, 7, <-7, <-19, <-24, <-19, <-7, 7, 19
e3_dy: .byte 0, 10, 16, 16, 10, 0, <-10, <-16, <-16, <-10

; --- 4: los muertos se arrodillan y se tumban, uno cada 96 cuadros
e_end4:
    lda #3
    sta ev_i
@next:
    ldx ev_i
    lda e4_x,x
    sta ev_x
    lda e4_y,x
    sta ev_y
    lda ev_q
    cmp e4_lie,x
    bcs @lies
    adc #8                ; C=0: ocho cuartos antes, de rodillas
    cmp e4_lie,x
    bcs @kneels
    lda sc_t              ; en pie, se mecen
    clc
    adc e4_phase,x
    and #32
    beq @stand0
    ldy #end4.MS_stand1
    bne @paint
@stand0:
    ldy #end4.MS_stand0
    bne @paint
@kneels:
    ldy #end4.MS_kneel
    bne @paint
@lies:
    sbc e4_lie,x          ; C=1
    cmp #1
    bcs @after
    lda sc_t
    and #3
    bne @after
    lda #SFX_GEAR
    jsr play_sfx
    ldx ev_i
@after:
    lda ev_x
    sec
    sbc #8
    sta ev_x
    lda ev_y
    clc
    adc #16
    sta ev_y
    ldy #end4.MS_lie
    lda ev_q
    sec
    sbc e4_lie,x
    cmp #16
    bcc @paint
    ldy #end4.MS_lie_off
@paint:
    lda ev_x
    ldx ev_y
    jsr efig
    dec ev_i
    bpl @next
    rts
e4_x:     .byte 32, 196, 92, 148
e4_y:     .byte 112, 112, 144, 144
e4_lie:   .byte 36, 64, 92, 120
e4_phase: .byte 0, 24, 48, 12

; --- 5: THE END. Suben notas desde Aria
e_end5:
    lda #196
    ldx #144
    pha
    lda #$40
    sta spr_flip
    pla
    jsr earia_idle
    lda #2
    sta ev_i
@note:
    ldx ev_i
    lda sc_t
    lsr a
    clc
    adc e5_phase,x
    and #31
    sta tmp
    lda #140
    sec
    sbc tmp
    sta ev_y
    lda ev_i
    clc
    adc #end5.MS_note0
    tay
    ldx ev_i
    lda e5_x,x
    ldx ev_y
    jsr efig
    dec ev_i
    bpl @note
    rts
e5_x:     .byte 180, 220, 164
e5_phase: .byte 0, 22, 43

; --- la página: un hueco por cada fragmento que falta, y cuántos son
HOLE_W = 3
HOLE_H = 8
e_page1:
    lda sc_t
    ora sc_t+1
    bne @run
    jsr e6_page
@run:
    lda #12
    ldx #144
    jmp earia_idle

e6_page:                  ; con la pantalla apagada
    ldx #0                ; las dos formas de hueco, de la esquina de arriba a la RAM
    ldy #0                ; fila
@read:
    lda #$20
    jsr ppu_at_rows
    lda PPUDATA
    lda #HOLE_W*2
    sta tmp
@copy:
    lda PPUDATA
    sta ev_tpl,x
    inx
    dec tmp
    bne @copy
    lda #$20
    jsr ppu_at_rows
    lda #0
    sta PPUDATA
    sta PPUDATA
    sta PPUDATA
    sta PPUDATA
    sta PPUDATA
    sta PPUDATA
    iny
    cpy #HOLE_H
    bne @read
    lda pages
    sta ev_q
    lda #0
    sta ev_i              ; nota
    sta ev_k              ; cuántas faltan
@note:
    lsr ev_q
    bcs @have
    inc ev_k
    lda ev_i              ; columna 4 + 3 * nota, fila 6
    asl a
    adc ev_i
    adc #$C4
    sta ev_x
    lda ev_i              ; las impares, la segunda forma: la plantilla lleva las dos en cada fila
    and #1
    beq @first
    lda #HOLE_W
@first:
    sta ev_tx
    lda #1                ; las filas de arriba y de abajo no se tocan: son el borde del papel
    sta ev_y              ; fila del hueco
@row:
    lda ev_y
    lsr a
    lsr a
    lsr a
    sta tmp+1
    lda ev_y
    asl a
    asl a
    asl a
    asl a
    asl a
    clc
    adc ev_x
    sta tmp
    lda tmp+1
    adc #$20
    bit PPUSTATUS
    sta PPUADDR
    lda tmp
    sta PPUADDR
    lda ev_y              ; ev_y * 6 + forma
    asl a
    adc ev_y
    asl a
    adc ev_tx
    tax
    ldy #HOLE_W
@tile:
    lda ev_tpl,x
    sta PPUDATA
    inx
    dey
    bne @tile
    inc ev_y
    lda ev_y
    cmp #HOLE_H-1
    bne @row
@have:
    inc ev_i
    lda ev_i
    cmp #8
    bne @note

    lda ev_k              ; de 1 a 8 (con los ocho no se pasa por aquí)
    asl a
    tax
    lda e6_words-2,x
    sta ptr
    lda e6_words-1,x
    sta ptr+1
    jsr draw_strings
    lda #<e6_last
    sta ptr
    lda #>e6_last
    sta ptr+1
    jsr draw_strings
    lda #$22              ; la cifra: los que hay
    ldx #$33
    jsr ppu_addr
    lda #CHAR_0+8
    sec
    sbc ev_k
    sta PPUDATA
    rts
e6_words: .word e6_one, e6_two, e6_three, e6_four, e6_five, e6_six, e6_seven, e6_eight
; cada una, centrada en la fila 15
e6_one:   .byte $21, $EA
    .text "ALL BUT ONE.", $FF
    .byte 0
e6_two:   .byte $21, $E8
    .text "TWO ARE MISSING.", $FF
    .byte 0
e6_three: .byte $21, $E7
    .text "THREE ARE MISSING.", $FF
    .byte 0
e6_four:  .byte $21, $E7
    .text "FOUR ARE MISSING.", $FF
    .byte 0
e6_five:  .byte $21, $E7
    .text "FIVE ARE MISSING.", $FF
    .byte 0
e6_six:   .byte $21, $E8
    .text "SIX ARE MISSING.", $FF
    .byte 0
e6_seven: .byte $21, $E7
    .text "SEVEN ARE MISSING.", $FF
    .byte 0
e6_eight: .byte $21, $E7
    .text "EIGHT ARE MISSING.", $FF
    .byte 0
e6_last:  .byte $22, $24      ; fila 17, columna 4; la cifra, en la 19
    .text "THE LAST PAGE:   OF 8", $FF
    .byte 0

; --- secreto 1: el Maestro marca el compás entre cirios; a la segunda línea se le ve muerto
e_page2:
    lda #SFX_BELL
    ldy #4
    jsr ecue
    lda ev_q
    cmp #44
    bne @ghost2
    lda #$0C
    ldx #21
    jsr ecolor
    lda #$0C
    ldx #22
    jsr ecolor
    lda #$10
    ldx #23
    jsr ecolor
@ghost2:
    lda ev_q
    cmp #60
    bne @draw
    lda #$0C
    ldx #21
    jsr ecolor
    lda #$1C
    ldx #22
    jsr ecolor
    lda #$3C
    ldx #23
    jsr ecolor
@draw:
    ldy #page2.MS_maestro_b
    lda ev_q
    cmp #44
    bcs @still            ; muerto, ya no dirige
    lda sc_t
    and #32
    beq @still
    ldy #page2.MS_maestro_a
@still:
    lda #104
    ldx #96
    jsr efig
    lda #1
    sta ev_i
@flame:
    lda sc_t
    lsr a
    lsr a
    lsr a
    clc
    adc ev_i
    and #1
    clc
    adc #page2.MS_fire0
    tay
    ldx ev_i
    lda e7_x,x
    ldx #101
    jsr efig
    dec ev_i
    bpl @flame
    rts
e7_x: .byte 68, 180

; --- secreto 2: ocho pedazos salen del libro, uno cada 8 cuadros, y se quedan en el aire
e_page3:
    lda #SFX_GUST
    ldy #12
    jsr ecue
    lda #7
    sta ev_i
@next:
    ldx ev_i
    lda ev_q
    sec
    sbc e8_start,x
    bcc @skip
    cmp #40               ; 160 cuadros volando, a 2 puntos por cada 4
    bcc @flying
    lda #40
@flying:
    asl a
    sta ev_k
    lda e8_dx,x
    jsr espoke_dx
    clc
    adc #152
    sta ev_x
    ldx ev_i
    lda sc_t              ; flotan
    lsr a
    lsr a
    lsr a
    lsr a
    clc
    adc ev_i
    and #1
    adc e8_y,x            ; cada uno a su altura: nunca dos en una línea
    sta ev_y
    lda ev_i
    and #3
    clc
    adc #page3.MS_piece0
    tay
    ldx ev_y
    lda ev_x
    jsr efig
@skip:
    dec ev_i
    bpl @next
    rts
e8_start: .byte 16, 19, 22, 25, 28, 31, 34, 37
e8_dx:    .byte <-18, 18, <-10, 8, <-14, 15, <-4, 4
e8_y:     .byte 72, 88, 56, 104, 40, 120, 24, 136

; --- se juega: el teclado. Sin tiempo, sin daño y sin forma de perder.
e_page4:
    lda sc_t
    ora sc_t+1
    bne @run
    jsr stop_music        ; las notas se oyen solas
    lda #8
    sta kx+1
    lda #KEY_FLOOR
    sta ky+1
    lda #1
    sta kground
    jsr key_at            ; donde empieza no cuenta
    sta klast
    jmp @draw             ; la A que ha traído hasta aquí no es un salto
@run:
    lda kwait
    beq @play
    dec kwait
    bne @draw
    lda #1                ; el reloj de la escena vuelve a correr: en dos cuadros, la siguiente
    sta sc_left
    jmp @paint
@play:
    lda kstep
    cmp #8
    bcs @paint
    jsr key_move
    jsr key_press
@draw:
    lda #2                ; con menos de 90 cuadros, story_update no mira los botones: A salta y Start no se lleva la escena
    sta sc_t
    lda #0
    sta sc_t+1
@paint:
    jsr key_lights
    jmp key_draw

; A = tecla bajo el centro de Aria
key_at:
    lda kx+1
    clc
    adc #12
    lsr a
    lsr a
    lsr a
    lsr a
    lsr a
    rts

; andar, correr y saltar con los números de la partida (WALK_MAX, ACCEL, JUMP_VEL...)
key_move:
    lda buttons
    and #BTN_LEFT|BTN_RIGHT
    bne @dir
    sta krun
    sta tmp               ; velocidad que se busca
    sta tmp+1
    lda #DECEL
    ldx kground
    bne @step
    lda #AIR_DECEL
    bne @step
@dir:
    ldx krun
    cpx #RUN_DELAY
    bcs @counted
    inc krun
@counted:
    and #BTN_RIGHT
    bne @right
    lda #$40
    sta kflip
    lda #<(0-WALK_MAX)
    ldx #>(0-WALK_MAX)
    ldy krun
    cpy #RUN_DELAY
    bcc @want
    lda #<(0-RUN_MAX)
    ldx #>(0-RUN_MAX)
    bne @want
@right:
    lda #0
    sta kflip
    lda #<WALK_MAX
    ldx #>WALK_MAX
    ldy krun
    cpy #RUN_DELAY
    bcc @want
    lda #<RUN_MAX
    ldx #>RUN_MAX
@want:
    sta tmp
    stx tmp+1
    lda #ACCEL
    cpx #0
    bmi @goleft
    ldx kvx+1
    bpl @step
    bmi @turn
@goleft:
    ldx kvx+1
    bmi @step
    lda kvx
    ora kvx+1
    beq @step0
@turn:
    lda #TURN
    bne @step
@step0:
    lda #ACCEL
@step:                    ; kvx se acerca a tmp en A
    sta tmp+2
    lda kvx
    sec
    sbc tmp
    sta tmp+3
    lda kvx+1
    sbc tmp+1
    sta tmp+4             ; tmp+3 = kvx - objetivo
    bmi @below
    bne @down
    lda tmp+3
    cmp tmp+2
    bcc @arrive
@down:
    lda kvx
    sec
    sbc tmp+2
    sta kvx
    bcs @moved
    dec kvx+1
    jmp @moved
@below:
    lda tmp+3
    clc
    adc tmp+2
    lda tmp+4
    adc #0
    bpl @arrive
    lda kvx
    clc
    adc tmp+2
    sta kvx
    bcc @moved
    inc kvx+1
    jmp @moved
@arrive:
    lda tmp
    sta kvx
    lda tmp+1
    sta kvx+1
@moved:
    lda kx
    clc
    adc kvx
    sta kx
    lda kx+1
    adc kvx+1
    sta kx+1
    ldx kvx+1
    bmi @leftwall
    bcs @maxed
    cmp #KEY_MAXX
    bcc @vertical
@maxed:
    lda #KEY_MAXX
    bne @wall
@leftwall:
    bcs @vertical         ; sin acarreo al sumar un negativo, se ha pasado del 0
    lda #0
@wall:
    sta kx+1
    lda #0
    sta kx
    sta kvx
    sta kvx+1
@vertical:
    lda kground
    beq @air
    lda pressed
    bpl @done
    lda #<(0-JUMP_VEL)
    sta kvy
    lda #>(0-JUMP_VEL)
    sta kvy+1
    lda #0
    sta kground
    lda #SFX_JUMP
    jsr play_sfx
@air:
    lda kvy+1
    bpl @falling
    lda buttons           ; soltar A corta el salto
    bmi @rise
    lda kvy
    cmp #<(0-JUMP_CUT)
    lda kvy+1
    sbc #>(0-JUMP_CUT)
    bcs @rise
    lda #<(0-JUMP_CUT)
    sta kvy
    lda #>(0-JUMP_CUT)
    sta kvy+1
@rise:
    lda #<GRAVITY
    bne @gravity
@falling:
    lda #<GRAV_FALL
@gravity:
    clc
    adc kvy
    sta kvy
    bcc @fall
    inc kvy+1
@fall:
    lda ky
    clc
    adc kvy
    sta ky
    lda ky+1
    adc kvy+1
    sta ky+1
    lda kvy+1
    bmi @done
    lda ky+1
    cmp #KEY_FLOOR
    bcc @done
    lda #KEY_FLOOR
    sta ky+1
    lda #0
    sta ky
    sta kvy
    sta kvy+1
    lda #1
    sta kground
@done:
    rts

; al pisar una tecla distinta de la que tenía debajo, suena: alto si es la que toca, bajito si no
key_press:
    lda kground
    bne @on
    lda #$FF
    sta klast
    rts
@on:
    jsr key_at
    cmp klast
    beq @done
    sta klast
    ldx kstep
    cmp end_notes,x
    beq @right
    clc
    adc #SFX_SOFT1
    jmp play_sfx
@right:
    pha
    clc
    adc #SFX_NOTE1
    jsr play_sfx
    pla
    sta kflash_k
    lda #16
    sta kflash
    lda kstep             ; su nota del pentagrama se enciende, en las dos filas de atributos
    clc
    adc #ATTR_STAFF
    jsr attr_lit
    lda kstep
    clc
    adc #ATTR_STAFF+8
    jsr attr_lit
    inc kstep
    lda kstep
    cmp #8
    bne @done
    lda #90
    sta kwait
@done:
    rts
attr_lit:
    ldx #ATTR_LIT
; A = atributo (byte bajo de $23xx), X = valor
attr_put:
    stx tmp+5
    tax
    lda #$23
    ldy #1
    jsr vram_open
    lda tmp+5
    jmp vram_put

; las ocho teclas: encendida la que toca y la recién pisada. Una por cuadro, que la cola es corta
key_lights:
    lda kflash
    beq @off
    dec kflash
@off:
    lda frame             ; el reloj de la escena está parado
    and #7
    sta ev_i
    ldx #0
    ldy kstep
    cpy #8
    bcs @flash
    cmp end_notes,y
    beq @lit
@flash:
    ldy kflash
    beq @put
    cmp kflash_k
    bne @put
@lit:
    ldx #ATTR_LIT
@put:
    clc
    adc #ATTR_KEYS
    jmp attr_put

key_draw:
    lda kflip
    sta spr_flip
    ldy #P_jump
    lda kground
    bne @ground
    lda kvy+1
    bmi @pose
    ldy #P_fall
    bne @pose
@ground:
    ldy #P_idle0
    lda kvx
    ora kvx+1
    beq @pose
    inc kanim
    lda kanim
    lsr a
    lsr a
    lsr a
    and #3
    clc
    adc #P_walk0
    tay
@pose:
    lda kx+1
    ldx ky+1
    jsr earia
    ldy kstep             ; la flecha sobre la tecla que toca
    cpy #8
    bcs @song
    lda end_notes,y
    asl a
    asl a
    asl a
    asl a
    asl a
    adc #12
    sta ev_x
    lda frame
    and #16
    lsr a
    lsr a
    lsr a
    adc #174
    tax
    ldy #page4.MS_arrow
    lda ev_x
    jsr efig
@song:
    lda kflash            ; una nota sale de la tecla acertada
    beq @done
    lda kflash_k
    asl a
    asl a
    asl a
    asl a
    asl a
    adc #4
    sta ev_x
    lda kflash
    asl a
    clc
    adc #146
    tax
    ldy #page4.MS_note
    lda ev_x
    jmp efig
@done:
    rts
end_notes: .byte 2, 3, 4, 5, 6, 4, 3, 2     ; la de page_notes, que está en el banco de las voces (tests/ending.py)

; --- la batuta cae
DROP_AT = 100
e_page5:
    lda sc_t
    ora sc_t+1
    bne @run
    lda #MUS_REQUIEM
    jsr play_music
    lda #98
    sta ev_y
@run:
    lda ev_q
    cmp #44
    bne @dim2
    lda #$00
    ldx #3
    jsr ecolor
    lda #$0C
    ldx #2
    jsr ecolor
@dim2:
    lda ev_q
    cmp #64
    bne @draw
    lda #$0F
    ldx #1
    jsr ecolor
    lda #$0C
    ldx #3
    jsr ecolor
@draw:                    ; ev_k = 0 en la mano, 1 cayendo, 2 rebotando, 3 en el suelo; ev_x = velocidad
    lda ev_k
    cmp #3
    beq @floor
    cmp #0
    bne @falls
    lda sc_t+1
    bne @let
    lda sc_t
    cmp #DROP_AT
    bcc @hand
@let:
    inc ev_k
@falls:
    lda sc_t
    and #3
    bne @move
    inc ev_x
@move:
    lda ev_y
    clc
    adc ev_x
    sta ev_y
    lda ev_x
    bmi @hand             ; sube del rebote
    lda ev_y
    cmp #144
    bcc @hand
    lda #144
    sta ev_y
    lda #SFX_CRYSTAL
    jsr play_sfx
    inc ev_k
    lda #<-3
    sta ev_x
    lda ev_k
    cmp #3
    bne @hand
@floor:
    lda #158
    ldx #144
    ldy #page5.MS_baton_flat
    jmp efig
@hand:
    lda #155
    ldx ev_y
    ldy #page5.MS_baton
    jmp efig

; --- descansa: el Maestro se apaga a saltos mientras se le van las luces
e_page6:
    lda ev_q
    ldx #0
@fade:
    cmp e11_at,x
    bne @skip
    txa
    pha
    lda e11_body,x
    ldx #10
    jsr ecolor
    pla
    pha
    tax
    lda e11_skin,x
    ldx #11
    jsr ecolor
    pla
    tax
    lda ev_q
@skip:
    inx
    cpx #4
    bne @fade
    lda #64
    ldx #128
    jsr earia_idle
    lda ev_q
    cmp #24
    bcc @done
    lda #7
    sta ev_i
@spark:
    lda ev_q
    cmp #108
    bcs @done             ; las últimas ya no salen
    ldx ev_i
    lda sc_t
    lsr a
    clc
    adc e11_phase,x
    and #63
    sta tmp
    lda #148
    sec
    sbc tmp
    sbc tmp
    bcc @next
    cmp #24
    bcc @next
    sta ev_y
    lda ev_i
    and #1
    clc
    adc #page6.MS_spark_a
    tay
    ldx ev_i
    lda e11_x,x
    ldx ev_y
    jsr efig
@next:
    dec ev_i
    bpl @spark
@done:
    rts
e11_at:    .byte 40, 60, 80, 100
e11_body:  .byte $03, $01, $0C, $0F
e11_skin:  .byte $10, $00, $0C, $0F
e11_phase: .byte 0, 40, 16, 56, 8, 48, 24, 32
e11_x:     .byte 124, 160, 136, 148, 118, 168, 142, 130

; --- amanece: el cielo clarea por pasos, sale el sol y cruzan dos pájaros
e_page7:
    lda sc_t
    ora sc_t+1
    bne @run
    lda #$12
    jsr e12_sky
    lda #120
    sta ev_y              ; la altura del sol
@run:
    ldx #3
@step:
    lda ev_q
    cmp e12_at,x
    bne @skip
    lda sc_t
    and #3
    bne @skip
    lda e12_rgb,x
    jsr e12_sky
    jmp @sun
@skip:
    dex
    bpl @step
@sun:
    lda sc_t              ; 1 punto cada 8 cuadros hasta la 96
    and #7
    bne @draw
    lda ev_y
    cmp #97
    bcc @draw
    dec ev_y
@draw:
    lda #200
    ldx ev_y
    ldy #page7.MS_sun
    jsr efig
    lda #56
    ldx #150
    jsr earia_idle
    lda #1
    sta ev_i
@bird:
    lda sc_t
    lsr a
    lsr a
    lsr a
    lsr a
    and #1
    clc
    adc #page7.MS_bird0
    tay
    lda sc_t
    lsr a
    ldx ev_i
    clc
    adc e12_x,x
    pha
    lda e12_y,x
    tax
    pla
    jsr efig
    dec ev_i
    bpl @bird
    rts
; A = color del cielo: el 0 del fondo, y su espejo en las figuras (la NMI escribe los 32)
e12_sky:
    pha
    ldx #0
    jsr ecolor
    pla
    ldx #16
    jmp ecolor
e12_at:  .byte 20, 40, 60, 80
e12_rgb: .byte $22, $32, $35, $36
e12_x:   .byte 8, 30
e12_y:   .byte 46, 54
