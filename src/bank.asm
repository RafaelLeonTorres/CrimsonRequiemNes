; Lo que lleva cada banco de nivel o de jefe. Se incluye dentro de su .scope, tras lo generado por tools/assets.py.

; X = enemigo. Su rutina upd_ o drw_ empieza con X puesto.
foe_update:
    lda o_type,x
    asl a
    tay
    lda upd_table-1,y
    pha
    lda upd_table-2,y
    pha
    rts

foe_draw:
    lda o_type,x
    asl a
    tay
    lda drw_table-1,y
    pha
    lda drw_table-2,y
    pha
    rts

; X = disparo, Y = enemigo. C=1 si hit_ ya resolvió el golpe; con C=0 debe conservar Y.
foe_hit:
    lda o_type,y
    asl a
    tax
    lda hit_table-1,x
    pha
    lda hit_table-2,x
    pha
    ldx shot_i
    rts
foe_none:
    clc
    rts

; Y = dibujo (MS_x), en spr_x y spr_y
paint:
    lda ms_lo,y
    sta ptr
    lda ms_hi,y
    sta ptr+1
    jmp draw_metasprite
