; Sala de pruebas: los enemigos clásicos, una plataforma y una bala de cada clase. No sale en el juego.
.include "foe_w.asm"
.include "foe_d.asm"
.include "foe_t.asm"
.include "foe_e.asm"

; M, plataforma: va y viene 32 px. No tiene vida, así que los disparos la ignoran, y no hace daño.
M_HP   = 0
M_DMG  = 0
M_ELEM = 0
M_DX   = 0
M_DY   = 0
M_W    = 32
M_H    = 4

upd_M:
    lda #1
    sta o_solid,x
    inc o_timer,x
    lda o_timer,x
    and #$3F
    bne @move
    lda o_dir,x
    eor #1
    sta o_dir,x
@move:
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

drw_M:
    ldy #MS_M0
    jmp paint

hit_M = foe_none

bank_start:
bank_tick:
bank_draw:
    rts

; daño, elemento, dx, dy, ancho, alto, marcas, dibujo
bullets:
    .byte 2, V_FIRE, 1, 5, 6, 6, BF_FALL|BF_ROLL, MS_ember0
    .byte 3, V_WIND, 1, 5, 6, 6, BF_GHOST|BF_POP, MS_ember0
    .byte 4, 0, 1, 5, 6, 6, BF_FALL|BF_STAY, MS_ember0
