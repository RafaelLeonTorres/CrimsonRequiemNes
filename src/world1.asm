; Nivel 1: el bosque de los autómatas. Los clásicos, el cepo (N) y el cuervo de latón (O).
.include "foe_w.asm"
.include "foe_d.asm"
.include "foe_t.asm"
.include "foe_e.asm"

; ---------------------------------------------------------- N, cepo: tiembla si Aria se acerca y se cierra de golpe
; o_state: 0 abierto, 1 avisa, 2 cerrado
N_HP   = 2
N_DMG  = 0            ; abierto no muerde: el daño lo hace solo el golpe al cerrarse
N_ELEM = 0
N_DX   = 1
N_DY   = 6
N_W    = 14
N_H    = 10
TRAP_DMG    = 3
TRAP_NEAR   = 32
TRAP_WARN   = 20
TRAP_SHUT   = 60
TRAP_BITE   = 6       ; cuadros en los que todavía muerde al cerrarse

upd_N:
    lda o_state,x
    bne @busy
    jsr foe_near
    cmp #TRAP_NEAR+1
    bcs @done
    lda py
    clc
    adc #32
    cmp o_y,x             ; si va muy por encima (salto o plataforma) no salta
    bcc @done
    inc o_state,x
    lda #TRAP_WARN
    sta o_timer,x
    lda #SFX_ALERT_CHARGE
    jmp play_sfx
@busy:
    cmp #1
    bne @shut
    dec o_timer,x
    bne @done
    inc o_state,x
    lda #TRAP_SHUT
    sta o_timer,x
    lda #SFX_CLINK
    jmp play_sfx
@shut:
    lda o_timer,x
    cmp #TRAP_SHUT-TRAP_BITE+1
    bcc @open
    lda #1
    sta tmp               ; dx
    lda #6
    sta tmp+1             ; dy
    lda #14
    sta tmp+2
    lda #10
    sta tmp+3
    ldy #16
    lda #TRAP_DMG
    jsr foe_strike
@open:
    dec o_timer,x
    bne @done
    lda #0
    sta o_state,x
@done:
    rts

drw_N:
    lda o_state,x
    cmp #1
    bne @pose
    lda frame
    and #2
    beq @pose
    inc spr_x
    bne @pose
    inc spr_x+1
@pose:
    lda o_state,x
    clc
    adc #MS_N0
    tay
    jmp paint

hit_N = foe_none

; ---------------------------------------------------------- O, cuervo: grazna y cruza una vez hacia donde estaba Aria
; o_state: 0 posado, 1 grazna, 2 vuela. o_aux: la y a la que apuntó
O_HP   = 1
O_DMG  = 2
O_ELEM = 0
O_DX   = 3
O_DY   = 4
O_W    = 11
O_H    = 12
CROW_NEAR  = 64
CROW_WARN  = 20
CROW_SPEED = 5        ; medios píxeles por cuadro

upd_O:
    lda o_state,x
    beq @perched
    cmp #1
    beq @caw
    jmp @fly
@perched:
    jsr foe_face
    cmp #CROW_NEAR+1
    bcs @done
    inc o_state,x
    lda #CROW_WARN
    sta o_timer,x
    lda #SFX_ALERT_CHARGE
    jmp play_sfx
@caw:
    dec o_timer,x
    bne @done
    inc o_state,x
    jsr foe_face
    lda #8
    sta tmp
    ldy #8
    jsr foe_muzzle        ; su centro
    lda cy
    sta o_aux,x
    lda py
    clc
    adc #PH/2
    cmp o_aux,x
    bcc @aim              ; Aria por encima: no hay suelo que lo pare
    sta o_aux,x
@aim:
    lda #CROW_SPEED
    jsr foe_aim
    lda tmp
    sta o_vxl,x
    lda tmp+1
    sta o_vxh,x
    lda tmp+2
    sta o_vyl,x
    lda tmp+3
    sta o_vyh,x
@done:
    rts
@fly:
    jsr foe_move
    lda o_type,x
    beq @done             ; se ha ido por abajo
    lda o_vyh,x
    bpl @down
    lda o_y,x
    cmp #208              ; la y ha dado la vuelta: se ha ido por arriba
    bcc @done
    jmp foe_gone
@down:
    lda o_y,x
    clc
    adc #8
    cmp o_aux,x           ; atraviesa su percha; solo lo para el suelo que hay pasada Aria
    bcc @done
    sta cy
    lda #0
    sta cy+1
    lda o_x,x
    clc
    adc #8
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    jsr foe_class
    cmp #COL_SOLID
    bne @done
    lda #FX_POOF
    jsr fx_spawn
    ldx obj_i
    jmp foe_gone

drw_O:
    lda o_state,x
    cmp #2
    bcs @wings
    adc #MS_O0            ; posado o graznando (C=0)
    tay
    jmp paint
@wings:
    ldy #MS_O2
    lda frame
    and #4
    beq @draw
    iny
@draw:
    jmp paint

hit_O = foe_none

bank_start:
bank_tick:
bank_draw:
    rts

bullets:
