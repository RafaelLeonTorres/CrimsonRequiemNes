; T, torreta: avisa 20 cuadros y dispara en horizontal o en diagonal, según la altura de Aria.
T_HP  = 4
T_DMG = 3
T_ELEM = 0
T_DX  = 1
T_DY  = 2
T_W   = 14
T_H   = 14

upd_T:
    lda px
    sec
    sbc o_x,x
    sta tmp
    lda px+1
    sbc o_xh,x
    sta tmp+1
    bmi @face_left
    lda #0
    beq @face
@face_left:
    lda #1
@face:
    sta o_dir,x
    lda o_xsub,x          ; avisa antes de disparar: al acabar el apunte dispara
    beq @cooldown
    sec
    sbc #1
    sta o_xsub,x
    beq @fire
    rts
@cooldown:
    lda o_timer,x
    beq @ready
    dec o_timer,x
    rts
@ready:
    lda tmp+1             ; |dx| < 144
    beq @close
    cmp #$FF
    beq @negate
    rts
@negate:
    lda #0
    sec
    sbc tmp
    sta tmp
@close:
    lda tmp
    cmp #112              ; siempre dentro de pantalla
    bcc @aiming
    rts
@aiming:
    lda #20
    sta o_xsub,x          ; en vez de disparar empieza el apunte
    rts
@fire:
    lda #0                ; vy = 0 y vx = 2.0, o diagonal según la altura de Aria
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #2
    sta tmp+1
    lda py
    clc
    adc #34
    cmp o_y,x
    bcc @up
    lda o_y,x
    clc
    adc #14
    cmp py
    bcs @aim
    lda #$70              ; hacia abajo
    sta tmp
    sta tmp+2
    lda #1
    sta tmp+1
    sta tmp+3
    bne @aim
@up:
    lda #$70
    sta tmp
    lda #1
    sta tmp+1
    lda #<(-$0170)
    sta tmp+2
    lda #>(-$0170)
    sta tmp+3
@aim:
    lda #12
    ldy o_dir,x
    beq @muzzle
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
    sta tmp+1
    lda #<(-4)
@muzzle:
    clc                   ; x de la boca del cañón: +12 a la derecha, -4 a la izquierda
    bmi @back
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    jmp @shoot
@back:
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #$FF
    sta cx+1
@shoot:
    lda o_y,x
    clc
    adc #3
    sta cy
    lda #90               ; recarga + apunte = el ritmo de antes
    sta o_timer,x
    lda #EB_ORB
    jsr ebullet_spawn
    lda #SFX_ENEMY_SHOT
    jsr play_sfx
@done:
    rts

drw_T:
    ldy #MS_T0
    lda o_timer,x         ; recién disparado, cuadro B; apuntando, los alterna
    cmp #82
    bcs @fired
    lda o_xsub,x
    beq @draw
    lda frame
    and #4
    beq @draw
@fired:
    iny
@draw:
    jmp paint

hit_T = foe_none
