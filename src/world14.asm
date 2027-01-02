; Nivel 14: Lux Aeterna. Ángel (N), página que corta (O), guardia (E), batuta (X) y las páginas que flotan (M).
; Además, la subida: las tres paletas del fondo aclaran cada tres tramos según por dónde va la cámara.

tier_shown = level_vars+0         ; la paleta puesta, más 1; 0 tras cargar el nivel, que trae la primera
lit        = level_vars+1         ; el portal con el marco encendido, más 1
flash_t    = level_vars+2         ; cuadros que le quedan al destello del portal final
p_i        = level_vars+3
p_k        = level_vars+4
p_n        = level_vars+6
opened     = level_vars+5         ; 1 = el portal final ya deja pasar

; ---------------------------------------------------------- E, guardia real: el del nivel 10
.include "foe_e.asm"

; ---------------------------------------------------------- N, ángel de latón: espera con las alas plegadas, las abre 30 cuadros y cruza en arco
; o_state: 0 espera, 1 abre, 2 cruza. o_timer: descanso, aviso o cuadros de vuelo que quedan. o_aux: lo que baja el arco
N_HP   = 3
N_DMG  = 2
N_ELEM = V_WIND
N_DX   = 2
N_DY   = 4
N_W    = 20
N_H    = 28
ANGEL_NEAR = 80
ANGEL_WARN = 30
ANGEL_FLY  = 64
ANGEL_REST = 40
ANGEL_MIN  = 48                   ; la mitad de lo menos que cruza
ANGEL_AIM  = 20                   ; de py a su y en lo más bajo: la caja llega al pecho y agachada se salva

upd_N:
    lda o_state,x
    beq @wait
    cmp #1
    beq @open
    jmp @fly
@wait:
    jsr foe_face
    sta tmp
    lda o_timer,x
    beq @ready
    dec o_timer,x
    rts
@ready:
    lda tmp
    cmp #ANGEL_NEAR
    bcc @go
    rts
@go:
    inc o_state,x
    lda #ANGEL_WARN
    sta o_timer,x
    lda #SFX_ALERT_CHARGE
    jmp play_sfx
@open:
    dec o_timer,x
    beq @take
    rts
@take:
    jsr foe_face          ; A = distancia: cruza el doble, así lo más bajo cae donde está Aria al despegar
    cmp #ANGEL_MIN
    bcs @far
    lda #ANGEL_MIN
@far:                     ; 2 * d px en 64 cuadros = d * 8 en 8.8
    sta tmp
    lda #0
    asl tmp
    rol a
    asl tmp
    rol a
    asl tmp
    rol a
    ldy o_dir,x
    beq @speed
    sta tmp+1
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
@speed:
    sta o_vxh,x
    lda tmp
    sta o_vxl,x
    lda py
    sec
    sbc #ANGEL_AIM
    bcc @level            ; Aria muy arriba: cruza a su altura
    sec
    sbc o_base,x
    bcs @deep
@level:
    lda #0
@deep:
    sta o_aux,x
    inc o_state,x
    lda #ANGEL_FLY
    sta o_timer,x
    lda #SFX_GUST
    jmp play_sfx
@fly:
    jsr foe_move
    dec o_timer,x
    beq @land
    lda #ANGEL_FLY
    sec
    sbc o_timer,x         ; 1 a 63
    lsr a
    tay
    lda angel_arc,y
    sta tmp+1
    lda o_aux,x
    sta tmp
    lda #0                ; A = (lo que baja * el arco) / 256
    ldy #8
@mul:
    lsr tmp+1
    bcc @next
    clc
    adc tmp
@next:
    ror a
    dey
    bne @mul
    clc
    adc o_base,x
    sta o_y,x
    rts
@land:
    lda o_base,x
    sta o_y,x
    lda #0
    sta o_state,x
    lda #ANGEL_REST
    sta o_timer,x
    jmp foe_face
angel_arc:                        ; 4t(1-t), de 0 a 255
    .byte 0, 31, 60, 87, 112, 134, 155, 174, 191, 206, 219, 230, 239, 246, 251, 254
    .byte 255, 254, 251, 246, 239, 230, 219, 206, 191, 174, 155, 134, 112, 87, 60, 31

drw_N:
    ldy #MS_N0
    lda o_state,x
    beq @paint
    iny
    cmp #1
    beq @paint
    iny
@paint:
    jmp paint
hit_N = foe_none

; ---------------------------------------------------------- O, página que corta: cruza en zigzag; un toque la rompe
; o_state: 0 quieta hasta que se la ve, 1 cruza. o_timer: el paso del zigzag
O_HP   = 1
O_DMG  = 2
O_ELEM = 0
O_DX   = 2
O_DY   = 2
O_W    = 12
O_H    = 12
LEAF_NEAR = 120
LEAF_VEL  = $0180                 ; 1,5 px

upd_O:
    lda o_state,x
    bne @fly
    jsr foe_face
    cmp #LEAF_NEAR
    bcs @done
    inc o_state,x
    lda #<LEAF_VEL
    ldy #>LEAF_VEL
    lda o_dir,x
    beq @right
    lda #<(0-LEAF_VEL)
    sta o_vxl,x
    lda #>(0-LEAF_VEL)
    sta o_vxh,x
    rts
@right:
    lda #<LEAF_VEL
    sta o_vxl,x
    lda #>LEAF_VEL
    sta o_vxh,x
@done:
    rts
@fly:
    jsr foe_move
    inc o_timer,x
    lda o_timer,x
    and #31
    cmp #16
    bcc @tri
    eor #31
@tri:                     ; 0 a 15 y vuelta: 16 px
    clc
    adc o_base,x
    sec
    sbc #8
    sta o_y,x
    rts

drw_O:
    ldy #MS_O0
    lda o_timer,x
    and #8
    beq @paint
    iny
@paint:
    jmp paint
hit_O = foe_none

; ---------------------------------------------------------- X, batuta: la del nivel 10; en el cuarto tiempo señala 30 cuadros y lanza una esquirla recta
; o_state: 0 marca, 1 señala. o_timer: cuadros que le quedan señalando. o_base: el suelo de su celda, de donde sale la esquirla
X_HP   = 3
X_DMG  = 2
X_ELEM = 0
X_DX   = 2
X_DY   = 2
X_W    = 12
X_H    = 12
BATON_NEAR  = 96
BATON_BEAT  = 12
BATON_POINT = 30
BATON_NEXT  = 24          ; entre las dos esquirlas
BATON_DROP  = 16          ; lo que baja la segunda
SHARD_VEL   = $0280

upd_X:
    lda o_state,x
    bne @point
    jsr foe_face
    sta tmp
    lda mus_beat          ; flota: un golpe de muñeca por tiempo
    and #3
    tay
    lda o_base,x
    sec
    sbc baton_bob,y
    sta o_y,x
    lda mus_beat
    cmp #BATON_BEAT
    bne @done
    lda tmp
    cmp #BATON_NEAR
    bcs @done
    inc o_state,x
    lda #BATON_POINT
    sta o_timer,x
    lda o_base,x
    sec
    sbc #8
    sta o_y,x
    lda #SFX_ALERT
    jmp play_sfx
@point:
    dec o_timer,x
    bne @done
    lda o_base,x          ; primero al pecho (agachada se evita) y BATON_NEXT cuadros después a los pies (se salta)
    sec
    sbc o_y,x
    sec
    sbc #10
    ldy o_aux,x
    beq @twice
    clc
    adc #BATON_DROP
    sta tmp
    dec o_aux,x
    dec o_state,x
    jmp @fire
@twice:
    sta tmp
    inc o_aux,x
    lda #BATON_NEXT
    sta o_timer,x
@fire:
    lda #12
    ldy #<-4
    jsr foe_muzzle
    lda #<SHARD_VEL
    sta tmp
    lda #>SHARD_VEL
    sta tmp+1
    lda #0
    sta tmp+2
    sta tmp+3
    lda #SPLINT
    jsr foe_shoot
    lda #SFX_SHARD
    jmp play_sfx
@done:
    rts
baton_bob: .byte 10, 8, 6, 8

drw_X:
    ldy #MS_X2
    lda o_state,x
    bne @paint
    ldy #MS_X0
    lda mus_beat
    and #4
    beq @paint
    iny
@paint:
    jmp paint
hit_X = foe_none

; ---------------------------------------------------------- M, páginas de partitura: suben y bajan con el compás
; o_aux: su número en el mapa. Ida y vuelta en dos compases (PAGE_CYCLE cuadros): quieta abajo, 64 subiendo, quieta arriba y 64 bajando
M_HP   = 0
M_DMG  = 0
M_ELEM = 0
M_DX   = 0
M_DY   = 0
M_W    = 32
M_H    = 8
PAGE_BAR   = 16*7                 ; un compás de LUX: 16 pasos de 7 cuadros
PAGE_CYCLE = 2*PAGE_BAR

upd_M:
    lda #1
    sta o_solid,x
    ldy o_aux,x
    lda page_phase-1,y
    jsr two_bars
    cmp #PAGE_BAR         ; ida y vuelta: 0..111..0
    bcc @up
    eor #$FF              ; 255 - t; y PAGE_CYCLE - 1 - t = 255 - t - (256 - PAGE_CYCLE)
    sec
    sbc #256-PAGE_CYCLE
@up:
    sec
    sbc #24
    bcs @moving
    lda #0
@moving:
    cmp #64
    bcc @offset
    lda #64
@offset:
    ldy o_aux,x
    lsr a                 ; hasta 32 px
    cpy #PAGES_LOW+1
    bcs @set
    lsr a                 ; las primeras, sobre suelo firme, solo 16
@set:
    sta tmp
    lda o_base,x
    sec
    sbc tmp
    sta o_y,x
    rts

; A = desfase: A = en qué cuadro de los dos compases va (0 a PAGE_CYCLE-1)
two_bars:
    sta tmp
    lda mus_bar
    lsr a
    lda mus_frame
    bcc @first
    clc
    adc #PAGE_BAR
@first:
    clc
    adc tmp               ; C=1 solo si pasa de 255
    bcs @wrap
    cmp #PAGE_CYCLE
    bcc @done
@wrap:
    sbc #PAGE_CYCLE       ; aquí C=1
@done:
    rts

PAGES_LOW = 2
; las M del mapa, en orden: dos del tramo 2, dos del 5 y tres del 7
page_phase: .byte 0, PAGE_BAR, 0, PAGE_BAR, 0, 75, 150

drw_M:
    lda spr_x             ; el dibujo mide 24 y la caja 32: tres sprites por línea en vez de cuatro
    clc
    adc #4
    sta spr_x
    bcc @centred
    inc spr_x+1
@centred:
    ldy #MS_M0
    lda mus_beat
    and #2
    beq @paint
    iny
@paint:
    jmp paint
hit_M = foe_none

; ---------------------------------------------------------- la subida: cada tres tramos, otra paleta
bank_tick:
    lda boss_state
    beq @room
    rts
@room:
    lda flash_t
    beq portal_watch
    dec flash_t
    lda flash_t
    cmp #20
    bne @off
    jsr open_final
    lda #SFX_BLAST
    jsr play_sfx
    lda #20
    sta shake
    ldx #15               ; destello: todo el fondo en blanco menos el negro
@white:
    txa
    and #3
    beq @keep
    lda #$30
    sta pal_buf,x
@keep:
    dex
    bpl @white
    bmi @dirty
@off:
    cmp #12
    bne portal_watch
    ldx #15
@back:
    lda pal_target,x
    sta pal_buf,x
    dex
    bpl @back
@dirty:
    lda #1
    sta pal_dirty

; Delante de un portal sin sellar se enciende su marco; ARRIBA (recién pulsada y sin A) entra en la arena de su jefe.
portal_watch:
    lda opened
    ora flash_t           ; con el destello en marcha se abre en él
    bne @front
    jsr all_sealed        ; las pruebas ponen sealed sin recargar el nivel
    bne @front
    jsr open_final
@front:
    lda grounded
    beq portal_dark
    lda px
    clc
    adc #PW/2
    sta tmp
    lda px+1
    adc #0
    cmp #10               ; la sala es el tramo 10: x = $0A00 a $0AFF
    bne portal_dark
    ldx #8
@find:
    lda py
    cmp stand_y,x
    bne @next
    lda tmp
    sec
    sbc portal_x,x
    cmp #32
    bcc portal_here
@next:
    dex
    bpl @find
portal_dark:
    ldx lit
    beq portal_done
    lda #0
    sta lit
    dex
    lda #0
    jmp frame_paint
portal_done:
    rts
portal_here:
    jsr sealed_x
    bne portal_dark
    inx
    cpx lit
    beq @listen
    stx p_n
    jsr portal_dark
    lda p_n
    sta lit
    tax
    dex
    lda #4
    jsr frame_paint
@listen:
    lda frame             ; el marco brilla: blanco y apagado, cada 16 cuadros
    and #15
    bne @up
    lda frame
    and #16
    lsr a
    lsr a
    lsr a                 ; 0 o 2
    asl a
    adc #4                ; 4 encendido, 8 apagado
    ldx lit
    dex
    jsr frame_paint
@up:
    lda pressed
    and #BTN_UP
    beq portal_done
    lda buttons
    and #BTN_A            ; con LEAP, ARRIBA+A es el salto alto
    bne portal_done
    lda lit
    jmp arena_borrow

; X = portal (0 a 8). Z=0 si su jefe ya está vencido
sealed_x:
    cpx #8
    bne @low
    lda sealed+1
    rts
@low:
    lda sealed
    and door_bit,x
    rts

; Z=1 si están los nueve
all_sealed:
    lda sealed
    cmp #$FF
    bne @done
    lda sealed+1
    cmp #1
@done:
    rts

; X = portal, A = 0 abierto, 4 encendido, 8 sellado: pinta sus cuatro bloques de marco
frame_paint:
    clc
    adc #BLOCK_door_tl
    sta p_k
    stx p_i
    ldy #0                ; tl, tr, bl, br
@cell:
    tya
    pha
    ldx p_i
    lda cell_dx,y
    clc
    adc portal_x,x
    sta cx
    lda #10
    sta cx+1
    lda stand_y,x
    sec
    sbc #20               ; 100 -> 80 y 148 -> 128: la fila de arriba del portal
    clc
    adc cell_dy,y
    sta cy
    lda #0
    sta cy+1
    tya
    clc
    adc p_k
    cpx #5                ; el arco de los de abajo es repisa: bloques aparte
    bcc @put
    cpy #2
    bcs @put
    lda p_k
    sec
    sbc #BLOCK_door_tl
    lsr a                 ; 0, 4, 8 -> 0, 2, 4
    sty cx
    clc
    adc cx
    adc #BLOCK_ldoor_tl
    pha
    lda cell_dx,y
    clc
    adc portal_x,x
    sta cx
    pla
@put:
    jsr block_set
    pla
    tay
    iny
    cpy #4
    bne @cell
    rts

; X = portal: el emblema apagado, en su fila del medio
emblem_shut:
    stx p_i
    ldy #0
@cell:
    tya
    pha
    ldx p_i
    lda cell_dx,y
    clc
    adc portal_x,x
    sta cx
    lda #10
    sta cx+1
    lda stand_y,x
    sec
    sbc #4                ; la fila del medio
    sta cy
    lda #0
    sta cy+1
    tya
    clc
    adc p_i
    adc p_i
    adc #BLOCK_s1l
    jsr block_set
    pla
    tay
    iny
    cpy #2
    bne @cell
    rts

; El portal final, de 3 x 4: deja de ser macizo
open_final:
    lda #1
    sta opened
    ldx #11
@cell:
    txa
    pha
    lda final_x,x
    sta cx
    lda #10
    sta cx+1
    lda final_y,x
    sta cy
    lda #0
    sta cy+1
    lda final_pat,x
    clc
    adc #BLOCK_openfin_tl
    jsr block_set
    pla
    tax
    dex
    bpl @cell
    rts

; Al cargar el nivel (también tras una arena o en una baliza): lo vencido, sellado; con los nueve, el final abierto.
bank_start:
    lda boss_state        ; el combate lo vuelve a llamar y las variables ya son del jefe
    bne @done
    ldx #8
@portal:
    jsr sealed_x
    beq @next
    txa
    pha
    lda #8
    jsr frame_paint
    ldx p_i
    jsr emblem_shut
    pla
    tax
@next:
    dex
    bpl @portal
    jsr all_sealed
    bne @done
    lda at_door           ; al volver de la novena arena se enciende a la vista, con destello
    beq @open
    lda door_x
    cmp #<FINAL_X         ; el que ha muerto en el combate ya lo tenía abierto
    beq @open
    lda #40
    sta flash_t
    rts
@open:
    jmp open_final
@done:
    rts
portal_x:  .byte 1*16, 3*16, 5*16, 7*16, 9*16,  2*16, 4*16, 6*16, 8*16
stand_y:   .byte 100, 100, 100, 100, 100,  148, 148, 148, 148
door_bit:  .byte 1, 2, 4, 8, 16, 32, 64, 128
cell_dx:   .byte 0, 16, 0, 16
cell_dy:   .byte 0, 0, 32, 32
final_x:   .byte 208, 224, 240,  208, 224, 240,  208, 224, 240,  208, 224, 240
final_y:   .byte 112, 112, 112,  128, 128, 128,  144, 144, 144,  160, 160, 160
final_pat: .byte 0, 1, 2,  3, 4, 6,  3, 5, 6,  3, 5, 6
.assert BLOCK_lit_tl == BLOCK_door_tl+4, "portales: el marco encendido no sigue al abierto"
.assert BLOCK_shut_tl == BLOCK_door_tl+8, "portales: el marco sellado no sigue al encendido"
.assert BLOCK_s9r == BLOCK_s1l+17, "portales: los emblemas apagados no van seguidos"
.assert BLOCK_lshut_tr == BLOCK_ldoor_tl+5, "portales: los arcos con repisa no van seguidos"
.assert BLOCK_openfin_r == BLOCK_openfin_tl+6, "portal final: bloques sueltos"

; va en bank_draw porque también corre al cargar el nivel, antes de encender la pantalla: así no asoma la primera paleta
bank_draw:
    lda cam_x
    clc
    adc #128              ; el tramo del centro de la pantalla
    lda cam_x+1
    adc #0
    ldy #0
@tier:
    cmp #3
    bcc @found
    sbc #3
    iny
    cpy #3
    bcc @tier
@found:
    iny
    cpy tier_shown
    beq @done
    sty tier_shown
    lda tier_at-1,y
    tay
    ldx #0
@copy:
    lda tier_colors,y
    sty tmp
    ldy tier_slot,x
    sta pal_target,y
    sta pal_buf,y
    ldy tmp
    iny
    inx
    cpx #9
    bne @copy
    lda #1
    sta pal_dirty
@done:
    rts
tier_at:   .byte 0, 9, 18, 27
tier_slot: .byte 1, 2, 3, 5, 6, 7, 9, 10, 11    ; los huecos de bg0, bg1 y bg2; bg3 es del marcador
tier_colors:
    .byte $06, $16, $26,  $07, $17, $37,  $07, $06, $15      ; rojo oscuro
    .byte $07, $17, $27,  $18, $28, $38,  $07, $08, $15      ; cobre
    .byte $17, $27, $37,  $18, $28, $30,  $07, $17, $15      ; oro
    .byte $27, $37, $30,  $17, $28, $30,  $08, $18, $28      ; blanco y oro

SPLINT = EB_OWN
bullets:
    .byte 2, 0, 0, 4, 8, 4, BF_FLIP, MS_splint0
