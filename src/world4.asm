; Nivel 4: el paso del viento. Dron cometa (D), polilla (N), fuelle (O), veleta (Q), cabra (X) y cardo (Y); al final, el viento.

; ---------------------------------------------------------- D, dron cometa: vuela como el dron, pero el viento lo arrastra
D_HP   = 2
D_DMG  = 3
D_ELEM = V_WIND
D_DX   = 1
D_DY   = 2
D_W    = 14
D_H    = 12

upd_D:
    jsr wind_here
    beq @fly
    cmp #3
    beq @fly
    lda o_state,x
    cmp #2                ; en el picado, el doble
    beq @push
    lda frame
    lsr a
    bcs @fly
@push:
    dey
    bne @left
    inc o_x,x
    bne @fly
    inc o_xh,x
@fly:
    jmp drone_fly
@left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
    jmp drone_fly
.include "drone.asm"

; A = Y = el viento en el centro de un enemigo de 16 x 16, como en wind_at. Conserva X.
wind_here:
    lda #8
    sta tmp
    tay
    jsr foe_muzzle
    jsr wind_at
    ldx obj_i
    tay
    rts

; ---------------------------------------------------------- N, polilla del vendaval: cruza la pantalla con el viento, a la altura de Aria
; o_state: 0 recién puesta, 1 espera escondida, 2 aletea, 3 vuela. o_timer: cuadros que le quedan o que lleva. o_aux: su columna del mapa
N_HP   = 2
N_DMG  = 2
N_ELEM = V_WIND
N_DX   = 1
N_DY   = 1
N_W    = 14
N_H    = 13
MOTH_NEAR = 96
MOTH_WARN = 30
MOTH_REST = 60
MOTH_HIDE = 240           ; fuera de la pantalla: ni se ve, ni toca, ni le dan

upd_N:
    ldy o_state,x
    beq @born
    dey
    beq @wait
    dey
    beq @warn
    jmp moth_fly
@born:
    lda o_xh,x
    sta tmp
    lda o_x,x
    ldy #4
@column:
    lsr tmp
    ror a
    dey
    bne @column
    sta o_aux,x
    lda #0
    jmp moth_hide
@wait:
    lda o_timer,x
    beq @look
    dec o_timer,x
    rts
@look:
    jsr foe_near
    cmp #MOTH_NEAR
    bcs @done
    inc o_state,x
    lda #MOTH_WARN
    sta o_timer,x
    lda #SFX_WHIRL
    jmp play_sfx
@warn:
    dec o_timer,x
    beq moth_enter
@done:
    rts

; Entra por donde sopla el viento que le da a Aria; si no le da ninguno, por donde diga el reloj
moth_enter:
    lda px
    clc
    adc #PW/2
    sta cx
    lda px+1
    adc #0
    sta cx+1
    lda py
    clc
    adc #PH/2
    sta cy
    lda py+1
    adc #0
    sta cy+1
    jsr wind_at
    ldx obj_i
    tay
    beq @clock
    cmp #3
    bne @side
@clock:
    lda wind_dir
@side:
    lsr a                 ; 1 a la derecha -> 0, 2 a la izquierda -> 1
    tay
    sta o_dir,x
    lda cam_x
    clc
    adc moth_x,y
    sta o_x,x
    lda cam_x+1
    adc moth_xh,y
    sta o_xh,x
    lda #$80
    sta o_vxl,x
    lda moth_vel,y
    sta o_vxh,x
    lda py
    clc
    adc #6
    sta o_base,x
    lda #0
    sta o_timer,x
    inc o_state,x
    rts
moth_x:   .byte <-8, 248
moth_xh:  .byte $FF, 0
moth_vel: .byte 1, $FE    ; con $80 detrás, 1,5 px por cuadro

moth_fly:
    inc o_timer,x
    jsr foe_move
    lda o_timer,x
    lsr a
    and #31
    tay
    lda sine,y
    clc
    adc o_base,x
    sta o_y,x
    lda o_timer,x
    cmp #16               ; al entrar aún tiene un trozo fuera
    bcc @done
    lda o_x,x
    sec
    sbc cam_x
    lda o_xh,x
    sbc cam_x+1
    beq @done
    lda #0
    sta o_xh,x
    lda o_aux,x
    ldy #4
@column:
    asl a
    rol o_xh,x
    dey
    bne @column
    sta o_x,x
    lda #MOTH_REST
    jmp moth_hide
@done:
    rts

; Se esconde en su sitio; A = cuadros que descansa
moth_hide:
    sta o_timer,x
    lda #MOTH_HIDE
    sta o_y,x
    lda #1
    sta o_state,x
    rts

drw_N:
    lda frame
    lsr a
    lsr a
    and #1
    clc
    adc #MS_N0
    tay
    jmp paint
hit_N = foe_none

; ---------------------------------------------------------- O, fuelle errante: se hincha y sopla; a quien tenga delante lo empuja
; o_state: 0 descansa, 1 se hincha, 2 sopla. o_timer: cuadros en ese estado
O_HP   = 4
O_DMG  = 2
O_ELEM = V_WIND
O_DX   = 2
O_DY   = 0
O_W    = 20
O_H    = 32
BELLOWS_NEAR = 112
BELLOWS_REST = 45
BELLOWS_OPEN = 30
BELLOWS_BLOW = 60
BELLOWS_PUSH = $0140      ; 1,25 px por cuadro

upd_O:
    lda o_state,x
    beq @rest
    cmp #2
    bne @count
    jsr bellows_push
@count:
    inc o_timer,x
    ldy o_state,x
    lda o_timer,x
    cmp bellows_len-1,y
    bcc @done
    lda #0
    sta o_timer,x
    cpy #2
    bne @blow
    sta o_state,x
@done:
    rts
@blow:
    inc o_state,x
    lda #SFX_WHIRL
    jmp play_sfx
@rest:
    jsr foe_face
    ldy o_timer,x
    cpy #BELLOWS_REST
    bcs @look
    inc o_timer,x
    rts
@look:
    cmp #BELLOWS_NEAR
    bcs @done
    lda #0
    sta o_timer,x
    inc o_state,x
    lda #SFX_ALERT
    jmp play_sfx
bellows_len:   .byte BELLOWS_OPEN, BELLOWS_BLOW

; Empuja a Aria si la tiene delante, a 60 px o menos de la boca y a su altura. Con ICE en el suelo no la mueve.
bellows_push:
    jsr foe_near
    cmp bellows_reach,y
    bcs @done
    tya
    eor o_dir,x
    bne @done
    lda py+1
    bne @done
    lda py
    clc
    adc #PH/2
    sec
    sbc o_y,x
    cmp #32
    bcs @done
    lda grounded
    beq @push
    lda voice
    cmp #V_ICE
    beq @done
@push:
    lda o_dir,x
    bne @left
    lda push
    clc
    adc #<BELLOWS_PUSH
    sta push
    lda push+1
    adc #>BELLOWS_PUSH
    sta push+1
    rts
@left:
    lda push
    sec
    sbc #<BELLOWS_PUSH
    sta push
    lda push+1
    sbc #>BELLOWS_PUSH
    sta push+1
@done:
    rts
bellows_reach: .byte 81, 73       ; foe_near mide desde o_x + 8

; Soplando, dos rayas de aire salen de la boca a 32 px una de otra; cada cuadro se pinta una.
drw_O:
    lda o_state,x
    cmp #2
    beq @blow
    clc
    adc #MS_O0
    tay
    jmp paint
@blow:
    ldy #MS_O2
    jsr paint
    lda spr_x+1           ; a medio salir de la pantalla no pinta rayas: recortarlo todo cuesta demasiado
    bne @done
    lda spr_x
    cmp #256-23
    bcs @done
    inc spr_y
    lda frame
    asl a
    asl a
    sta tmp
    lda frame
    lsr a
    lda tmp
    bcc @streak
    eor #32
@streak:
    and #63
    ldx obj_i
    ldy o_dir,x
    bne @left
    clc
    adc #24
    adc spr_x
    sta spr_x
    bcc @paint
    inc spr_x+1
    bne @paint
@left:
    eor #$FF
    sec
    sbc #15               ; -16 - A
    clc
    adc spr_x
    sta spr_x
    bcs @paint
    dec spr_x+1
@paint:
    ldy #MS_wind0
    jmp paint
@done:
    rts
hit_O = foe_none

; ---------------------------------------------------------- Q, veleta: apunta hacia donde sopla, gira cuando va a cambiar y al cambiar lanza una pluma
; o_state: 0 quieta, 1 gira
Q_HP   = 3
Q_DMG  = 2
Q_ELEM = V_WIND
Q_DX   = 3
Q_DY   = 0
Q_W    = 10
Q_H    = 32
VANE_WARN = 30
VANE_VEL  = $0280

upd_Q:
    lda wind_left
    cmp #VANE_WARN+1      ; C=1: queda más que el aviso
    lda o_state,x
    bne @spin
    bcs @point
    inc o_state,x
    lda #SFX_ALERT
    jmp play_sfx
@point:
    ldy wind_dir
    dey
    tya
    sta o_dir,x
@done:
    rts
@spin:
    bcc @done
    dec o_state,x
    jsr @point
    lda #6                ; a la altura del pecho: agachada se evita
    sta tmp
    lda #8
    ldy #<-8
    jsr foe_muzzle
    lda #<VANE_VEL
    sta tmp
    lda #>VANE_VEL
    sta tmp+1
    lda #0
    sta tmp+2
    sta tmp+3
    lda #FEATHER
    jmp foe_shoot

drw_Q:
    ldy #MS_Q0
    lda o_state,x
    beq @paint
    lda frame
    and #4
    beq @side
    ldy #MS_Q1
    jmp paint
@side:
    lda frame
    and #8
    beq @paint
    lda spr_flip
    eor #$40
    sta spr_flip
@paint:
    jmp paint
hit_Q = foe_none

; ---------------------------------------------------------- X, cabra embestidora: rasca el suelo y embiste; contra un muro se queda aturdida
; o_state: 0 anda, 1 rasca, 2 embiste, 3 aturdida. o_timer: cuadros que le quedan
X_HP   = 4
X_DMG  = 2
X_ELEM = 0
X_DX   = 2
X_DY   = 1
X_W    = 20
X_H    = 15
GOAT_NEAR   = 80
GOAT_SCRAPE = 30
GOAT_RUN    = 32
GOAT_STUN   = 60
GOAT_REST   = 30
GOAT_VEL    = 3

upd_X:
    lda o_state,x
    beq goat_walk
    lsr a
    beq @scrape
    bcc goat_run
    jsr goat_fall
    dec o_timer,x
    beq goat_calm
    rts
@scrape:
    dec o_timer,x
    bne @done
    inc o_state,x
    lda #GOAT_RUN
    sta o_timer,x
@done:
    rts

goat_walk:
    lda #$80
    ldy #0
    jsr foe_walk
    lda o_timer,x
    beq @look
    dec o_timer,x
@done:
    rts
@look:
    lda py+1
    bne @done
    lda py                ; solo si está en su mismo suelo
    clc
    adc #PH
    sec
    sbc o_y,x
    cmp #32
    bcs @done
    jsr foe_near
    cmp #GOAT_NEAR
    bcs @done
    tya
    sta o_dir,x
    inc o_state,x
    lda #GOAT_SCRAPE
    sta o_timer,x
    lda #SFX_ALERT_CHARGE
    jmp play_sfx

goat_run:
    lda #GOAT_VEL
    ldy o_dir,x
    beq @right
    lda #<-GOAT_VEL
@right:
    sta o_vxh,x
    jsr foe_blocked
    bcc @go
    lda #0
    sta o_vxh,x
    inc o_state,x
    lda #GOAT_STUN
    sta o_timer,x
    lda #SFX_SLAM
    jmp play_sfx
@go:
    jsr goat_fall
    lda o_timer,x
    beq @over
    dec o_timer,x
    bne @done
@over:
    bcs goat_calm         ; en el aire no para
@done:
    rts

goat_calm:
    lda #0
    sta o_state,x
    lda #GOAT_REST
    sta o_timer,x
    rts

; Aturdida también le pesa: puede haber topado con la pared de un foso. C=1 si pisa.
goat_fall:
    jsr foe_gravity
    jsr foe_move
    lda o_type,x
    beq @gone
    jmp foe_floor
@gone:
    rts

drw_X:
    lda o_state,x
    beq @walk
    lsr a
    beq @scrape
    bcc @run
    ldy #MS_X3
    jmp paint
@walk:
    lda o_x,x
    and #8
    beq @still
    ldy #MS_X1
    jmp paint
@scrape:
    lda frame
    and #8
    bne @run
@still:
    ldy #MS_X0
    jmp paint
@run:
    ldy #MS_X2
    jmp paint
hit_X = foe_none

; ---------------------------------------------------------- Y, cardo rodante: rueda con el viento; FIRE lo prende, y él a los que tenga cerca
; o_state: 0 seco, 1 arde. o_timer: cuadros que le quedan ardiendo
Y_HP   = 1
Y_DMG  = 2
Y_ELEM = V_WIND
Y_DX   = 2
Y_DY   = 2
Y_W    = 12
Y_H    = 14
THISTLE_BURN = 40
THISTLE_JUMP = 20         ; cuando le quedan estos, el fuego salta
THISTLE_NEAR = 32

upd_Y:
    lda o_state,x
    beq @roll
    lda #V_FIRE
    sta o_elem,x
    dec o_timer,x
    beq thistle_burst
    lda o_timer,x
    cmp #THISTLE_JUMP
    bne @roll
    jsr thistle_jump
@roll:
    jsr wind_here
    lda thistle_vl,y
    sta o_vxl,x
    lda thistle_vh,y
    sta o_vxh,x
    lda o_vxl,x
    beq @fall
    tya
    lsr a                 ; 1 a la derecha -> 0, 2 a la izquierda -> 1
    sta o_dir,x
    jsr foe_blocked
    bcc @fall
    lda #0
    sta o_vxl,x
    sta o_vxh,x
@fall:
    jsr foe_gravity
    jsr foe_move
    lda o_type,x
    beq @done
    jmp foe_floor
@done:
    rts
thistle_vl: .byte 0, $80, $80, 0  ; 1,5 px por cuadro con el viento de los lados; con el de abajo, nada
thistle_vh: .byte 0, 1, $FE, 0

thistle_burst:
    lda #8
    sta tmp
    tay
    jsr foe_muzzle
    lda #FX_BOOM
    jsr fx_spawn
    ldx obj_i
    lda #SFX_EXPLODE
    jsr play_sfx
    jmp foe_gone

; Prende a los cardos secos que tenga a menos de THISTLE_NEAR
thistle_jump:
    ldy #MAX_OBJ-1
@each:
    lda o_type,y
    cmp #OBJ_Y
    bne @next
    lda o_state,y
    bne @next
    lda o_x,x
    sec
    sbc o_x,y
    sta tmp
    lda o_xh,x
    sbc o_xh,y
    beq @right
    cmp #$FF
    bne @next
    lda tmp
    eor #$FF              ; la distancia menos 1
    cmp #THISTLE_NEAR-1
    bcc @light
@next:
    dey
    bpl @each
    rts
@right:
    lda tmp
    cmp #THISTLE_NEAR
    bcs @next
@light:
    jsr thistle_light
    jmp @next

; Y = el cardo que empieza a arder
thistle_light:
    lda #1
    sta o_state,y
    lda #THISTLE_BURN
    sta o_timer,y
    rts

hit_Y:
    lda shot_k
    and #$FE
    cmp #V_FIRE*2
    beq @fire
    clc
    rts
@fire:
    lda o_state,y
    bne @spend
    jsr thistle_light
    lda #SFX_FLAME
    jsr play_sfx
@spend:
    tya
    pha
    jsr shot_spend
    pla
    tay
    sec
    rts

drw_Y:
    lda o_state,x
    bne @fire
    ldy #MS_Y0
    lda o_x,x
    and #8
    beq @paint
    ldy #MS_Y1
    jmp paint
@fire:
    ldy #MS_Y2
    lda frame
    and #4
    beq @paint
    lda spr_flip
    eor #$40
    sta spr_flip
@paint:
    jmp paint

; ---------------------------------------------------------- el viento: lo comparten el mapa, los enemigos y las pruebas
WIND_TIME = 180                   ; cuadros que sopla hacia cada lado
wind_dir  = level_vars+0          ; hacia dónde sopla en los bloques gust_level: 1 a la derecha, 2 a la izquierda
wind_left = level_vars+1          ; cuadros que faltan para que cambie
streak_i  = level_vars+2
streak_d  = level_vars+3

bank_start:
    lda #1
    sta wind_dir
    lda #WIND_TIME
    sta wind_left
    rts

bank_tick:
    dec wind_left
    bne @same
    lda #WIND_TIME
    sta wind_left
    lda wind_dir
    eor #3
    sta wind_dir
@same:
    lda wind_dir
    ldx px+1
    cpx #10               ; en la antesala y en la cumbre calla
    bcc @set
    lda #0
@set:
    sta gust_dir
    rts

; A = el viento que hay en (cx, cy): 0 calma, 1 a la derecha, 2 a la izquierda, 3 hacia arriba. Cambia X e Y.
wind_at:
    jsr kind_at
; Lo mismo para un bloque con el efecto A (K_x)
wind_of:
    sec
    sbc #K_GUST_RIGHT
    bcc @calm
    cmp #6
    bcs @calm
    cmp #4
    bcc @gust
    ldx fan_timer         ; el chorro de un ventilador, mientras gira
    bne @calm
@gust:
    tax
    lda winds,x
    bpl @done
    lda gust_dir
@done:
    rts
@calm:
    lda #0
    rts
winds: .byte 1, 2, $80, 3, 1, 2   ; desde K_GUST_RIGHT; $80 = lo que diga gust_dir

; Rayas que vuelan con el viento que le da a Aria, para que se vea hacia dónde sopla. Van por detrás del fondo.
bank_draw:
    lda env
    jsr wind_of
    beq @done
    sta streak_d
    lda #3
    sta streak_i
@each:
    lda #0
    sta spr_x+1
    sta spr_y+1
    lda #$20
    sta spr_flip
    lda #$FF
    sta spr_pal
    ldx streak_i
    lda frame             ; 4 px por cuadro
    asl a
    asl a
    clc
    adc streak_x,x
    ldy streak_d
    cpy #3
    beq @up
    dey
    beq @right
    eor #$FF
@right:
    sta spr_x
    lda streak_y,x
    sta spr_y
    ldy #MS_wind0
    jmp @paint
@up:
    eor #$FF
    sta spr_y
    lda streak_y,x
    sta spr_x
    ldy #MS_wind1
@paint:
    jsr paint
    dec streak_i
    bpl @each
@done:
    rts
streak_x: .byte 0, 150, 60, 210
streak_y: .byte 60, 96, 140, 186

FEATHER = EB_OWN
bullets:
    .byte 2, V_WIND, 2, 5, 12, 5, BF_FLIP, MS_feather0
