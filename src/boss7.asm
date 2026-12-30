; El Herrero: mazazo con dos ondas (se saltan), escoria que deja brasas (se cae entre ellas), prensa (se sale de debajo) y suelo al rojo. Furioso, lluvia de metal (se va al hueco).
HIT_X     = 4                     ; las mismas cajas en todas las posturas
HIT_Y     = 8
HIT_W     = 24
HIT_H     = 40
TOUCH_X   = 5
TOUCH_Y   = 12
TOUCH_W   = 22
TOUCH_H   = 36
TOUCH_DMG = 4
STAND     = BOSS_FLOOR - 48

B_IDLE  = 2
B_RAISE = 3
B_SLAM  = 4
B_STOKE = 5
B_TOSS  = 6
B_PULL  = 7
B_DROP  = 8
B_RAIN  = 9

SHADE_TIME = 40                   ; la sombra, antes de que caiga cada tanda
WAVE_GAP   = 48                   ; de una tanda a la otra
FALL_TIME  = 36                   ; del techo (16) al suelo, a 4 px por cuadro
RAIN_TIME  = WAVE_GAP+SHADE_TIME+FALL_TIME+2
GAP_MIN    = 3                    ; el hueco, de 3 columnas, siempre pisa alguna de las del centro
GAP_MAX    = 9

RAISE_TIME = 36
SLAM_TIME  = 24
STOKE_TIME = 30
TOSS_TIME  = 40
PULL_TIME  = 40
DROP_TIME  = 40
PRESS_DMG  = 8
PRESS_REST = 20
WALK_L     = 148
WALK_R     = 200
EB_BLAST   = EB_OWN
EB_SLAG    = EB_OWN+1
EB_DRIP    = EB_OWN+2

; las x de la arena son su byte bajo
.assert (MAX_CAM & $FF) == 0

press_row   = level_vars+0        ; fila de arriba de la cabeza, de 1 a 9
press_move  = level_vars+1        ; 0 quieta arriba, 1 cae, 2 abajo, 3 sube
press_t     = level_vars+2
press_shake = level_vars+3
heat_t      = level_vars+4
heat_side   = level_vars+5        ; 0 sin elegir, 1 la izquierda, 2 la derecha
slag_col    = level_vars+6        ; tres bytes
smith_i     = level_vars+9
cool_i      = level_vars+10
gap         = level_vars+11       ; primera columna libre de la tanda; la siguiente no repite sitio
drip_col    = level_vars+12       ; cuatro bytes

; Ataques por turnos: en calma y en la segunda fase.
pattern:
    .byte B_RAISE, B_STOKE, B_PULL, B_RAISE, B_PULL, B_STOKE, B_RAISE, B_PULL
    .byte B_RAIN, B_RAISE, B_STOKE, B_PULL, B_RAIN, B_STOKE, B_RAISE, B_PULL
; por estado, desde B_RAISE
durations: .byte RAISE_TIME, 0, STOKE_TIME, 0, PULL_TIME, 0, RAIN_TIME
sounds:    .byte SFX_CHARGE, 0, SFX_FLAME, 0, SFX_GRATE, 0, SFX_SLAM

bank_start:
    lda #V_FIRE
    sta boss_elem
    lda #192
    sta boss_x
    lda #>MAX_CAM
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    lda #1
    sta press_row
    rts

bank_tick:
    lda boss_state
    beq @done
    bmi @off
    jsr @step
    jsr press_run
    jsr press_hurt
    jsr slag_land
    lda boss_rage
    beq @done
    jmp heat_run
@off:
    jsr boss_gravity
    lda press_shake         ; si no, la prensa se queda torcida
    beq @still
    lda #0
    sta press_shake
    jsr press_paint
@still:
    jsr press_run
    lda boss_state
    cmp #B_DYING
    bne @done
    jmp cool_floor
@step:
    asl a
    tax
    lda steps-1,x
    pha
    lda steps-2,x
    pha
@done:
    rts
steps:
    .word b_intro-1, b_idle-1, b_raise-1, b_slam-1, b_stoke-1, b_toss-1, b_pull-1, b_drop-1, b_rain-1

rest:
    lda #B_IDLE
    sta boss_state
    lda boss_rage
    beq @calm
    lda #24                 ; furioso: menos pausa
    bne @set
@calm:
    lda #48
@set:
    sta boss_timer
    rts

b_intro:
    jsr boss_gravity
    bcc @done
    lda boss_timer
    cmp #90
    bne @wait
    lda #20
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
@wait:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_idle:
    jsr boss_face
    jsr walk
    dec boss_timer
    bne @done
    lda boss_rage
    asl a
    asl a
    asl a
    ora boss_attack
    tax
    lda boss_attack
    clc
    adc #1
    and #7
    sta boss_attack
    lda pattern,x
    sta boss_state
    tax
    lda durations-B_RAISE,x
    sta boss_timer
    lda sounds-B_RAISE,x
    jsr play_sfx
    lda boss_state
    cmp #B_RAIN
    bne @done
    lda #12                 ; golpea el suelo
    sta shake
    jmp rain_aim
@done:
    rts

b_rain:
    dec boss_timer
    beq @rest
    lda boss_timer
    cmp #RAIN_TIME-SHADE_TIME
    beq rain_fall
    cmp #RAIN_TIME-WAVE_GAP-SHADE_TIME
    beq rain_fall
    cmp #RAIN_TIME-WAVE_GAP
    bne @done
    jmp rain_aim
@rest:
    jmp rest
@done:
    rts

rain_fall:
    lda #3
    sta smith_i
@each:
    ldx smith_i
    lda drip_col,x
    asl a
    asl a
    asl a
    asl a
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #16
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+1
    sta tmp+2
    lda #4
    sta tmp+3
    lda #EB_DRIP
    jsr ebullet_spawn
    bcc @next
    lda #FALL_TIME+1        ; se acaba al llegar al suelo
    sta e_time,x
@next:
    dec smith_i
    bpl @each
    lda #SFX_DROP
    jmp play_sfx

; El hueco es el más cercano a Aria que no la incluye ni repite el anterior; una gota va a su columna.
rain_aim:
    lda px
    clc
    adc #PW/2
    lsr a
    lsr a
    lsr a
    lsr a
    cmp #15
    bcc @aria
    lda #14
@aria:
    sta tmp                 ; su columna
    lda #$FF
    sta tmp+1               ; el coste del mejor
    jsr random
    and #1
    sta tmp+3               ; a igual distancia, al azar
    ldx #GAP_MIN
@try:
    txa
    sec
    sbc gap
    clc
    adc #1
    cmp #3
    bcc @next               ; a menos de dos columnas del anterior
    txa
    sec
    sbc tmp
    beq @next
    bcs @cost               ; a la derecha de Aria: lo que falta hasta él
    eor #$FF
    adc #1                  ; C=0: A = columna de Aria - hueco
    sec
    sbc #2
    beq @next
    bcc @next
@cost:
    cmp tmp+1
    bcc @best
    bne @next
    ldy tmp+3
    beq @next
@best:
    sta tmp+1
    stx tmp+2
@next:
    inx
    cpx #GAP_MAX+1
    bne @try
    lda tmp+2
    sta gap
    lda tmp                 ; posición de Aria entre las 12 columnas que no son hueco
    clc
    adc #15-3
    sec
    sbc gap
    cmp #15
    bcc @mine
    sbc #15
@mine:
    sta tmp                 ; y las otras tres, cada tres, con un baile de una
    ldx #0
    lda #0
@drop:
    clc
    adc tmp
    cmp #12
    bcc @in
    sbc #12
@in:
    sec
    adc gap
    adc #2                  ; hueco + 3 + su sitio
    cmp #15
    bcc @col
    sbc #15
@col:
    sta drip_col,x
    jsr random
    and #1
    sta tmp+5
    inx
    cpx #4
    beq @end
    lda times3,x
    clc
    adc tmp+5
    bne @drop
@end:
    rts
times3: .byte 0, 3, 6, 9

; Un píxel cada dos cuadros: entre 88 y 120 de Aria, sin salir de WALK_L a WALK_R.
walk:
    lda frame
    and #1
    bne @done
    lda boss_x
    clc
    adc #16
    sta tmp
    lda px
    clc
    adc #PW/2
    sec
    sbc tmp                 ; C=1: Aria a la derecha
    ror tmp+1               ; el bit 7 guarda de qué lado está
    bit tmp+1
    bmi @abs
    eor #$FF
    clc
    adc #1
@abs:
    cmp #88
    bcc @away
    cmp #121
    bcc @done
    bit tmp+1
    bmi @plus
    bpl @minus
@away:
    bit tmp+1
    bpl @plus
@minus:
    lda boss_x
    cmp #WALK_L+1
    bcc @done
    dec boss_x
    rts
@plus:
    lda boss_x
    cmp #WALK_R
    bcs @done
    inc boss_x
@done:
    rts

b_raise:
    dec boss_timer
    bne b_slam_done
    lda #B_SLAM
    sta boss_state
    lda #SLAM_TIME
    sta boss_timer
    lda #12
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
    lda boss_x
    sec
    sbc #8
    ldx #<(-$0280)
    ldy #>(-$0280)
    jsr wave
    lda boss_x
    clc
    adc #24
    ldx #<$0280
    ldy #>$0280
; A = x de la onda, X/Y = su velocidad
wave:
    sta cx
    stx tmp
    sty tmp+1
    lda #>MAX_CAM
    sta cx+1
    lda #160
    sta cy
    lda #0
    sta cy+1
    sta tmp+2
    sta tmp+3
    lda #EB_BLAST
    jmp ebullet_spawn

b_slam:
    dec boss_timer
    bne b_slam_done
    jmp rest
b_slam_done:
    rts

b_stoke:
    dec boss_timer
    bne b_slam_done
    lda #B_TOSS
    sta boss_state
    lda #TOSS_TIME
    sta boss_timer
    lda px                  ; la columna de Aria
    clc
    adc #PW/2
    lsr a
    lsr a
    lsr a
    lsr a
    sta slag_col
    sec                     ; la segunda, 4 a la izquierda; si no cabe, 8 a la derecha
    sbc #4
    bcs @second
    adc #12
@second:
    sta slag_col+1
    lda slag_col            ; la tercera, 4 a la derecha; si no cabe, 8 a la izquierda
    cmp #11
    bcs @back
    adc #4
    bne @third
@back:
    sbc #8
@third:
    sta slag_col+2
    ldx #2
@dodge:
    lda slag_col,x          ; en las columnas 7 y 8 manda la prensa
    cmp #7
    bne @eight
    dec slag_col,x
@eight:
    cmp #8
    bne @next
    inc slag_col,x
@next:
    dex
    bpl @dodge
    rts

b_toss:
    ldx #0
    lda boss_timer
    cmp #TOSS_TIME
    beq @throw
    inx
    cmp #TOSS_TIME-10
    beq @throw
    inx
    cmp #TOSS_TIME-20
    bne @tick
@throw:
    lda boss_x
    clc
    adc #8
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda slag_col,x          ; vx = (columna * 16 - cx) * 4
    asl a
    asl a
    asl a
    asl a
    ldy #0
    sec
    sbc cx
    bcs @positive
    dey
@positive:
    sty tmp+1
    asl a
    rol tmp+1
    asl a
    rol tmp+1
    sta tmp
    lda #136
    sta cy
    lda #0
    sta cy+1
    lda #<(-$03B0)
    sta tmp+2
    lda #>(-$03B0)
    sta tmp+3
    lda #EB_SLAG
    jsr ebullet_spawn
    lda #SFX_DROP
    jsr play_sfx
@tick:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

; Las bolas que llegan al suelo se quedan en brasa.
slag_land:
    ldx #MAX_BULLET-1
@each:
    lda e_type,x
    cmp #EB_SLAG
    bne @next
    lda e_y,x
    cmp #156
    bcc @next
    stx smith_i
    lda e_x,x
    clc
    adc #8
    sta cx
    lda e_xh,x
    adc #0
    sta cx+1
    lda #168
    sta cy
    lda #0
    sta cy+1
    sta e_type,x
    lda #world7.BLOCK_flame_top
    ldx #30                 ; 120 cuadros
    jsr block_temp
    lda #SFX_FLAME
    jsr play_sfx
    ldx smith_i
@next:
    dex
    bpl @each
    rts

b_pull:
    dec boss_timer
    beq @drop
    lda boss_timer
    lsr a
    lsr a
    and #1
    cmp press_shake
    beq @done
    sta press_shake
    jmp press_paint
@drop:
    lda #0
    sta press_shake
    sta press_t
    lda #1
    sta press_move
    lda #B_DROP
    sta boss_state
    lda #DROP_TIME
    sta boss_timer
@done:
    rts

b_drop:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

; La prensa va por su cuenta: cae, espera abajo y sube.
press_run:
    lda press_move
    beq @done
    cmp #2
    beq @down
    bcs @up
    inc press_t
    lda press_t
    and #1
    bne @done
    inc press_row
    jsr press_paint
    lda press_row
    cmp #9
    bne @done
    lda #2
    sta press_move
    lda #PRESS_REST
    sta press_t
    lda #12
    sta shake
    lda #SFX_SLAM
    jmp play_sfx
@down:
    dec press_t
    bne @done
    inc press_move
    rts
@up:
    inc press_t
    lda press_t
    and #3
    bne @done
    dec press_row
    jsr press_paint
    lda press_row
    cmp #1
    bne @done
    lda #0
    sta press_move
@done:
    rts

press_hurt:
    lda press_move
    beq @done
    lda #114
    sta b_x
    lda #>MAX_CAM
    sta b_x+1
    lda press_row
    asl a
    asl a
    asl a
    asl a
    sta b_y
    lda #0
    sta b_y+1
    lda #28
    sta b_w
    lda #32
    sta b_h
    jsr player_box
    jsr boxes_overlap
    bcc @done
    lda #PRESS_DMG
    ldx #0
    jmp player_damage_by
@done:
    rts

press_paint:
    lda #$70
    ldx #0
    jsr @column
    lda #$80
    ldx #1
@column:                  ; A = byte bajo de la columna, X = 0 la izquierda y 1 la derecha
    sta lvl_ptr
    lda #>(level_ram+MAX_CAM)
    sta lvl_ptr+1
    ldy #1
@row:
    cpy press_row
    bcc @rod
    beq @top
    tya
    sbc press_row
    cmp #1
    beq @bottom
    lda press_shaft,x
    bne @put
@rod:
    lda press_rod,x
    bne @put
@top:
    lda press_top,x
    bne @put
@bottom:
    lda press_shake
    beq @still
    lda press_shaken,x
    bne @put
@still:
    lda press_low,x
@put:
    sta (lvl_ptr),y
    iny
    cpy #11
    bne @row
    inc lvl_ptr           ; la fila 1: se repite para pedir que suba la columna
    ldy #0
    lda (lvl_ptr),y
    jmp block_put
press_shaft:  .byte world7.BLOCK_shaft_l, world7.BLOCK_shaft_r
press_rod:    .byte world7.BLOCK_rod_l, world7.BLOCK_rod_r
press_top:    .byte world7.BLOCK_press_tl, world7.BLOCK_press_tr
press_low:    .byte world7.BLOCK_press_bl, world7.BLOCK_press_br
press_shaken: .byte world7.BLOCK_shake_l, world7.BLOCK_shake_r

; Furioso: un tercio lateral cada vez se calienta, quema y se enfría. Una columna por cuadro.
heat_run:
    lda heat_side
    bne @go
    ldx #1                  ; empieza por el lado de Aria
    lda px
    bpl @first
    inx
@first:
    stx heat_side
@go:
    ldx #world7.BLOCK_warm
    lda heat_t
    cmp #5
    bcc @paint
    ldx #world7.BLOCK_hot
    sec
    sbc #48
    cmp #5
    bcc @paint
    ldx #world7.BLOCK_grill
    sbc #96
    cmp #5
    bcs @clock
@paint:
    ldy heat_side
    cpy #2
    bne @column
    adc #9                  ; con C=1: +10
@column:
    jsr floor_block
    ldy #SFX_STEAM
    lda heat_t
    beq @sound
    ldy #SFX_FLAME
    cmp #48
    bne @clock
@sound:
    tya
    jsr play_sfx
@clock:
    inc heat_t
    lda heat_t
    cmp #150
    bcc @done
    lda #0
    sta heat_t
    lda heat_side
    eor #3
    sta heat_side
@done:
    rts

; A = columna de la arena, X = bloque para su suelo
floor_block:
    asl a
    asl a
    asl a
    asl a
    ora #8
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #184
    sta cy
    lda #0
    sta cy+1
    txa
    jmp block_set

; Al morir: se apagan las diez columnas laterales, una por cuadro.
cool_floor:
    lda cool_i
    cmp #10
    bcs @done
    inc cool_i
    cmp #5
    bcc @paint
    adc #4                  ; con C=1: +5
@paint:
    ldx #world7.BLOCK_grill
    jmp floor_block
@done:
    rts

bullets:                  ; daño, elemento, caja, marcas, dibujo
    .byte 3, V_FIRE, 2, 4, 12, 12, BF_GROUND|BF_ANIM, MS_blast0
    .byte 3, V_FIRE, 2, 2, 12, 12, BF_FALL|BF_GHOST|BF_ANIM, MS_slag0
    .byte 3, V_FIRE, 2, 2, 12, 12, BF_GHOST, MS_drip0

; por estado, desde B_INTRO
poses:
    .byte MS_boss_idle, MS_boss_idle, MS_boss_raise, MS_boss_slam, MS_boss_stoke, MS_boss_toss
    .byte MS_boss_pull, MS_boss_pull, MS_boss_slam

bank_draw:
    ldy #MS_boss_idle
    ldx boss_state
    bmi @draw
    beq @draw
    ldy poses-1,x
    cpx #B_SLAM             ; mide 40: mirando a la izquierda, el mazo sale 8 px por delante
    beq @wide
    cpx #B_RAIN
    bne @draw
@wide:
    lda boss_dir
    beq @draw
    lda spr_x
    sec
    sbc #8
    sta spr_x
    bcs @draw
    dec spr_x+1
@draw:
    jsr paint
    lda boss_state
    cmp #B_RAIN
    bne @press
    lda #RAIN_TIME
    sec
    sbc boss_timer          ; cada tanda tiene su sombra SHADE_TIME cuadros
    cmp #WAVE_GAP
    bcc @wave
    sbc #WAVE_GAP
@wave:
    cmp #SHADE_TIME
    bcs @done
    lda #3
    sta smith_i
@shadow:
    ldx smith_i
    lda drip_col,x
    asl a
    asl a
    asl a
    asl a
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_FLOOR-16
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    ldy #MS_drip_shade
    jsr paint
    dec smith_i
    bpl @shadow
    rts
@press:
    lda frame               ; la sombra de la prensa parpadea
    and #4
    beq @done
    lda press_move
    cmp #1
    beq @shade
    lda boss_state
    cmp #B_PULL
    bne @done
@shade:
    lda #112
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #176
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    ldy #MS_shade0
    jmp paint
@done:
    rts
