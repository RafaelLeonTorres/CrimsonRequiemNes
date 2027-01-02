; Nivel 2: la catedral de hierro. Torreta y guardián clásicos, monaguillo (N), murciélago (O), campana (Q) y cirio (X).
.include "foe_t.asm"
.include "foe_e.asm"

BELL_WAVE = EB_OWN
WAX_DROP  = EB_OWN+1

; ---------------------------------------------------------- N, monaguillo: anda despacio y voltea un incensario
; o_timer: el giro
N_HP   = 3
N_DMG  = 2
N_ELEM = 0
N_DX   = 2
N_DY   = 1
N_W    = 12
N_H    = 31
CENSER_DMG = 2

; una cosa por cuadro, para no pasar de 1500 ciclos: pared, incensario, hueco y paso (un cuarto de píxel), incensario
upd_N:
    inc o_timer,x
    lda o_timer,x
    and #3
    beq @wall
    cmp #2
    beq @step
    jsr censer_at
    lda tmp
    clc
    adc #5                ; la caja de 6x6 en el centro de la bola, medida mirando a la izquierda
    sta tmp
    inc tmp+1
    lda #6
    sta tmp+2
    sta tmp+3
    ldy #16
    lda #CENSER_DMG
    jmp foe_strike
@wall:
    jsr foe_blocked
    bcs @turn
    rts
@step:
    jsr foe_edge
    bcs @turn
    lda o_dir,x
    bne @left
    inc o_x,x
    bne @done
    inc o_xh,x
    rts
@left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
@done:
    rts
@turn:
    lda o_dir,x
    eor #1
    sta o_dir,x
    rts

; tmp = x y tmp+1 = y de la bola respecto a (8, 0) de su dibujo, mirando a la izquierda
censer_at:
    lda o_timer,x
    lsr a                 ; una vuelta cada 64 cuadros
    and #31
    tay
    lda censer_circle,y
    clc
    adc #4                ; centro del giro: a la altura del hombro
    sta tmp+1
    tya
    clc
    adc #8
    and #31
    tay
    lda censer_circle,y
    sta tmp
    rts

; seno de radio 24 en 32 pasos
censer_circle:
    .byte 0, 5, 9, 13, 17, 20, 22, 24, 24, 24, 22, 20, 17, 13, 9, 5
    .byte 0, -5, -9, -13, -17, -20, -22, -24, -24, -24, -22, -20, -17, -13, -9, -5

drw_N:
    ldy #MS_N0
    lda o_x,x             ; los pies siguen al movimiento
    and #4
    beq @body
    iny
@body:
    jsr paint
    ldx obj_draw
    jsr censer_at
    lda o_dir,x
    bne @left
    lda #0                ; el dibujo se refleja: el giro también
    sec
    sbc tmp
    sta tmp
@left:
    ldy #0
    lda tmp
    clc
    adc #4                ; 8 del centro menos media bola
    bpl @dx
    dey
@dx:
    clc
    adc spr_x
    sta spr_x
    tya
    adc spr_x+1
    sta spr_x+1
    ldy #0
    lda tmp+1
    sec
    sbc #11               ; la bola está 11 líneas bajo el borde de su dibujo
    bpl @dy
    dey
@dy:
    clc
    adc spr_y
    sta spr_y
    tya
    adc spr_y+1
    sta spr_y+1
    ldy #MS_N2
    jmp paint

hit_N = foe_none

; ---------------------------------------------------------- O, murciélago: se balancea, cae 24 px y se va en zigzag
; o_state: 0 colgado, 1 se balancea, 2 cae, 3 zigzag
O_HP   = 2
O_DMG  = 2
O_ELEM = 0
O_DX   = 2
O_DY   = 2
O_W    = 12
O_H    = 12
BAT_NEAR = 64         ; el plan no la dice: la misma que la del cuervo
BAT_WARN = 20
BAT_DROP = 12         ; cuadros a 2 px: 24 px

upd_O:
    lda o_state,x
    beq @hang
    cmp #1
    beq @swing
    cmp #2
    beq @drop
    inc o_timer,x
    lda #1
    sta o_vyh,x
    lda o_timer,x
    clc
    adc #8                ; empieza a media onda: oscila 8 px arriba y abajo de donde cayó
    and #16               ; 16 cuadros subiendo y 16 bajando
    bne @move
    lda #$FF
    sta o_vyh,x
@move:
    jmp foe_move
@hang:
    jsr foe_face
    cmp #BAT_NEAR+1
    bcs @done
    inc o_state,x
    lda #BAT_WARN
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jmp play_sfx
@swing:
    dec o_timer,x
    bne @done
    inc o_state,x
    lda #BAT_DROP
    sta o_timer,x
@done:
    rts
@drop:
    inc o_y,x
    inc o_y,x
    dec o_timer,x
    bne @done
    inc o_state,x
    jsr foe_face          ; sale hacia el lado donde está ella
    lda #1
    ldy o_dir,x
    beq @speed
    lda #$FF
@speed:
    sta o_vxh,x
    rts

drw_O:
    lda o_state,x
    beq @hanging
    cmp #1
    beq @swinging
    ldy #MS_O0
    lda frame
    and #4
    beq @draw
    iny
@draw:
    jmp paint
@swinging:
    lda frame
    and #8
    beq @hanging
    inc spr_x
    bne @open
    inc spr_x+1
@open:
    ldy #MS_O3
    jmp paint
@hanging:
    ldy #MS_O2
    jmp paint

hit_O = foe_none

; ---------------------------------------------------------- Q, campana viva: cae a plomo, hace dos ondas y vuelve a subir
; o_state: 0 colgada, 1 vibra, 2 cae, 3 en el suelo, 4 sube
Q_HP   = 3
Q_DMG  = 2
Q_ELEM = 0
Q_DX   = 0
Q_DY   = 0
Q_W    = 16
Q_H    = 16
BELL_NEAR  = 16
BELL_WARN  = 24
BELL_DOWN  = 40
BELL_REST  = 30       ; tras subir, para que no caiga otra vez sin respiro
WAVE_LIFE  = 24       ; a 2 px por cuadro: 48 px

upd_Q:
    lda o_state,x
    beq @hang
    cmp #1
    beq @shake
    cmp #2
    beq @fall
    cmp #3
    beq @wait
    lda o_ysub,x          ; sube a medio píxel por cuadro
    sec
    sbc #$80
    sta o_ysub,x
    lda o_y,x
    sbc #0
    sta o_y,x
    cmp o_base,x
    bne @done
    lda #0
    sta o_state,x
    lda #BELL_REST
    sta o_timer,x
@done:
    rts
@hang:
    lda o_timer,x
    beq @watch
    dec o_timer,x
    rts
@watch:
    jsr foe_near
    cmp #BELL_NEAR+1
    bcs @done
    lda py+1
    bne @done
    lda py
    cmp o_y,x             ; solo si pasa por debajo
    bcc @done
    inc o_state,x
    lda #BELL_WARN
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jmp play_sfx
@shake:
    dec o_timer,x
    bne @done
    inc o_state,x
    rts
@wait:
    dec o_timer,x
    bne @done
    inc o_state,x
    rts
@fall:
    jsr foe_gravity
    jsr foe_move
    lda o_type,x
    beq @done             ; al vacío
    jsr foe_floor
    bcc @done
    inc o_state,x
    lda #BELL_DOWN
    sta o_timer,x
    lda #SFX_SLAM
    jsr play_sfx
    lda #$FE              ; -2 px por cuadro
    ldy #0
    jsr bell_wave
    lda #2
    ldy #8

; A = velocidad en px, Y = dx desde su esquina
bell_wave:
    sta tmp+1
    lda #0
    sta tmp
    sta tmp+2
    sta tmp+3
    sta cy+1
    tya
    clc
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_y,x
    sta cy
    lda #BELL_WAVE
    jsr ebullet_spawn
    bcc @full
    lda #WAVE_LIFE
    sta e_time,x
@full:
    ldx obj_i
    rts

drw_Q:
    ldy #MS_Q0
    lda o_state,x
    cmp #1
    bne @draw
    iny
    lda frame
    and #2
    beq @draw
    inc spr_x
    bne @draw
    inc spr_x+1
@draw:
    jmp paint

hit_Q = foe_none

; ---------------------------------------------------------- X, cirio: aviva la llama y suelta una gota que rueda
; o_timer: el ciclo; los últimos WAX_WARN cuadros avisa
X_HP   = 2
X_DMG  = 2
X_ELEM = V_FIRE
X_DX   = 3
X_DY   = 1
X_W    = 10
X_H    = 31
WAX_CYCLE = 90        ; segundo y medio
WAX_WARN  = 24
WAX_LIFE  = 66        ; unos 18 cuadros cayendo y 48 px rodando a 1 px

upd_X:
    inc o_timer,x
    lda o_timer,x
    cmp #WAX_CYCLE-WAX_WARN
    bne @drop
    lda #SFX_FLAME
    jmp play_sfx
@drop:
    cmp #WAX_CYCLE
    bcc @done
    lda #0
    sta o_timer,x
    jsr foe_face
    lda #0
    sta tmp
    sta tmp+2
    sta tmp+3
    ldy #0
    lda o_dir,x
    bne @from
    ldy #8                ; sale por el lado de Aria
    lda #1
    bne @side
@from:
    lda #$FF
@side:
    sta tmp+1
    tya
    clc
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_y,x
    sec
    sbc #4
    sta cy
    lda #0
    sta cy+1
    lda #WAX_DROP
    jsr ebullet_spawn
    bcc @full
    lda #WAX_LIFE
    sta e_time,x
@full:
    ldx obj_i
@done:
    rts

drw_X:
    ldy #MS_X0
    lda o_timer,x
    cmp #WAX_CYCLE-WAX_WARN
    bcc @draw
    iny
@draw:
    jmp paint

hit_X = foe_none

bank_start:
bank_tick:
bank_draw:
    rts

; daño, elemento, dx, dy, ancho, alto, marcas, dibujo
bullets:
    .byte 2, 0, 1, 9, 6, 7, BF_GROUND|BF_ANIM|BF_FLIP, MS_ring0
    .byte 2, V_FIRE, 1, 9, 6, 7, BF_FALL|BF_ROLL|BF_ANIM, MS_wax0
