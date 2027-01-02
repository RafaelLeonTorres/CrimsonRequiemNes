; Arranque, bancos, NMI, escritura en el PPU, mandos, paletas y utilidades.

reset:
    cld
    ldx #$40
    stx APUFRAME          ; sin IRQ del contador de cuadros
    ldx #$FF
    txs
    inx
    stx PPUCTRL
    stx PPUMASK
    stx DMC_CTRL
    bit PPUSTATUS
@vb1:
    bit PPUSTATUS
    bpl @vb1
    txa
@clear:
    sta $0000,x
    sta $0100,x
    sta $0300,x
    sta $0400,x
    sta $0500,x
    sta $0600,x
    sta $0700,x
    inx
    bne @clear
    jsr hide_oam
@vb2:
    bit PPUSTATUS
    bpl @vb2
    ; PAL y Dendy van a 50 Hz: cuántas vueltas de 12 ciclos hay de un vblank al siguiente (entre 256: NTSC 9, PAL 10, Dendy 11)
    ldx #0
    ldy #0
@vb3:
    inx
    bne @same
    iny
@same:
    bit PPUSTATUS
    bpl @vb3
    cpy #15               ; se leyó justo al saltar el aviso y se perdió: son dos cuadros
    bcc @one
    tya
    lsr a
    tay
@one:
    cpy #10
    rol tv_pal            ; 1 = 50 Hz
    lda #1
    sta rng_seed
    lda #BANK_PLAY
    jsr bank_a
    lda #CHR_VOICE
    sta chr_r+3
    jsr audio_init
    lda #%10100000        ; NMI, sprites de 8x16, fondo en $0000
    sta ppuctrl
    sta PPUCTRL
    cli
    lda #SCR_STORY
    jsr open_screen
main_loop:
    jsr wait_frame
    jsr read_input
    jsr state_update
    jmp main_loop

state_update:
    lda state
    asl a
    tax
    lda state_table+1,x
    pha
    lda state_table,x
    pha
    rts
state_table:              ; las pantallas están en el banco de la historia, que pone open_screen
    .word title_update-1, intro_update-1, play_update-1, menu_update-1, end_update-1, end_update-1, mode_update-1
    .word story_update-1, song_update-1, sing_update-1, board_update-1, map_update-1

; A = pantalla (SCR_x): pone su banco y la abre
open_screen:
    pha
    tax
    lda screen_banks,x
    jsr bank_b
    pla
    asl a
    tax
    lda screen_table+1,x
    pha
    lda screen_table,x
    pha
    rts
screen_table:
    .word title_enter-1, gameover_enter-1, victory_enter-1, intro_story-1, next_world-1, board_enter-1, intro_enter-1, ending_enter-1
screen_banks:
    .byte BANK_STORY, BANK_STORY, BANK_STORY, BANK_STORY, BANK_STORY, BANK_BOARD, BANK_STORY, BANK_ENDING

; Los finales (ending.asm) y el motor de escenas van en dos bancos de $A000: desde aquí se cruza de uno a otro.
ending_story:             ; A, X, Y como story_play
    pha
    lda #BANK_STORY
    jsr bank_b
    pla
    jmp (ending_far)
tick_end1:
tick_end2:
tick_end3:
tick_end4:
tick_end5:
tick_page1:
tick_page2:
tick_page3:
tick_page4:
tick_page5:
tick_page6:
tick_page7:
    lda #BANK_ENDING
    jsr bank_b
    jsr @tick
    lda #BANK_STORY
    jmp bank_b
@tick:
    jmp (ending_far+2)
ending_far: .word story_play, ending_tick   ; por tabla: son etiquetas de bancos que aquí se ponen a mano

; A = banco de 8 KB que se ve en $8000. Conserva X e Y. La NMI puede entrar entre dos escrituras:
; por eso el valor se apunta antes, y ella deja el registro elegido como lo encontró.
bank_a:
    sta prg_a
    lda #6
    sta mmc_sel
    sta MMC_SEL
    lda prg_a
    sta MMC_DATA
    rts

; A = banco de 8 KB que se ve en $A000. Conserva X e Y.
bank_b:
    sta prg_b
    lda #7
    sta mmc_sel
    sta MMC_SEL
    lda prg_b
    sta MMC_DATA
    rts

; A = primera página de los 4 KB de fondo. La NMI la pone en el siguiente cuadro.
chr_background:
    sta chr_r
    clc
    adc #2
    sta chr_r+1
    rts

; A = primera página de los 2 KB de los enemigos o del jefe.
chr_foes:
    sta chr_r+4
    clc
    adc #1
    sta chr_r+5
    rts

; Fin del marcador: desde aquí se ve el nivel con su scroll.
irq:
    pha
    sta IRQ_OFF
    bit PPUSTATUS
    lda nmi_sx
    sta PPUSCROLL
    lda #0
    sta PPUSCROLL
    lda ppuctrl
    ora nmi_snt
    sta PPUCTRL
    pla
    rti

; Entrega el cuadro a la NMI y espera a que lo suba.
wait_frame:
    lda #1
    sta nmi_ready
@wait:
    lda nmi_ready
    bne @wait
    inc frame
    rts

wait_4:
    jsr wait_frame
    jsr wait_frame
    jsr wait_frame
    jmp wait_frame

nmi:
    pha
    txa
    pha
    tya
    pha
    inc nmi_count
    lda ppu_busy
    beq @free
    jmp @sound
@free:
    lda nmi_ready
    bne @commit
    inc lag_count
    jmp @video
@commit:
    lda #0
    sta OAMADDR
    lda #>oam
    sta OAMDMA
    lda col_pending
    beq @nocol
    jsr nmi_column
    lda #0
    sta col_pending
    beq @queue            ; si hubo columna, la paleta espera un cuadro
@nocol:
    lda pal_dirty
    beq @queue
    jsr nmi_palette
@queue:
    jsr nmi_vram
    lda scroll_x
    sta nmi_sx
    lda scroll_nt
    sta nmi_snt
    ldx #5
@chr:
    stx MMC_SEL
    lda chr_r,x
    sta MMC_DATA
    dex
    bpl @chr
@video:
    lda ppumask
    sta PPUMASK
    lda split_on
    beq @scroll
    bit PPUSTATUS
    lda #0
    sta PPUSCROLL
    sta PPUSCROLL
    lda ppuctrl
    sta PPUCTRL
    lda #HUD_END
    sta IRQ_LATCH
    sta IRQ_RELOAD
    sta IRQ_OFF
    sta IRQ_ON
    jmp @sound
@scroll:
    sta IRQ_OFF           ; con la pantalla apagada, escribir en el PPU también cuenta líneas
    bit PPUSTATUS
    lda nmi_sx
    sta PPUSCROLL
    lda scroll_y
    sta PPUSCROLL
    lda ppuctrl
    ora nmi_snt
    sta PPUCTRL
@sound:
    cli                   ; el sonido puede alargarse más allá del marcador
    jsr audio_tick
    lda tv_pal
    beq @tempo
    dec tv_skip
    bpl @tempo
    lda #4
    sta tv_skip
    jsr audio_tick        ; a 50 Hz, seis pasos de música cada cinco cuadros
@tempo:
    lda mmc_sel
    sta MMC_SEL
    lda #0
    sta nmi_ready
    pla
    tay
    pla
    tax
    pla
    rti

; Sube la columna preparada: dos tiras verticales de 26 tiles y 7 atributos.
nmi_column:
    lda ppuctrl
    ora #$04              ; incremento de 32
    sta PPUCTRL
    bit PPUSTATUS
    lda col_addr_hi
    sta PPUADDR
    lda col_addr_lo
    sta PPUADDR
    ldx #0
@left:
    lda col_buf_l,x
    sta PPUDATA
    inx
    cpx #26
    bne @left
    lda col_addr_hi
    sta PPUADDR
    ldx col_addr_lo
    inx
    stx PPUADDR
    ldx #0
@right:
    lda col_buf_r,x
    sta PPUDATA
    inx
    cpx #26
    bne @right
    lda ppuctrl
    sta PPUCTRL
    ldy col_attr_lo
    ldx #0
@attr:
    lda col_attr_hi
    sta PPUADDR
    sty PPUADDR
    lda col_attr,x
    sta PPUDATA
    tya
    clc
    adc #8
    tay
    inx
    cpx #7
    bne @attr
    rts

nmi_palette:
    bit PPUSTATUS
    lda #$3F
    sta PPUADDR
    lda #0
    sta PPUADDR
    tax
@loop:
    lda pal_buf,x
    sta PPUDATA
    inx
    cpx #32
    bne @loop
    lda #0
    sta pal_dirty
    rts

; Cola: [dirección alta (bit 7 = vertical), baja, longitud, datos...]..., 0
nmi_vram:
    ldx #0
@next:
    lda vram_buf,x
    beq @done
    tay
    lda ppuctrl
    cpy #$80
    bcc @horizontal
    ora #$04
@horizontal:
    sta PPUCTRL
    bit PPUSTATUS
    tya
    and #$3F
    sta PPUADDR
    lda vram_buf+1,x
    sta PPUADDR
    ldy vram_buf+2,x
    inx
    inx
    inx
@copy:
    lda vram_buf,x
    sta PPUDATA
    inx
    dey
    bne @copy
    beq @next
@done:
    lda #0
    sta vram_len
    sta vram_buf
    lda ppuctrl
    sta PPUCTRL
    rts

; A = dirección alta, X = baja, Y = longitud. Después, Y llamadas a vram_put.
vram_open:
    sty vq_y
    ldy vram_len
    sta vram_buf,y
    iny
    txa
    sta vram_buf,y
    iny
    lda vq_y
    sta vram_buf,y
    iny
    sty vram_len
    lda #0
    sta vram_buf,y
    rts

; A = byte. Conserva X e Y.
vram_put:
    sty vq_y
    ldy vram_len
    sta vram_buf,y
    iny
    sty vram_len
    lda #0
    sta vram_buf,y
    ldy vq_y
    rts

read_input:
    lda buttons
    sta prev_buttons
    lda #1
    sta JOY1
    sta buttons
    lsr a
    sta JOY1
@bit:
    lda JOY1
    lsr a
    rol buttons
    bcc @bit
    lda prev_buttons
    eor #$FF
    and buttons
    sta pressed
    rts

; Generador pseudoaleatorio de 8 bits (nunca se queda en 0).
random:
    lda rng_seed
    asl a
    bcc @keep
    eor #$1D
@keep:
    sta rng_seed
    rts

hide_oam:
    lda #$FF
    ldx #0
@loop:
    sta oam,x
    inx
    bne @loop
    rts

; ---------------------------------------------------- cambios de pantalla
screen_off:
    lda #0
    sta ppumask
    sta split_on
    sta col_pending
    jsr wait_frame
    lda #0
    sta scroll_y
    sta MMC_MIRROR
    lda #1
    sta ppu_busy
    rts

screen_on:
    lda #$1E
    sta ppumask
    lda #1                ; el cuadro ya está listo antes de dejar pasar a la NMI
    sta nmi_ready
    lda #0
    sta ppu_busy
    jmp wait_frame

; Enciende la pantalla en negro y sube el brillo.
show_faded:
    lda #4
    jsr set_fade
    jsr screen_on
fade_in:
    lda #3
    sta fade_lvl
@step:
    lda fade_lvl
    jsr set_fade
    jsr wait_4
    dec fade_lvl
    bpl @step
    rts

fade_out:
    lda #1
    sta fade_lvl
@step:
    lda fade_lvl
    jsr set_fade
    jsr wait_4
    inc fade_lvl
    lda fade_lvl
    cmp #5
    bne @step
    rts

; A = nivel de oscurecimiento 0..4: resta $10 por nivel a la paleta objetivo.
set_fade:
    asl a
    asl a
    asl a
    asl a
    sta tmp
    ldx #31
@loop:
    lda pal_target,x
    sec
    sbc tmp
    bcs @ok
    lda #$0F
@ok:
    sta pal_buf,x
    dex
    bpl @loop
    lda #1
    sta pal_dirty
    rts

; ptr -> 32 bytes de paleta
load_palette:
    ldy #31
@loop:
    lda (ptr),y
    sta pal_target,y
    dey
    bpl @loop
    rts

; Solo con la pantalla apagada: A = dirección alta, X = baja.
ppu_addr:
    bit PPUSTATUS
    sta PPUADDR
    stx PPUADDR
    rts

clear_nametables:
    lda #$20
    ldx #0
    jsr ppu_addr
    lda #0
    tax
    ldy #8
@loop:
    sta PPUDATA
    inx
    bne @loop
    dey
    bne @loop
    rts

; Todos los atributos de la primera pantalla a la paleta 3 (texto).
attr_text:
    lda #$23
    ldx #$C0
    jsr ppu_addr
    lda #$FF
    ldx #64
@loop:
    sta PPUDATA
    dex
    bne @loop
    rts

; ptr -> [alta, baja, tiles..., $FF] repetido, termina con 0
draw_strings:
    ldy #0
    lda (ptr),y
    beq @done
    bit PPUSTATUS
    sta PPUADDR
    iny
    lda (ptr),y
    sta PPUADDR
    iny
@char:
    lda (ptr),y
    cmp #$FF
    beq @end
    sta PPUDATA
    iny
    bne @char
@end:
    iny
    tya
    clc
    adc ptr
    sta ptr
    bcc draw_strings
    inc ptr+1
    bcs draw_strings
@done:
    rts
