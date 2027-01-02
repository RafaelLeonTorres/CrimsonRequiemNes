; Nivel 12, Dies Irae: sus cuatro enemigos.
LEAF      = EB_OWN
WAX_DROP  = EB_OWN+1
FLOOR_Y   = 11*16-PH

; ---------------------------------------------------------- N, nota en llamas: cuelga, se enciende, cae y corre
; o_state: 0 cuelga, 1 se enciende, 2 cae, 3 corre
N_HP   = 1
N_DMG  = 2
N_ELEM = V_FIRE
N_DX   = 3
N_DY   = 2
N_W    = 10
N_H    = 14
NOTE_NEAR = 48
NOTE_WARN = 24
NOTE_RUN  = 32                  ; 64 px a 2 px por cuadro

upd_N:
    lda o_state,x
    beq @hang
    cmp #2
    beq @fall
    bcs @run
    dec o_timer,x
    bne @done
    inc o_state,x
@done:
    rts
@hang:
    jsr foe_near
    cmp #NOTE_NEAR+1
    bcs @done
    lda #NOTE_WARN
    sta o_timer,x
    inc o_state,x
    lda #SFX_FLAME
    jmp play_sfx
@fall:
    lda #0
    sta o_vxl,x
    sta o_vxh,x
    sta o_vyl,x
    lda #4
    sta o_vyh,x
    jsr foe_move
    lda o_type,x
    beq @done             ; se ha caído del nivel
    jsr foe_floor
    bcc @done
    jsr foe_face
    lda #NOTE_RUN
    sta o_timer,x
    inc o_state,x
    rts
@run:
    dec o_timer,x
    beq @gone
    jsr foe_blocked
    bcs @gone
    lda o_dir,x
    bne @left
    lda o_x,x
    clc
    adc #2
    sta o_x,x
    bcc @done
    inc o_xh,x
    rts
@left:
    lda o_x,x
    sec
    sbc #2
    sta o_x,x
    bcs @done
    dec o_xh,x
    rts
@gone:
    jmp foe_gone

drw_N:
    ldy #MS_N0
    lda o_state,x
    beq @paint
    cmp #1
    bne @lit
    lda o_timer,x
    and #4
    beq @paint
@lit:
    iny
@paint:
    jmp paint

hit_N = foe_none

; ---------------------------------------------------------- O, atril: volcado y humeando; se endereza y lanza tres hojas
; o_state: 0 volcado, 1 se endereza, 2 descansa
O_HP   = 3
O_DMG  = 0
O_ELEM = 0
O_DX   = 2
O_DY   = 4
O_W    = 12
O_H    = 28
STAND_NEAR = 96
STAND_RISE = 30
STAND_REST = 60

upd_O:
    inc o_aux,x
    lda o_state,x
    bne @up
    jsr foe_near
    cmp #STAND_NEAR+1
    bcs @done
    jmp @rise
@up:
    cmp #1
    bne @rest
    dec o_timer,x
    bne @done
    lda #2
    sta o_state,x
    lda #STAND_REST
    sta o_timer,x
    jsr foe_face
    lda #2                ; la hoja alta: 2 px por cuadro, pasa sobre quien se agacha
    sta tmp+1
    lda #0
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #2
    jsr leaf
    lda #1                ; la de en medio sube
    sta tmp+1
    lda #$80
    sta tmp
    lda #$40
    sta tmp+2
    lda #$FF
    sta tmp+3
    lda #2
    jsr leaf
    lda #1                ; la baja, más lenta: llega después y se salta
    sta tmp+1
    lda #0
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #19
    jsr leaf
    lda #SFX_FLAME
    jmp play_sfx
@rest:
    dec o_timer,x
    bne @done
    jsr foe_near
    cmp #STAND_NEAR+1
    bcc @rise
    lda #0
    sta o_state,x
@done:
    rts
@rise:
    jsr foe_face
    lda #1
    sta o_state,x
    lda #STAND_RISE
    sta o_timer,x
    rts

; A = altura bajo el borde de arriba, tmp = velocidad hacia la derecha
leaf:
    sta tmp+4
    lda tmp
    pha
    lda tmp+4
    sta tmp
    lda #4
    ldy #4
    jsr foe_muzzle
    pla
    sta tmp
    lda #LEAF
    jmp foe_shoot

drw_O:
    ldy #MS_O2
    lda o_state,x
    cmp #2
    beq @paint
    cmp #1
    bne @down
    lda o_timer,x
    cmp #STAND_RISE/2
    bcc @paint
@down:
    ldy #MS_O0
    lda o_aux,x
    and #16
    beq @paint
    iny
@paint:
    jmp paint

hit_O = foe_none

; ---------------------------------------------------------- W, andante de escoria: al morir deja una llama, salvo que lo venza WATER
W_HP   = 3
W_DMG  = 2
W_ELEM = V_FIRE
W_DX   = 3
W_DY   = 1
W_W    = 10
W_H    = 31
SLAG_TIME = 10                    ; 40 cuadros

upd_W:
    lda #$80
    ldy #0
    jmp foe_walk

drw_W:
    ldy #MS_W0
    lda o_x,x
    and #8
    beq @paint
    iny
@paint:
    jmp paint

hit_W:
    lda shot_k
    cmp #V_ICE*2+1        ; la escarcha nunca mata
    beq @done
    cmp #V_WATER*2
    bcs @done
    jsr foe_power
    cmp o_hp,y
    bcc @done
    lda o_x,y
    clc
    adc #8
    sta cx
    lda o_xh,y
    adc #0
    sta cx+1
    lda o_y,y
    clc
    adc #24
    sta cy
    lda #0
    sta cy+1
    lda #BLOCK_flame_top
    ldx #SLAG_TIME
    jsr block_temp
@done:
    clc
    rts

; ---------------------------------------------------------- X, cirio: aviva la llama y derrama dos gotas que ruedan, una a cada lado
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
    jsr wax_side          ; hacia ella y también a la espalda del cirio: ya no vale ponerse detrás
    jsr wax_turn
    jsr wax_side
    jmp wax_turn
@done:
    rts

wax_turn:
    lda o_dir,x
    eor #1
    sta o_dir,x
    rts

wax_side:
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
    .byte 2, V_FIRE, 1, 4, 6, 6, BF_ANIM|BF_FLIP, MS_leaf0
    .byte 2, V_FIRE, 1, 9, 6, 7, BF_FALL|BF_ROLL|BF_ANIM, MS_wax0
