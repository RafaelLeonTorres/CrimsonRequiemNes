; Nivel 10: The Requiem Engine. Guardia real (E), nota (N), tubo (O), fuelle (Q), batuta (X) y corista (Y); al final, las teclas y el coro.
; Todo lo que va al compás sale del reloj de la música: mus_beat (0 a 15, 6 cuadros cada uno) y mus_bar.

choir_t = level_vars+0            ; cuadros que le quedan al coro tomando aire
key_col = level_vars+1            ; columna de la última tecla pisada, más 1
tone_t  = level_vars+2            ; la nota que suelta esa tecla: cuadros que le quedan y su sitio
tone_x  = level_vars+3            ; 16 bits
tone_y  = level_vars+5

; ---------------------------------------------------------- E, guardia real: el guardián de siempre; aquí no hay campana y no cambia
.include "foe_e.asm"

; ---------------------------------------------------------- N, nota: va y viene por su línea; cada cuatro compases todas cambian de FIRE a WIND o al revés
N_HP   = 1
N_DMG  = 2
N_ELEM = V_FIRE
N_DX   = 2
N_DY   = 4
N_W    = 12
N_H    = 12

upd_N:
    jsr note_elem
    sta o_elem,x
    lda #$80              ; 1,5 px
    ldy #1
    jmp foe_walk

drw_N:
    ldy #MS_N0
    lda mus_beat
    and #2
    beq @paint
    iny
@paint:
    jmp paint
hit_N = foe_none

; A = el elemento de las notas en este compás
note_elem:
    lda mus_bar
    and #4
    beq @fire
    lda #V_WIND
    rts
@fire:
    lda #V_FIRE
    rts

; ---------------------------------------------------------- O, tubo: media parte del compás sopla y sube a quien tenga encima. No se rompe ni hace daño
; o_state: 0 calla, 1 sopla
O_HP   = 0
O_DMG  = 0
O_ELEM = 0
O_DX   = 0
O_DY   = 0
O_W    = 16
O_H    = 32
TUBE_BEATS = 8                    ; sopla del paso 0 al 7
TUBE_WARN  = 14                   ; y tiembla en los dos últimos
TUBE_REACH = 96                   ; desde el pie del tubo
TUBE_NEAR  = 14

upd_O:
    lda mus_beat
    cmp #TUBE_BEATS
    bcc @blow
    lda #0
    sta o_state,x
    rts
@blow:
    lda o_state,x
    bne @lift
    inc o_state,x
    jsr foe_near
    cmp #128
    bcs @lift
    lda #SFX_GUST
    jsr play_sfx
@lift:
    jsr foe_near
    cmp #TUBE_NEAR
    bcs @done
    lda py+1
    bne @done
    lda o_y,x             ; los pies de Aria, entre el pie del tubo y lo que alcanza
    clc
    adc #O_H-PH
    sec
    sbc py
    bcc @done
    cmp #TUBE_REACH
    bcs @done
    lda #1
    sta lift
@done:
    rts

drw_O:
    lda o_state,x
    bne @blow
    lda mus_beat
    cmp #TUBE_WARN
    bcc @still
    lda frame             ; tiembla: va a soplar
    and #2
    lsr a
    clc
    adc spr_x
    sta spr_x
    bcc @still
    inc spr_x+1
@still:
    ldy #MS_O0
    jmp paint
@blow:
    ldy #MS_O0
    jsr paint
    lda spr_x             ; dos soplos que suben desde la boca, uno a cada lado
    clc
    adc #4
    sta spr_x
    bcc @y
    inc spr_x+1
@y:
    lda frame
    asl a
    and #31
    eor #$FF              ; -1 - A
    sec
    jsr puff_up
    ldy #MS_draft0
    jsr paint
    lda #<-32
    clc
    jsr puff_up
    ldy #MS_draft0
    jmp paint
; spr_y += A + C, con A negativo
puff_up:
    adc spr_y
    sta spr_y
    bcs @done
    dec spr_y+1
@done:
    rts
hit_O = foe_none

; ---------------------------------------------------------- Q, fuelle: se hincha del paso 3 al 7 y sopla del 8 al 15; empuja a quien tenga delante
; o_state: 0 descansa, 1 se hincha, 2 sopla
Q_HP   = 4
Q_DMG  = 2
Q_ELEM = 0
Q_DX   = 1
Q_DY   = 1
Q_W    = 22
Q_H    = 15
Q_OPEN = 3
Q_BLOW = 8
Q_PUSH = $0140                    ; 1,25 px por cuadro, como el de los molinos

upd_Q:
    ldy #0
    lda mus_beat
    cmp #Q_OPEN
    bcc @set
    iny
    cmp #Q_BLOW
    bcc @set
    iny
@set:
    tya
    cmp o_state,x
    beq @same
    sta o_state,x
    cmp #1
    bne @same
    jsr foe_near
    cmp #128
    bcs @same
    lda #SFX_ALERT
    jsr play_sfx
@same:
    lda o_state,x
    beq @turn
    cmp #2
    beq bellows_push
    rts
@turn:
    jmp foe_face          ; solo se vuelve mientras descansa

; Empuja a Aria si la tiene delante, a 60 px o menos de la boca y a su altura. Con ICE en el suelo no la mueve.
bellows_push:
    jsr foe_near
    cmp bellows_reach,y
    bcs @done
    tya
    eor o_dir,x
    bne @done
    lda py+1
    bne @done
    lda py
    clc
    adc #PH/2
    sec
    sbc o_y,x
    cmp #32
    bcs @done
    lda grounded
    beq @push
    lda voice
    cmp #V_ICE
    beq @done
@push:
    lda o_dir,x
    bne @left
    lda push
    clc
    adc #<Q_PUSH
    sta push
    lda push+1
    adc #>Q_PUSH
    sta push+1
    rts
@left:
    lda push
    sec
    sbc #<Q_PUSH
    sta push
    lda push+1
    sbc #>Q_PUSH
    sta push+1
@done:
    rts
bellows_reach: .byte 81, 73       ; foe_near mide desde o_x + 8

; Mirando a la derecha el dibujo se refleja sobre sus 24 px. Soplando, una ráfaga sale por la tobera.
drw_Q:
    lda o_state,x
    cmp #1
    beq @open
    ldy #MS_Q0
    cmp #2
    bne @paint
    jsr paint
    lda spr_x+1           ; a medio salir de la pantalla no pinta la ráfaga
    bne @done
    lda spr_x
    cmp #256-24
    bcs @done
    lda frame             ; avanza de 0 a 31 px desde la boca
    asl a
    and #31
    sta tmp
    ldx obj_i
    ldy o_dir,x
    bne @left
    lda #24
    clc
    adc tmp
    adc spr_x
    sta spr_x
    bcc @puff
    inc spr_x+1
    bne @puff
@left:
    lda spr_x
    sec
    sbc #8
    bcs @far
    dec spr_x+1
    sec
@far:
    sbc tmp
    sta spr_x
    bcs @puff
    dec spr_x+1
@puff:
    ldy #MS_draft0
    jmp paint
@open:
    ldy #MS_Q1
@paint:
    jmp paint
@done:
    rts
hit_Q = foe_none

; ---------------------------------------------------------- X, batuta: flota marcando el compás; en el cuarto tiempo señala 30 cuadros y lanza una esquirla recta
; o_state: 0 marca, 1 señala. o_timer: cuadros que le quedan señalando. o_base: el suelo de su celda, de donde sale la esquirla
X_HP   = 3
X_DMG  = 2
X_ELEM = 0
X_DX   = 2
X_DY   = 2
X_W    = 12
X_H    = 12
BATON_NEAR  = 96
BATON_BEAT  = 12
BATON_POINT = 30
SHARD_VEL   = $0280

upd_X:
    lda o_state,x
    bne @point
    jsr foe_face
    sta tmp
    lda mus_beat          ; flota: un golpe de muñeca por tiempo
    and #3
    tay
    lda o_base,x
    sec
    sbc baton_bob,y
    sta o_y,x
    lda mus_beat
    cmp #BATON_BEAT
    bne @done
    lda tmp
    cmp #BATON_NEAR
    bcs @done
    inc o_state,x
    lda #BATON_POINT
    sta o_timer,x
    lda o_base,x
    sec
    sbc #8
    sta o_y,x
    lda #SFX_ALERT
    jmp play_sfx
@point:
    dec o_timer,x
    bne @done
    dec o_state,x
    lda o_base,x          ; a la altura del pecho: agachada se evita
    sec
    sbc o_y,x
    sec
    sbc #10
    sta tmp
    lda #12
    ldy #<-4
    jsr foe_muzzle
    lda #<SHARD_VEL
    sta tmp
    lda #>SHARD_VEL
    sta tmp+1
    lda #0
    sta tmp+2
    sta tmp+3
    lda #SPLINT
    jsr foe_shoot
    lda #SFX_SHARD
    jmp play_sfx
@done:
    rts
baton_bob: .byte 10, 8, 6, 8

drw_X:
    ldy #MS_X2
    lda o_state,x
    bne @paint
    ldy #MS_X0
    lda mus_beat
    and #4
    beq @paint
    iny
@paint:
    jmp paint
hit_X = foe_none

; ---------------------------------------------------------- Y, corista: toman aire 30 cuadros y cantan juntos. Con tres, la onda cruza la pantalla; con dos, 96 px; con uno, 48
; o_state: 0 calla, 1 toma aire, 2 canta. o_timer: cuadros que le quedan cantando. El coro lo lleva bank_tick
Y_HP   = 2
Y_DMG  = 2
Y_ELEM = 0
Y_DX   = 2
Y_DY   = 2
Y_W    = 12
Y_H    = 30
CHOIR_BREATH = 30
CHOIR_SING   = 20
WAVE_VEL     = $0280

upd_Y:
    lda o_state,x
    beq @face
    cmp #2
    bne @breath
    dec o_timer,x
    bne @done
    lda #0
    sta o_state,x
@done:
    rts
@breath:
    lda choir_t           ; se quedó congelado y el coro ya ha cantado
    bne @done
    sta o_state,x
    rts
@face:
    jmp foe_face

drw_Y:
    lda o_state,x
    clc
    adc #MS_Y0
    tay
    jmp paint
hit_Y = foe_none

; Cada dos compases, los que están a la vista toman aire.
choir_cue:
    lda mus_bar
    and #1
    ora mus_beat
    bne @done
    ldx #MAX_OBJ-1
@each:
    lda o_type,x
    cmp #OBJ_Y
    bne @next
    lda o_ice,x
    bne @next
    jsr choir_off
    bcs @next
    lda #1
    sta o_state,x
    lda #CHOIR_BREATH
    sta choir_t
@next:
    dex
    bpl @each
    lda choir_t
    beq @done
    lda #SFX_ALERT
    jmp play_sfx
@done:
    rts

; C=1 si su centro cae fuera de la pantalla: ahí no canta
choir_off:
    lda o_x,x
    clc
    adc #8
    sta tmp
    lda o_xh,x
    adc #0
    tay
    lda tmp
    sec
    sbc cam_x
    tya
    sbc cam_x+1
    cmp #1
    rts

; Se cuentan los que siguen en pie y canta la onda el que está más a la altura de Aria.
choir_sing:
    lda #0
    sta tmp+6             ; cuántos
    lda #$FF
    sta tmp+7             ; la menor diferencia de altura
    ldx #MAX_OBJ-1
@each:
    lda o_type,x
    cmp #OBJ_Y
    bne @next
    lda o_state,x
    cmp #1
    bne @next
    lda o_ice,x
    bne @next
    jsr choir_off         ; la pantalla se ha movido desde que tomó aire
    bcs @next
    inc tmp+6
    lda #2
    sta o_state,x
    lda #CHOIR_SING
    sta o_timer,x
    lda o_y,x             ; |sus pies - los de Aria|
    clc
    adc #Y_DY+Y_H-PH      ; una sola resta: el acarreo da el signo
    sec
    sbc py
    bcs @height
    eor #$FF
    adc #1
@height:
    cmp tmp+7
    bcs @next
    sta tmp+7
    stx obj_i
@next:
    dex
    bpl @each
    lda tmp+6
    bne @sing
    rts
@sing:
    cmp #3
    bcc @few
    lda #3
@few:
    tay
    lda wave_time-1,y
    pha
    ldx obj_i
    lda #4                ; el pecho
    sta tmp
    lda #16
    ldy #<-8
    jsr foe_muzzle
    lda #<WAVE_VEL
    sta tmp
    lda #>WAVE_VEL
    sta tmp+1
    lda #0
    sta tmp+2
    sta tmp+3
    lda #WAVE
    jsr foe_shoot
    pla
    bcc @full
    sta e_time,y
@full:
    lda #SFX_BELL
    jmp play_sfx
wave_time: .byte 19, 38, 0        ; 48 px, 96 px y sin límite

; ---------------------------------------------------------- las teclas del tramo 1, el coro y el color de las notas
KEY_CHUNK  = 1
KEY_HOLD   = 8                    ; 32 cuadros
TONE_LIFE  = 48
TONE_TOP   = 100

bank_start:
    rts

bank_tick:
    lda choir_t
    beq @cue
    dec choir_t
    bne @color
    jsr choir_sing
    jmp @color
@cue:
    jsr choir_cue
@color:
    jsr note_color
    jsr tone_move
    jsr draft_lift
    jmp keys_step

; La toma del tramo 0: sube a Aria mientras esté dentro. La mueve el nivel, no un bloque de ráfaga, para que ICE no la sujete.
DRAFT_LEFT = 6*16                 ; columnas 6 y 7, desde la fila 4
DRAFT_TOP  = 4*16
draft_lift:
    lda px+1
    ora py+1
    bne @done
    lda px
    clc
    adc #PW/2
    sec
    sbc #DRAFT_LEFT
    cmp #32
    bcs @done
    lda py
    clc
    adc #PH
    cmp #DRAFT_TOP+1
    bcc @done
    lda #1
    sta lift
@done:
    rts

; sprites 3: naranja con las notas de FIRE y verde con las de WIND
note_color:
    ldy #0
    jsr note_elem
    cmp #V_FIRE
    beq @set
    ldy #3
@set:
    lda note_colors+2,y
    cmp pal_target+31
    beq @done
    ldx #0
@copy:
    lda note_colors,y
    sta pal_target+29,x
    sta pal_buf+29,x
    iny
    inx
    cpx #3
    bne @copy
    lda #1
    sta pal_dirty
@done:
    rts
note_colors: .byte $0F, $16, $27, $0F, $1A, $3A

; Pisar una tecla la hunde; una nueva suelta su nota.
keys_step:
    lda px+1
    cmp #KEY_CHUNK
    bne @off
    lda grounded
    beq @off
    lda px
    clc
    adc #PW/2
    sta cx
    lda px+1
    adc #0
    sta cx+1
    lda py
    clc
    adc #PH+2
    sta cy
    lda #0
    sta cy+1
    jsr coll_at           ; X = el bloque
    cpx #BLOCK_keys
    beq @key
    cpx #BLOCK_keyd
    bne @off
@key:
    lda cx
    lsr a
    lsr a
    lsr a
    lsr a
    clc
    adc #1
    cmp key_col
    beq @hold
    sta key_col
    and #7
    clc
    adc #SFX_NOTE1
    jsr play_sfx
    lda #TONE_LIFE
    sta tone_t
    lda cx
    and #$F0
    ora #4
    sta tone_x
    lda cx+1
    sta tone_x+1
    lda py
    sta tone_y
    jmp @sink
@hold:
    lda frame             ; mientras sigue encima, no vuelve a subir
    and #7
    bne @done
@sink:
    lda #BLOCK_keyd
    ldx #KEY_HOLD
    jmp block_temp
@off:
    lda #0
    sta key_col
@done:
    rts

; La nota sube hasta su pentagrama y se va por él.
tone_move:
    lda tone_t
    beq @done
    dec tone_t
    lda tone_y
    cmp #TONE_TOP
    bcc @along
    sbc #2
    sta tone_y
@along:
    inc tone_x
    bne @done
    inc tone_x+1
@done:
    rts

bank_draw:
    lda tone_t
    beq @done
    lda tone_x
    sta cx
    lda tone_x+1
    sta cx+1
    lda tone_y
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    ldy #MS_keynote0
    jmp paint
@done:
    rts

SPLINT = EB_OWN
WAVE   = EB_OWN+1
bullets:
    .byte 2, 0, 0, 4, 8, 4, BF_FLIP, MS_splint0
    .byte 2, 0, 1, 4, 6, 8, BF_FLIP, MS_chant0
