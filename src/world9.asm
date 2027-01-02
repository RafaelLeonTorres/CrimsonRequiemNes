; Nivel 9: The Crimson Keep. Guardia real (E), gárgola (D), candelabro (N), cantor de palacio (O), armadura (Q) y
; espejo (X); la campana que cambia el elemento de E, D y Q, los tres conductores y las paletas de las salas.

bell_t    = level_vars+0          ; 2 bytes: cuadros desde la última campanada
bell_elem = level_vars+2          ; V_FIRE a V_WATER
singing   = level_vars+3          ; 1 = hay un cantor cantando en pantalla
step      = level_vars+4          ; conductores bien encendidos
fail_t    = level_vars+5          ; cuadros hasta que se apagan los tres
home_x    = level_vars+8          ; por enemigo: a dónde vuelve cada gárgola...
home_xh   = level_vars+18
dive_y    = level_vars+28         ; ...y hasta dónde baja

BELL_TIME = 300
BELL_WARN = 30
.assert >BELL_TIME == 1, "la campana pasa de 256 cuadros"
.assert >(BELL_TIME-BELL_WARN) == 1, "y su aviso"

; ---------------------------------------------------------- E, guardia real: el guardián de siempre (foe_e) con el color de la campana
E_HP  = 3
E_DMG = 3
E_ELEM = 0
E_DX  = 4
E_DY  = 2
E_W   = 16
E_H   = 30

upd_E:
    lda o_x,x
    clc
    adc #7
    sta tmp
    lda o_xh,x
    adc #0
    sta tmp+1
    lda px
    sec
    sbc tmp                 ; lado de Aria: 0 derecha, 1 izquierda
    lda px+1
    sbc tmp+1
    bcs @side_right
    lda #1
    jmp @side_set
@side_right:
    lda #0
@side_set:
    cmp o_dir,x
    beq @walk
    inc o_timer,x           ; tarda 30 cuadros en girarse, y no camina
    lda o_timer,x
    cmp #30
    bne @guard_done
    lda #0
    sta o_timer,x
    lda o_dir,x
    eor #1
    sta o_dir,x
@guard_done:
    rts
@walk:
    lda #0
    sta o_timer,x
    lda o_state,x           ; con escudo avanza más despacio
    bne @bare
    lda #$60
    bne @sub
@bare:
    lda #$C0
@sub:
    clc
    adc o_xsub,x
    sta o_xsub,x
    bcc @guard_done         ; aún no le toca dar el paso
    lda o_dir,x
    bne @probe_left
    lda #20
    bne @probe
@probe_left:
    lda #3
@probe:
    clc
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_x,x               ; pared y suelo, por turnos: los dos en un cuadro no caben en sus ciclos
    lsr a
    bcs @ground
    lda o_y,x
    clc
    adc #24                 ; altura del pecho: tiene que estar despejada
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    ldx obj_i
    cmp #COL_AIR
    bne @guard_done
    beq @step
@ground:
    lda o_y,x
    clc
    adc #32                 ; tiene suelo delante: no se tira a los fosos
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    ldx obj_i
    cmp #COL_AIR
    beq @guard_done
    cmp #COL_SOLID
    beq @step
    cmp #COL_PLATFORM
    bne @guard_done
@step:
    lda o_dir,x
    bne @left
    inc o_x,x
    bne @guard_done
    inc o_xh,x
    rts
@left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
    rts

drw_E:
    lda o_state,x
    asl a
    adc #MS_E0
    tay
    lda o_x,x             ; los pies siguen al movimiento
    and #4
    beq @draw
    iny
@draw:
    jmp paint

hit_E:
    jsr guarded           ; antes que el escudo: con un cantor delante, ni se rompe
    bcs @done
    lda o_state,y
    bne @pass
    lda s_dir,x
    cmp o_dir,y           ; el disparo que llega por la espalda sí le da
    beq @pass
    lda s_type,x
    cmp #SHOT_CHARGE
    beq @break
    lda voice             ; la chispa de THUNDER lo atraviesa
    cmp #V_THUNDER
    beq @pass
    lda #SFX_CLINK
    jsr play_sfx
    jmp @spend
@break:
    lda #1
    sta o_state,y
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
    jsr fx_spawn          ; cambia X
    lda #SFX_EXPLODE
    jsr play_sfx
    ldx shot_i
@spend:
    jsr shot_spend
    sec
    rts
@pass:
    clc
@done:
    rts

; ---------------------------------------------------------- D, gárgola: quieta como una estatua hasta que Aria pasa por debajo; se tira y vuelve
; o_state: 0 de piedra, 1 abre las alas, 2 cae, 3 en el sitio al que ha caído, 4 vuelve. o_aux: 0 recién puesta
D_HP  = 2
D_DMG = 3
D_ELEM = 0
D_DX  = 2
D_DY  = 2
D_W   = 12
D_H   = 13
GARGOYLE_NEAR = 40
GARGOYLE_WARN = 24
GARGOYLE_REST = 30

upd_D:
    lda o_aux,x
    bne @act
    inc o_aux,x
    lda o_x,x
    sta home_x,x
    lda o_xh,x
    sta home_xh,x
@act:
    lda o_state,x
    beq @stone
    cmp #2
    bcc @warn
    beq @dive
    cmp #3
    beq @rest
    jmp gargoyle_back
@stone:
    lda py+1
    bne @done
    lda py
    cmp o_y,x             ; solo si pasa por debajo
    bcc @done
    jsr foe_near
    cmp #GARGOYLE_NEAR+1
    bcs @done
    jsr foe_face
    inc o_state,x
    lda #GARGOYLE_WARN
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jmp play_sfx
@warn:
    dec o_timer,x
    bne @done
    inc o_state,x
    lda py                ; baja hasta su altura
    clc
    adc #12
    sta dive_y,x
    lda #8
    sta tmp
    tay
    jsr foe_muzzle
    lda #6                ; 3 px por cuadro, hacia donde está ahora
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
@dive:
    jsr foe_move
    lda o_type,x
    beq @done
    lda o_y,x
    cmp dive_y,x
    bcc @done
    lda dive_y,x
    sta o_y,x
    inc o_state,x
    lda #GARGOYLE_REST
    sta o_timer,x
    rts
@rest:
    dec o_timer,x
    bne @done
    inc o_state,x
    rts

; Un píxel por cuadro en cada eje hasta su sitio.
gargoyle_back:
    lda #0
    sta tmp
    lda o_y,x
    cmp o_base,x
    beq @x
    bcc @down
    dec o_y,x
    dec o_y,x
@down:
    inc o_y,x
    inc tmp
@x:
    lda home_x,x
    cmp o_x,x
    bne @side
    lda home_xh,x
    cmp o_xh,x
    bne @side
    lda tmp
    bne @done
    sta o_state,x
    sta o_vxl,x
    sta o_vxh,x
    sta o_vyl,x
    sta o_vyh,x
    rts
@side:
    lda o_x,x
    cmp home_x,x
    lda o_xh,x
    sbc home_xh,x
    bcc @right
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
    rts
@right:
    inc o_x,x
    bne @done
    inc o_xh,x
@done:
    rts

drw_D:
    lda o_state,x
    beq @stone
    cmp #1
    beq @shake
    ldy #MS_D1
    lda frame
    and #8
    beq @paint
    iny
@paint:
    jmp paint
@stone:
    ldy #MS_D0
    jmp paint
@shake:
    ldy #MS_D1
    lda frame
    and #2
    beq @paint
    inc spr_x
    bne @paint
    inc spr_x+1
    jmp paint

hit_D:
    jmp guarded

; ---------------------------------------------------------- N, candelabro: tiembla, cae a plomo y se rompe
N_HP   = 1
N_DMG  = 2
N_ELEM = 0
N_DX   = 3
N_DY   = 0
N_W    = 10
N_H    = 16
CHAND_NEAR = 40
CHAND_WARN = 24

upd_N:
    lda o_state,x
    beq @hang
    cmp #1
    beq @shake
    jsr foe_gravity
    jsr foe_move
    lda o_type,x
    beq @done
    jsr foe_floor
    bcc @done
    lda o_x,x
    sta cx
    lda o_xh,x
    sta cx+1
    lda o_y,x
    sta cy
    lda #0
    sta cy+1
    lda #FX_SPARK
    jsr fx_spawn
    ldx obj_i
    lda #SFX_GLASS
    jsr play_sfx
    jmp foe_gone          ; no vuelve hasta que su sitio salga de la pantalla
@hang:
    lda py+1
    bne @done
    lda py
    cmp o_y,x
    bcc @done
    jsr foe_near
    cmp #CHAND_NEAR+1
    bcs @done
    inc o_state,x
    lda #CHAND_WARN
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jmp play_sfx
@shake:
    dec o_timer,x
    bne @done
    inc o_state,x
@done:
    rts

drw_N:
    ldy #MS_N0
    lda frame
    and #8
    beq @flame
    iny
@flame:
    lda o_state,x
    cmp #1
    bne @paint
    lda frame
    and #2
    beq @paint
    inc spr_x
    bne @paint
    inc spr_x+1
@paint:
    jmp paint

hit_N:
    jmp guarded

; ---------------------------------------------------------- O, cantor de palacio: no ataca. Mientras canta, a los demás no les entra nada
; o_state: 0 canta, 1 toma aire. o_timer: cuadros que le quedan. o_aux: 0 recién puesto
O_HP   = 3
O_DMG  = 2
O_ELEM = 0
O_DX   = 1
O_DY   = 0
O_W    = 14
O_H    = 32
SONG_TIME   = 180
SONG_BREATH = 60

upd_O:
    lda o_aux,x
    bne @run
    inc o_aux,x
    lda #SONG_TIME
    sta o_timer,x
    lda #SFX_PIPE
    jsr play_sfx
@run:
    jsr foe_face
    dec o_timer,x
    bne @done
    lda o_state,x
    eor #1
    sta o_state,x
    bne @breathe
    lda #SONG_TIME
    sta o_timer,x
    lda #SFX_PIPE
    jmp play_sfx
@breathe:
    lda #SONG_BREATH
    sta o_timer,x
@done:
    rts

drw_O:
    lda o_state,x
    beq @sings
    ldy #MS_O0
    jmp paint
@sings:
    ldy #MS_O1
    lda frame
    and #16
    beq @paint
    iny
@paint:
    jsr paint
    lda spr_y             ; la nota, encima, meciéndose
    sec
    sbc #14
    sta spr_y
    lda spr_y+1
    sbc #0
    sta spr_y+1
    lda frame
    and #32
    beq @note
    lda spr_x
    clc
    adc #8
    sta spr_x
    bcc @note
    inc spr_x+1
@note:
    ldy #MS_note0
    jmp paint

hit_O = foe_none

; C=1 si un cantor protege al enemigo Y del disparo X: rebota con un brillo. Conserva Y.
guarded:
    lda singing
    beq @no
    tya
    pha
    lda o_x,y
    clc
    adc #4
    sta cx
    lda o_xh,y
    adc #0
    sta cx+1
    lda o_y,y
    clc
    adc #4
    sta cy
    lda #0
    sta cy+1
    lda #FX_SPARK
    jsr fx_spawn
    jsr clink
    ldx shot_i
    jsr shot_spend
    pla
    tay
    sec
    rts
@no:
    clc
    rts

; ---------------------------------------------------------- Q, armadura: un adorno hasta que Aria lo deja atrás; cruje y le lanza la alabarda
; o_state: 0 quieta, 1 cruje, 2 sin alabarda. o_timer: cuadros que le quedan así, o de descanso
Q_HP   = 4
Q_DMG  = 0                        ; quieta es parte del pasillo
Q_ELEM = 0
Q_DX   = 4
Q_DY   = 2
Q_W    = 16
Q_H    = 30
ARMOR_FROM  = 24                  ; a qué distancia por detrás despierta...
ARMOR_TO    = 112                 ; ...y hasta cuál
ARMOR_WARN  = 30
ARMOR_BARE  = 150
ARMOR_REST  = 60

upd_Q:
    lda o_state,x
    beq @still
    dec o_timer,x
    bne @done
    lsr a
    bne @rearm
    inc o_state,x         ; se vuelve y la lanza
    lda #ARMOR_BARE
    sta o_timer,x
    lda o_dir,x
    eor #1
    sta o_dir,x
    lda #8                ; a la altura del pecho
    sta tmp
    lda #16
    ldy #<-16
    jsr foe_muzzle
    lda #$80              ; 2,5 px por cuadro
    sta tmp
    lda #2
    sta tmp+1
    lda #0
    sta tmp+2
    sta tmp+3
    lda #HALBERD
    jsr foe_shoot
    lda #SFX_BLADE
    jmp play_sfx
@rearm:
    lda #0
    sta o_state,x
    lda #ARMOR_REST
    sta o_timer,x
@done:
    rts
@still:
    lda o_timer,x
    beq @look
    dec o_timer,x
    rts
@look:
    jsr foe_near          ; Y = de qué lado está Aria
    cmp #ARMOR_FROM
    bcc @done
    cmp #ARMOR_TO+1
    bcs @done
    tya
    cmp o_dir,x
    beq @done             ; la tiene delante
    lda py+1
    bne @done
    lda py                ; y a su altura
    sec
    sbc o_y,x
    clc
    adc #24
    cmp #49
    bcs @done
    inc o_state,x
    lda #ARMOR_WARN
    sta o_timer,x
    lda #SFX_GEAR
    jmp play_sfx

drw_Q:
    ldy #MS_Q0
    lda o_state,x
    beq @paint
    cmp #2
    bne @shake
    iny
    bne @paint
@shake:
    lda frame
    and #2
    beq @paint
    inc spr_x
    bne @paint
    inc spr_x+1
@paint:
    jmp paint

hit_Q:
    jmp guarded

; ---------------------------------------------------------- X, espejo: devuelve los toques; solo lo rompe un especial de cualquier voz
X_HP   = 1
X_DMG  = 0
X_ELEM = 0
X_DX   = 1
X_DY   = 1
X_W    = 14
X_H    = 31

upd_X:
    rts

drw_X:
    ldy #MS_X0
    lda frame
    and #64
    beq @paint
    iny
@paint:
    jmp paint

hit_X:
    jsr guarded
    bcs @done
    lda shot_k
    lsr a                 ; C=1 si es un especial
    bcs @break
    jsr foe_reflect
    sec
    rts
@break:
    lda #10               ; aquí y no en el motor: la escarcha nunca mata
    jsr obj_damage
    lda #SFX_GLASS
    jsr play_sfx
    sec
@done:
    rts

; ---------------------------------------------------------- la campana, los cantores, los conductores y las paletas
bank_start:
    lda #V_FIRE
    sta bell_elem
    lda #1
    sta grates_own
    rts

bank_tick:
    jsr bell
    jsr singers
    jsr conductors
    jmp colors

bell:
    inc bell_t
    bne @count
    inc bell_t+1
@count:
    lda bell_t+1
    beq @apply
    lda bell_t
    cmp #<BELL_TIME
    bcc @apply
    lda #0
    sta bell_t
    sta bell_t+1
    jsr next_elem
    sta bell_elem
    lda #SFX_BELL
    jsr play_sfx
@apply:                   ; también a los congelados y a los que acaban de aparecer
    ldx #MAX_OBJ-1
@each:
    lda o_type,x
    cmp #OBJ_E
    beq @set
    cmp #OBJ_D
    beq @set
    cmp #OBJ_Q
    bne @next
@set:
    lda bell_elem
    sta o_elem,x
@next:
    dex
    bpl @each
    rts

; A = el elemento que sigue en la rueda
next_elem:
    lda bell_elem
    cmp #V_WATER
    bcc @up
    lda #0
@up:
    clc
    adc #1
    rts

singers:
    lda #0
    sta singing
    ldx #MAX_OBJ-1
@each:
    lda o_type,x
    cmp #OBJ_O
    bne @next
    lda o_state,x
    ora o_ice,x           ; congelado no canta
    bne @next
    lda o_aux,x
    beq @next
    lda o_x,x             ; su centro, en pantalla
    clc
    adc #8
    sta tmp
    lda o_xh,x
    adc #0
    sta tmp+1
    lda tmp
    cmp cam_x
    lda tmp+1
    sbc cam_x+1
    bne @next
    inc singing
@next:
    dex
    bpl @each
    rts

; Los tres conductores del tramo 6, por orden de velas. Uno a destiempo apaga los tres.
GRATE_COL = 6*16+13
conductors:
    lda fail_t
    beq @check
    dec fail_t
    beq @reset
    rts
@check:
    lda lit_col
    beq @done
    ldx step
    cpx #3
    bcs @done
    cmp order,x
    bne @wrong
    lda #0
    sta lit_col
    inc step
    lda step
    cmp #3
    bne @done
    lda #<(GRATE_COL*16)
    sta cx
    lda #>(GRATE_COL*16)
    sta cx+1
    lda #160
    sta cy
    lda #0
    sta cy+1
    lda #SFX_GRATE
    jsr play_sfx
    lda #K_GRATE
    jmp clear_column
@wrong:
    lda #40               ; que se vea encendido antes de apagarse
    sta fail_t
@done:
    rts
@reset:
    lda #0
    sta step
    sta lit_col
    lda #SFX_WRONG
    jsr play_sfx
    ldx #2
@off:
    txa
    pha
    lda order,x
    asl a
    asl a
    asl a
    asl a
    sta cx
    lda order,x
    lsr a
    lsr a
    lsr a
    lsr a
    sta cx+1
    lda #160
    sta cy
    lda #0
    sta cy+1
    lda #BLOCK_conductor
    jsr block_set
    pla
    tax
    dex
    bpl @off
    rts
order: .byte 6*16+7, 6*16+3, 6*16+12      ; una, dos y tres velas

; sprites 3 con el color de la campana (30 cuadros antes, parpadea con el que viene) y, según la cámara, las
; paletas de fondo: el color 2 de bg0 es la voz de la urna que se ve; en el tramo 10, las cinco a la vez.
colors:
    ldy bell_elem
    lda bell_t+1
    beq @sprites
    lda bell_t
    cmp #<(BELL_TIME-BELL_WARN)
    bcc @sprites
    and #4
    bne @sprites
    jsr next_elem
    tay
@sprites:
    ldx #30
    lda elem_dark-1,y
    jsr set_color
    inx
    lda elem_light-1,y
    jsr set_color
    ldy #6
@room:
    lda cam_col
    cmp room_from,y
    bcs @found
    dey
    bpl @room
@found:
    ldx #2
    lda room_c2,y
    jsr set_color
    inx
    lda #$26
    cpy #5
    bne @c3
    lda #$2A
@c3:
    jsr set_color
    ldx #9
    lda #$06
    cpy #5
    bne @w1
    lda #$28
@w1:
    jsr set_color
    inx
    lda #$15
    cpy #5
    bne set_color
    lda #$12

; A = color, X = hueco de la paleta. Conserva X e Y.
set_color:
    cmp pal_target,x
    beq @done
    sta pal_target,x
    sta pal_buf,x
    lda #1
    sta pal_dirty
@done:
    rts

elem_dark:  .byte $16, $11, $1A, $18, $02
elem_light: .byte $27, $31, $2A, $28, $12
room_from:  .byte 0, 25, 43, 70, 106, 144, 176  ; columna de la cámara: FIRE, ICE, WIND, THUNDER, WATER, las cinco y el trono
room_c2:    .byte $16, $2C, $2A, $28, $12, $2C, $16

bank_draw:
    rts

HALBERD = EB_OWN
bullets:
    .byte 2, 0, 1, 1, 22, 6, BF_FLIP, MS_halberd0
