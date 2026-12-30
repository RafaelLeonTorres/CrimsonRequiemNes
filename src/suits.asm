; Los trajes: BREEZE (un impulso en el aire), LEAP (salto alto), TIDE (nadar) y WING (volar). Con un traje voice es
; V_CRIMSON y suit dice cuál. Va con las voces.

; Un cuadro de sus relojes, antes de moverse.
suit_tick:
    lda grounded
    beq @air
    lda #0
    sta lifted
    sta leapt
    sta leaping
    sta flying
    lda py                ; de dónde salta
    sta jump_y
@air:
    lda pvy+1
    bmi @puff
    lda #0
    sta leaping
@puff:
    lda puff_t
    beq @bubble
    dec puff_t
@bubble:
    lda bub_t
    beq @clock
    dec bub_t
    dec bub_y
@clock:
    jsr swimming
    bcc @hint
    inc bub_clock
    lda bub_clock
    cmp #48               ; una burbuja de vez en cuando
    bcc @hint
    lda #0
    sta bub_clock
    lda #32
    sta bub_t
    lda py
    sta bub_y
    lda facing
    beq @right
    lda #256-4
    bne @side
@right:
    lda #6
@side:
    jsr probe_x
    lda cx
    sta bub_x
    lda cx+1
    sta bub_x+1
@hint:
    lda hint_t
    beq @done
    dec hint_t
    bne @done
    lda hud_dirty
    ora #HUD_D_HINT
    sta hud_dirty
@done:
    rts

; C=1 si TIDE está nadando. Conserva X.
swimming:
    lda suit
    cmp #S_TIDE
    bne @no
    lda wet
    beq @no
    lda hurt_timer
    bne @no
    sec
    rts
@no:
    clc
    rts

; C=1 si nada y además aprieta hacia un lado.
swim_across:
    jsr swimming
    bcc @done
    lda buttons
    and #BTN_LEFT|BTN_RIGHT
    cmp #1                ; C=1 si hay alguna
@done:
    rts

; Un salto que acaba de empezar en el suelo.
suit_jump:
    lda suit
    cmp #S_TIDE
    bne @leap
    lda wet
    sta kick
    lda #0
    sta grace
    rts
@leap:
    cmp #S_LEAP
    bne @done
    lda buttons
    and #BTN_UP
    beq @done
    lda wet
    bne @done
    lda energy
    cmp #LEAP_COST
    bcc @done             ; sin barra, un salto normal
    sbc #LEAP_COST
    sta energy
    lda #<(-LEAP_VEL)
    sta pvy
    lda #>(-LEAP_VEL)
    sta pvy+1
    lda #1
    sta leaping
    sta leapt
    jmp voice_dirty
@done:
    rts

; Una A nueva que no ha saltado: si el traje la usa, no queda además guardada.
suit_press:
    lda pressed
    and #BTN_A
    beq @no
    lda hurt_timer
    ora grounded
    ora coyote
    bne @no
    ldx suit
    dex
    beq @breeze
    dex
    beq @no               ; LEAP solo salta desde el suelo
    dex
    beq @tide
    dex
    beq @wing
@no:
    rts
@breeze:
    jmp breeze_lift
@tide:
    lda grace
    beq @no
    lda #<(-WET_JUMP)     ; el impulso de siempre, para salir del agua
    sta pvy
    lda #>(-WET_JUMP)
    sta pvy+1
    lda #1
    sta kick
    lda #0
    sta grace
    sta jumpbuf
    lda #SFX_JUMP
    jmp play_sfx
@wing:
    lda wet
    bne @no
    lda energy
    beq @no
    dec energy
    lda #FLY_TIME+1       ; este mismo cuadro ya cuenta uno
    sta fly_t
    lda #1
    sta flying
    lda #0
    sta jumpbuf
    jsr voice_dirty
    lda #SFX_BLADE
    jmp play_sfx

; C=1 si el traje lleva la velocidad horizontal: nadando o volando.
suit_horizontal:
    lda duck
    bne @no
    lda flying
    bne @fly
    jsr swimming
    bcc @no
    lda #<SWIM_VEL
    ldx #>SWIM_VEL
    jsr pad_x
    lda #SWIM_ACCEL
    sta tmp+2
    jsr approach_vx
    sec
    rts
@fly:
    lda #<FLY_VEL
    ldx #>FLY_VEL
    jsr pad_x
    lda tmp
    sta pvx
    lda tmp+1
    sta pvx+1
    sec
    rts
@no:
    clc
    rts

; A, X = velocidad -> tmp = esa hacia donde diga la cruceta, o 0; y la mira hacia allí.
pad_x:
    sta tmp
    stx tmp+1
    lda buttons
    and #BTN_LEFT|BTN_RIGHT
    cmp #BTN_RIGHT
    beq @right
    cmp #BTN_LEFT
    beq @left
    lda #0
    sta tmp
    sta tmp+1
    rts
@right:
    lda #0
    sta facing
    rts
@left:
    lda #1
    sta facing
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
    sta tmp+1
    rts

; A, X = velocidad -> tmp = esa hacia arriba o hacia abajo según la cruceta, o 0.
pad_y:
    sta tmp
    stx tmp+1
    lda buttons
    and #BTN_UP|BTN_DOWN
    cmp #BTN_DOWN
    beq @done
    cmp #BTN_UP
    beq @up
    lda #0
    sta tmp
    sta tmp+1
@done:
    rts
@up:
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
    sta tmp+1
    rts

; C=1 si el traje lleva la velocidad vertical y no hay gravedad que valga.
suit_vertical:
    lda grace
    beq @fly
    dec grace
@fly:
    lda flying
    beq @swim
    lda hurt_timer
    ora wet
    bne @drop
    lda buttons           ; soltar A corta el vuelo
    and #BTN_A
    beq @drop
    dec fly_t
    bne @steer
    lda energy
    beq @drop             ; sin barra, cae
    dec energy
    lda #FLY_TIME
    sta fly_t
    jsr voice_dirty
@steer:
    lda #<FLY_VEL
    ldx #>FLY_VEL
    jsr pad_y
    lda tmp
    sta pvy
    lda tmp+1
    sta pvy+1
    bpl @held
    lda py+1              ; no sube por encima de y = 4
    bmi @ceiling
    bne @held
    lda py
    cmp #6
    bcs @held
@ceiling:
    lda #0
    sta pvy
    sta pvy+1
@held:
    sec
    rts
@drop:
    lda #0
    sta flying
    clc
    rts
@swim:
    jsr swimming
    bcs @in
    rts                   ; C=0
@in:
    lda kick
    beq @paddle
    lda buttons
    and #BTN_DOWN
    bne @ended
    lda pvy+1
    bmi @no               ; el impulso sigue: manda la gravedad
@ended:
    lda #0
    sta kick
@paddle:
    lda #8
    sta grace
    lda #<SWIM_VEL
    ldx #>SWIM_VEL
    jsr pad_y
    lda tmp+1
    bpl @ease
    lda #2                ; en la superficie no sube más: ni salta fuera ni chapotea
    jsr aria_kind
    jsr is_water
    bcs @up
    lda #0
    sta pvy
    sta pvy+1
    sec
    rts
@up:
    lda #<(-SWIM_VEL)
    sta tmp
    lda #>(-SWIM_VEL)
    sta tmp+1
@ease:                    ; pvy se acerca a tmp de SWIM_ACCEL en SWIM_ACCEL
    lda pvy
    sec
    sbc tmp
    sta tmp+2
    lda pvy+1
    sbc tmp+1
    bmi @below
    bne @slower
    lda tmp+2
    cmp #SWIM_ACCEL
    bcc @snap
@slower:
    lda pvy
    sec
    sbc #SWIM_ACCEL
    sta pvy
    lda pvy+1
    sbc #0
    sta pvy+1
    sec
    rts
@below:
    cmp #$FF
    bne @faster
    lda tmp+2
    cmp #256-SWIM_ACCEL
    bcs @snap
@faster:
    lda pvy
    clc
    adc #SWIM_ACCEL
    sta pvy
    lda pvy+1
    adc #0
    sta pvy+1
    sec
    rts
@snap:
    lda tmp
    sta pvy
    lda tmp+1
    sta pvy+1
    sec
    rts
@no:
    clc
    rts

; --------------------------------------------------------- recoger y avisar
level_suit:               ; A = el traje que da este nivel
    lda world
    cmp #4
    beq @tide
    cmp #6
    beq @wing
    lda #S_LEAP
    rts
@tide:
    lda #S_TIDE
    rts
@wing:
    lda #S_WING
    rts

suit_bits: .byte 1, 2, 4, 8

; C=1 si ya tiene el traje de este nivel. Cambia A y X.
suit_owned:
    jsr level_suit
    tax
    lda suit_bits-1,x
    and suits
    cmp #1
    rts

; El sabueso: se lo pone en el acto, con la barra llena.
suit_take:
    ldx #V_CRIMSON
    jsr voice_set
    jsr level_suit
    sta suit
    tax
    lda suit_bits-1,x
    ora suits
    sta suits
    jsr voice_look
    jsr energy_fill
    jsr hint_start
    lda #SFX_POWER
    jmp play_sfx

hint_start:
    lda #HINT_TIME
    sta hint_t
    bne hint_dirty
hint_stop:
    lda hint_t
    beq hint_done
    lda #0
    sta hint_t
hint_dirty:
    lda hud_dirty
    ora #HUD_D_HINT
    sta hud_dirty
hint_done:
    rts

; Fila 2, columnas 2 a 27: cómo se usa el traje; acabado el aviso, en blanco y vuelve lo de siempre.
HINT_W = 26
hud_hint:
    lda hud_dirty
    and #~HUD_D_HINT
    sta hud_dirty
    lda #$20
    ldx #$42
    ldy #HINT_W
    jsr vram_open
    lda hint_t
    beq @clear
    ldx suit
    beq @clear
    lda hint_at-1,x
    tax
    ldy #HINT_W
@letter:
    lda hint_text,x
    jsr hud_char
    jsr vram_put
    inx
    dey
    bne @letter
    rts
@clear:
    lda hud_dirty
    ora #HUD_D_STATUS|HUD_D_VOICE
    sta hud_dirty
    ldx #HINT_W
    jmp blanks

hint_at: .byte 0, HINT_W, HINT_W*2, HINT_W*3
hint_text:
    .text "A IN THE AIR - WIND LIFT  "
    .text "UP AND A - HIGH JUMP      "
    .text "SWIM ANY WAY IN WATER     "
    .text "HOLD A IN THE AIR - FLY   "

; ------------------------------------------------------------------- dibujo
; La ráfaga, la burbuja y las alas, detrás de Aria.
draw_suit:
    lda dead_timer
    beq @puff
    rts
@puff:
    lda puff_t
    beq @bubble
    lda puff_x
    sec
    sbc #3
    sta cx
    lda puff_x+1
    sbc #0
    sta cx+1
    lda puff_y
    jsr @puff_piece
    lda puff_x
    clc
    adc #5
    sta cx
    lda puff_x+1
    adc #0
    sta cx+1
    lda puff_y
    clc
    adc #5
    jsr @puff_piece
@bubble:
    lda bub_t
    beq @wings
    lda bub_x
    sta cx
    lda bub_x+1
    sta cx+1
    lda bub_y
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    lda #<ms_bubble
    ldx #>ms_bubble
    jsr @draw
@wings:
    lda flying
    beq @done
    lda #13               ; una a cada lado, asomando por encima de los hombros
    ldy #10
    jsr around_aria
    jsr @wing
    lda #256-13
    ldy #10
    jsr around_aria
    lda #$40
    sta spr_flip
@wing:
    lda frame
    and #8
    bne @down
    lda #<ms_wing0
    ldx #>ms_wing0
    bne @draw
@down:
    lda #<ms_wing1
    ldx #>ms_wing1
@draw:
    sta ptr
    stx ptr+1
    jmp draw_metasprite
@puff_piece:
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    lda #<ms_gale
    ldx #>ms_gale
    jmp @draw
@done:
    rts

; El impulso de BREEZE, una vez por salto.
breeze_lift:
    lda wet
    ora lifted
    ora leapt             ; cambiando de traje en el aire, no se suma al salto de LEAP
    bne @no
    ldy #1
    lda pvy+1             ; subiendo, en lo más alto o recién empezada la caída
    bmi @lift
    cmp #BREEZE_LATE
    bcs @no
    iny                   ; cayendo avanza aún menos: si no, cruzaría un foso de más
@lift:
    sty lifted
    ldx #0                ; llega siempre a la misma altura: cuanto más abajo esté, más fuerte es
    lda py+1
    bne @top
    lda jump_y
    sec
    sbc py
    bcc @from
    lsr a
    lsr a
    lsr a
    tax
    cpx #BREEZE_STEPS
    bcc @from
@top:
    ldx #BREEZE_STEPS-1
@from:
    lda breeze_lo,x
    sta pvy
    lda breeze_hi,x
    sta pvy+1
    lda #0
    sta pvx
    sta pvx+1
    sta run_timer
    sta jumpbuf
    lda #12
    sta puff_t
    lda px
    sta puff_x
    lda px+1
    sta puff_x+1
    lda py
    clc
    adc #PH-6
    sta puff_y
    lda #SFX_BLADE
    jmp play_sfx
@no:
    rts

; el impulso de BREEZE según lo que haya subido ya, de 8 en 8 px: le faltan 88, 80... hasta 40
breeze_lo: .byte <(-$0634), <(-$05EB), <(-$059D), <(-$054B), <(-$04F3), <(-$0495), <(-$042F)
breeze_hi: .byte >(-$0634), >(-$05EB), >(-$059D), >(-$054B), >(-$04F3), >(-$0495), >(-$042F)
BREEZE_STEPS = 7
