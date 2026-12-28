; Escenas de la historia: un fondo, su texto letra a letra y las figuras que pinta su rutina tick_ (story.asm).
; Mientras hay una puesta, en $8000 está el banco de sus dibujos y no el de las voces.

ty_ptr = lvl_ptr          ; en la historia no hay nivel
.enum level_vars
sc_now:   .res 1          ; escena puesta (SC_x)
sc_end:   .res 1          ; la que sigue a la última
sc_exit:  .res 1          ; pantalla que se abre al acabar (SCR_x)
sc_left:  .res 1          ; lo que le queda, de 4 en 4 cuadros; 0 = hasta que se pulse
sc_tint:  .res 1          ; color de la voz que se libera
song:     .res 8          ; la melodía de la contraseña: notas de 0 a 7
sg_pos:   .res 1          ; la que suena; $FF u 8 = ninguna
sg_wait:  .res 1          ; cuadros que le quedan; 0 = callada
sg_sel:   .res 1          ; CONTINUE: la que se cambia
sg_pick:  .res 1          ; con el juego acabado, el nivel elegido
sg_i:     .res 1
sc_t:     .res 2          ; cuadros que lleva puesta
sc_y:     .res 1          ; en las de dos pantallas, la línea por la que empieza lo que se ve: de 240, abajo, a 0
sc_ms:    .res 2          ; dibujos de su grupo
ty_hi:    .res 1          ; sitio de la próxima letra; 0 = falta leer el de la próxima línea
ty_lo:    .res 1
ty_wait:  .res 1          ; cuadros hasta la próxima letra; $FF = ya está todo
story_vars:               ; desde aquí, para las rutinas tick_: a cero al poner cada escena
.ende
TYPE_TIME = 3

intro_story:
    lda #MUS_INTRO
    jsr play_music
    lda #SC_intro1
    ldx #SC_intro6+1
    ldy #SCR_TITLE
; A = primera escena, X = la que sigue a la última, Y = pantalla que se abre después
story_play:
    stx sc_end
    sty sc_exit
    pha
    lda #ST_STORY
    sta state
    pla
; A = escena (SC_x). La pantalla sube de brillo con ella puesta; el texto sale después.
scene_open:
    jsr scene_load
    jsr scene_draw
    jmp show_faded

; Los niveles 2 a 6 acaban liberando una voz: la misma escena, con su color y su texto.
voice_story:
    ldx world
    lda voice_colors,x
    sta sc_tint
    lda #MUS_VOICE
    jsr play_music
    lda #SC_voice+1
    sta sc_end
    lda #SCR_NEXT
    sta sc_exit
    lda #ST_STORY
    sta state
    lda #SC_voice
    jsr scene_load
    lda world
    asl a
    tax
    lda voice_text-2,x
    sta ty_ptr
    lda voice_text-1,x
    sta ty_ptr+1
    jsr scene_draw
    jmp show_faded

; A = escena. La carga entera, con la pantalla apagada.
scene_load:
    pha
    jsr screen_off
    jsr hide_oam
    pla
    sta sc_now
    tax
    lda scene_bank,x
    jsr bank_a
    lda scene_bg,x
    jsr chr_background
    lda scene_foes,x
    jsr chr_foes
    lda scene_time,x
    sta sc_left
    lda #0
    sta scroll_x
    ldy #$7F
@clear:
    sta level_vars,y
    dey
    cpy #sc_t-level_vars-1
    bne @clear
    txa
    asl a
    tax
    lda scene_text,x
    sta ty_ptr
    lda scene_text+1,x
    sta ty_ptr+1
    lda scene_ms,x
    sta sc_ms
    lda scene_ms+1,x
    sta sc_ms+1
    lda scene_ptr,x
    sta ptr
    lda scene_ptr+1,x
    sta ptr+1
    ldy #0
    lda (ptr),y           ; 1 = dos pantallas, una encima de otra
    sta MMC_MIRROR
    pha
    jsr ptr_next
    jsr load_palette
    lda #32
    jsr ptr_add
    lda #$20
    ldx #0
    jsr ppu_addr
    jsr unpack
    pla
    beq ptr_done
    lda #$28
    ldx #0
    jsr ppu_addr

; ptr -> repeticiones ($80+n y un byte), trozos tal cual (n y n bytes) y un 0: los escribe en PPUDATA y deja ptr detrás.
unpack:
    ldy #0
    lda (ptr),y
    tax
    jsr ptr_next
    txa
    beq ptr_done
    bpl @plain
    and #$7F
    tax
    lda (ptr),y
@run:
    sta PPUDATA
    dex
    bne @run
    jsr ptr_next
    jmp unpack
@plain:
    lda (ptr),y
    sta PPUDATA
    iny
    dex
    bne @plain
    tya
    jsr ptr_add
    jmp unpack
ptr_next:
    lda #1
ptr_add:
    clc
    adc ptr
    sta ptr
    bcc ptr_done
    inc ptr+1
ptr_done:
    rts

story_update:
    lda sc_left
    ora sc_t+1
    bne @input            ; las que esperan un botón no lo miran hasta que han pasado 90 cuadros
    lda sc_t
    cmp #90
    bcc @tick
@input:
    lda pressed
    and #BTN_START
    bne @leave            ; se salta la historia entera
    lda pressed
    bmi @next             ; A: la escena siguiente
@tick:
    jsr scene_frame
    lda sc_t
    and #3
    bne @done
    lda sc_left
    beq @done
    dec sc_left
    bne @done
@next:
    jsr fade_out
    ldx sc_now
    inx
    txa
    cmp sc_end
    bcs scene_leave
    jmp scene_open
@leave:
    jsr fade_out
    jmp scene_leave
@done:
    rts

scene_leave:
    lda sc_exit
    jmp open_screen

; Un cuadro de la escena: texto, reloj y figuras
scene_frame:
    lda sc_y              ; el texto espera a que la cámara llegue arriba
    bne @still
    jsr type_letter
@still:
    inc sc_t
    bne scene_draw
    inc sc_t+1
scene_draw:
    jsr hide_oam
    lda #4
    sta oam_idx
    sta oam_step
    lda #63
    sta oam_left
    lda #0
    sta spr_x+1
    sta spr_flip
    lda #$FF
    sta spr_pal
    jsr @tick
    ldx #0
    lda sc_y
    cmp #240
    bcc @scroll
    lda #0
    ldx #2
@scroll:
    sta scroll_y
    stx scroll_nt
    rts
@tick:
    lda sc_now
    asl a
    tax
    lda scene_tick+1,x
    pha
    lda scene_tick,x
    pha
scene_still:              ; la rutina de las escenas que no tienen
    rts

; Y = dibujo (escena.MS_x), A = x, X = y en la escena. Con spr_flip = $40 sale reflejado; después vuelve a 0.
figure:
    jsr figure_at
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
figure_paint:
    jsr draw_metasprite
    lda #0
    sta spr_flip
    rts
figure_at:
    sta spr_x
    txa
    sec
    sbc sc_y
    sta spr_y
    lda #0
    sbc #0
    sta spr_y+1
    rts

; Y = pose de Aria (P_x), A = x, X = y. Mira a la derecha.
aria_figure:
    jsr figure_at
    lda aria_page,y
    sta chr_r+2
    tya
    asl a
    tay
    lda aria_frames,y
    sta ptr
    lda aria_frames+1,y
    sta ptr+1
    jmp figure_paint

; A = color, X = su sitio en la paleta: 4 por paleta + 1 a 3, y 16 más en las de los sprites (el 1 de sp2, 25). Conserva X e Y.
scene_color:
    sta pal_target,x
    pha
    lda sc_t
    ora sc_t+1
    beq @later            ; aún está a oscuras: lo pone el fundido
    pla
    sta pal_buf,x
    lda #1
    sta pal_dirty
    rts
@later:
    pla
    rts

; Saca una letra cada TYPE_TIME cuadros; los espacios no esperan.
type_letter:
    lda ty_wait
    beq @next
    bmi @done
    dec ty_wait
    rts
@next:
    ldy #0
    lda ty_hi
    bne @letter
    lda (ty_ptr),y
    bne @line
    dec ty_wait           ; $FF: no queda texto
@done:
    rts
@line:
    sta ty_hi
    iny
    lda (ty_ptr),y
    sta ty_lo
    lda #2
    jsr @skip
    jmp @next
@letter:
    lda (ty_ptr),y
    pha
    lda #1
    jsr @skip
    pla
    beq @space
    cmp #$FF
    bne @put
    lda #0
    sta ty_hi
    beq @next
@space:
    inc ty_lo
    bne @next
@put:
    pha
    lda ty_hi
    ldx ty_lo
    ldy #1
    jsr vram_open
    pla
    jsr vram_put
    inc ty_lo
    lda #TYPE_TIME-1
    sta ty_wait
    rts
@skip:
    clc
    adc ty_ptr
    sta ty_ptr
    bcc @same
    inc ty_ptr+1
@same:
    rts
