; The Heart: cambia de voz cada cuatro latidos (anillo, cuerdas, latido y, furioso, cinco voces). Vacía la barra, se
; vuelve invisible y solo le hiere la voz que vence a su color.
HIT_X     = 2
HIT_Y     = 4
HIT_W     = 28
HIT_H     = 44            ; 92..136: un disparo de pie (y 158) pasa por debajo
TOUCH_X   = 6
TOUCH_Y   = 10
TOUCH_W   = 20
TOUCH_H   = 32
TOUCH_DMG = 4
HURT      = 4             ; con la tercera fase por delante: con 7 el robot torpe no ganaba nunca
STAND     = BOSS_FLOOR - 48

B_REST    = 2             ; late
B_RING    = 3
B_STRINGS = 4
B_PULSE   = 5
B_FIVE    = 6
B_FADE    = 7             ; tercera fase: se desvanece, no está, avisa y vuelve
B_GONE    = 8
B_WARN    = 9
B_SHOWN   = 10
FADE      = 24
GONE      = 102           ; con el aviso, 150 cuadros sin estar
WARN      = 48
CAP       = 10            ; lo que aguanta cada aparición (en EASY, 8): cae a la quinta en las tres
HIDDEN    = >(MAX_CAM+512); el byte alto de boss_x cuando no está: ni cajas ni rayo
HINT_VOICE = 6            ; hint_text, en suits.asm
DIF_EASY  = 1
DIF_HARD  = 2

BOSS_X    = 112
BOSS_Y    = 88
CENTER_X  = 124           ; de donde salen las notas (su esquina)
CENTER_Y  = 104
REST_CALM = 60
REST_FURY = 30
BEAT      = 60            ; un latido
VOICE_LEN      = 4*BEAT        ; cuánto dura cada voz
FLASH     = 24            ; aviso del cambio
N_NOTES     = 8
SLOT      = 18            ; 8 notas y un hueco, cada 18 px: entre dos no cabe Aria
RING_GO   = 48            ; se van a su sitio
RING_DROP = 80            ; y caen
MARK_END  = 92
RING_LEN  = 124
FIVE_2    = 120           ; el segundo anillo
VIBRATE   = 36
TENSE     = 20
STR_END   = VIBRATE+TENSE+4
SHRINK    = 30
PULSE_LEN = 100
WAVE_V    = $0200
ROWS      = 9             ; las cuerdas, filas 2 a 10: el clavijero no se toca

EB_NOTE   = EB_OWN
EB_HWAVE  = EB_OWN + 1

.assert (MAX_CAM & $FF) == 0
.assert SLOT == 18            ; slot_x multiplica por 18

t          = level_vars+0      ; cuadros de ataque
gap        = level_vars+1      ; hueco del anillo, 0..8
left       = level_vars+2      ; x de la primera posición
beat_t     = level_vars+3
turn_t     = level_vars+4
scol       = level_vars+5      ; 3 columnas
sdir       = level_vars+8
painted    = level_vars+9      ; bit k: la cuerda k no está como estaba
gap2       = level_vars+10
note_i     = level_vars+11
k          = level_vars+12
gap_now    = level_vars+13     ; el hueco del anillo que sale
atk        = level_vars+14     ; el ataque en marcha de la tercera fase, o 0
attacked   = level_vars+15     ; ya ha atacado en este rato
spot       = level_vars+16     ; 0..4: dónde reaparece
floor_hp   = level_vars+17     ; la barra no baja de aquí en esta aparición
told       = level_vars+18
alt        = level_vars+20     ; cuerdas y latido, por turnos
hurry      = level_vars+22     ; pasos de tempo que faltan al reanudar en una fase ya empezada
kept       = level_vars+32     ; lo que había en las 3 columnas, 10 filas cada una

calm:     .byte B_RING, B_STRINGS, B_PULSE
fury:     .byte B_FIVE, B_STRINGS, B_PULSE, B_RING, B_STRINGS, B_PULSE
; las ocho del círculo (radio 30), de izquierda a derecha
ring_dx:   .byte <(-30), <(-21), <(-21), 0, 0, 21, 21, 30
ring_dy:   .byte 0, <(-21), 21, <(-30), 30, <(-21), 21, 0
; sp3 de cada voz (FIRE, ICE, WIND, THUNDER, WATER)
voices:    .byte $06,$16,$26, $0C,$2C,$3C, $0A,$1A,$2A, $07,$28,$38, $02,$12,$22
bit_of:    .byte 1, 2, 4
spot_x:    .byte 16, 64, 112, 160, 208
glint_x:  .byte 12, 2, 22
glint_y:  .byte 6, 30, 30
glass:     .byte $0F, $06, $16      ; sp2: cristal rojo
stone:     .byte $07, $17, $27      ; bg1: el fondo de la arena, apagado para que se vea lo que hiere

bank_start:
    lda #V_FIRE
    sta boss_elem
    lda #$0F
    jsr boss_sky
    jsr paint_glass
    ldx #2
@stone:
    lda stone,x
    sta pal_target+5,x
    sta pal_buf+5,x
    dex
    bpl @stone
    jsr paint_voice
    lda #<(MAX_CAM+BOSS_X)
    sta boss_x
    lda #>(MAX_CAM+BOSS_X)
    sta boss_x+1
    lda #BOSS_Y
    sta boss_y
    lda #0
    sta boss_y+1
    lda #1
    sta boss_more
    ldx boss_part         ; aquí llega la fase en la que murió: 0 la primera, 1 la segunda, 2 la tercera
    lda #0
    sta boss_part
    stx hurry             ; un paso de tempo por fase pasada; se dan cuando la música ya suena
    dex
    bmi @first
    beq @second
    dec boss_more
    jmp third_start
@second:
    inc boss_rage
    ldx boss_rage_at
    dex
    stx boss_hp           ; con la barra que quedaba al enfurecerse
@first:
    rts

paint_glass:
    ldx #2
@each:
    lda glass,x
    sta pal_target+25,x
    sta pal_buf+25,x
    dex
    bpl @each
    lda #1
    sta pal_dirty
    rts

; La tercera fase: barra llena, sin white y solo la voz que vence
third_start:
    lda #1
    sta boss_part
    sta boss_weak
    lda #2
    sta boss_rage
    lda #0
    sta white
    sta atk
    lda max_hp             ; la vida también vuelve entera
    sta hp
    lda #48
    jsr boss_life
    lda hud_dirty
    ora #HUD_D_STATUS|HUD_D_VOICE
    sta hud_dirty
    jmp voice_look

; Con la barra vacía (B_RAGE): se raja y se apaga, y nada hace daño
crack:
    lda #0
    sta boss_touch
    lda boss_part
    bne @going
    jsr third_start
@going:
    lda #$0F
    jsr boss_sky           ; el motor hace parpadear el cielo: aquí, negro
    lda boss_timer
    cmp #30
    bcs @done
    lda #$00
    sta pal_target+26
    sta pal_buf+26
    sta pal_target+29
    sta pal_buf+29
    sta pal_target+30
    sta pal_buf+30
    lda #$10
    sta pal_target+27
    sta pal_buf+27
    sta pal_target+31
    sta pal_buf+31
@done:
    rts

; La vidriera, del color de boss_elem
paint_voice:
    lda boss_elem
    sec
    sbc #V_FIRE
    sta tmp
    asl a
    adc tmp
    tay
    ldx #0
@each:
    lda voices,y
    sta pal_target+29,x
    sta pal_buf+29,x
    iny
    inx
    cpx #3
    bne @each
    lda #1
    sta pal_dirty
    rts

bank_tick:
    lda boss_state
    beq @done
    bpl @live
    cmp #B_RAGE
    bne @over
    lda boss_more
    bne @over
    jsr crack
@over:
    jmp restore_all        ; cambio de fase o vencido: las cuerdas, a su sitio
@live:
    lda hurry
    beq @tempo
    dec mus_tempo
    dec hurry
@tempo:
    jsr wheel
    ldx #TOUCH_DMG         ; mientras late, saltar debajo de él no hace daño: es como se esquiva
    lda boss_state
    cmp #B_PULSE
    bne @touch
    ldx #0
@touch:
    stx boss_touch
    lda boss_state
    cmp #B_FADE
    bcc @two
    jmp third
@two:
    cmp #B_REST
    beq @rest
    cmp #B_RING
    beq @ring
    cmp #B_STRINGS
    beq @strings
    cmp #B_PULSE
    beq @pulse
    cmp #B_FIVE
    beq @five
    dec boss_timer         ; B_INTRO: se forma
    bne @done
    lda #REST_CALM
    jmp to_rest
@rest:
    jmp rest
@ring:
    jmp ring_state
@five:
    jmp five_state
@strings:
    jmp strings
@pulse:
    jmp pulse
@done:
    rts

; La rueda de voces y el latido
wheel:
    inc beat_t
    lda beat_t
    cmp #BEAT
    bcc @turn
    lda #0
    sta beat_t
@turn:
    lda boss_part
    bne @done              ; en la tercera fase el color lo dice cada aparición
    inc turn_t
    lda turn_t
    cmp #VOICE_LEN
    bcs @change
    cmp #VOICE_LEN-FLASH
    bcc @done
    and #7
    beq @white
    cmp #4
    bne @done
    jmp paint_voice
@white:
    lda #$30
    ldx #2
@w:
    sta pal_target+29,x
    sta pal_buf+29,x
    dex
    bpl @w
    lda #1
    sta pal_dirty
@done:
    rts
@change:
    lda #0
    sta turn_t
    ldx boss_elem
    inx
    cpx #V_WATER+1
    bcc @set
    ldx #V_FIRE
@set:
    stx boss_elem
    jsr paint_voice
    lda #SFX_BELL
    jmp play_sfx

; A = cuadros latiendo antes del siguiente ataque
to_rest:
    sta boss_timer
    lda #B_REST
    sta boss_state
    rts

rest_time:
    lda boss_part
    beq @bar
    lda #0                 ; en la tercera fase solo se acaba el ataque
    sta atk
    rts
@bar:
    lda boss_rage
    bne @fury
    lda #REST_CALM
    bne to_rest
@fury:
    lda #REST_FURY
    bne to_rest

rest:
    jsr restore_all
    lda pal_target         ; la furia deja el cielo rojo
    cmp #$0F
    beq @dark
    lda #$0F
    jsr boss_sky
@dark:
    lda boss_part
    beq @song
    jmp vanish
@song:
    lda boss_rage
    beq @wait
    lda white
    bne @wait
    inc white              ; Aria canta con las cinco voces
    lda #$30               ; y se ve ya: el motor solo la pinta al cambiar de voz
    sta pal_target+18
    sta pal_buf+18
    sta pal_dirty
    lda #SFX_BLAST
    jsr play_sfx
    lda #HINT_OWN
    jsr hint_show
@wait:
    dec boss_timer
    bne @done
    ldy boss_attack
    lda boss_rage
    beq @calm
    lda fury,y
    ldx #6
    bne @pick
@calm:
    lda calm,y
    ldx #3
@pick:
    sta tmp+6
    stx tmp+7
    cmp #B_RING
    beq @alone
    cmp #B_FIVE
    bne @go
@alone:                    ; el anillo son las 8 balas: sale entero o no sale
    ldx #MAX_BULLET-1
@busy:
    lda e_type,x
    bne @hold
    dex
    bpl @busy
@go:
    inc boss_attack
    lda boss_attack
    cmp tmp+7
    bcc @keep
    lda #0
    sta boss_attack
@keep:
    lda #0
    sta t
    lda tmp+6
    sta boss_state
    lda #SFX_ALERT
    jmp play_sfx
@hold:
    inc boss_timer
@done:
    rts

; ---------------------------------------------------------- tercera fase
vanish:
    lda #B_FADE
    sta boss_state
    lda #FADE
    sta boss_timer
    lda #HIDDEN
    sta boss_x+1
    lda #0
    sta boss_flash
    jsr paint_glass        ; tras apagarse en el cambio de fase
    jsr paint_voice
    lda #SFX_SHARD
    jmp play_sfx

; X = el ataque que empieza
begin:
    stx atk
    inc attacked
    lda #0
    sta t
    lda #SFX_ALERT
    jmp play_sfx

attack:
    ldx atk
    beq @done
    cpx #B_RING
    bne @other
    jmp ring_state
@other:
    cpx #B_STRINGS
    bne @waves
    jmp strings
@waves:
    jmp pulse
@done:
    rts

third:
    jsr attack
    lda boss_state
    cmp #B_SHOWN
    bne @hidden
    jmp shown
@hidden:
    cmp #B_GONE
    bne @count
    lda attacked
    ora atk                ; el ataque de la aparición puede no haber acabado
    bne @count
    jsr in_air             ; ni sus balas: dos ataques a la vez no dejan sitio
    bne @count
    inc alt
    ldx #B_STRINGS
    lda alt
    and #1
    bne @begin
    ldx #B_PULSE
@begin:
    jsr begin
@count:
    dec boss_timer
    bne @done
    lda boss_state
    cmp #B_GONE
    beq warn
    bcs show
    lda #B_GONE
    sta boss_state
    lda #GONE
    sta boss_timer
    lda #0
    sta attacked
@done:
    rts

warn:
    jsr choose_spot
    jsr random             ; otro color: nunca dos veces seguidas el mismo
    and #3
    sec
    adc boss_elem
    cmp #V_WATER+1
    bcc @elem
    sbc #V_WATER
@elem:
    sta boss_elem
    jsr paint_voice
    ldx spot
    lda spot_x,x
    sta boss_x             ; el alto sigue fuera hasta que aparezca
    lda #B_WARN
    sta boss_state
    lda #WARN
    sta boss_timer
    lda #SFX_BELL
    jmp play_sfx

show:
    lda #>MAX_CAM
    sta boss_x+1
    lda #B_SHOWN
    sta boss_state
    jsr shown_time
    sta boss_timer
    lda #0
    sta attacked
    lda #CAP
    ldx dif
    cpx #DIF_EASY
    bne @cap
    lda #CAP-2
@cap:
    sta tmp
    lda boss_hp
    sec
    sbc tmp
    bcs @floor
    lda #0
@floor:
    sta floor_hp
    lda #SFX_PIPE
    jmp play_sfx

shown_time:
    lda dif
    cmp #DIF_EASY
    bne @hard
    lda #200
    rts
@hard:
    cmp #DIF_HARD
    bne @normal
    lda #120
    rts
@normal:
    lda #180
    rts

shown:
    lda boss_weak          ; el motor lo sube cuando la voz no es la que vence
    cmp #2
    bcc @bar
    lda #1
    sta boss_weak
    lda told
    bne @bar
    inc told
    lda #HINT_VOICE
    jsr hint_show
@bar:
    lda floor_hp
    beq @attack            ; la última: cae
    cmp boss_hp
    bcc @attack
    sta boss_hp
    lda frame              ; ya no se le puede quitar más: parpadea
    and #2
    ora #8
    sta boss_flash
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
@attack:
    lda attacked
    ora atk
    bne @count
    jsr shown_time         ; a mitad, el anillo
    lsr a
    cmp boss_timer
    bcc @count
    jsr in_air
    bne @count
    ldx #B_STRINGS         ; a mitad, lo que no tocó estando invisible: cuerdas tras el latido, anillo tras las cuerdas
    lda alt
    and #1
    beq @mid
    ldx #B_RING
@mid:
    jsr begin
@count:
    dec boss_timer
    bne @done
    jmp vanish
@done:
    rts

; Z=0 si queda alguna bala en el aire
in_air:
    ldx #MAX_BULLET-1
    lda #0
@each:
    ora e_type,x
    dex
    bpl @each
    cmp #0
    rts

; Uno de los cinco sitios, a más de 48 px de Aria y no el de antes
choose_spot:
    lda px
    clc
    adc #5
    sta k
    jsr random
    and #7
    cmp #5
    bcc @from
    sbc #5
@from:
    tax
@try:
    cpx spot
    beq @next
    lda spot_x,x
    clc
    adc #16
    sec
    sbc k
    bcs @abs
    eor #$FF
    adc #1
@abs:
    cmp #49
    bcs @good
@next:
    inx
    cpx #5
    bcc @try
    ldx #0
    beq @try
@good:
    stx spot
    rts

; ---------------------------------------------------------- anillo
ring_state:
    lda t
    jsr ring
    inc t
    lda t
    cmp #RING_LEN
    bcc @done
    jmp rest_time
@done:
    rts

five_state:
    lda t
    cmp #FIVE_2
    bcs @second
    jsr ring
    jmp @count
@second:
    sec
    sbc #FIVE_2
    jsr ring
@count:
    inc t
    lda t
    cmp #FIVE_2+RING_LEN
    bcc @done
    jmp rest_time
@done:
    rts

; A = cuadro del anillo
ring:
    cmp #0
    beq @birth
    cmp #RING_GO
    bne @not_go
    jmp @go
@not_go:
    cmp #RING_DROP
    beq @drop
    rts
@birth:
    lda t
    bne @second
    jsr choose_gap
    jsr beside             ; y ya se sabe cuál será el segundo
    lda gap
    jmp @spawn
@second:
    lda gap2
@spawn:
    sta gap_now
    lda #0
    sta note_i
@note:
    ldy note_i
    lda #CENTER_X
    clc
    adc ring_dx,y
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #CENTER_Y          ; nacen ya en círculo: juntas en el centro serían 8 en una línea
    clc
    adc ring_dy,y
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+1
    sta tmp+2
    sta tmp+3
    lda #EB_NOTE
    jsr ebullet_spawn
    inc note_i
    lda note_i
    cmp #N_NOTES
    bne @note
    lda #SFX_PIPE
    jmp play_sfx
@drop:
    ldx #N_NOTES-1
@fall:
    lda #0
    sta e_vxl,x
    sta e_vxh,x
    sta e_vyl,x
    lda #4
    sta e_vyh,x
    dex
    bpl @fall
    lda #SFX_SHARD
    jmp play_sfx
@go:                       ; cada una a su posición en 32 cuadros: v = distancia * 8
    ldx #N_NOTES-1
@aim:
    txa
    cmp gap_now
    bcc @slot
    adc #0                 ; C=1: salta el hueco
@slot:
    jsr slot_x
    sec
    sbc e_x,x
    sta tmp
    lda #0
    sbc #0
    sta tmp+1
    ldy #3
@eight:
    asl tmp
    rol tmp+1
    dey
    bne @eight
    lda tmp
    sta e_vxl,x
    lda tmp+1
    sta e_vxh,x
    dex
    bpl @aim
    rts

; A = posición 0..8 -> A = x de su nota en la arena. Cambia tmp.
slot_x:
    sta tmp
    asl a
    asl a
    asl a
    adc tmp                ; x 9
    asl a
    adc left
    adc #SLOT/2-4
    rts

; El hueco: a 64 px como mucho de Aria y no donde ya está. La ventana, centrada en ella.
choose_gap:
    lda px
    clc
    adc #5
    sta k                  ; el centro de Aria
    lda px
    clc
    adc #5-81
    bcs @mid
    lda #0
@mid:
    cmp #8
    bcs @low
    lda #8
@low:
    cmp #75
    bcc @set
    lda #74
@set:
    sta left
    jsr random
    and #7
    sta gap
@try:
    jsr gap_far
    bcs @done
    inc gap
    lda gap
    cmp #9
    bcc @try
    lda #0
    sta gap
    beq @try
@done:
    rts

; C=1 si el hueco `gap` está entre 14 y 64 px de Aria
gap_far:
    lda gap
    jsr slot_x
    clc
    adc #4
    sec
    sbc k
    bcs @abs
    eor #$FF
    adc #1
@abs:
    cmp #65
    bcs @no
    cmp #14
    rts
@no:
    clc
    rts

; El segundo hueco: uno a cada lado del primero, al azar; en los bordes, hacia dentro
beside:
    jsr random
    and #1
    beq @down
    lda gap
    cmp #8
    bcc @up
@down:
    lda gap
    beq @up
    sec
    sbc #1
    jmp @set
@up:
    lda gap
    clc
    adc #1
@set:
    sta gap2
    rts

; ---------------------------------------------------------- cuerdas
strings:
    lda t
    bne @run
    lda px                 ; una sobre ella; las otras, a 5 y 10 columnas
    clc
    adc #5
    lsr a
    lsr a
    lsr a
    lsr a
@mod:
    cmp #5
    bcc @first
    sbc #5
    bcs @mod
@first:
    sta scol
    ldx #1
    cmp #3
    bcc @dir
    ldx #$FF
@dir:
    stx sdir
    clc
    adc #5
    sta scol+1
    adc #5
    sta scol+2
@run:
    lda t
    cmp #VIBRATE
    bcs @taut
    and #7                 ; vibran: una columna por cuadro, cada cuatro cambian de dibujo
    cmp #3
    bcc @shake
    cmp #4
    bcc @next
    cmp #7
    bcs @next
    sec
    sbc #4
    tax
    jsr unpaint            ; y vuelven a lo que había
    jmp @next
@shake:
    tax
    ldy #world14.BLOCK_heart_strv
    jsr paint_string
    jmp @next
@taut:
    cmp #VIBRATE+3
    bcs @moving
    sbc #VIBRATE-1         ; C=0
    tax
    ldy #world14.BLOCK_heart_strt
    jsr paint_string
    jmp @hurt
@moving:
    cmp #VIBRATE+TENSE
    bcs @off
    lda boss_rage          ; furioso, se corren dos columnas
    beq @hurt
    lda t
    sec
    sbc #VIBRATE+6
    cmp #3
    bcc @slide
    sbc #7
    cmp #3
    bcs @hurt
@slide:
    tax
    stx k
    jsr unpaint
    ldx k
    lda scol,x
    clc
    adc sdir
    sta scol,x
    ldy #world14.BLOCK_heart_strt
    jsr paint_string
@hurt:
    jsr sting
    jmp @next
@off:
    sbc #VIBRATE+TENSE     ; C=1
    cmp #3
    bcs @next
    tax
    jsr unpaint
@next:
    inc t
    lda t
    cmp #STR_END
    bcc @done
    jmp rest_time
@done:
    rts

; X = cuerda -> lvl_ptr en la fila 1 de su columna. Conserva X.
string_at:
    txa
    pha
    lda scol,x
    asl a
    asl a
    asl a
    asl a
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #32
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    pla
    tax
    rts

times10:   .byte 0, ROWS, 2*ROWS

; X = cuerda, Y = bloque: la pinta, guardando antes lo que había
paint_string:
    sty tmp+6
    jsr string_at
    ldy times10,x
    sty tmp+7
    lda painted
    and bit_of,x
    bne @paint
    lda painted
    ora bit_of,x
    sta painted
    ldy #0
    ldx tmp+7
@keep:
    lda (lvl_ptr),y
    sta kept,x
    inx
    iny
    cpy #ROWS
    bne @keep
@paint:
    lda #ROWS
    sta tmp+7
@each:
    lda tmp+6
    jsr block_put
    inc lvl_ptr
    dec tmp+7
    bne @each
    rts

; X = cuerda: vuelve lo que había
unpaint:
    lda painted
    and bit_of,x
    beq @done
    lda painted
    eor bit_of,x
    sta painted
    jsr string_at
    lda times10,x
    tax
    lda #ROWS
    sta tmp+7
@each:
    lda kept,x
    jsr block_put
    inc lvl_ptr
    inx
    dec tmp+7
    bne @each
@done:
    rts

; Las tres, una por cuadro
restore_all:
    ldx #0
@find:
    lda painted
    and bit_of,x
    bne unpaint
    inx
    cpx #3
    bne @find
    rts

; Las tensas hacen daño a quien las toca
sting:
    lda px
    clc
    adc #5
    sta k
    ldx #2
@each:
    lda painted
    and bit_of,x
    beq @next
    lda scol,x
    asl a
    asl a
    asl a
    asl a
    clc
    adc #8                 ; su centro
    sec
    sbc k
    bcs @abs
    eor #$FF
    adc #1
@abs:
    cmp #9
    bcs @next
    lda dead_timer
    bne @next
    lda #HURT
    ldx #0
    jmp player_damage_by
@next:
    dex
    bpl @each
    rts

; ---------------------------------------------------------- latido
pulse:
    lda t
    cmp #SHRINK
    bne @count
    lda boss_part
    bne @walls
    lda px                 ; si está debajo, las ondas llegan desde los muros: no le nacen encima
    clc
    adc #5
    cmp #128-24
    bcc @centre
    cmp #128+25
    bcs @centre
@walls:
    lda #4
    sta cx
    lda #226
    ldx #0
    beq @two
@centre:
    lda #134
    sta cx
    lda #114
@two:
    sta k
    lda #>MAX_CAM
    sta cx+1
    lda #162
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #>WAVE_V
    sta tmp+1
    lda #EB_HWAVE
    jsr ebullet_spawn
    lda k
    sta cx
    lda #>(-WAVE_V)
    sta tmp+1
    lda #EB_HWAVE
    jsr ebullet_spawn
    lda #8
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
@count:
    inc t
    lda t
    cmp #PULSE_LEN
    bcc @done
    jmp rest_time
@done:
    rts

; ---------------------------------------------------------- dibujo
bank_draw:
    lda boss_state
    bne @seen
    rts
@seen:
    cmp #B_RAGE
    bcs @body
    cmp #B_INTRO
    bne @marks
    lda frame              ; al entrar parpadea hasta formarse
    and #4
    beq @formed
    rts
@formed:
    jmp @body
@marks:
    ldx boss_part
    beq @kind
    lda atk                ; en la tercera fase las marcas van con el ataque, no con el estado
@kind:
    cmp #B_RING
    beq @one
    cmp #B_FIVE
    beq @both
    cmp #B_STRINGS
    bne @walls
    jsr destinations
    jmp @body
@walls:
    cmp #B_PULSE
    bne @body
    cpx #0
    beq @body
    lda t                  ; invisible, el latido se anuncia en los muros
    cmp #SHRINK
    bcs @body
    lda frame
    and #4
    bne @body
    lda #8
    jsr floor_spark
    lda #232
    jsr floor_spark
    jmp @body
@one:
    lda t
    cmp #MARK_END
    bcs @body
    lda gap
    jsr mark
    jmp @body
@both:
    lda t
    cmp #MARK_END
    bcs @second
    lda gap
    jsr mark
    jmp @body
@second:
    cmp #FIVE_2-24         ; el otro, uno detrás
    bcc @body
    cmp #FIVE_2+MARK_END
    bcs @body
    lda gap2
    jsr mark
@body:
    lda boss_state
    cmp #B_GONE
    beq @done
    cmp #B_WARN
    beq @warn
    cmp #B_FADE
    bne @there
    lda boss_timer
    and #4
    beq @done
@there:
    lda boss_x             ; invisible, boss_x está fuera: el alto es siempre el de la arena
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_Y
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    lda boss_flash
    and #2
    beq @pose
    lda #2
    sta spr_pal
@pose:
    ldy #MS_cracked
    lda boss_state
    cmp #B_RAGE
    bne @whole
    lda boss_more
    beq @paint
@whole:
    ldy #MS_heart
    lda boss_state
    cmp #B_PULSE
    bne @beat
    lda t
    cmp #SHRINK
    bcs @beat
    ldy #MS_shrunk
    bne @paint
@beat:
    lda beat_t
    cmp #8
    bcs @paint
    ldy #MS_throb
@paint:
    jmp paint
@done:
    rts
@warn:                     ; tres destellos del color que viene
    lda frame
    and #4
    bne @done
    ldx #2
@spark:
    lda boss_x
    clc
    adc glint_x,x
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_Y
    clc
    adc glint_y,x
    sta cy
    lda #0
    sta cy+1
    txa
    pha
    jsr screen_pos
    ldy #MS_spark
    jsr paint
    pla
    tax
    dex
    bpl @spark
    rts

; A = posición del hueco: el destello donde Aria puede ponerse
mark:
    jsr slot_x
    sta tmp+6
    lda frame
    and #4
    bne floor_done
    lda tmp+6
; A = x en la arena: un destello a ras de suelo
floor_spark:
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #160
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    ldy #MS_spark
    jmp paint
floor_done:
    rts

; Furioso, dónde acabará cada cuerda
destinations:
    lda boss_rage
    beq floor_done
    lda t
    cmp #VIBRATE
    bcs floor_done
    and #4
    bne floor_done
    lda #0
    sta k
@each:
    ldx k
    lda sdir
    asl a
    clc
    adc scol,x
    asl a
    asl a
    asl a
    asl a
    adc #4
    jsr floor_spark
    inc k
    lda k
    cmp #3
    bne @each
    rts

bullets:
    .byte HURT, 0, 0, 4, 9, 8, BF_GHOST, MS_note
    .byte HURT, 0, 0, 4, 8, 10, BF_GROUND|BF_STAY|BF_ANIM|BF_FLIP, MS_hwave0
