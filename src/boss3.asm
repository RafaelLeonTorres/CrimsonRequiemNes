; El Centinela pálido: aliento (se salta), carámbanos (se sale de la sombra) y derrape (se salta). Patina; furioso, púas (se anda).
HIT_X     = 4                     ; de pie
HIT_Y     = 4
HIT_W     = 24
HIT_H     = 44
TOUCH_X   = 5
TOUCH_Y   = 8
TOUCH_W   = 22
TOUCH_H   = 40
TOUCH_DMG = 4
EASE_REST = 8             ; cuadros más de descanso en EASY y NORMAL
STAND     = BOSS_FLOOR - 48
MAX_X     = MAX_CAM + 240 - 32
LOW_Y     = 48 - 28               ; agachado y derrapando mide 28

B_IDLE   = 2
B_INHALE = 3
B_BLOW   = 4
B_CALL   = 5
B_CROUCH = 6
B_SLIDE  = 7
B_SPIKE  = 8

SPIKE_GAP  = 40                   ; de una marca a la siguiente
SPIKE_WARN = 30                   ; y de cada marca a su pico
SPIKE_LIFE = 16
SPIKE_TIME = 2*SPIKE_GAP+SPIKE_WARN+SPIKE_LIFE
NEAR       = 80                   ; patina para quedar entre estas distancias de Aria
FAR        = 120

SHADOWS   = 36                    ; cuadros de sombra
ICE_FALL  = 44                    ; y los que se le dejan para caer
EB_BREATH = EB_OWN
EB_ICICLE = EB_OWN + 1
EB_SPIKE  = EB_OWN + 2

; las x de la arena son su byte bajo
.assert (MAX_CAM & $FF) == 0

ice_n    = level_vars+0           ; carámbanos de esta tanda y sus columnas de 16 px
ice_col  = level_vars+1           ; 5; la primera, la de Aria
ice_i    = level_vars+6
blk_on   = level_vars+7           ; hay un bloque clavado: su x y lo que tapó
blk_x    = level_vars+8
blk_old  = level_vars+9
lean     = level_vars+10          ; 0 quieta, 1 patina hacia Aria, 2 se aparta
spike_x  = level_vars+11

; Ataques por turnos: en calma y en la segunda fase.
pattern:
    .byte B_INHALE, B_CALL, B_CROUCH, B_INHALE, B_CROUCH, B_CALL, B_INHALE, B_CROUCH
    .byte B_SPIKE, B_CALL, B_CROUCH, B_INHALE, B_SPIKE, B_CROUCH, B_CALL, B_INHALE
; por estado, desde B_INHALE
durations: .byte 30, 0, SHADOWS+ICE_FALL, 30, 0, SPIKE_TIME
sounds:    .byte SFX_WHIRL, 0, SFX_FREEZE, SFX_ALERT_CHARGE, 0, SFX_ALERT

bank_start:
    lda #V_ICE
    sta boss_elem
    lda #<(MAX_X-16)
    sta boss_x
    lda #>(MAX_X-16)
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    rts

bank_tick:
    lda boss_state
    beq @done
    bmi @boxes              ; la furia y la caída: de pie
    jsr @step
@boxes:
    jmp set_boxes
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
    .word b_intro-1, b_idle-1, b_inhale-1, b_blow-1, b_call-1, b_crouch-1, b_slide-1, b_spike-1

; Las dos cajas según la postura.
set_boxes:
    ldx #7
    lda boss_state
    cmp #B_CROUCH
    bne @slide
    ldx #15
@slide:
    cmp #B_SLIDE
    bne @copy
    ldx #23
@copy:
    ldy #7
@each:
    lda boxes,x
    sta boss_hit,y
    dex
    dey
    bpl @each
    rts
boxes:
    .byte HIT_X, HIT_Y, HIT_W, HIT_H, TOUCH_X, TOUCH_Y, TOUCH_W, TOUCH_H
    .byte HIT_X, LOW_Y, HIT_W, 28, TOUCH_X, LOW_Y, TOUCH_W, 28
    .byte 0, LOW_Y, 32, 28, 0, LOW_Y, 32, 28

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
    ldx dif
    cpx #2                ; HARD
    beq @store
    adc #EASE_REST        ; C=0 tras el cpx
@store:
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
    dec boss_timer
    beq @attack
    jmp skate
@attack:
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
    lda durations-B_INHALE,x
    sta boss_timer
    lda sounds-B_INHALE,x
    jsr play_sfx
    lda boss_state
    cmp #B_SPIKE
    bne @call
    jmp mark
@call:
    cmp #B_CALL
    bne @done
    jmp aim
@done:
    rts

; 0,75 px por cuadro hasta quedar entre NEAR y FAR de Aria; el bloque clavado la para como una pared.
skate:
    lda #0
    sta lean
    lda boss_x
    sta tmp+1               ; donde estaba
    clc
    adc #16
    sta tmp
    lda px
    clc
    adc #PW/2
    ldx #0                  ; X = 0: Aria a la derecha
    sec
    sbc tmp
    bcs @abs
    eor #$FF
    adc #1
    inx
@abs:
    ldy #1                  ; acercarse
    cmp #FAR+1
    bcs @go
    cmp #NEAR
    bcs @done
    iny                     ; apartarse: hacia el otro lado
    txa
    eor #1
    tax
@go:
    sty tmp+2
    cpx #0
    bne @left
    lda boss_x
    cmp #<MAX_X
    bcs @done
    lda boss_xsub
    adc #$C0                ; C=0
    sta boss_xsub
    lda boss_x
    adc #0
    jmp @move
@left:
    lda boss_x
    cmp #<BOSS_MIN_X+1
    bcc @done
    lda boss_xsub
    sec
    sbc #$C0
    sta boss_xsub
    lda boss_x
    sbc #0
@move:
    sta boss_x
    lda blk_on
    beq @moved
    lda boss_x              ; ¿se mete en el bloque?
    sec
    sbc blk_x
    clc
    adc #31
    cmp #47
    bcs @moved
    lda blk_x
    jsr cell
    jsr kind_at
    cmp #K_MELT             ; derretido ya no estorba
    bne @moved
    lda tmp+1
    sta boss_x
    rts
@moved:
    lda tmp+2
    sta lean
@done:
    rts

; Marca el suelo donde está Aria.
mark:
    lda px
    sec
    sbc #(16-PW)/2
    bcs @set
    lda #0
@set:
    sta spike_x
    rts

b_spike:
    dec boss_timer
    beq @rest
    lda boss_timer
    cmp #SPIKE_TIME-SPIKE_WARN
    beq @spike
    cmp #SPIKE_TIME-SPIKE_GAP-SPIKE_WARN
    beq @spike
    cmp #SPIKE_TIME-2*SPIKE_GAP-SPIKE_WARN
    beq @spike
    cmp #SPIKE_TIME-SPIKE_GAP
    beq @mark
    cmp #SPIKE_TIME-2*SPIKE_GAP
    bne @done
@mark:
    lda #SFX_ALERT
    jsr play_sfx
    jmp mark
@spike:
    lda spike_x
    jsr cell
    lda #BOSS_FLOOR-32
    sta cy
    lda #0
    sta tmp
    sta tmp+1
    sta tmp+2
    sta tmp+3
    lda #EB_SPIKE
    jsr ebullet_spawn
    bcc @done
    lda #SPIKE_LIFE+1       ; se descuenta ya en este cuadro
    sta e_time,x
    lda #SFX_SHARD
    jmp play_sfx
@rest:
    jmp rest
@done:
    rts

b_inhale:
    dec boss_timer
    bne @done
    lda #B_BLOW
    sta boss_state
    lda #24
    sta boss_timer
    lda boss_dir
    beq @right
    lda boss_x              ; a su izquierda; no antes de x=24, que se iría de la pantalla sin verse
    sec
    sbc #72
    bcs @left
    lda #0
@left:
    clc
    adc #24
    sta cx
    lda #<(-$0300)
    sta tmp
    lda #>(-$0300)
    bne @spawn
@right:
    lda boss_x
    clc
    adc #32
    sta cx
    lda #0
    sta tmp
    lda #>$0300
@spawn:
    sta tmp+1
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_FLOOR-16
    sta cy
    lda #0
    sta tmp+2
    sta tmp+3
    lda #EB_BREATH
    jsr ebullet_spawn
    lda #SFX_FLAME
    jmp play_sfx
@done:
    rts

b_blow:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

; Elige las columnas. Con cinco, tres seguidas quedan libres (48 px) y ninguna toca a otra.
aim:
    lda px
    clc
    adc #PW/2
    lsr a
    lsr a
    lsr a
    lsr a
    sta ice_col
    lda boss_rage
    bne @five
    jsr random
    and #3
    clc
    adc #3
    adc ice_col
    and #15
    sta ice_col+1
    jsr random
    and #3
    clc
    adc #3
    sta tmp
    lda ice_col
    sec
    sbc tmp
    and #15
    sta ice_col+2
    lda #3
    sta ice_n
    rts
@five:
    lda #5
    sta ice_n
    jsr random
    and #15                 ; tmp = primera columna del hueco, 0 a 13
@fit:
    cmp #14
    bcc @in
    sbc #14
@in:
    sta tmp
    lda ice_col             ; el hueco no puede ser donde está Aria
    sec
    sbc tmp
    cmp #3
    bcs @clear
    lda tmp
    clc
    adc #3
    bne @fit
@clear:
    sbc #3                  ; columnas de Aria tras el hueco, de 0 a 12 (C=1)
    and #15
    tay
    ldx #0
@each:
    tya
    sec
    adc tmp
    adc #2                  ; hueco + 3 + Y
    and #15
    sta ice_col,x
    iny
    iny
    cpy #13
    bcc @next
    tya
    sbc #13                 ; la vuelta es de 13: nunca quedan dos pegados
    tay
@next:
    inx
    cpx #5
    bne @each
    rts

b_call:
    dec boss_timer
    beq @rest
    lda boss_timer
    cmp #ICE_FALL
    beq drop
    cmp #4                  ; el carámbano ya está abajo
    bne @done
    lda boss_rage
    beq @done
    jmp plant
@rest:
    jmp rest
@done:
    rts

drop:
    lda #0
    sta ice_i
@each:
    ldx ice_i
    lda ice_col,x
    asl a
    asl a
    asl a
    asl a
    ora #4
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #0
    sta cy
    sta tmp
    sta tmp+1
    sta tmp+2
    lda #4                  ; 4 px por cuadro
    sta tmp+3
    lda #EB_ICICLE
    jsr ebullet_spawn
    bcc @next
    lda #43                 ; llega al suelo y se acaba
    sta e_time,x
@next:
    inc ice_i
    lda ice_i
    cmp ice_n
    bne @each
    lda #SFX_SHARD
    jmp play_sfx

; (cx, cy) = un punto de la fila 10, en la x A de la arena
cell:
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_FLOOR-8
    sta cy
    lda #0
    sta cy+1
    rts

; Quita el bloque de antes y clava otro donde cayó uno de los que no apuntaban a Aria.
plant:
    lda blk_on
    beq @new
    lda blk_x
    jsr cell
    lda blk_old
    jsr block_set
    lda #0
    sta blk_on
@new:
    lda #1
    sta ice_i
@each:
    ldx ice_i
    lda ice_col,x
    cmp #2                  ; ni pegado a los bordes: no encierra a nadie
    bcc @next
    cmp #14
    bcs @next
    asl a
    asl a
    asl a
    asl a
    sta blk_x
    lda px                  ; encima de Aria, no
    sec
    sbc blk_x
    clc
    adc #PW-1
    cmp #PW+15
    bcc @next
    lda boss_x              ; ni del jefe
    sec
    sbc blk_x
    clc
    adc #31
    cmp #47
    bcc @next
    lda blk_x
    jsr cell
    jsr coll_at             ; X = el bloque que hay ahí
    stx blk_old
    inc blk_on
    lda #world3.BLOCK_ice_block
    jsr block_set
    lda #SFX_SLAM
    jmp play_sfx
@next:
    inc ice_i
    lda ice_i
    cmp #5
    bne @each
    rts

b_crouch:
    dec boss_timer
    bne @done
    lda #B_SLIDE
    sta boss_state
@done:
    rts

; 3 px por cuadro hasta el borde de la arena o el bloque: tmp = donde se para.
b_slide:
    lda #<BOSS_MIN_X
    ldx boss_dir
    bne @edge
    lda #<MAX_X
@edge:
    sta tmp
    lda blk_on
    beq @move
    lda blk_x
    jsr cell
    jsr kind_at
    cmp #K_MELT             ; FIRE ha podido derretirlo
    bne @move
    lda boss_dir
    beq @right
    lda blk_x               ; hacia la izquierda: solo si está detrás de su borde
    clc
    adc #16
    cmp boss_x
    beq @use
    bcs @move
    bcc @use
@right:
    lda blk_x
    sec
    sbc #32
    bcc @move
    cmp boss_x
    bcc @move
@use:
    sta tmp
@move:
    lda boss_dir
    beq @plus
    lda boss_x
    sec
    sbc tmp                 ; lo que le falta
    cmp #4
    bcc @stop
    lda boss_x
    sbc #3
    sta boss_x
    rts
@plus:
    lda tmp
    sec
    sbc boss_x
    cmp #4
    bcc @stop
    lda boss_x
    clc
    adc #3
    sta boss_x
    rts
@stop:
    lda tmp
    sta boss_x
    lda #12
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
    jmp rest

bullets:                  ; daño, elemento, caja, marcas, dibujo
    .byte 3, V_ICE, 0, 0, 48, 16, BF_GHOST|BF_STAY, MS_boss_breath
    .byte 3, V_ICE, 0, 0, 8, 16, BF_GHOST, MS_boss_icicle
    .byte 3, V_ICE, 0, 0, 16, 32, BF_GHOST|BF_STAY, MS_boss_spikes

; por estado, desde B_INTRO
poses: .byte MS_boss_idle, MS_boss_idle, MS_boss_inhale, MS_boss_blow, MS_boss_call, MS_boss_crouch, MS_boss_slide, MS_boss_spike

bank_draw:
    ldy #MS_boss_idle
    ldx boss_state
    bmi @draw
    beq @draw
    ldy poses-1,x
    cpx #B_IDLE
    bne @crouch
    lda lean
    beq @draw
    ldy #MS_boss_leanf
    cmp #1
    beq @leaning
    ldy #MS_boss_leanb
@leaning:
    lda spr_x               ; mide 36: 2 a cada lado
    sec
    sbc #2
    sta spr_x
    bcs @draw
    dec spr_x+1
    jmp @draw
@crouch:
    cpx #B_CROUCH
    bne @draw
    lda frame               ; tiembla antes de salir disparado
    and #2
    beq @draw
    inc spr_x
    bne @draw
    inc spr_x+1
@draw:
    jsr paint
    lda boss_state
    cmp #B_SPIKE
    bne @call
    lda #SPIKE_TIME
    sec
    sbc boss_timer          ; cuadros desde la primera marca
    cmp #2*SPIKE_GAP+SPIKE_WARN
    bcs @done
@turn:
    cmp #SPIKE_GAP
    bcc @warned
    sbc #SPIKE_GAP
    bcs @turn
@warned:
    cmp #SPIKE_WARN
    bcs @done
    lda spike_x
    jsr cell
    lda #BOSS_FLOOR-16
    sta cy
    jsr screen_pos
    ldy #MS_boss_mark
    jmp paint
@call:
    cmp #B_CALL
    bne @done
    lda boss_timer
    cmp #ICE_FALL+1
    bcc @done
    lda #0
    sta ice_i
@shadow:
    ldx ice_i
    lda ice_col,x
    asl a
    asl a
    asl a
    asl a
    jsr cell
    lda #BOSS_FLOOR
    sta cy
    jsr screen_pos
    ldy #MS_boss_shadow
    jsr paint
    inc ice_i
    lda ice_i
    cmp ice_n
    bne @shadow
@done:
    rts
