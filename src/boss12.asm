; The Last Measure: la batuta del Maestro. El suelo son cuatro tiempos de 64 px que brillan y arden.
HIT_X     = 0
HIT_Y     = 2
HIT_W     = 16
HIT_H     = 44
TOUCH_X   = 3
TOUCH_Y   = 6
TOUCH_W   = 10
TOUCH_H   = 36
TOUCH_DMG = 4
STAND     = BOSS_FLOOR - 48

B_REST    = 2         ; dirige a la altura del pecho: ahí se le pega
B_COMPAS  = 3
B_ANACRUSA = 4
B_REDOBLE = 5

REST_Y    = 124
HIGH_Y    = 24
REST_LEN  = 90
NORMAL_CUT = 12           ; en NORMAL descansa menos: ganaba de más
TANDAS    = 2         ; compases seguidos antes de bajar
BAR_WARN  = 36        ; cuadros que brilla un tiempo antes de arder
BAR_FIRE  = 12
BAR_STEP  = BAR_WARN + BAR_FIRE + 4
BACK_LEN  = 30
ROLL_STEP = 20
ROLL_FIRE = 6
FIRE_DMG  = 3
FIRE_Y    = 112       ; la columna llega a los 64 px: saltando tampoco se libra
EMBER_Y   = 56
EMBER_VY  = $01C0     ; 64 cuadros de EMBER_Y al suelo: vx = distancia * 4
EMBER_FAN = $00C0

EB_EMBER  = EB_OWN

.assert (MAX_CAM & $FF) == 0

want      = level_vars+0      ; un bit por tiempo que debe brillar
fire      = level_vars+1      ; un bit por tiempo que arde
at        = level_vars+2      ; cuadros del golpe o del ataque
step      = level_vars+3      ; golpe del compás
tandas    = level_vars+4      ; compases dados: elige el orden
rolls     = level_vars+5      ; redobles dados: elige el lado
goal      = level_vars+6      ; x en la arena a la que va
goal_y    = level_vars+7
beat      = level_vars+8      ; tiempo que se está tratando
bits      = level_vars+9
paint_i   = level_vars+10
cur       = level_vars+11
ember_vx  = level_vars+12     ; 2 bytes
arrived   = level_vars+14
shown     = level_vars+16     ; 16: cómo está pintada cada columna del suelo

pattern:
    .byte B_COMPAS, B_ANACRUSA, B_COMPAS, B_ANACRUSA, B_COMPAS, B_ANACRUSA, B_COMPAS, B_ANACRUSA
    .byte B_REDOBLE, B_COMPAS, B_ANACRUSA, B_COMPAS, B_REDOBLE, B_ANACRUSA, B_COMPAS, B_ANACRUSA
orders:
    .byte 0, 1, 2, 3,  3, 2, 1, 0,  1, 3, 0, 2
bit_of:
    .byte 1, 2, 4, 8

bank_start:
    lda #V_FIRE
    sta boss_elem
    lda #32
    jsr boss_life
    lda #<(MAX_CAM+152)
    sta boss_x
    lda #>(MAX_CAM+152)
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    lda #152
    sta goal
    lda #REST_Y
    sta goal_y
    rts

bank_tick:
    lda boss_state
    beq @done
    bpl @live
    lda #0                ; cambio de fase o vencida: el suelo se apaga
    sta want
    sta fire
    jsr deck
    lda boss_state
    cmp #B_RAGE
    beq @done
    jmp boss_gravity
@live:
    jsr glide             ; C=1 si ya llegó
    ror arrived
    lda boss_state
    cmp #B_REST
    beq @rest
    cmp #B_COMPAS
    beq @compas
    cmp #B_ANACRUSA
    beq @anacrusa
    cmp #B_REDOBLE
    beq @redoble
    bcc @intro
@done:
    rts
@intro:
    bit arrived
    bpl @done             ; aún baja
    lda #B_REST
    sta boss_state
    lda #40
    sta boss_timer
    rts
@rest:
    jsr deck
    bit arrived
    bpl @done             ; los 90 cuadros cuentan desde que está abajo
    jsr boss_face
    dec boss_timer
    bne @done
    jmp attack
@compas:
    jsr compas
    jmp burn
@anacrusa:
    jmp anacrusa
@redoble:
    jsr redoble
    jmp burn

attack:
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
    lda #0
    sta at
    sta step
    lda #HIGH_Y
    sta goal_y
    lda pattern,y
    sta boss_state
    cmp #B_REDOBLE
    bne @done
    inc rolls
    lda rolls             ; se tumba hacia el lado por el que empieza
    and #1
    eor #1
    sta boss_dir
    lda #SFX_ALERT_CHARGE
    jmp play_sfx
@done:
    lda #SFX_ALERT
    jmp play_sfx

; Un tiempo tras otro; furiosa, de dos en dos.
compas:
    lda at
    bne @burn
    lda tandas
@mod:
    cmp #3
    bcc @order
    sbc #3
    bcs @mod
@order:
    asl a
    asl a
    sta tmp
    lda step
    and #3
    ora tmp
    tay
    lda orders,y
    tax
    lda bit_of,x
    ldy boss_rage
    beq @one
    sta bits
    txa
    eor #2
    tax
    lda bit_of,x
    ora bits
@one:
    sta want
@burn:
    lda at
    cmp #BAR_WARN
    bne @off
    lda want
    sta fire
    jsr slam
@off:
    lda at
    cmp #BAR_WARN+BAR_FIRE
    bne @next
    lda #0
    sta fire
    sta want
@next:
    inc at
    lda at
    cmp #BAR_STEP
    bne @paint
    lda #0
    sta at
    inc step
    lda step
    and #3
    bne @paint
    inc tandas
    lda tandas            ; que no pase de 255 con el resto cambiado
    cmp #3
    bcc @end
    lda #0
    sta tandas
@end:
    lda step
    cmp #TANDAS*4
    bne @paint
    jsr to_rest
@paint:
    jmp deck

; Los cuatro de un lado a otro, uno cada ROLL_STEP cuadros.
redoble:
    lda #3
    sta beat
@each:
    ldx beat
    lda rolls
    and #1
    beq @from_left
    txa
    eor #3
    tax
@from_left:
    lda bit_of,x
    sta bits
    lda beat              ; d = at - 20*i
    asl a
    asl a
    sta tmp
    asl a
    asl a
    adc tmp
    sta tmp
    lda at
    sec
    sbc tmp
    bcc @next
    ldx beat              ; el primero brilla desde el aviso; los demás, 20 cuadros antes de arder
    bne @late
    cmp #0
    beq @light
@late:
    cmp #BAR_WARN-ROLL_STEP
    bne @strike
@light:
    lda want
    ora bits
    sta want
    jmp @next
@strike:
    cmp #BAR_WARN
    bne @off
    lda fire
    ora bits
    sta fire
    jsr slam
    jmp @next
@off:
    cmp #BAR_WARN+ROLL_FIRE
    bne @next
    lda bits
    eor #$FF
    and fire
    sta fire
    lda bits
    eor #$FF
    and want
    sta want
@next:
    dec beat
    bpl @each
    inc at
    lda at
    cmp #BAR_WARN+3*ROLL_STEP+ROLL_FIRE+1
    bne @paint
    jsr to_rest
@paint:
    jmp deck

slam:
    lda #10
    sta shake
    lda #SFX_SLAM
    jmp play_sfx

; Tres brasas desde lo alto: la de en medio, a donde está Aria.
anacrusa:
    jsr deck
    inc at
    lda at
    cmp #BACK_LEN
    beq @throw
    cmp #BACK_LEN+40
    bne @done
    jmp attack            ; la anacrusa enlaza con el compás, sin bajar
@done:
    rts
@throw:
    lda boss_x            ; (px - boss_x - 2) * 4
    clc
    adc #2
    sta tmp
    lda px
    sec
    sbc tmp
    sta ember_vx
    lda px+1
    sbc boss_x+1
    sta ember_vx+1
    asl ember_vx
    rol ember_vx+1
    asl ember_vx
    rol ember_vx+1
    lda ember_vx
    sec
    sbc #<EMBER_FAN
    sta ember_vx
    lda ember_vx+1
    sbc #>EMBER_FAN
    sta ember_vx+1
    lda #3
    sta beat
@ember:
    lda boss_x
    clc
    adc #4
    sta cx
    lda boss_x+1
    adc #0
    sta cx+1
    lda #EMBER_Y
    sta cy
    lda #0
    sta cy+1
    lda ember_vx
    sta tmp
    lda ember_vx+1
    sta tmp+1
    lda #<EMBER_VY
    sta tmp+2
    lda #>EMBER_VY
    sta tmp+3
    lda #EB_EMBER
    jsr ebullet_spawn
    lda ember_vx
    clc
    adc #<EMBER_FAN
    sta ember_vx
    lda ember_vx+1
    adc #>EMBER_FAN
    sta ember_vx+1
    dec beat
    bne @ember
    lda #SFX_BLAST
    jmp play_sfx

; Al acabar: baja junto a un tiempo que no sea el de Aria.
to_rest:
    lda #0
    sta want
    sta fire
    lda #B_REST
    sta boss_state
    lda #REST_LEN
    ldx dif
    bne @rest
    lda #REST_LEN-NORMAL_CUT
@rest:
    sta boss_timer
    lda px                ; tiempo de Aria: x / 64
    clc
    adc #PW/2
    rol a
    rol a
    rol a
    and #3
    tax
    beq @up
    cpx #3
    beq @down
    jsr random
    and #1
    bne @up
@down:
    dex
    dex
@up:
    inx
    txa
    lsr a
    ror a
    ror a                 ; × 64
    and #$C0
    clc
    adc #24
    sta goal
    lda #REST_Y
    sta goal_y
    rts

; Se acerca a (goal, goal_y) de 4 en 4; C=1 si ya está.
glide:
    lda #0
    sta bits
    lda boss_x
    cmp goal
    beq @y
    bcc @right
    sbc #4
    bcc @x_there
    cmp goal
    bcs @x_set
    bcc @x_there
@right:
    adc #4
    bcs @x_there
    cmp goal
    bcc @x_set
@x_there:
    lda goal
@x_set:
    sta boss_x
    inc bits
@y:
    lda boss_y+1
    bmi @down             ; entra por arriba
    lda boss_y
    cmp goal_y
    beq @end
    bcc @down
    sec
    sbc #4
    cmp goal_y
    bcs @y_set
    bcc @y_there
@down:
    lda boss_y
    clc
    adc #4
    sta boss_y
    lda boss_y+1
    adc #0
    sta boss_y+1
    bne @moved
    lda boss_y
    cmp goal_y
    bcc @moved
@y_there:
    lda goal_y
@y_set:
    sta boss_y
@moved:
    clc
    rts
@end:
    lda bits
    bne @moved
    sec
    rts

; Pinta una columna del suelo por cuadro hasta que coincida con want.
deck:
    ldx #15
@each:
    txa
    lsr a
    lsr a
    tay
    lda want
    and bit_of,y
    beq @off
    lda #1
@off:
    cmp shown,x
    bne @paint
    dex
    bpl @each
    rts
@paint:
    sta shown,x
    stx paint_i
    asl a                 ; bloque: 2 * encendido + (no es la barra del compás)
    sta tmp
    txa
    and #3
    beq @bar
    lda #1
@bar:
    ora tmp
    tay
    txa
    asl a
    asl a
    asl a
    asl a
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_FLOOR
    sta cy
    lda #0
    sta cy+1
    lda blocks,y
    jmp block_set
blocks:
    .byte world12.BLOCK_beat_a, world12.BLOCK_beat_b, world12.BLOCK_beat_a_lit, world12.BLOCK_beat_b_lit

; Los tiempos que arden queman a quien esté encima; 4 px de margen a cada lado.
burn:
    lda fire
    beq @done
    lda dead_timer
    bne @done
    lda #3
    sta beat
@each:
    ldx beat
    lda fire
    and bit_of,x
    beq @next
    txa
    lsr a
    ror a
    ror a
    and #$C0
    ora #4
    sta b_x
    lda #>MAX_CAM
    sta b_x+1
    lda #FIRE_Y
    sta b_y
    lda #0
    sta b_y+1
    lda #56
    sta b_w
    lda #BOSS_FLOOR-FIRE_Y
    sta b_h
    jsr player_box
    jsr boxes_overlap
    bcc @next
    lda #FIRE_DMG
    ldx #V_FIRE
    jsr player_damage_by
@next:
    dec beat
    bpl @each
@done:
    rts

bullets:
    .byte 3, V_FIRE, 1, 4, 6, 8, 0, MS_ember

; La batuta, con la postura de cada ataque, y encima las columnas de fuego.
bank_draw:
    ldy #MS_boss_idle
    lda boss_state
    cmp #B_COMPAS
    bne @back
    ldy #MS_boss_up
@back:
    cmp #B_ANACRUSA
    bne @lean
    ldy #MS_boss_back
@lean:
    cmp #B_REDOBLE
    bne @body
    ldy #MS_boss_lean
@body:
    jsr paint
    lda boss_state
    bmi @done
    lda fire
    beq @done
    lda #3
    sta cur
@each:
    ldx cur
    lda fire
    and bit_of,x
    beq @next
    lda fire              ; dos tiempos a la vez: una llama cada uno, alternando, o no caben con Aria en la línea
    cmp #5
    beq @two
    cmp #10
    beq @two
    lda #8                ; dos llamas: con Aria (3 sprites) quedan 7 en la línea
    jsr flame
    lda #40
    jsr flame
    jmp @next
@two:
    lda frame
    and #1
    beq @odd
    lda #40
    bne @draw
@odd:
    lda #8
@draw:
    jsr flame
@next:
    dec cur
    bpl @each
@done:
    rts

; A = x dentro del tiempo de cur
flame:
    sta cx
    lda cur
    lsr a
    ror a
    ror a
    and #$C0
    ora cx
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #FIRE_Y
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    lda #$FF
    sta spr_pal
    lda #0
    sta spr_flip
    ldy #MS_boss_fire
    jmp paint
