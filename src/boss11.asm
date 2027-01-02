; The Empty Choir: cinco capuchas, una por elemento. Las sentadas son bloques; la que canta, sprites.
HIT_X     = 0
HIT_Y     = 2
HIT_W     = 16
HIT_H     = 32
TOUCH_X   = 2
TOUCH_Y   = 4
TOUCH_W   = 12
TOUCH_H   = 26
TOUCH_DMG = 4
STAND     = BOSS_FLOOR - 32

B_REST    = 2         ; silencio
B_SING    = 3
B_CHORD   = 4

SING_LEN      = 180
SILENCE   = 40
PAIR_AT   = SING_LEN/2    ; la segunda entra a mitad del turno de la primera
EASE_WARN     = 8          ; aviso más largo en EASY y NORMAL; con más, el tercero de la segunda no llegaría a salir
GAP_WARN  = 48
CHORD_GO  = 6+GAP_WARN        ; cuadro en que sale la cortina
CHORD_SIT = CHORD_GO+64
ARC_Y     = 162       ; e_y en que acaba el arco
ROLL_Y    = 154       ; e_y del bote
HIDDEN    = 2         ; byte alto de boss_y cuando nadie canta: fuera de la pantalla

EB_EMBER  = EB_OWN
EB_ICE    = EB_OWN + 1
EB_GUST   = EB_OWN + 2
EB_ARC    = EB_OWN + 3
EB_ROLL   = EB_OWN + 4
EB_CHORD  = EB_OWN + 5

E_FIRE    = 0         ; orden de las sillas y de V_FIRE..V_WATER
E_ICE     = 1
E_WIND    = 2
E_THUNDER = 3
E_WATER   = 4

.assert (MAX_CAM & $FF) == 0

sg_t       = level_vars+0      ; por cantora (0 y 1): cuadros que le quedan; 0 = sentada
sg_e       = level_vars+2      ; su elemento, que es también su silla
sg_w       = level_vars+4      ; aviso que le queda
sg_x       = level_vars+6      ; dónde estaba Aria al empezar el aviso
pend      = level_vars+8      ; 1 = falta que entre la segunda
turns     = level_vars+9      ; turnos dobles hasta el acorde
chord_t   = level_vars+10
gap       = level_vars+11     ; x del hueco del acorde
hurt      = level_vars+12     ; elemento de la golpeada, para que parpadee ella
cur       = level_vars+13     ; cantora que se está tratando
chair_n   = level_vars+14
note_n    = level_vars+15

; En calma y en la segunda fase (de dos en dos); ninguna sale dos veces seguidas.
pattern:
    .byte E_FIRE, E_ICE, E_WIND, E_THUNDER, E_WATER, E_ICE, E_THUNDER, E_WIND
    .byte E_WATER, E_THUNDER, E_WIND, E_ICE, E_FIRE, E_THUNDER, E_ICE, E_WIND
warn_len:  .byte 30, 36, 30, 36, 30
warn_one:  .byte 160, 135         ; cuándo avisa cada cantora, en su turno
warn_two:  .byte 110, 90
warn_tri:  .byte 60, 45
chair_x:   .byte 48, 80, 112, 144, 176
voices:                           ; sprites de la que canta, por elemento
    .byte $06, $16, $26,  $0C, $2C, $3C,  $0A, $1A, $2A,  $07, $28, $38,  $02, $12, $22
pal_at:    .byte 29, 25           ; la primera, sp3; la segunda, sp2
mine:      .byte 3, 2

bank_start:
    lda #V_FIRE
    sta boss_elem
    lda #$0F
    jsr boss_sky
    lda #96
    jsr boss_life
    lda #<(MAX_CAM+112)
    sta boss_x
    lda #>(MAX_CAM+112)
    sta boss_x+1
    lda #0
    sta boss_y
    lda #HIDDEN
    sta boss_y+1
    rts

bank_tick:
    lda boss_state
    beq @done
    bpl @live
    lda #0                ; cambio de fase o vencida: se callan los avisos
    sta sg_w
    sta sg_w+1
    lda boss_state
    cmp #B_RAGE
    beq @done
    jmp boss_gravity
@live:
    lda boss_flash
    cmp #21
    bne @seen
    lda boss_elem
    sta hurt
@seen:
    jsr bounce
    lda boss_state
    cmp #B_SING
    beq @sing
    cmp #B_CHORD
    beq @chord
    cmp #B_REST
    beq @rest
    dec boss_timer        ; B_INTRO
    bne @done
    lda #B_REST
    sta boss_state
    lda #SILENCE
    sta boss_timer
@done:
    rts
@rest:
    jmp rest
@sing:
    jmp sing
@chord:
    jmp chord

hide:
    lda #HIDDEN
    sta boss_y+1
    rts

rest:
    jsr hide
    lda pal_target        ; la furia deja el cielo rojo
    cmp #$0F
    beq @dark
    lda #$0F
    jsr boss_sky
@dark:
    lda sg_t               ; la furia la pilló cantando: se sientan de una en una
    beq @one
    ldx #0
    beq @sit
@one:
    lda sg_t+1
    beq @quiet
    ldx #1
@sit:
    lda #0
    sta sg_t,x
    lda sg_e,x
    jsr seat
    lda #SILENCE
    sta boss_timer
    rts
@quiet:
    dec boss_timer
    bne @done
    lda #0
    sta pend
    lda boss_rage
    beq @solo
    lda turns
    bne @pair
    lda #4                ; cada quinto turno, el acorde; el primero de la furia
    sta turns
    lda #0
    sta chord_t
    lda #B_CHORD
    sta boss_state
    jmp clear_ebullets
@pair:
    dec turns
    inc pend
@solo:
    lda #B_SING
    sta boss_state
    ldx #0
    jmp enter
@done:
    rts

; X = cantora: se levanta la que toca
enter:
    stx cur
    lda boss_rage
    asl a
    asl a
    asl a
    ora boss_attack
    tay
    lda boss_attack
    clc
    adc #1
    and #7
    sta boss_attack
    lda pattern,y
    sta sg_e,x
    lda #SING_LEN
    sta sg_t,x
    lda #0
    sta sg_w,x
    lda sg_e,x
    asl a
    adc sg_e,x             ; × 3
    tay
    lda pal_at,x
    tax
    lda voices,y
    sta pal_target,x
    sta pal_buf,x
    lda voices+1,y
    sta pal_target+1,x
    sta pal_buf+1,x
    lda voices+2,y
    sta pal_target+2,x
    sta pal_buf+2,x
    lda #1
    sta pal_dirty
    ldx cur
    lda sg_e,x
    jsr empty
    lda #SFX_ALERT
    jmp play_sfx

; A = silla. empty la deja vacía y seat la vuelve a ocupar.
empty:
    jsr at_chair
    lda #world11.BLOCK_seat_t
    jsr block_set
    jsr lower
    lda #world11.BLOCK_seat_b
    jmp block_set
seat:
    jsr at_chair
    lda #world11.BLOCK_hood_t
    jsr block_set
    jsr lower
    lda #world11.BLOCK_hood_b
    jmp block_set
at_chair:
    tax
    lda chair_x,x
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #144
    sta cy
    lda #0
    sta cy+1
    rts
lower:
    lda cy
    clc
    adc #16
    sta cy
    rts

sing:
    lda pend
    beq @turns
    lda sg_t
    cmp #PAIR_AT
    bne @turns
    lda #0
    sta pend
    ldx #1
    jsr enter
@turns:
    ldx #0
    jsr turn
    ldx #1
    jsr turn
    lda sg_t
    ora sg_t+1
    ora pend
    bne @someone
    lda #B_REST
    sta boss_state
    lda #SILENCE
    sta boss_timer
    jmp hide
@someone:
    lda frame             ; con dos, la caja cambia de una a otra en cada cuadro
    and #1
    tax
    lda sg_t,x
    bne @this
    txa
    eor #1
    tax
    lda sg_t,x
    bne @this
    jmp hide
@this:
    jsr height
    sta boss_y
    lda #0
    sta boss_y+1
    lda #>MAX_CAM
    sta boss_x+1
    ldy sg_e,x
    lda chair_x,y
    sta boss_x
    tya
    clc
    adc #V_FIRE
    sta boss_elem
    rts

; X = cantora -> A = su y: 40 cuadros abajo (pies a 16 px del suelo), sube, 40 arriba (a 40) y baja
height:
    lda #SING_LEN
    sec
    sbc sg_t,x
    and #$7F
    cmp #104
    bcs @down
    cmp #64
    bcs @high
    cmp #40
    bcs @rise
    lda #BOSS_FLOOR-48
    rts
@rise:
    eor #$FF
    sec
    adc #BOSS_FLOOR-48+40
    rts
@high:
    lda #BOSS_FLOOR-72
    rts
@down:
    clc
    adc #BOSS_FLOOR-72-104
    rts

; X = cantora: un cuadro de su turno
turn:
    stx cur
    lda sg_t,x
    beq @done
    dec sg_t,x
    bne @alive
    lda sg_e,x
    jmp seat
@alive:
    lda sg_t,x
    cmp warn_one,x
    beq @warn
    cmp warn_two,x
    beq @warn
    cmp warn_tri,x
    beq @warn
    lda sg_w,x
    beq @done
    dec sg_w,x
    bne @done
    jmp fire
@warn:
    ldy sg_e,x
    lda warn_len,y
    ldy dif
    cpy #2                ; HARD
    beq @store
    adc #EASE_WARN        ; C=0 tras el cpy
@store:
    sta sg_w,x
    lda px
    sec
    sbc #3                ; centrada en Aria la marca de 16 px
    bcs @left
    lda #0
@left:
    cmp #225
    bcc @in
    lda #224
@in:
    sta sg_x,x
    lda #SFX_ALERT_FALL
    jmp play_sfx
@done:
    rts

; X = cantora: su ataque
fire:
    lda #0
    sta tmp
    sta tmp+1
    sta tmp+2
    sta tmp+3
    lda #>MAX_CAM
    sta cx+1
    ldy sg_e,x
    lda chair_x,y
    sta cx
    cpy #E_ICE
    bne @notice
    jmp icicles
@notice:
    cpy #E_THUNDER
    bne @notarc
    jmp arc
@notarc:
    cpy #E_FIRE
    bne @aimed
    lda #160              ; una a cada lado
    sta cy
    lda #$80
    sta tmp
    lda #>$0280
    sta tmp+1
    lda cx
    pha
    clc
    adc #12
    sta cx
    lda #EB_EMBER
    jsr ebullet_spawn
    pla
    sec
    sbc #12
    sta cx
    lda #$80
    sta tmp
    lda #>(-$0280)
    sta tmp+1
    lda #EB_EMBER
    jsr ebullet_spawn
    lda #SFX_FLAME
    jmp play_sfx
@aimed:                   ; WIND y WATER van hacia Aria
    lda px
    cmp cx
    bcs @right
    lda cx
    sbc #11               ; C=0: resta 12
    sta cx
    lda #>(-$0200)
    cpy #E_WIND
    beq @vx
    lda #$80
    sta tmp
    lda #>(-$0180)
    bne @vx
@right:
    lda cx
    clc
    adc #12
    sta cx
    lda #>$0200
    cpy #E_WIND
    beq @vx
    lda #$80
    sta tmp
    lda #>$0180
@vx:
    sta tmp+1
    cpy #E_WIND
    bne @roll
    lda #146              ; al pecho: agachada pasa por encima
    sta cy
    lda #EB_GUST
    bne @spawn
@roll:
    lda tmp               ; height la usa
    pha
    jsr height
    clc
    adc #16
    sta cy
    pla
    sta tmp
    lda #EB_ROLL
@spawn:
    jsr ebullet_spawn
    lda #SFX_FLAME
    jmp play_sfx

; Tres a 64 px unas de otras, una sobre donde estaba Aria. X = cantora -> A = x de la primera
first_ice:
    lda sg_x,x
    cmp #64
    bcc @done
    sbc #64
    cmp #112
    bcc @done
    sbc #64
@done:
    rts

icicles:
    jsr first_ice
    sta cx
    lda #24
    sta cy
    lda #5
    sta tmp+3
    lda #3
    sta note_n
@each:
    lda #EB_ICE
    jsr ebullet_spawn
    lda cx
    clc
    adc #64
    sta cx
    dec note_n
    bne @each
    lda #SFX_FLAME
    jmp play_sfx

; En 32 cuadros, de la cantora a sg_x: vx = dx × 8 y vy = (dy - 66) × 8, con la gravedad de BF_FALL.
arc:
    stx cur
    jsr height
    clc
    adc #8
    sta cy
    lda #ARC_Y-66
    sec
    sbc cy
    sta tmp+2
    ldy #0
    cmp #$80
    bcc @vy
    dey
@vy:
    sty tmp+3
    ldx cur
    lda sg_x,x
    sec
    sbc cx
    sta tmp
    lda #0
    sbc #0
    sta tmp+1
    ldy #3
@eight:
    asl tmp
    rol tmp+1
    asl tmp+2
    rol tmp+3
    dey
    bne @eight
    lda #EB_ARC
    jsr ebullet_spawn
    lda #SFX_FLAME
    jmp play_sfx

; La nota que rueda bota 32 px.
bounce:
    ldx #MAX_BULLET-1
@each:
    lda e_type,x
    cmp #EB_ROLL
    bne @next
    lda e_vyh,x
    bmi @next
    lda e_y,x
    cmp #ROLL_Y
    bcc @next
    lda #ROLL_Y
    sta e_y,x
    lda #$20
    sta e_vyl,x
    lda #>(-$02E0)
    sta e_vyh,x
@next:
    dex
    bpl @each
    rts

; Se levantan todas, brilla el hueco, cae la cortina y se sientan.
chord:
    jsr hide
    lda chord_t
    inc chord_t
    cmp #5
    bcs @up
    jsr at_chair          ; una silla por cuadro
    lda #128
    sta cy
    lda #world11.BLOCK_hood_t
    jsr block_set
    jsr lower
    lda #world11.BLOCK_hood_b
    jsr block_set
    jsr lower
    lda #world11.BLOCK_seat_b
    jmp block_set
@up:
    cmp #6
    bne @fall
    lda px                ; el hueco, a unos 48 px de Aria, hacia el centro
    cmp #120
    bcs @left
    adc #48+5-8
    bne @snap
@left:
    sbc #48-5+8
@snap:
    and #$E0
    sta gap
    lda #SFX_ALERT_FALL
    jmp play_sfx
@fall:
    cmp #CHORD_GO
    beq curtain
    cmp #CHORD_SIT
    bcc @done
    sbc #CHORD_SIT
    cmp #5
    bcs @end
    pha                   ; de pie ocupaban una fila más: vuelve el fondo
    jsr at_chair
    lda #128
    sta cy
    lda #world11.BLOCK_choir_dark
    jsr block_set
    pla
    jmp seat
@end:
    lda #B_REST
    sta boss_state
    lda #SILENCE
    sta boss_timer
@done:
    rts

; Seis notas de 32 px: los 192 que no son el hueco, en tres alturas para no llenar una línea de sprites.
curtain:
    lda #0
    sta tmp
    sta tmp+1
    sta tmp+2
    lda #3
    sta tmp+3
    lda #>MAX_CAM
    sta cx+1
    lda #0
    sta note_n
@each:
    lda note_n
    asl a
    asl a
    asl a
    asl a
    asl a
    cmp gap
    bcc @place
    adc #47               ; C=1: salta el hueco
@place:
    sta cx
    ldx note_n
    lda note_y,x
    sta cy
    lda #EB_CHORD
    jsr ebullet_spawn
    inc note_n
    lda note_n
    cmp #6
    bne @each
    lda #16
    sta shake
    lda #SFX_SLAM
    jmp play_sfx
note_y:
    .byte 16, 40, 64, 16, 40, 64

bullets:
    .byte 3, V_FIRE, 4, 6, 8, 8, 0, MS_ember
    .byte 3, V_ICE, 4, 2, 8, 12, 0, MS_icenote
    .byte 3, V_WIND, 4, 4, 8, 10, BF_FLIP, MS_wave
    .byte 3, V_THUNDER, 4, 4, 8, 10, BF_FALL, MS_bolt
    .byte 3, V_WATER, 4, 4, 8, 8, BF_FALL, MS_drop
    .byte 3, V_CRIMSON, 0, 4, 32, 10, 0, MS_chord

; Pinta por su cuenta: el motor solo sabe de una caja y aquí puede haber dos cantoras.
bank_draw:
    lda boss_state
    cmp #B_SING
    beq @both
    cmp #B_CHORD
    beq @gleam
    cmp #B_RAGE
    bcc @none
    lda #$FF              ; cambio de fase o vencida: solo una, donde la dejó el combate
    sta spr_pal
    ldy #MS_boss_idle
    jmp paint
@both:
    ldx #0
    jsr draw_singer
    ldx #1
    jmp draw_singer
@gleam:
    lda chord_t
    cmp #7
    bcc @none
    cmp #CHORD_GO+1
    bcs @none
    lda gap               ; los dos bordes del hueco
    sta sg_x
    jsr column
    lda gap
    clc
    adc #32
    sta sg_x
    jmp column
@none:
    rts

column:
    lda #160
    jsr mark
    lda #128
    jsr mark
    lda #96
    jmp mark
; A = y de la marca, en la x de sg_x
mark:
    ldx #0
; A = y, X = cantora
mark_at:
    sta cy
    lda sg_x,x
; A = x en la arena
mark_x:
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #0
    sta cy+1
    jsr screen_pos
    lda #$FF
    sta spr_pal
    lda #0
    sta spr_flip
    ldy #MS_gleam
    jmp paint

draw_singer:
    stx cur
    lda sg_t,x
    bne @here
    rts
@here:
    lda sg_w,x
    beq @body
    ldy sg_e,x             ; las marcas de lo que va a caer
    cpy #E_THUNDER
    bne @ice
    lda #160
    jsr mark_at
    lda #124              ; y otra sobre su cabeza: la del suelo la tapa ella
    ldx cur
    jsr mark_at
    jmp @body
@ice:
    cpy #E_ICE
    bne @body
    jsr first_ice
    sta note_n
    lda #3
    sta chair_n
@shadow:
    lda #160
    sta cy
    lda note_n
    jsr mark_x
    lda #124
    sta cy
    lda note_n
    jsr mark_x
    lda note_n
    clc
    adc #64
    sta note_n
    dec chair_n
    bne @shadow
@body:
    ldx cur
    lda sg_e,x
    clc
    adc #V_FIRE
    cmp hurt
    bne @whole
    lda boss_flash
    and #2
    bne @gone
@whole:
    ldy sg_e,x
    lda chair_x,y
    sta cx
    lda #>MAX_CAM
    sta cx+1
    jsr height
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    ldx cur
    lda mine,x
    sta spr_pal
    lda #0
    sta spr_flip
    ldy #MS_boss_idle
    lda sg_w,x
    beq @draw
    lda sg_e,x
    bne @wind
    ldy #MS_boss_up
@wind:
    cmp #E_WIND
    bne @water
    ldy #MS_boss_curl
@water:
    cmp #E_WATER
    bne @draw
    lda frame             ; se mece
    and #8
    beq @sway
    lda #6
@sway:
    sec
    sbc #3
    clc
    adc spr_x             ; la silla nunca está pegada al borde: no hay acarreo que llevar
    sta spr_x
@draw:
    jmp paint
@gone:
    rts
