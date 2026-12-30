; Lo que casi todos los enemigos necesitan. Todas reciben X = enemigo, que es obj_i, y lo conservan.
; Pueden cambiar A, Y, cx, cy y de tmp a tmp+5.

; A = distancia en horizontal entre su centro y el de Aria (255 = esa o más). Y = 0 si ella está a la derecha, 1 a la izquierda.
foe_near:
    lda o_x,x
    clc
    adc #8-PW/2
    sta tmp
    lda o_xh,x
    adc #0
    sta tmp+1
    lda px
    sec
    sbc tmp
    sta tmp
    lda px+1
    sbc tmp+1
    ldy #0
    bcs @positive
    iny
    eor #$FF
    pha
    lda tmp
    eor #$FF
    sta tmp
    pla
@positive:
    cmp #0
    bne @far
    lda tmp
    rts
@far:
    lda #$FF
    rts

; Se vuelve hacia Aria. Deja en A e Y lo mismo que foe_near.
foe_face:
    jsr foe_near
    pha
    tya
    sta o_dir,x
    pla
    rts

; Le pesa: suma 0,25 px a su velocidad de caída, hasta 4. No lo mueve.
foe_gravity:
    lda o_vyl,x
    clc
    adc #$40
    sta o_vyl,x
    lda o_vyh,x
    adc #0
    sta o_vyh,x
    bmi @done
    cmp #4
    bcc @done
    lda #4
    sta o_vyh,x
    lda #0
    sta o_vyl,x
@done:
    rts

; Suma su velocidad (o_vx y o_vy, 8.8 con signo) a su posición. Si cae por debajo del nivel, desaparece.
foe_move:
    ldy #0
    lda o_vxh,x
    bpl @right
    dey
@right:
    lda o_xsub,x
    clc
    adc o_vxl,x
    sta o_xsub,x
    lda o_x,x
    adc o_vxh,x
    sta o_x,x
    tya
    adc o_xh,x
    sta o_xh,x
    lda o_ysub,x
    clc
    adc o_vyl,x
    sta o_ysub,x
    lda o_y,x
    adc o_vyh,x
    sta o_y,x
    cmp #216
    bcc @done
    cmp #232              ; más allá es que se ha salido por arriba
    bcs @done
    lda o_vyh,x
    bpl foe_gone
@done:
    rts

; Desaparece sin explotar. Vuelve a estar en su sitio cuando este salga de la pantalla.
foe_gone:
    lda #0
    sta o_type,x
    ldy o_spawn,x
    bmi @done
    lda #2
    sta spawn_state,y
@done:
    rts

; Tras foe_move. C=1 si no sube y el centro de sus pies toca suelo: lo deja encima, sin velocidad vertical.
foe_floor:
    lda o_vyh,x
    bmi @air
    ldy o_type,x
    lda box_w-1,y
    lsr a
    clc
    adc box_ox-1,y
    clc
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    jsr foe_feet
    jsr foe_class
    cmp #COL_SOLID
    beq @land
    cmp #COL_PLATFORM
    bne @air
    lda cy
    and #15
    cmp #6                ; una plataforma solo para a quien llega desde arriba
    bcs @air
@land:
    lda cy
    and #15
    sta tmp
    lda o_y,x
    sec
    sbc tmp
    sta o_y,x
    lda #0
    sta o_ysub,x
    sta o_vyl,x
    sta o_vyh,x
    sec
    rts
@air:
    clc
    rts

; cy = la primera línea por debajo de su caja
foe_feet:
    ldy o_type,x
    lda o_y,x
    clc
    adc box_oy-1,y
    clc
    adc box_h-1,y
    sta cy
    lda #0
    sta cy+1
    rts

; A = clase (COL_x) del punto (cx, cy)
foe_class:
    jsr coll_at
    ldx obj_i
    rts

; cx = el píxel que tiene justo delante de su caja
foe_front:
    ldy o_type,x
    lda o_x,x
    clc
    adc box_ox-1,y
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_dir,x
    bne @left
    lda cx
    clc
    adc box_w-1,y
    sta cx
    bcc @done
    inc cx+1
@done:
    rts
@left:
    lda cx
    bne @dec
    dec cx+1
@dec:
    dec cx
    rts

; C=1 si tiene delante una pared o unas púas, a la altura de los pies o 16 px más arriba si es alto
foe_blocked:
    jsr foe_front
    jsr foe_feet
    lda cy
    sec
    sbc #4
    sta cy
    jsr foe_wall
    bcs @done
    ldy o_type,x
    lda box_h-1,y
    cmp #20
    bcc @no
    lda cy
    sbc #16
    sta cy
    jmp foe_wall
@no:
    clc
@done:
    rts

foe_wall:
    jsr foe_class
    cmp #COL_SOLID
    beq @yes
    cmp #COL_HAZARD       ; deja C=1 si lo es: no hay clases mayores
    rts
@yes:
    sec
    rts

; C=1 si delante se le acaba el suelo
foe_edge:
    jsr foe_front
foe_ledge:                ; lo mismo, con cx ya puesto por foe_front o por foe_blocked
    jsr foe_feet
    jsr foe_class
    cmp #COL_SOLID
    beq @floor
    cmp #COL_PLATFORM
    beq @floor
    sec
    rts
@floor:
    clc
    rts

; Anda hacia donde mira, a Y + A/256 px por cuadro. Ante una pared, unas púas o un hueco se da la vuelta: entonces C=1.
foe_walk:
    sta tmp+4
    sty tmp+5
    jsr foe_blocked
    bcs @turn
    jsr foe_ledge
    bcs @turn
    lda o_dir,x
    bne @left
    lda o_xsub,x
    clc
    adc tmp+4
    sta o_xsub,x
    lda o_x,x
    adc tmp+5
    sta o_x,x
    bcc @done
    inc o_xh,x
    clc
@done:
    rts
@left:
    lda o_xsub,x
    sec
    sbc tmp+4
    sta o_xsub,x
    lda o_x,x
    sbc tmp+5
    sta o_x,x
    bcs @moved
    dec o_xh,x
@moved:
    clc
    rts
@turn:
    lda o_dir,x
    eor #1
    sta o_dir,x
    sec
    rts

; (cx, cy) = un punto de su sprite: A = dx si mira a la derecha, Y = dx si mira a la izquierda (con signo) y tmp = dy
foe_muzzle:
    sta cx
    lda o_dir,x
    beq @right
    sty cx
@right:
    ldy #0
    lda cx
    bpl @positive
    dey
@positive:
    clc
    adc o_x,x
    sta cx
    tya
    adc o_xh,x
    sta cx+1
    lda o_y,x
    clc
    adc tmp
    sta cy
    lda #0
    sta cy+1
    rts

; Lanza desde (cx, cy) la bala A hacia donde mira: tmp = velocidad horizontal como si mirase a la derecha y tmp+2 = vertical (8.8).
; C=1 e Y = su hueco si ha salido.
foe_shoot:
    ldy o_dir,x
    beq foe_throw
    pha
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
    sta tmp+1
    pla
; Lo mismo con tmp y tmp+2 tal como están: para después de foe_aim
foe_throw:
    jsr ebullet_spawn
    txa
    tay
    ldx obj_i
    rts

; tmp y tmp+2 = la velocidad para ir de (cx, cy) hacia el centro de Aria a A medios píxeles por cuadro (8 como mucho)
foe_aim:
    sta tmp+5
    lda px
    clc
    adc #PW/2
    sta tmp
    lda px+1
    adc #0
    sta tmp+1
    lda tmp
    sec
    sbc cx
    sta tmp
    lda tmp+1
    sbc cx+1
    jsr aim_half
    sta tmp+2             ; |dx| y su signo
    sty tmp+3
    lda py
    clc
    adc #PH/2
    sta tmp
    lda py+1
    adc #0
    sta tmp+1
    lda tmp
    sec
    sbc cy
    sta tmp
    lda tmp+1
    sbc #0
    jsr aim_half
    sta tmp               ; |dy| y su signo
    sty tmp+4
    ldy #0                ; una de cinco inclinaciones, según |dy| / |dx|
    lda tmp+2
    lsr a
    lsr a
    cmp tmp               ; 1/4
    bcs @angle
    iny
    adc tmp+2             ; 5/8 (C=0)
    lsr a
    cmp tmp
    bcs @angle
    iny
    lda tmp+2
    lsr a
    clc
    adc tmp+2             ; 3/2
    cmp tmp
    bcs @angle
    iny
    lda tmp
    lsr a
    lsr a
    cmp tmp+2             ; y 4
    bcc @angle
    iny
@angle:
    lda aim_x,y
    sta tmp
    lda aim_y,y
    ldy tmp+4
    jsr aim_scale
    sta tmp+2
    lda tmp+3
    sty tmp+3
    tay
    lda tmp
    jsr aim_scale
    sta tmp
    sty tmp+1
    ldx obj_i
    rts

; Las inclinaciones 0, 22, 45, 67 y 90 grados, en 128avos
aim_x: .byte 128, 118, 91, 49, 0
aim_y: .byte 0, 49, 91, 118, 128

; A = valor, Y = signo, tmp+5 = veces -> A (baja) e Y (alta) = el producto. Cambia X, tmp+1 y tmp+4.
aim_scale:
    sta tmp+1
    lda #0
    sta tmp+4
    ldx tmp+5
@add:
    clc
    adc tmp+1
    bcc @next
    inc tmp+4
@next:
    dex
    bne @add
    cpy #0
    beq @done
    eor #$FF
    clc
    adc #1
    pha
    lda tmp+4
    eor #$FF
    adc #0
    tay
    pla
    rts
@done:
    ldy tmp+4
    rts

; A (parte alta) y tmp (baja) = diferencia con signo -> A = su mitad, 127 como mucho, e Y = $FF si era negativa
aim_half:
    ldy #0
    cmp #$80
    bcc @positive
    dey
    eor #$FF
    pha
    lda tmp
    eor #$FF
    sta tmp
    pla
@positive:
    lsr a
    bne @far
    ror tmp
    lda tmp
    bpl @done
@far:
    lda #127
@done:
    rts

; Un golpe que no es una bala: quita A, de su elemento, si Aria toca una caja junto al enemigo. Entonces C=1.
; tmp = dx y tmp+1 = dy (con signo, desde la esquina del sprite que mira a la izquierda), tmp+2 = ancho, tmp+3 = alto.
; Y = ancho de su sprite, para reflejar la caja si mira a la derecha.
foe_strike:
    pha
    lda o_dir,x
    bne @left
    tya
    sec
    sbc tmp
    sec
    sbc tmp+2
    sta tmp
@left:
    ldy #0
    lda tmp
    bpl @right
    dey
@right:
    clc
    adc o_x,x
    sta b_x
    tya
    adc o_xh,x
    sta b_x+1
    ldy #0
    lda tmp+1
    bpl @down
    dey
@down:
    clc
    adc o_y,x
    sta b_y
    tya
    adc #0
    sta b_y+1
    lda tmp+2
    sta b_w
    lda tmp+3
    sta b_h
    jsr player_box
    jsr boxes_overlap
    pla
    bcc @done
    tay
    lda o_elem,x
    tax
    tya
    jsr player_damage_by
    ldx obj_i
    sec
@done:
    rts

; Otro enemigo de tipo A (OBJ_x) con la esquina de su sprite en (cx, cy), que mira igual que este. C=1 e Y = su hueco si cabe.
foe_spawn:
    sta tmp+4
    ldy #0
@find:
    lda o_type,y
    beq @free
    iny
    cpy #MAX_OBJ
    bne @find
    clc
    rts
@free:
    lda tmp+4
    sta o_type,y
    lda cx
    sta o_x,y
    lda cx+1
    sta o_xh,y
    lda cy
    sta o_y,y
    sta o_base,y
    lda o_dir,x
    sta o_dir,y
    lda #$FE              ; no es de la lista del mapa
    sta o_spawn,y
    jsr object_new
    ldx obj_i
    sec
    rts

; Devuelve un toque (bailarina, espejo): X = disparo, Y = enemigo. Lo gasta y sale una bala hacia atrás a 3 px por cuadro. C=1.
foe_reflect:
    cpx #BODY             ; la embestida es Aria misma: solo rebota
    beq @clink
    jsr shot_spend        ; antes: su chispa usa cx y cy
    lda s_x,x
    sta cx
    lda s_xh,x
    sta cx+1
    lda s_y,x
    sec
    sbc #2
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #3
    ldy s_dir,x
    bne @back
    lda #<-3
@back:
    sta tmp+1
    lda #EB_ORB
    jsr ebullet_spawn     ; cambia X
@clink:
    jsr clink
    ldy hit_i
    ldx shot_i
    sec
    rts
