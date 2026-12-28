; Disparos de Aria, balas enemigas, efectos y solapamiento de cajas.

shot_w:   .byte 8, 8, 14          ; por tipo: normal, surge, cargado
shot_h:   .byte 10, 10, 14        ; la caja baja más que el rayo: alcanza a los andantes
shot_dmg: .byte 1, 2, 4

fire_shot:
    lda py+1
    bne @done
    ldx #0
@find:
    lda s_type,x
    beq @free
    inx
    cpx #3                ; como mucho 3 disparos normales a la vez
    bne @find
@done:
    rts
@free:
    lda #SHOT_NORMAL
    ldy surge_timer
    bne @surge
    ldy surge_timer+1
    beq @type
@surge:
    lda #SHOT_SURGE
@type:
    sta s_type,x
    lda facing
    sta s_dir,x
    bne @left
    lda px
    clc
    adc #PW
    sta s_x,x
    lda px+1
    adc #0
    sta s_xh,x
    jmp @y
@left:
    lda px
    sec
    sbc #8
    sta s_x,x
    lda px+1
    sbc #0
    sta s_xh,x
@y:
    lda py
    clc
    adc #10
    ldy duck
    beq @high
    adc #8
@high:
    sta s_y,x
    lda #14
    sta shoot_timer
    lda #SFX_SHOOT
    jmp play_sfx

fire_charged:
    lda s_type+3
    bne @done
    lda py+1
    bne @done
    lda #SHOT_CHARGE
    sta s_type+3
    lda facing
    sta s_dir+3
    bne @left
    lda px
    clc
    adc #PW
    sta s_x+3
    lda px+1
    adc #0
    sta s_xh+3
    jmp @y
@left:
    lda px
    sec
    sbc #16
    sta s_x+3
    lda px+1
    sbc #0
    sta s_xh+3
@y:
    lda py
    clc
    adc #5
    ldy duck
    beq @high
    adc #8
@high:
    sta s_y+3
    lda #18
    sta shoot_timer
    lda #SFX_BLAST
    jmp play_sfx
@done:
    rts

shots_update:
    ldx #3
@loop:
    stx shot_i
    lda s_type,x
    beq @next
    jsr move_shot
    ldx shot_i
    lda s_type,x
    beq @next
    jsr shot_hits
@next:
    ldx shot_i
    dex
    bpl @loop
    rts

move_shot:
    lda s_dir,x
    bne @left
    lda s_x,x
    clc
    adc #4
    sta s_x,x
    lda s_xh,x
    adc #0
    sta s_xh,x
    jmp @check
@left:
    lda s_x,x
    sec
    sbc #4
    sta s_x,x
    lda s_xh,x
    sbc #0
    sta s_xh,x
@check:
    lda s_x,x             ; se apaga fuera de [-16, 255] respecto a la cámara
    sec
    sbc cam_x
    sta tmp
    lda s_xh,x
    sbc cam_x+1
    beq @inside
    cmp #$FF
    bne @kill
    lda tmp
    cmp #$F0
    bcs @inside
@kill:
    lda #0
    sta s_type,x
    rts
@inside:
    lda s_x,x
    clc
    adc #4
    sta cx
    lda s_xh,x
    adc #0
    sta cx+1
    lda s_y,x
    clc
    adc #3
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    cmp #COL_SOLID
    bne @done
    ldx shot_i
    jsr shot_poof
    lda #0
    sta s_type,x
@done:
    rts

shot_hits:
    ldx shot_i
    lda s_x,x
    sta a_x
    lda s_xh,x
    sta a_x+1
    lda s_y,x
    sta a_y
    lda #0
    sta a_y+1
    ldy s_type,x
    lda shot_w-1,y
    sta a_w
    lda shot_h-1,y
    sta a_h
    ldy #0
@enemy:
    lda o_type,y
    beq @skip
    cmp #OBJ_CRYSTAL
    bcs @skip
    jsr object_box
    jsr boxes_overlap
    bcc @skip
    ldx shot_i
    lda o_type,y
    cmp #OBJ_GUARD
    bne @hit
    lda o_state,y             ; el escudo solo vale mientras está puesto
    beq @hit
    lda s_dir,x
    cmp o_dir,y               ; solo frena al disparo que llega de frente
    beq @hit
    jmp @shield
@hit:
    lda s_type,x
    tax
    lda shot_dmg-1,x
    sty tmp+7
    jsr obj_damage        ; C=1 si lo destruye
    ldy tmp+7
    ldx shot_i
    bcc @spend
    lda s_type,x
    cmp #SHOT_CHARGE      ; el cargado atraviesa a los que destruye
    beq @skip
@spend:
    jsr shot_poof
    lda #0
    sta s_type,x
    rts
@skip:
    iny
    cpy #MAX_OBJ
    bne @enemy
    jsr boss_box          ; C=1 si el jefe está en combate; deja su caja en b_
    bcc @done
    jsr boxes_overlap
    bcc @done
    ldx shot_i
    lda s_type,x
    tax
    lda shot_dmg-1,x
    jsr boss_damage
    ldx shot_i
    jsr shot_poof
    lda #0
    sta s_type,x
@done:
    rts
@shield:
    lda s_type,x
    cmp #SHOT_CHARGE
    beq @break
    lda #SFX_CLINK
    jsr play_sfx              ; clink: el disparo se gasta, el guardián no pierde vida
    jsr shot_poof
    lda #0
    sta s_type,x
    rts
@break:
    lda #0
    sta o_state,y             ; el cargado rompe el escudo
    lda #8
    sta o_flash,y
    lda o_x,y
    sta cx
    lda o_xh,y
    sta cx+1
    lda o_y,y
    clc
    adc #8
    sta cy
    lda #0
    sta cy+1
    lda #FX_BOOM
    jsr fx_spawn              ; fx_spawn cambia X
    lda #SFX_EXPLODE
    jsr play_sfx
    ldx shot_i
    jsr shot_poof
    lda #0
    sta s_type,x
    rts

; X = disparo (se conserva)
shot_poof:
    lda s_x,x
    sta cx
    lda s_xh,x
    sta cx+1
    lda s_y,x
    sec
    sbc #5
    sta cy
    lda #0
    sta cy+1
    stx tmp+6
    lda #FX_POOF
    jsr fx_spawn
    ldx tmp+6
    rts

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
; A = tipo, cx/cy = origen, tmp = vx (8.8), tmp+2 = vy (8.8)
ebullet_spawn:
    sta tmp+4
    ldx #0
@find:
    lda e_type,x
    beq @free
    inx
    cpx #5
    bne @find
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
    lda tmp
    sta e_vxl,x
    lda tmp+1
    sta e_vxh,x
    lda tmp+2
    sta e_vyl,x
    lda tmp+3
    sta e_vyh,x
    rts

ebullets_update:
    ldx #4
@loop:
    stx shot_i
    lda e_type,x
    beq @next
    jsr ebullet_step
@next:
    ldx shot_i
    dex
    bpl @loop
    rts

ebullet_step:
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
    jmp @kill
@visible:
    lda e_x,x
    clc
    adc #4
    sta cx
    lda e_xh,x
    adc #0
    sta cx+1
    lda #0
    sta cy+1
    lda e_type,x
    cmp #EB_WAVE
    beq @wave
    lda e_y,x
    clc
    adc #3
    sta cy
    jsr coll_at
    cmp #COL_SOLID
    bne @touch
    ldx shot_i
    jmp @kill
@wave:
    lda e_y,x             ; la onda muere contra una pared o sin suelo debajo
    clc
    adc #8
    sta cy
    jsr coll_at
    cmp #COL_SOLID
    beq @kill_reload
    ldx shot_i
    lda e_y,x
    clc
    adc #16
    sta cy
    jsr coll_at
    cmp #COL_SOLID
    bne @kill_reload
@touch:
    ldx shot_i
    jsr player_box
    lda e_x,x
    sta b_x
    lda e_xh,x
    sta b_x+1
    lda #0
    sta b_y+1
    lda e_type,x
    cmp #EB_WAVE
    beq @wave_box
    lda e_y,x
    sta b_y
    lda #6
    sta b_w
    sta b_h
    jsr boxes_overlap
    bcc @done
    lda #0
    sta e_type,x
    lda #2
    jmp player_damage
@wave_box:
    lda e_y,x
    clc
    adc #4
    sta b_y
    lda #12
    sta b_w
    sta b_h
    jsr boxes_overlap
    bcc @done
    lda #3
    jmp player_damage
@kill_reload:
    ldx shot_i
@kill:
    lda #0
    sta e_type,x
@done:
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
    cpx #6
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
    ldx #5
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
