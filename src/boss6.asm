; La Centinela Azul: arpón (según la altura), burbujas (entre la espuma) y embestida a nado (se salta o se sube al muelle).
HIT_X     = 4                     ; de pie
HIT_Y     = 4
HIT_W     = 24
HIT_H     = 44
TOUCH_X   = 5
TOUCH_Y   = 8
TOUCH_W   = 22
TOUCH_H   = 40
TOUCH_DMG = 4
STAND     = BOSS_FLOOR - 48
SIDE_L    = 16                    ; byte bajo de boss_x en cada orilla
SIDE_R    = 192

B_IDLE  = 2
B_AIM   = 3
B_THROW = 4
B_SWELL = 5
B_BLOW  = 6
B_FOAM  = 7
B_SWIM  = 8

REST_CALM   = 32
REST_RAGE   = 24                  ; furiosa: menos pausa
AIM_TIME    = 30
THROW_TIME  = 24
SWELL_TIME  = 24
BLOW_TIME   = 72
FOAM_TIME   = 30
BUBBLE_LIFE = 150
BUBBLE_GAP  = 20
HIGH        = 131
LOW         = 160
EB_HARPOON  = EB_OWN
EB_BUBBLE   = EB_OWN+1

; las x de la arena son su byte bajo
.assert (MAX_CAM & $FF) == 0

harpoon_y  = level_vars+0
bubble_x   = level_vars+1         ; la primera de las cuatro, de 0 a 55
tide       = level_vars+2         ; 0 nada, 1 empuja a la derecha, 2 a la izquierda
azure_i    = level_vars+3
azure_flip = level_vars+4

; Ataques por turnos: en calma y en la segunda fase.
pattern:
    .byte B_AIM, B_SWELL, B_FOAM, B_AIM, B_FOAM, B_SWELL, B_AIM, B_FOAM
    .byte B_FOAM, B_SWELL, B_AIM, B_FOAM, B_AIM, B_SWELL, B_FOAM, B_AIM
; por estado, desde B_AIM
durations: .byte AIM_TIME, 0, SWELL_TIME, 0, FOAM_TIME
sounds:    .byte SFX_CHARGE, 0, SFX_STEAM, 0, SFX_ALERT

bank_start:
    lda #V_WATER
    sta boss_elem
    lda #SIDE_R
    sta boss_x
    lda #>MAX_CAM
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    rts

bank_tick:
    lda boss_state
    beq @done
    bmi @off
    jsr @step
    jsr current
    jmp set_boxes
@off:
    lda #0                  ; la furia o la caída paran la corriente
    sta tide
    jsr boss_gravity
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
    .word b_intro-1, b_idle-1, b_aim-1, b_throw-1, b_swell-1, b_blow-1, b_foam-1, b_swim-1

; Las dos cajas según la postura.
set_boxes:
    ldx #7
    lda boss_state
    cmp #B_FOAM
    bne @swim
    ldx #15
@swim:
    cmp #B_SWIM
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
    .byte 4, 20, 24, 28, 5, 24, 22, 24      ; encogida
    .byte 0, 22, 32, 20, 0, 24, 32, 16      ; nadando

; La corriente solo empuja a Aria dentro del agua.
current:
    lda wet
    beq @done
    lda tide
    beq @done
    cmp #2
    beq @left
    lda push
    clc
    adc #$80
    sta push
    bcc @done
    inc push+1
@done:
    rts
@left:
    lda push
    sec
    sbc #$80
    sta push
    bcs @done
    dec push+1
    rts

rest:
    lda #B_IDLE
    sta boss_state
    lda boss_rage
    beq @calm
    lda #REST_RAGE
    bne @set
@calm:
    lda #REST_CALM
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
    lda #SFX_SPLASH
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
    lda durations-B_AIM,x
    sta boss_timer
    lda sounds-B_AIM,x
    jsr play_sfx
    lda boss_rage
    beq @calm
    lda boss_attack         ; furiosa: la corriente cambia de lado en cada ataque
    and #1
    clc
    adc #1
    sta tide
@calm:
    lda boss_state
    cmp #B_SWELL
    beq @swell
    cmp #B_FOAM
    beq @foam
    lda #HIGH               ; el arpón: alto si Aria está en un muelle o en el aire
    ldx py
    cpx #132
    bcc @height
    lda #LOW
@height:
    sta harpoon_y
@done:
    rts
@swell:
    lda px                  ; una burbuja, justo debajo de Aria
    sec
    sbc #3                  ; el motor no la deja bajar de x=4
@mod:
    cmp #56
    bcc @bubble
    sbc #56
    bcs @mod
@bubble:
    sta bubble_x
    rts
@foam:
    ldx #0                  ; nada hacia la otra orilla
    lda boss_x
    cmp #104
    bcc @dir
    inx
@dir:
    stx boss_dir
    rts

b_aim:
    dec boss_timer
    bne @done
    lda #B_THROW
    sta boss_state
    lda #THROW_TIME
    sta boss_timer
    jsr hand
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda harpoon_y
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #>$0400
    ldx boss_dir
    beq @speed
    lda #>(-$0400)
@speed:
    sta tmp+1
    lda #EB_HARPOON
    jsr ebullet_spawn
    lda #SFX_BLADE
    jmp play_sfx
@done:
    rts

; A = x del arpón en su mano
hand:
    lda boss_dir
    beq @right
    lda boss_x
    sec
    sbc #12
    rts
@right:
    lda boss_x
    clc
    adc #28
    rts

b_throw:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_swell:
    dec boss_timer
    bne @done
    lda #B_BLOW
    sta boss_state
    lda #BLOW_TIME
    sta boss_timer
@done:
    rts

b_blow:
    ldx #3
@turn:
    lda boss_timer
    cmp release,x
    beq @blow
    dex
    bpl @turn
    bmi @tick
@blow:
    lda boss_dir            ; de la jefa hacia el otro lado
    beq @order
    txa
    eor #3
    tax
@order:
    jsr bubble_at
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #LOW
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+1
    lda #<(-$00C0)
    sta tmp+2
    lda #>(-$00C0)
    sta tmp+3
    lda #EB_BUBBLE
    jsr ebullet_spawn
    bcc @tick
    lda #BUBBLE_LIFE
    sta e_time,x
    lda #SFX_DROP
    jsr play_sfx
@tick:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts
; el boss_timer en que sale cada una, por orden
release: .byte BLOW_TIME, BLOW_TIME-BUBBLE_GAP, BLOW_TIME-2*BUBBLE_GAP, BLOW_TIME-3*BUBBLE_GAP

; X = burbuja (0 a 3, de izquierda a derecha) -> A = su x
bubble_at:
    lda bubble_x
    cpx #0
    beq @done
    clc
    adc spread,x
@done:
    rts
spread: .byte 0, 56, 112, 168

b_foam:
    dec boss_timer
    bne @done
    lda #B_SWIM
    sta boss_state
    lda #SFX_SPLASH
    jmp play_sfx
@done:
    rts

b_swim:
    lda boss_dir
    beq @right
    lda boss_x
    sec
    sbc #4
    cmp #SIDE_L+1
    bcs @move
    lda #SIDE_L
    bne @arrive
@right:
    lda boss_x
    clc
    adc #4
    cmp #SIDE_R
    bcc @move
    lda #SIDE_R
@arrive:
    sta boss_x
    jmp rest
@move:
    sta boss_x
    rts

bullets:                  ; daño, elemento, caja, marcas, dibujo
    .byte 3, V_WATER, 1, 6, 14, 4, BF_FLIP, MS_harpoon0
    .byte 3, V_WATER, 2, 2, 12, 12, BF_POP|BF_GHOST, MS_bubble0

; por estado, desde B_INTRO
poses:
    .byte MS_boss_idle, MS_boss_idle, MS_boss_aim, MS_boss_aim, MS_boss_swell, MS_boss_swell
    .byte MS_boss_crouch, MS_boss_swim0

bank_draw:
    ldy #MS_boss_idle
    ldx boss_state
    bmi @draw
    beq @draw
    ldy poses-1,x
    cpx #B_AIM
    beq @arm
    cpx #B_THROW
    bne @low
@arm:
    lda harpoon_y
    cmp #HIGH
    bne @draw
    ldy #MS_boss_lift
    bne @draw
@low:
    cpx #B_FOAM
    bcc @draw
    lda spr_y               ; encogida o nadando: 16 px más abajo
    clc
    adc #16
    sta spr_y
    bcc @down
    inc spr_y+1
@down:
    cpx #B_SWIM
    bne @draw
    lda spr_x               ; nadando es más ancha: 4 a la izquierda
    sec
    sbc #4
    sta spr_x
    bcs @stroke
    dec spr_x+1
@stroke:
    lda frame
    and #4
    beq @draw
    ldy #MS_boss_swim1
@draw:
    jsr paint
    lda #0
    sta azure_flip
    lda boss_state
    cmp #B_AIM
    bne @marks
    lda boss_dir
    bne @held
    lda #$40
    sta azure_flip
@held:
    jsr hand
    ldx harpoon_y
    ldy #MS_harpoon0
    jsr at
    jmp flow
@marks:
    cmp #B_SWELL
    beq @bubbles
    cmp #B_BLOW
    beq @bubbles
    cmp #B_FOAM
    bne flow
    lda frame
    and #4
    bne @behind
    lda boss_x
    sec
    sbc #8
    jmp @splash
@behind:
    lda boss_x
    clc
    adc #32
@splash:
    ldx #144
    ldy #MS_foam0
    jsr at
    jmp flow
@bubbles:
    lda #3
    sta azure_i
@each:
    ldx azure_i
    lda boss_state
    cmp #B_SWELL
    beq @pending
    txa                     ; ¿ha salido ya? según su turno
    ldy boss_dir
    beq @turn
    eor #3
@turn:
    tay
    lda boss_timer
    cmp release,y
    bcc @next
@pending:
    lda frame               ; parpadean de dos en dos
    lsr a
    lsr a
    clc
    adc azure_i
    and #1
    bne @next
    jsr bubble_at
    clc
    adc #4
    ldx #LOW
    ldy #MS_foam0
    jsr at
@next:
    dec azure_i
    bpl @each

; Las dos rayas de la corriente.
flow:
    lda tide
    beq @done
    lda #0
    sta azure_flip
    lda tide
    cmp #1
    bne @first
    lda #$40
    sta azure_flip
@first:
    lda #0
    ldx #154
    jsr @stripe
    lda #128
    ldx #164
@stripe:
    sta tmp
    lda frame
    asl a
    clc
    adc tmp
    ldy tide
    cpy #2
    bne @place
    eor #$FF
@place:
    cmp #232
    bcs @done
    ldy #MS_flow0
    jmp at
@done:
    rts

; Pinta Y en la x A de la arena, altura X, reflejado según azure_flip.
at:
    sta cx
    stx cy
    lda #>MAX_CAM
    sta cx+1
    lda #0
    sta cy+1
    tya
    pha
    jsr screen_pos
    lda azure_flip
    sta spr_flip
    pla
    tay
    jmp paint
