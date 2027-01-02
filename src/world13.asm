; Nivel 13, Lacrimosa: estatua que llora (N), banco vivo (O), medusa (Q), nubarrón (X) y pila (Z); y el agua que sube y baja.

ray_t    = level_vars+0           ; los rayos del nubarrón: cuadros que les quedan, contando el aviso; 0 = hueco libre
ray_x    = level_vars+4
ray_xh   = level_vars+8
ray_top  = level_vars+12
ray_end  = level_vars+16
ray_i    = level_vars+20
ray_y    = level_vars+21
w_high   = level_vars+24          ; por cada agua que se mueve: 1 = arriba
w_next   = level_vars+28          ; la columna que toca + 1; 0 = quieta
w_done   = level_vars+32          ; los dos conductores que ya han lanzado la suya
w_wait   = level_vars+34          ; cuadros en que la pila no vuelve a hacer caso
sky_t    = level_vars+35          ; 2 bytes: cuadros desde el último relámpago
wv_j     = level_vars+37
wv_col   = level_vars+38
wv_row   = level_vars+39

; ---------------------------------------------------------- N, estatua que llora: se le llenan los ojos y suelta tres lágrimas
; o_state: 0 quieta, 1 se le llenan los ojos, 2 llora. o_timer: cuadros que le quedan. o_aux: lágrimas que faltan
N_HP   = 3
N_DMG  = 2
N_ELEM = 0
N_DX   = 2
N_DY   = 2
N_W    = 12
N_H    = 30
STATUE_NEAR = 144
STATUE_REST = 57                  ; con el aviso y las tres lágrimas, dos segundos
STATUE_WARN = 30
STATUE_GAP  = 16
TEAR_VEL    = $0180

upd_N:
    lda o_timer,x
    beq @ready
    dec o_timer,x
    rts
@ready:
    jsr statue_sees       ; a su espalda no llora
    bcc @calm
    lda o_state,x
    beq @warn
    cmp #1
    bne @tear
    inc o_state,x
    lda #3
    sta o_aux,x
@tear:
    lda #8                ; a la altura de los ojos
    sta tmp
    lda #8
    tay
    jsr foe_muzzle
    lda #<TEAR_VEL
    sta tmp
    lda #>TEAR_VEL
    sta tmp+1
    lda #0
    sta tmp+2
    sta tmp+3
    lda #TEAR
    jsr foe_shoot
    lda #SFX_DROP
    jsr play_sfx
    ldx obj_i
    dec o_aux,x
    beq @calm
    lda #STATUE_GAP-1
    sta o_timer,x
    rts
@warn:
    inc o_state,x
    lda #STATUE_WARN-1
    sta o_timer,x
    lda #SFX_ALERT
    jmp play_sfx
@calm:
    lda o_state,x
    beq @done
    lda #0
    sta o_state,x
    lda #STATUE_REST
    sta o_timer,x
@done:
    rts

; C=1 si Aria está delante de ella y cerca. Conserva X.
statue_sees:
    jsr foe_near
    cmp #STATUE_NEAR+1
    bcs @no
    tya
    cmp o_dir,x
    bne @no
    sec
    rts
@no:
    clc
    rts

drw_N:
    lda o_state,x
    clc
    adc #MS_N0
    tay
    jmp paint
hit_N = foe_none

; ---------------------------------------------------------- O, banco vivo: se pisa; se balancea 30 cuadros, se da la vuelta y a los 60 vuelve
; o_state: 0 flota, 1 se balancea, 2 boca abajo
O_HP   = 0
O_DMG  = 0
O_ELEM = 0
O_DX   = 0
O_DY   = 0
O_W    = 32
O_H    = 16
PEW_WOBBLE = 30
PEW_UNDER  = 30

upd_O:
    lda o_state,x
    bne @busy
    lda #1
    sta o_solid,x
    txa
    clc
    adc #1
    cmp ride
    bne @done
    inc o_state,x
    lda #PEW_WOBBLE
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jmp play_sfx
@busy:
    dec o_timer,x
    bne @done
    lda o_state,x
    cmp #2
    beq @back
    inc o_state,x
    lda #PEW_UNDER
    sta o_timer,x
    lda #0
    sta o_solid,x
    lda #SFX_SPLASH
    jmp play_sfx
@back:
    lda #0
    sta o_state,x
    lda #1
    sta o_solid,x
@done:
    rts

drw_O:
    ldy #MS_O0
    lda o_state,x
    beq @paint
    cmp #2
    beq @under
    lda o_timer,x
    and #4                ; se balancea: un lado y otro
    beq @paint
    ldy #MS_O1
    bne @paint
@under:
    ldy #MS_O2
@paint:
    jmp paint
hit_O = foe_none

; ---------------------------------------------------------- Q, medusa: sube y baja despacio entre el fondo y la superficie
; o_state: 0 sube, 1 baja. o_aux: 0 si está recién puesta
Q_HP   = 2
Q_DMG  = 2
Q_ELEM = V_WATER
Q_DX   = 2
Q_DY   = 1
Q_W    = 12
Q_H    = 15

upd_Q:
    lda o_aux,x
    bne @tick
    inc o_aux,x
    lda o_x,x             ; dos seguidas van a destiempo
    and #16
    beq @tick
    inc o_state,x
@tick:
    lda frame
    lsr a
    bcs @done
    lda o_y,x
    and #15
    bne @go               ; solo mira cuando está alineada con los bloques
    ldy o_state,x
    lda float_dy,y
    sta tmp
    lda #8
    tay
    jsr foe_muzzle
    jsr kind_at
    jsr is_water
    ldx obj_i
    bcs @go
    lda o_state,x
    eor #1
    sta o_state,x
@go:
    lda o_state,x
    bne @down
    dec o_y,x
@done:
    rts
@down:
    inc o_y,x
    rts
float_dy: .byte <-1, 16

drw_Q:
    ldy #MS_Q0
    lda o_state,x
    bne @paint
    lda o_y,x             ; al subir se encoge a cada brazada
    and #8
    beq @paint
    iny
@paint:
    jmp paint
hit_Q = foe_none

; ---------------------------------------------------------- X, nubarrón: se pone encima de Aria, se oscurece y descarga un rayo
; o_state: 0 la sigue, 1 se oscurece y descarga. o_timer: cuadros que le quedan de descanso o de descarga
X_HP   = 3
X_DMG  = 2
X_ELEM = V_THUNDER
X_DX   = 3
X_DY   = 2
X_W    = 26
X_H    = 12
CLOUD_NEAR = 112
CLOUD_OVER = 64                   ; py - 64: su borde de abajo queda 48 px por encima de Aria
CLOUD_TOP  = 24
CLOUD_DARK = 42
CLOUD_REST = 90
CLOUD_TWIN = 12                   ; en el castillo repite: descansa apenas y vuelve a oscurecerse

upd_X:
    lda o_state,x
    beq @follow
    dec o_timer,x
    bne @done
    dec o_state,x
    lda o_aux,x
    eor #1
    sta o_aux,x
    beq @long
    lda #CLOUD_TWIN
    bne @rest
@long:
    lda #CLOUD_REST
@rest:
    sta o_timer,x
@done:
    rts
@follow:
    jsr foe_near
    cmp #CLOUD_NEAR
    bcs @done
    lda py+1
    bne @top
    lda py
    sec
    sbc #CLOUD_OVER
    bcc @top
    cmp #CLOUD_TOP
    bcs @height
@top:
    lda #CLOUD_TOP
@height:
    cmp o_y,x
    beq @side
    bcc @up
    inc o_y,x
    bne @side
@up:
    dec o_y,x
@side:
    lda px                ; tmp = lo que le falta para quedar centrada: px - 11 - o_x
    sec
    sbc #11
    sta tmp
    lda px+1
    sbc #0
    sta tmp+1
    lda tmp
    sec
    sbc o_x,x
    sta tmp
    lda tmp+1
    sbc o_xh,x
    bmi @left
    ora tmp
    beq @over
    inc o_x,x
    bne @over
    inc o_xh,x
    bne @over
@left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
@over:
    lda o_timer,x
    beq @ready
    dec o_timer,x
@wait:
    rts
@ready:
    lda tmp
    clc
    adc #3
    cmp #7                ; a 3 px o menos
    bcs @wait
    inc o_state,x
    lda #CLOUD_DARK
    sta o_timer,x
    lda #SFX_ALERT_FALL
    jsr play_sfx
    lda #16
    sta tmp
    tay
    jsr foe_muzzle
    lda o_y,x
    clc
    adc #12
    jsr ray_at
    ldx obj_i
    rts

drw_X:
    ldy #MS_X0
    lda o_state,x
    beq @paint
    lda o_timer,x
    cmp #RAY_TIME+1
    bcc @dark
    lda frame
    and #4
    beq @paint
@dark:
    iny
@paint:
    jmp paint
hit_X = foe_none

; ---------------------------------------------------------- Z, pila: un toque de WATER cambia el agua de su tramo
; Tiene un punto de vida que nunca baja: con 0 los disparos ni la verían
Z_HP   = 1
Z_DMG  = 0
Z_ELEM = 0
Z_DX   = 1
Z_DY   = 8
Z_W    = 14
Z_H    = 24
BASIN_WAIT = 40

upd_Z:
    rts

drw_Z:                    ; la cabeza es de piedra y oro (sp2); lo que mana, de agua (sp3): van en dos dibujos
    lda spr_y
    pha
    ldy #MS_Z0
    jsr paint
    pla
    clc
    adc #16
    sta spr_y
    ldy #MS_Z1
    lda frame
    and #8
    beq @paint
    iny
@paint:
    jmp paint

hit_Z:
    tya
    pha
    lda shot_k
    lsr a
    cmp #V_WATER
    bne @clink
    lda w_wait
    bne @spend
    lda o_xh,y            ; su tramo dice qué agua: la del 4 o la del 8
    ldy #1
    cmp #4
    beq @wave
    ldy #3
@wave:
    lda w_next,y
    bne @spend
    jsr wave_start
    lda #BASIN_WAIT       ; una gota que la atraviesa no la cambia dos veces
    sta w_wait
@spend:
    jsr shot_spend
    pla
    tay
    sec
    rts
@clink:
    jsr clink
    jmp @spend

; ---------------------------------------------------------- el agua: cambia una columna por cuadro, las filas 8 a 10
WAVES = 4
WATER_ROW = 8
;           conductor (1), pila (4), conductor con el agua electrificada (6), pila (8)
t_first:    .byte 17, 65, 97, 129
t_last:     .byte 24, 77, 107, 142
t_top:      .byte BLOCK_water_top, BLOCK_water_top, BLOCK_live_top, BLOCK_water_top
t_body:     .byte BLOCK_water, BLOCK_water, BLOCK_live, BLOCK_water
t_high:     .byte 0, 1, 1, 1
t_pew:      .byte 18, 255, 255, 132    ; primera columna de los bancos que suben a flote con el agua
t_pews:     .byte 7, 0, 0, 4             ; y cuántos son
t_jam:      .byte 255, 74, 106, 141    ; columna de los restos que se atascan con el agua arriba

; Y = agua: cambia de altura. Conserva X.
wave_start:
    lda w_high,y
    eor #1
    sta w_high,y
    lda t_first,y
    clc
    adc #1
    sta w_next,y
    lda #SFX_SPLASH
    jmp play_sfx

; Y = agua que se está moviendo: su siguiente columna.
wave_step:
    sty wv_j
    ldx w_next,y
    dex
    stx wv_col
    txa
    cmp t_jam,y
    bne @go
    lda w_high,y
    beq @go
    jsr aria_in           ; los restos esperan a que se quite
    bcs @done
@go:
    lda #0                ; tmp = esa columna tal como es el mapa: level_map + columna*13
    sta tmp+1
    lda wv_col
    asl a
    rol tmp+1
    clc
    adc wv_col
    bcc @three
    inc tmp+1
@three:
    asl a
    rol tmp+1
    asl a
    rol tmp+1
    clc
    adc wv_col
    bcc @thirteen
    inc tmp+1
@thirteen:
    clc
    adc #<level_map
    sta tmp
    lda tmp+1
    adc #>level_map
    sta tmp+1
    lda wv_col            ; lvl_ptr = level_ram + columna*16
    asl a
    asl a
    asl a
    asl a
    sta lvl_ptr
    lda wv_col
    lsr a
    lsr a
    lsr a
    lsr a
    ora #>level_ram
    sta lvl_ptr+1
    lda #WATER_ROW
    sta wv_row
@row:
    jsr wave_cell
    inc wv_row
    lda wv_row
    cmp #WATER_ROW+3
    bne @row
    ldy wv_j
    lda wv_col
    cmp t_last,y
    beq @end
    lda w_next,y
    clc
    adc #1
    sta w_next,y
    rts
@end:
    lda #0
    sta w_next,y
@done:
    rts

; El bloque de la fila wv_row de la columna wv_col. Lo sólido del mapa no se toca.
wave_cell:
    lda lvl_ptr
    and #$F0
    ora wv_row
    sta lvl_ptr
    ldy #0
    lda (lvl_ptr),y
    tax
    ldy wv_j
    lda w_high,y
    beq @low
    lda mt_coll,x         ; arriba: solo en lo que era aire o agua
    bne @keep
    lda wv_col
    cmp t_jam,y
    bne @pew
    lda #BLOCK_jam
    bne @put
@pew:
    lda wv_row
    cmp #WATER_ROW
    bne @body
    lda wv_col
    sec
    sbc t_pew,y
    cmp t_pews,y
    bcs @surface
    lda #BLOCK_pew
    bne @put
@surface:
    lda t_top,y
    bne @put
@body:
    lda t_body,y
    bne @put
@low:
    jsr afloat            ; abajo: se va lo que trajo el agua, y queda lo que diga el mapa
    bcc @keep
    ldy wv_row
    lda (tmp),y
    tax
    jsr afloat
    bcs @dry
    txa
    jmp @put
@dry:
    lda #0                ; el aire
@put:
    jmp block_put
@keep:
    rts

; C=1 si el bloque X es de los que trae el agua: agua, el banco a flote o los restos
afloat:
    cpx #BLOCK_pew
    beq @yes
    cpx #BLOCK_jam
    beq @yes
    lda mt_kind,x
    jmp is_water
@yes:
    sec
    rts

; C=1 si Aria pisa la columna wv_col
aria_in:
    lda wv_col
    asl a
    asl a
    asl a
    asl a
    sta tmp
    lda wv_col
    lsr a
    lsr a
    lsr a
    lsr a
    sta tmp+1
    lda px                ; px + PW - 1 - columna*16 entre 0 y 15 + PW - 1
    clc
    adc #PW-1
    sta tmp+2
    lda px+1
    adc #0
    sta tmp+3
    lda tmp+2
    sec
    sbc tmp
    sta tmp+2
    lda tmp+3
    sbc tmp+1
    bne @no
    lda tmp+2
    cmp #16+PW-1
    bcs @no
    sec
    rts
@no:
    clc
    rts

; ---------------------------------------------------------- lo del nivel entero
BOLT_EVERY = 420                  ; un relámpago cada siete segundos, que solo enciende las vidrieras
BOLT_TIME  = 8
BELL_CHUNK = 10

bank_start:
    ldx #WAVES-1
@each:
    lda t_high,x
    sta w_high,x
    dex
    bpl @each
    rts

level_tick:
    lda w_wait
    beq @waves
    dec w_wait
@waves:
    ldy #WAVES-1
@each:
    lda w_next,y
    beq @next
    tya
    pha
    jsr wave_step
    pla
    tay
@next:
    dey
    bpl @each

    ; los conductores: al verlos encendidos, lanzan su agua una sola vez
    lda w_done
    bne @second
    lda level_ram+25*16+10
    cmp #BLOCK_coil_on
    bne @second
    inc w_done
    ldy #0
    jsr wave_start
@second:
    lda w_done+1
    bne @sky
    lda level_ram+96*16+10
    cmp #BLOCK_coil_on
    bne @sky
    inc w_done+1
    ldy #2
    jsr wave_start
@sky:
    inc sky_t
    bne @high
    inc sky_t+1
@high:
    lda sky_t+1
    cmp #>BOLT_EVERY
    bne @fade
    lda sky_t
    cmp #<BOLT_EVERY
    bne @fade
    lda #0
    sta sky_t
    sta sky_t+1
    ldx pal_target+10
    jmp @glass
@fade:
    lda sky_t+1
    bne @bell
    lda sky_t
    cmp #BOLT_TIME
    bne @bell
    ldx pal_target+9
@glass:
    stx pal_buf+9
    lda #1
    sta pal_dirty
@bell:
    lda cam_x+1
    cmp #BELL_CHUNK
    bcc @done
    lda frame
    bne @done
    lda #SFX_BELL
    jmp play_sfx
@done:
    rts

bank_tick:
    jsr level_tick
    ldx #RAYS-1
@each:
    stx ray_i
    lda ray_t,x
    beq @next
    dec ray_t,x
    cmp #RAY_TIME+1
    bcc @hit
    bne @next
    lda #SFX_BOLT
    jsr play_sfx
@hit:
    lda ray_x,x
    sta b_x
    lda ray_xh,x
    sta b_x+1
    lda ray_top,x
    sta b_y
    lda #0
    sta b_y+1
    lda #16
    sta b_w
    lda ray_end,x
    sec
    sbc ray_top,x
    sta b_h
    jsr player_box
    jsr boxes_overlap
    bcc @next
    lda #RAY_DMG
    ldx #V_THUNDER
    jsr player_damage_by
@next:
    ldx ray_i
    dex
    bpl @each

    rts

; Mientras avisa, una chispa en el suelo donde va a dar; al caer, un zigzag de 8 px que barre los 16.
bank_draw:
    ldx #RAYS-1
@each:
    stx ray_i
    lda ray_t,x
    beq @next
    lda ray_end,x
    sec
    sbc #16
    sta ray_y
    lda ray_t,x
    cmp #RAY_TIME+1
    bcc @ray
    and #4
    beq @next
    lda #4
    ldy #MS_glint0
    jsr @paint
    jmp @next
@ray:
    lda ray_y            ; 0 a 3: por dónde va el zigzag a esa altura
    lsr a
    lsr a
    lsr a
    lsr a
    and #3
    tay
    lda ray_side,y
    ldy #MS_ray0
    jsr @paint
    ldx ray_i
    lda ray_y
    sec
    sbc #16
    bcc @next
    sta ray_y
    cmp ray_top,x
    bcs @ray
@next:
    ldx ray_i
    dex
    bpl @each
    rts
; A = px desde su borde, con el bit 6 si va reflejado; Y = dibujo
@paint:
    sty tmp
    ldx ray_i
    pha
    and #$40
    sta spr_flip
    pla
    and #$0F
    clc
    adc ray_x,x
    sta spr_x
    lda ray_xh,x
    adc #0
    sta spr_x+1
    lda spr_x
    sec
    sbc view_x
    sta spr_x
    lda spr_x+1
    sbc view_x+1
    sta spr_x+1
    lda ray_y
    sta spr_y
    lda #0
    sta spr_y+1
    lda #$FF
    sta spr_pal
    ldy tmp
    jmp paint
ray_side: .byte $40, $48, 8, 0   ; de abajo arriba

RAYS     = 4
RAY_WARN = 30                    ; cuadros que chispea el suelo antes de caer
RAY_TIME = 12                    ; los que dura
RAY_DMG  = 3

; Un rayo de 16 px centrado en cx: avisa RAY_WARN cuadros y cae hasta el primer suelo que haya por debajo de cy, desde la altura A
; o desde el techo que haya entre ella y cy.
; C=1 si había hueco. Cambia X, Y, tmp+6 y tmp+7.
ray_at:
    sta tmp+6
    ldy #RAYS-1
@find:
    lda ray_t,y
    beq @free
    dey
    bpl @find
    clc
    rts
@free:
    sty ray_i
    lda #RAY_WARN+RAY_TIME+1
    sta ray_t,y
    lda cx
    sec
    sbc #8
    sta ray_x,y
    lda cx+1
    sbc #0
    sta ray_xh,y
    lda cx                ; la columna se lee aquí mismo: coll_at en cada fila cuesta el triple
    and #$F0
    sta lvl_ptr
    lda cx+1
    ora #>level_ram
    sta lvl_ptr+1
    lda cy
    lsr a
    lsr a
    lsr a
    lsr a
    cmp #13
    bcc @row
    lda #13               ; por debajo del nivel
@row:
    sta tmp+7
    tay
@up:
    dey
    bmi @sky
    tya
    jsr ray_px
    cmp tmp+6
    bcc @sky
    lda (lvl_ptr),y
    tax
    lda mt_coll,x
    beq @up
    iny
    tya
    jsr ray_px
    sta tmp+6
@sky:
    ldy ray_i
    lda tmp+6
    sta ray_top,y
    ldy tmp+7
@down:
    cpy #13
    bcs @floor
    lda (lvl_ptr),y
    tax
    lda mt_coll,x
    bne @floor
    iny
    bne @down
@floor:
    tya
    ldy ray_i
    jsr ray_px
    sta ray_end,y
    sec
    rts
ray_px:                   ; A = fila -> su altura
    asl a
    asl a
    asl a
    asl a
    rts


TEAR = EB_OWN
; daño, elemento, dx, dy, ancho, alto, marcas, dibujo
bullets:
    .byte 2, 0, 1, 6, 6, 10, BF_FALL|BF_ROLL, MS_tear0
