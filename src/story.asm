; Lo que se mueve en cada escena. tick_<escena> se llama una vez por cuadro, con sc_t = cuadros que lleva puesta.
; En intro1, intro2 e intro3 los tiempos van en medios cuadros (sc_t / 2) para que quepan en un byte.

st_i   = story_vars+0
st_age = story_vars+1
march  = story_vars+2      ; intro5: cuánto ha avanzado el desfile (0 a 319)
v_i    = story_vars+4      ; índice de bucle: figure cambia X e Y
v_x    = story_vars+5

; A = sc_t / 2
story_half:
    lda sc_t+1
    lsr a
    lda sc_t
    ror a
    rts

; A = efecto, solo en el primer cuadro del medio cuadro en que st_age = 0
story_cue:
    ldy st_age
    bne @no
    tay
    lda sc_t
    lsr a
    bcs @no
    tya
    jmp play_sfx
@no:
    rts

; ---- intro1: cantan por turnos, de izquierda a derecha, y Aria la última

NOTE_LIFE = 36            ; medios cuadros que dura cada nota

tick_intro1:
    lda #$40              ; Aria mira hacia las otras
    sta spr_flip
    lda #192
    ldx #128
    ldy #P_idle0
    jsr aria_figure
    lda #5
    sta st_i
@next:
    jsr story_half
    ldx st_i
    sec
    sbc i1_note_start,x
    bcc @skip
    cmp #NOTE_LIFE
    bcs @skip
    sta st_age
    lda i1_note_sfx,x
    jsr story_cue
    ldx st_i
    lda st_age
    cmp #24
    lda i1_note_color,x      ; al final se apaga: un tono menos y parpadea
    bcc @bright
    sbc #$10
@bright:
    pha
    lda i1_note_slot,x
    tax
    pla
    jsr scene_color
    lda st_age
    cmp #24
    bcs @fading
    ldx st_i              ; la boca, abierta mientras sostiene la nota
    lda i1_mouth_y,x
    pha
    lda i1_mouth_x,x
    tax
    pla
    ldy #intro1.MS_mouth
    jsr note_figure
    jmp @note
@fading:
    cmp #30
    bcc @note
    lda sc_t
    and #4
    bne @skip
@note:
    ldx st_i
    lda i1_note_pal,x
    sta spr_pal
    ldy i1_note_fig,x
    lda #112
    sec
    sbc st_age
    pha
    lda i1_note_x,x
    tax
    pla
    jsr note_figure
@skip:
    dec st_i
    bpl @next
    rts

; X = x, A = y: figure los quiere al revés
note_figure:
    stx tmp
    tax
    lda tmp
    jmp figure

i1_note_start: .byte 35, 55, 75, 95, 115, 135
i1_note_sfx:   .byte SFX_NOTE1+1, SFX_NOTE1+2, SFX_NOTE1+3, SFX_NOTE1+4, SFX_NOTE1+5, SFX_NOTE1+1   ; re menor, como la música
i1_note_color: .byte $27, $21, $2A, $38, $12, $16
i1_note_slot:  .byte 21, 22, 23, 25, 26, 27
i1_note_fig:   .byte intro1.MS_note_a, intro1.MS_note_b, intro1.MS_note_c, intro1.MS_note_a, intro1.MS_note_b, intro1.MS_note_c
i1_note_pal:   .byte 1, 1, 1, 2, 2, 2
i1_note_x:     .byte 36, 68, 100, 132, 164, 200
i1_mouth_x:    .byte 39, 71, 103, 135, 167, 195
i1_mouth_y:    .byte 133, 133, 133, 133, 133, 138

; ---- intro2: el Maestro marca el compás y, con la tercera línea, el órgano despierta

; STEAM_AT, en medios cuadros, lo calcula tools/scenes.py: poco después de que empiece la tercera línea
tick_intro2:
    lda sc_t              ; un golpe de batuta cada 32 cuadros
    and #32
    beq @up
    ldy #intro2.MS_maestro_b
    bne @draw
@up:
    ldy #intro2.MS_maestro_a
@draw:
    lda #104
    ldx #96
    jsr figure
    jsr story_half
    sec
    sbc #STEAM_AT
    bcc @done
    sta st_age
    lda #SFX_WHIRL
    jsr story_cue
    lda #3
    sta st_i
@puff:
    ldx st_i
    lda st_age
    sec
    sbc i2_puff_delay,x
    bcc @skip
    and #31
    lsr a                 ; sube 16 puntos y vuelve a salir
    sta tmp
    lda i2_puff_y,x
    sec
    sbc tmp
    pha
    lda i2_puff_x,x
    tax
    pla
    ldy #intro2.MS_puff
    jsr note_figure
@skip:
    dec st_i
    bpl @puff
@done:
    rts

i2_puff_x:     .byte 8, 40, 200, 232   ; los tubos bajos: por encima de la línea 24 no se pinta
i2_puff_y:     .byte 52, 38, 38, 52
i2_puff_delay: .byte 8, 0, 4, 12

; ---- intro3: cinco luces bajan una por una a los pechos y luego laten juntas

FALL = 20                 ; medios cuadros de caída
LAST_IN = 40+4*22+FALL    ; cuando entra la quinta

tick_intro3:
    lda #4
    sta st_i
@next:
    jsr story_half
    ldx st_i
    sec
    sbc i3_light_start,x
    bcc @skip
    cmp #FALL
    bcs @in
    asl a                 ; y = 4 + 3 por cuadro
    sta tmp
    lda sc_t
    and #1
    ora tmp
    sta tmp
    asl a
    adc tmp
    adc #4
    sta st_age
    jsr light_color
    jsr light_draw
    lda sc_t              ; estela que parpadea
    lsr a
    bcc @skip
    lda st_age
    sec
    sbc #18
    bcc @skip
    sta st_age
    jsr light_draw
    jmp @skip
@in:
    sbc #FALL
    sta st_age
    lda #SFX_CRYSTAL
    jsr story_cue
    lda #124
    sta st_age
    jsr light_color
    jsr light_draw
@skip:
    dec st_i
    bpl @next
    rts

light_color:
    jsr story_half
    ldx st_i
    cmp #LAST_IN
    bcc @bright
    and #32               ; laten despacio: 64 cuadros cada tono
    beq @bright
    lda i3_light_rgb,x
    sec
    sbc #$10
    bne @set
@bright:
    lda i3_light_rgb,x
@set:
    pha
    lda i3_light_slot,x
    tax
    pla
    jmp scene_color

; la luz st_i a la altura st_age
light_draw:
    ldx st_i
    lda i3_light_pal,x
    sta spr_pal
    ldy i3_light_fig,x
    lda i3_light_x,x
    ldx st_age
    jmp figure

i3_light_start: .byte 40, 62, 84, 106, 128
i3_light_x:     .byte 28, 76, 124, 172, 220
i3_light_rgb:   .byte $27, $21, $2A, $38, $12
i3_light_slot:  .byte 17, 18, 21, 22, 26
i3_light_pal:   .byte 0, 0, 1, 1, 2
i3_light_fig:   .byte intro3.MS_light_a, intro3.MS_light_b, intro3.MS_light_a, intro3.MS_light_b, intro3.MS_light_b

; ---- intro4

tick_intro4:              ; se aleja andando; oye la risa, se para, mira atrás y sigue
    lda sc_t
    ldy sc_t+1
    bne @resume
    cmp #120
    bcc @walk
    cmp #252
    bcs @resume
    ldx #0                ; parada
    cmp #150
    bcc @stand
    cmp #228
    bcs @stand
    ldx #$40              ; mira atrás, hacia el castillo
@stand:
    stx spr_flip
    ldy #P_idle0
    ldx #128
    lda #160
    jsr aria_figure
    jmp laugh
@resume:                  ; lo andado = sc_t menos los 132 cuadros de la parada
    sec
    sbc #132
    bcs @walk
    dey
@walk:                    ; Y:A = lo andado; avanza 1 px cada 2 cuadros
    sta tmp
    sty tmp+1
    lsr tmp+1
    ror a
    clc
    adc #100
    sta v_x
    lda tmp
    lsr a
    lsr a
    lsr a
    and #3
    clc
    adc #P_walk0
    tay
    ldx #128
    lda v_x
    jsr aria_figure

laugh:                    ; las ventanas parpadean (color 3 de bg1) y suben tres carcajadas
    ldy #$3C
    lda sc_t+1
    bne @lights
    lda sc_t
    sec
    sbc #96
    bcc @lights
    cmp #136
    bcs @lights
    ldy #$28
    and #8
    beq @lights
    ldy #$0F
@lights:
    tya
    ldx #7
    jsr scene_color
    lda sc_t+1
    bne @done
    lda #3
    sta v_i
@ha:
    ldx v_i
    lda sc_t
    sec
    sbc ha_from,x
    cmp #56               ; antes de tiempo da la vuelta y queda por encima
    bcs @next
    lsr a
    lsr a
    sta tmp
    lda ha_y,x
    sec
    sbc tmp
    tay
    lda ha_x,x
    pha
    tya
    tax
    ldy #intro4.MS_ha
    pla
    jsr figure
@next:
    dec v_i
    bpl @ha
@done:
    rts
ha_from: .byte 96, 120, 144, 168
ha_x:    .byte 96, 24, 72, 112
ha_y:    .byte 64, 56, 40, 72

; ---- intro5: cinco guardias a 64 px unos de otros en una vuelta de 320, así que siempre hay 8 sprites en una línea

tick_intro5:
    lda sc_t
    lsr a
    bcs @draw             ; 1 px cada 2 cuadros
    inc march
    bne @wrapped
    inc march+1
@wrapped:
    lda march
    cmp #<320
    lda march+1
    sbc #>320
    bcc @draw
    lda #0
    sta march
    sta march+1
@draw:
    lda #4
    sta v_i
@next:
    ldx v_i
    lda march_x,x
    sec
    sbc march
    tay
    lda march_xh,x
    sbc march+1
    bpl @place
    cmp #$FF
    bne @wrap
    cpy #<-16             ; hasta -16 aún asoma por la izquierda
    bcs @place
@wrap:
    pha
    tya
    clc
    adc #<320
    tay
    pla
    adc #>320
@place:
    sta spr_x+1
    sty v_x
    ldy #intro5.MS_guard0
    lda sc_t              ; todos con el mismo paso
    and #16
    beq @step
    iny
@step:
    ldx #128
    lda v_x
    jsr figure
    dec v_i
    bpl @next
    lda #0
    sta spr_x+1
    rts
march_x:  .byte <0, <64, <128, <192, <256
march_xh: .byte >0, >64, >128, >192, >256

; ---- intro6

tick_intro6:              ; la cámara sube por la torre, 1 px por cuadro, y entra la música del título
    lda sc_t
    ora sc_t+1
    bne @climb
    lda #MUS_TITLE
    jsr play_music
@climb:
    lda sc_t+1
    bne @top
    lda #240
    sec
    sbc sc_t
    bcs @set
@top:
    lda #0
@set:
    sta sc_y
    lda sc_t              ; el viento: cuadros 0, 1, 2, 1
    lsr a
    lsr a
    lsr a
    and #3
    tax
    ldy wind_ms,x
    lda #$40              ; mira hacia el castillo
    sta spr_flip
    ldx #80
    lda #156
    jmp figure
wind_ms: .byte intro6.MS_aria0, intro6.MS_aria1, intro6.MS_aria2, intro6.MS_aria1

; ---- voice: la voz sale del Centinela (40), sube (-96), cruza (-164), baja a Aria (-216) y la tiñe
V_OUT  = 40
V_IN   = 216
ARIA_X = 52

tick_voice:
    lda sc_t
    ora sc_t+1
    bne @run
    lda sc_tint
    ldx #11               ; la luz del pecho abierto
    jsr scene_color
    ldx #26               ; la cantora y las chispas
    jsr scene_color
@run:
    lda sc_t+1
    beq @early
    jmp @after
@early:
    lda sc_t
    cmp #V_IN
    bcs @in
    cmp #V_OUT
    bcc @inside
    cmp #72
    bne @fly
    lda sc_tint
    and #$0F              ; queda un rescoldo oscuro del mismo tono
    ldx #11
    jsr scene_color
@fly:
    lda #2                ; la cantora y dos chispas que la siguen
    sta v_i
@trail:
    lda v_i
    asl a
    asl a
    asl a
    asl a
    sta tmp
    lda sc_t
    sec
    sbc tmp
    cmp #V_OUT
    bcc @skip
    jsr voice_at
    ldy v_i
    bne @spark
    pha
    lda sc_t
    lsr a
    lsr a
    lsr a
    lsr a
    and #1
    clc
    adc #voice.MS_singer0
    tay
    pla
    jsr figure
    jmp @skip
@spark:
    clc
    adc #4
    pha
    txa
    clc
    adc #8
    tax
    pla
    ldy #voice.MS_spark
    jsr figure
@skip:
    dec v_i
    bpl @trail
    jmp @still
@inside:
    and #16               ; late en el pecho antes de salir
    beq @still
    lda #$30
    bne @beat
@still:
    lda sc_t
    cmp #V_OUT
    bcs @aria
    lda sc_tint
@beat:
    ldx #11
    jsr scene_color
    jmp @aria
@in:
    bne @after
    lda sc_tint
    ldx #18               ; vestido y pelo
    jsr scene_color
    lda #SFX_POWER
    jsr play_sfx
@after:                   ; chispas que suben alrededor de ella
    lda #3
    sta v_i
@rise:
    ldx v_i
    txa
    asl a
    asl a
    asl a
    asl a
    adc sc_t
    and #63
    sta tmp
    lda #120
    sec
    sbc tmp
    tay
    lda rise_x,x
    pha
    tya
    tax
    pla
    ldy #voice.MS_spark
    jsr figure
    dec v_i
    bpl @rise
@aria:
    lda sc_t              ; respira
    and #32
    beq @pose
    lda #P_idle1-P_idle0
@pose:
    clc
    adc #P_idle0
    tay
    ldx #96
    lda #ARIA_X
    jmp aria_figure
rise_x: .byte ARIA_X-10, ARIA_X+26, ARIA_X-2, ARIA_X+18

; A = cuadro (40 a 215) -> A = x, X = y de la voz en ese momento
voice_at:
    cmp #96
    bcs @cross
    eor #$FF              ; sube: y = 96 - (t - 40)
    sec
    adc #136
    tax
    lda #192
    rts
@cross:
    cmp #164
    bcs @down
    sbc #95               ; C=0: resta 96
    asl a
    eor #$FF
    sec
    adc #192              ; x = 192 - 2 (t - 96)
    ldx #40
    rts
@down:
    sbc #124              ; y = 40 + (t - 164)
    tax
    lda #ARIA_X+4
    rts
