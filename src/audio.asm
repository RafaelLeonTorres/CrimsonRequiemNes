; Motor de sonido. Música en pulso 1, pulso 2, triángulo y ruido; los efectos toman
; prestado pulso 2 o ruido. Los datos los genera tools/audio.py.
;
; Flujo de canal: [nota, ticks] | $80,ticks (silencio) | $F0,instrumento | $F1 (aquí vuelve) | $FF (repetir) | $FE (fin)
; Efecto en pulso: [control, período bajo, alto]... 0     en ruido: [control, período]... 0

audio_init:
    lda #$0F
    sta APUSTATUS
    lda #$40
    sta APUFRAME
    lda #$08              ; sin barrido
    sta SQ1_SWEEP
    sta SQ2_SWEEP
    lda #$30
    sta SQ1_VOL
    sta SQ2_VOL
    sta NOI_VOL
    lda #$80
    sta TRI_LIN
    rts

; A = canción
play_music:
    inc snd_lock          ; la NMI no toca el motor mientras cambia
    sta mus_now
    tax
    lda prg_a
    pha
    lda song_bank,x
    sta mus_bank
    jsr bank_a
    lda song_lo,x
    sta snd_ptr
    lda song_hi,x
    sta snd_ptr+1
    ldy #0
    lda (snd_ptr),y
    sta mus_tempo
    iny
    ldx #0
@pointers:
    lda (snd_ptr),y
    sta mus_ptr,x
    sta mus_start,x
    iny
    inx
    cpx #8
    bne @pointers
    ldx #3
    lda #0
@channels:
    sta mus_wait,x
    sta mus_vol,x
    sta mus_new,x
    sta mus_inst,x
    dex
    bpl @channels
    lda #$80
    ldx #3
@rest:
    sta mus_note,x
    dex
    bpl @rest
    lda #1
    sta mus_tick
    lda #15               ; el primer cuadro abre el compás 0
    sta mus_beat
    lda #$FF
    sta mus_bar
    sta mus_frame
    lda #1
    sta mus_on
    lda #0
    sta mus_paused
    pla
    jsr bank_a
    dec snd_lock
    rts

stop_music:
    lda #0
    sta mus_on
    lda #$FF
    sta mus_now
silence_music:
    lda #$30
    sta SQ1_VOL
    lda #$80
    sta TRI_LIN
    lda sfx_on
    bne @pulse_busy
    lda #$30
    sta SQ2_VOL
@pulse_busy:
    lda sfx_on+1
    bne @done
    lda #$30
    sta NOI_VOL
@done:
    rts

pause_music:
    lda #1
    sta mus_paused
    jmp silence_music

resume_music:
    inc snd_lock
    ldx #3
    lda #1
@retrigger:
    sta mus_new,x
    dex
    bpl @retrigger
    lda #0
    sta mus_paused
    dec snd_lock
    rts

; A = efecto. Conserva X e Y.
play_sfx:
    inc snd_lock
    sta snd_tmp
    txa
    pha
    tya
    pha
    ldx snd_tmp
    ldy sfx_chan,x
    lda sfx_on,y
    beq @start
    lda sfx_priority,x    ; no corta a uno más importante
    cmp sfx_prio,y
    bcc @out
@start:
    lda sfx_priority,x
    sta sfx_prio,y
    lda #1
    sta sfx_on,y
    tya
    bne @noise
    lda sfx_lo,x
    sta sfx_ptr
    lda sfx_hi,x
    sta sfx_ptr+1
    lda #$FF
    sta sq2_hi
    bne @out
@noise:
    lda sfx_lo,x
    sta sfx_ptr+2
    lda sfx_hi,x
    sta sfx_ptr+3
    lda #1
    sta sfx_first
@out:
    pla
    tay
    pla
    tax
    dec snd_lock
    rts

; Calla la carga si es lo que suena en el pulso 2 (ahí su prioridad es única).
stop_charge_sfx:
    lda sfx_prio
    cmp sfx_priority+SFX_CHARGE
    bne @done
    inc snd_lock
    lda #<sfx_end         ; el motor lee el 0 y devuelve el canal a la música
    sta sfx_ptr
    lda #>sfx_end
    sta sfx_ptr+1
    dec snd_lock
@done:
    rts
sfx_end:
    .byte 0

; Llamado desde la NMI: pone en $8000 el banco de la canción y el de los efectos, y devuelve el que había.
audio_tick:
    lda snd_lock
    bne @done
    lda #6
    sta MMC_SEL
    lda mus_bank
    sta MMC_DATA
    lda mus_on
    beq @effects
    lda mus_paused
    bne @effects
    inc mus_frame
    dec mus_tick
    bne @play
    lda mus_tempo
    sta mus_tick
    inc mus_beat
    lda mus_beat
    and #15
    sta mus_beat
    bne @beat
    sta mus_frame
    inc mus_bar
@beat:
    ldx #3
@sequence:
    jsr mus_step
    dex
    bpl @sequence
@play:
    jsr mus_cut
    jsr mus_apply
@effects:
    lda #BANK_MUSIC
    sta MMC_DATA
    jsr sfx_step_pulse
    jsr sfx_step_noise
    lda prg_a
    sta MMC_DATA
@done:
    rts

; En el Motor cada baliza calla un canal: sin volumen antes de sonar; los efectos van aparte y se oyen.
mus_cut:
    ldy #0
    lda state
    cmp #ST_PLAY
    bne @set
    lda world
    cmp #ENGINE_WORLD
    bne @set
    lda boss_state        ; el combate suena entero
    bne @set
    ldx checkpoint
    ldy engine_mute,x
@set:
    sty mus_mute
    tya
    ldx #0
@each:
    lsr a
    bcc @next
    pha
    lda #0
    sta mus_vol,x
    pla
@next:
    inx
    cpx #4
    bne @each
    rts
ENGINE_WORLD = 9
engine_mute: .byte %0000, %0010, %1010, %1011    ; el arpegio, luego la batería y luego la melodía: queda el bajo

; X = canal
mus_step:
    lda mus_wait,x
    cmp #2
    bcc @fetch
    dec mus_wait,x
    rts
@fetch:
    txa
    asl a
    tay
    lda mus_ptr,y
    sta snd_ptr
    lda mus_ptr+1,y
    sta snd_ptr+1
    ldy #0
@read:
    lda (snd_ptr),y
    cmp #$FF
    bne @not_loop
    txa
    asl a
    tay
    lda mus_start,y
    sta snd_ptr
    lda mus_start+1,y
    sta snd_ptr+1
    ldy #0
    beq @read
@not_loop:
    cmp #$FE
    bne @not_end
    lda #$80
    sta mus_note,x
    lda #255
    sta mus_wait,x
    rts
@not_end:
    cmp #$F1              ; tras la entrada: la vuelta empieza aquí
    bne @not_mark
    iny
    sty snd_tmp
    txa
    asl a
    tay
    lda snd_tmp
    clc
    adc snd_ptr
    sta mus_start,y
    lda snd_ptr+1
    adc #0
    sta mus_start+1,y
    ldy snd_tmp
    bne @read
@not_mark:
    cmp #$F0
    bne @note
    iny
    lda (snd_ptr),y
    sta mus_inst,x
    iny
    bne @read
@note:
    sta mus_note,x
    iny
    lda (snd_ptr),y
    sta mus_wait,x
    iny
    tya                   ; avanza el puntero del canal
    clc
    adc snd_ptr
    sta snd_tmp
    lda snd_ptr+1
    adc #0
    sta snd_tmp+1
    txa
    asl a
    tay
    lda snd_tmp
    sta mus_ptr,y
    lda snd_tmp+1
    sta mus_ptr+1,y
    lda mus_note,x
    bmi @silent
    ldy mus_inst,x
    lda inst_vol,y
    sta mus_vol,x
    lda inst_decay,y
    sta mus_decay,x
    lda #1
    sta mus_new,x
    rts
@silent:
    lda #0
    sta mus_vol,x
    rts

mus_apply:
    lda mus_note          ; pulso 1
    bpl @p1
    lda #$30
    sta SQ1_VOL
    bne @pulse2
@p1:
    ldy mus_inst
    lda inst_duty,y
    ora mus_vol
    sta SQ1_VOL
    lda mus_new
    beq @pulse2
    ldy mus_note
    lda note_lo,y
    sta SQ1_LO
    lda note_hi,y
    sta SQ1_HI
@pulse2:
    lda sfx_on
    bne @triangle
    lda mus_note+1
    bpl @p2
    lda #$30
    sta SQ2_VOL
    bne @triangle
@p2:
    ldy mus_inst+1
    lda inst_duty,y
    ora mus_vol+1
    sta SQ2_VOL
    lda mus_new+1
    beq @triangle
    ldy mus_note+1
    lda note_lo,y
    sta SQ2_LO
    lda note_hi,y
    sta SQ2_HI
@triangle:
    lda mus_note+2
    bmi @tri_off
    lda mus_vol+2
    beq @tri_off
    lda mus_new+2
    beq @noise
    lda #$FF
    sta TRI_LIN
    ldy mus_note+2
    lda note_lo,y
    sta TRI_LO
    lda note_hi,y
    sta TRI_HI
    jmp @noise
@tri_off:
    lda #$80
    sta TRI_LIN
@noise:
    lda sfx_on+1
    bne @decay
    lda mus_note+3
    bpl @n_on
    lda #$30
    sta NOI_VOL
    bne @decay
@n_on:
    lda mus_vol+3
    ora #$30
    sta NOI_VOL
    lda mus_new+3
    beq @decay
    lda mus_note+3
    sta NOI_PER
    lda #$F8
    sta NOI_LEN
@decay:
    ldx #3
@channel:
    lda #0
    sta mus_new,x
    ldy mus_inst,x
    lda inst_decay,y
    beq @next
    dec mus_decay,x
    bne @next
    sta mus_decay,x
    lda mus_vol,x
    beq @next
    dec mus_vol,x
@next:
    dex
    bpl @channel
    rts

sfx_step_pulse:
    lda sfx_on
    beq @done
    ldy #0
    lda (sfx_ptr),y
    bne @play
    sty sfx_on
    lda #$30
    sta SQ2_VOL
    lda #1                ; la música recupera el canal
    sta mus_new+1
    rts
@play:
    sta SQ2_VOL
    iny
    lda (sfx_ptr),y
    sta SQ2_LO
    iny
    lda (sfx_ptr),y
    cmp sq2_hi            ; escribir el byte alto reinicia la onda: solo si cambia
    beq @same
    sta sq2_hi
    sta SQ2_HI
@same:
    lda sfx_ptr
    clc
    adc #3
    sta sfx_ptr
    bcc @done
    inc sfx_ptr+1
@done:
    rts

sfx_step_noise:
    lda sfx_on+1
    beq @done
    ldy #0
    lda (sfx_ptr+2),y
    bne @play
    sty sfx_on+1
    lda #$30
    sta NOI_VOL
    lda #1
    sta mus_new+3
    rts
@play:
    sta NOI_VOL
    iny
    lda (sfx_ptr+2),y
    sta NOI_PER
    lda sfx_first
    beq @advance
    lda #$F8
    sta NOI_LEN
    lda #0
    sta sfx_first
@advance:
    lda sfx_ptr+2
    clc
    adc #2
    sta sfx_ptr+2
    bcc @done
    inc sfx_ptr+3
@done:
    rts
