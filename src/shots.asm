; Balas enemigas, efectos y solapamiento de cajas. Los disparos de Aria están en voices.asm.

; C=1 si las cajas a_ y b_ se solapan. No toca X ni Y.
boxes_overlap:
    lda b_x               ; t = b.x + b.w - a.x; hay solape si 0 < t < a.w + b.w
    clc
    adc b_w
    sta ov_t
    lda b_x+1
    adc #0
    sta ov_t+1
    lda ov_t
    sec
    sbc a_x
    sta ov_t
    lda ov_t+1
    sbc a_x+1
    bne @no
    lda ov_t
    beq @no
    sec
    sbc a_w
    bcc @vertical
    cmp b_w
    bcs @no
@vertical:
    lda b_y
    clc
    adc b_h
    sta ov_t
    lda b_y+1
    adc #0
    sta ov_t+1
    lda ov_t
    sec
    sbc a_y
    sta ov_t
    lda ov_t+1
    sbc a_y+1
    bne @no
    lda ov_t
    beq @no
    sec
    sbc a_h
    bcc @yes
    cmp b_h
    bcs @no
@yes:
    sec
    rts
@no:
    clc
    rts

; a_ = caja de Aria
player_box:
    lda px
    sta a_x
    lda px+1
    sta a_x+1
    lda py
    sta a_y
    lda py+1
    sta a_y+1
    lda #PW
    sta a_w
    lda #PH
    sta a_h
    lda duck
    beq @done
    lda a_y
    clc
    adc #DUCK_TOP
    sta a_y
    bcc @low
    inc a_y+1
@low:
    lda #PH-DUCK_TOP
    sta a_h
@done:
    rts

; ---------------------------------------------------------- balas enemigas
; Cada tipo son 8 bytes: daño, elemento, su caja desde (e_x, e_y) (dx, dy, ancho y alto), marcas BF_x y dibujo.
; Los del motor; los de cada banco, desde EB_OWN, están en su tabla `bullets`.
engine_bullets:
    .byte 2, 0, 0, 0, 6, 6, 0, 0
    .byte 3, 0, 0, 4, 12, 12, BF_GROUND|BF_STAY, 0

; X = bala -> ptr2 = sus 8 bytes
bullet_data:
    lda e_type,x
    cmp #EB_OWN
    bcs @own
    asl a
    asl a
    asl a
    adc #<(engine_bullets-8)
    sta ptr2
    lda #>(engine_bullets-8)
    adc #0
    sta ptr2+1
    rts
@own:
    sbc #EB_OWN
    asl a
    asl a
    asl a
    adc bullet_ptr
    sta ptr2
    lda bullet_ptr+1
    adc #0
    sta ptr2+1
    rts

; A = tipo, cx/cy = origen, tmp = vx (8.8), tmp+2 = vy (8.8). C=1 y X = su hueco si ha salido.
ebullet_spawn:
    sta tmp+4
    ldx #0
@find:
    lda e_type,x
    beq @free
    inx
    cpx #MAX_BULLET
    bne @find
    clc
    rts
@free:
    lda tmp+4
    sta e_type,x
    lda cx
    sta e_x,x
    lda cx+1
    sta e_xh,x
    lda cy
    sta e_y,x
    lda #0
    sta e_xsub,x
    sta e_ysub,x
    sta e_time,x
    lda tmp
    sta e_vxl,x
    lda tmp+1
    sta e_vxh,x
    lda tmp+2
    sta e_vyl,x
    lda tmp+3
    sta e_vyh,x
    sec
    rts

ebullets_update:
    ldx #MAX_BULLET-1
@loop:
    lda e_type,x
    beq @next
    stx shot_i
    jsr ebullet_step
    ldx shot_i
@next:
    dex
    bpl @loop
    rts

ebullet_step:
    jsr bullet_data
    ldy #6
    lda (ptr2),y
    sta tmp+5             ; sus marcas, hasta el final
    and #BF_FALL
    beq @time
    lda e_vyl,x
    clc
    adc #$20
    sta e_vyl,x
    lda e_vyh,x
    adc #0
    sta e_vyh,x
    bmi @time
    cmp #4
    bcc @time
    lda #4
    sta e_vyh,x
    lda #0
    sta e_vyl,x
@time:
    lda e_time,x
    beq @move
    dec e_time,x
    beq @off
@move:
    ldy #0
    lda e_vxh,x
    bpl @positive
    dey
@positive:
    lda e_xsub,x
    clc
    adc e_vxl,x
    sta e_xsub,x
    lda e_x,x
    adc e_vxh,x
    sta e_x,x
    tya
    adc e_xh,x
    sta e_xh,x
    lda e_ysub,x
    clc
    adc e_vyl,x
    sta e_ysub,x
    lda e_y,x
    adc e_vyh,x
    sta e_y,x
    cmp #208              ; también cubre la salida por arriba
    bcs @off
    lda e_x,x
    sec
    sbc cam_x
    lda e_xh,x
    sbc cam_x+1
    beq @visible
@off:
    jmp bullet_gone
@visible:
    lda tmp+5
    and #BF_GHOST
    beq @terrain
    jmp @touch
@terrain:
    ldy #4                ; el centro de su caja, contra las paredes
    lda (ptr2),y
    lsr a
    ldy #2
    clc
    adc (ptr2),y
    clc
    adc e_x,x
    sta cx
    lda e_xh,x
    adc #0
    sta cx+1
    ldy #5
    lda (ptr2),y
    lsr a
    ldy #3
    clc
    adc (ptr2),y
    clc
    adc e_y,x
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    ldx shot_i
    cmp #COL_SOLID
    beq @off
    lda tmp+5
    and #BF_GROUND|BF_ROLL
    beq @touch
    ldy #3                ; y lo que tiene justo debajo
    lda (ptr2),y
    ldy #5
    clc
    adc (ptr2),y
    sta tmp+4
    clc
    adc e_y,x
    sta cy
    jsr coll_at
    ldx shot_i
    cmp #COL_SOLID
    beq @floor
    cmp #COL_PLATFORM
    beq @floor
    lda tmp+5
    bmi @off              ; BF_GROUND: se acabó el suelo
    bpl @touch
@floor:
    lda tmp+5
    and #BF_ROLL
    beq @touch
    lda e_vyh,x
    bmi @touch
    lda cy
    and #$F0
    sec
    sbc tmp+4
    sta e_y,x
    lda #0
    sta e_ysub,x
    sta e_vyl,x
    sta e_vyh,x
@touch:
    lda e_x,x             ; lejos de Aria solo importa si la puede reventar un disparo
    sec
    sbc px
    clc
    adc #48
    cmp #96
    lda tmp+5
    and #BF_POP
    bne @box
    bcc @box
    rts
@box:
    ldy #2
    lda (ptr2),y
    clc
    adc e_x,x
    sta b_x
    lda e_xh,x
    adc #0
    sta b_x+1
    iny
    lda (ptr2),y
    clc
    adc e_y,x
    sta b_y
    lda #0
    adc #0
    sta b_y+1
    iny
    lda (ptr2),y
    sta b_w
    iny
    lda (ptr2),y
    sta b_h
    lda tmp+5
    and #BF_POP
    beq @whirl
    jsr shot_pops
    bcs @burst
@whirl:
    lda whirl             ; el torbellino borra las que se gastan
    beq @wave
    lda tmp+5
    and #BF_STAY
    bne @wave
    jsr whirl_box
    jsr boxes_overlap
    bcs @burst
@wave:
    lda s_type+3          ; la ola de WATER apaga las brasas que alcanza, aunque no se gasten
    cmp #SHOT_CHARGE
    bne @aria
    lda voice
    cmp #V_WATER
    bne @aria
    lda b_h               ; solo el fuego bajo: las columnas y los aros siguen
    cmp #9
    bcs @aria
    ldy #1
    lda (ptr2),y
    cmp #V_FIRE
    bne @aria
    jsr wave_box
    jsr boxes_overlap
    bcs @burst
@aria:
    jsr player_box
    jsr boxes_overlap
    bcc bullet_done
    lda tmp+5
    and #BF_STAY
    bne @hurt
    lda #0
    sta e_type,x
@hurt:
    ldy #1
    lda (ptr2),y
    tax
    dey
    lda (ptr2),y
    beq bullet_done
    jmp player_damage_by
@burst:
    lda b_x
    sta cx
    lda b_x+1
    sta cx+1
    lda b_y
    sec
    sbc #4
    sta cy
    lda #FX_POOF
    jsr fx_spawn
    ldx shot_i
bullet_gone:
    lda #0
    sta e_type,x
bullet_done:
    rts

; ----------------------------------------------------------------- efectos
; A = tipo, cx/cy = esquina superior izquierda. Cambia X.
fx_spawn:
    sta tmp+5
    ldx #0
@find:
    lda f_type,x
    beq @free
    inx
    cpx #MAX_FX
    bne @find
    rts
@free:
    lda tmp+5
    sta f_type,x
    lda cx
    sta f_x,x
    lda cx+1
    sta f_xh,x
    lda cy
    sta f_y,x
    lda #0
    sta f_timer,x
    rts

fx_update:
    ldx #MAX_FX-1
@loop:
    lda f_type,x
    beq @next
    inc f_timer,x
    cmp #FX_SPARK         ; las chispas suben
    bne @age
    dec f_y,x
@age:
    lda f_timer,x
    cmp #16
    bcc @next
    lda #0
    sta f_type,x
@next:
    dex
    bpl @loop
    rts

spark_dx: .byte 0, 14, 4, 10
spark_dy: .byte 4, 8, 18, 22

; Cuatro chispas carmesí alrededor de Aria al caer.
death_sparks:
    lda py+1
    bne @done
    lda #3
    sta tmp+7
@loop:
    ldx tmp+7
    lda spark_dx,x
    clc
    adc px
    sta cx
    lda px+1
    adc #0
    sta cx+1
    lda spark_dy,x
    clc
    adc py
    sta cy
    lda #0
    sta cy+1
    lda #FX_SPARK
    jsr fx_spawn
    dec tmp+7
    bpl @loop
@done:
    rts
