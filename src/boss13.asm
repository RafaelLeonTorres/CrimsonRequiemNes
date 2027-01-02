; The Weeping Bell: una campana con rostro que se balancea de su cadena. Cae, llora, tañe y, furiosa, sube la marea.
HIT_X     = 2
HIT_Y     = 4
HIT_W     = 28
HIT_H     = 54            ; hasta el badajo: a 24 px del suelo la alcanza un disparo de pie
TOUCH_X   = 4
TOUCH_Y   = 8
TOUCH_W   = 24
TOUCH_H   = 48            ; agachada (14 px) pasa por debajo
TOUCH_DMG = 6             ; con 4 el robot torpe ganaba 9 de 20
STAND     = BOSS_FLOOR - 48

B_REST    = 2             ; se balancea
B_CLAPPER = 3
B_TEARS   = 4
B_TOLL    = 5
B_TIDE    = 6             ; el suelo se moja; la marea sigue sola mientras ataca

HANG      = 104           ; boss_y colgando: el borde a 24 px del suelo
HIGH      = 80            ; recogida: no toca a quien está de pie
TOP       = 72            ; desde donde cae
MIN_X     = 8
MAX_X     = 200
FLOOR_T   = 48            ; cuadros en el suelo tras el badajo
VIBRATE   = 30
EYES      = 30
TOLL_WARN = 30
REST_CALM = 44
REST_FURY = 28            ; 24 como poco: es cuando se le pega
WAVE_V    = $0200
TEAR_V    = $0180
RING_V    = $0280
PULL      = $00C0         ; menos de lo que anda Aria ($0140)
TIDE_WET  = 48
TIDE_END  = TIDE_WET + 300

EB_TEAR   = EB_OWN
EB_RING   = EB_OWN + 1
EB_BWAVE  = EB_OWN + 2

.assert (MAX_CAM & $FF) == 0
.assert TIDE_END >= 256
.assert TIDE_END < 368

bdir      = level_vars+0       ; balanceo: 0 a la derecha
step      = level_vars+1
tide_on   = level_vars+2
tide_t    = level_vars+3       ; 2 bytes
tgt       = level_vars+5       ; x a la que va
link_x    = level_vars+6       ; la cadena: 8.8 cada uno
link_y    = level_vars+8
link_dx   = level_vars+10
link_dy   = level_vars+12
link_n    = level_vars+14
under     = level_vars+16      ; lo que había en las tres filas de agua: 15 columnas x 3

pattern:                       ; en calma y furiosa (la marea, una de cada tres)
    .byte B_CLAPPER, B_TEARS, B_TOLL, B_CLAPPER, B_TOLL, B_TEARS, B_CLAPPER, B_TEARS, B_TOLL
    .byte B_TIDE, B_CLAPPER, B_TEARS, B_TIDE, B_TOLL, B_CLAPPER, B_TIDE, B_TEARS, B_TOLL
colors:    .byte $0F, $00, $27, $0F, $0F, $11, $31

bank_start:
    lda #V_WATER
    sta boss_elem
    lda #$0F
    jsr boss_sky
    ldx #2                 ; sp2 el bronce, sp3 el agua
@pal:
    lda colors,x
    sta pal_target+25,x
    sta pal_buf+25,x
    lda colors+4,x
    sta pal_target+29,x
    sta pal_buf+29,x
    dex
    bpl @pal
    lda #<(MAX_CAM+112)
    sta boss_x
    lda #>(MAX_CAM+112)
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    ldx #0                 ; X = columna
@keep:
    jsr water_at
    stx tmp+6
    txa
    asl a
    adc tmp+6              ; x 3
    tax
    ldy #0
@rows:
    lda (lvl_ptr),y
    sta under,x
    inx
    iny
    cpy #3
    bne @rows
    ldx tmp+6
    inx
    cpx #15                ; la 15 es la pared
    bne @keep
    rts

; X = columna: lvl_ptr en su primera fila de agua (la 8). Conserva X.
water_at:
    txa
    pha
    asl a
    asl a
    asl a
    asl a
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #128
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    pla
    tax
    rts

bank_tick:
    lda boss_state
    beq @done
    jsr tide
    lda boss_state
    bpl @live
    cmp #B_RAGE
    beq @done
    jmp boss_gravity
@live:
    cmp #B_REST
    beq @rest
    cmp #B_CLAPPER
    beq @clapper
    cmp #B_TEARS
    beq @tears
    cmp #B_TOLL
    beq @toll
    cmp #B_TIDE
    beq @tidewarn
    lda boss_y             ; B_INTRO: baja con su cadena
    clc
    adc #2
    sta boss_y
    bcc @low
    inc boss_y+1
@low:
    lda boss_y+1
    bne @done
    lda boss_y
    cmp #HANG
    bcc @done
    lda #60
    jmp to_rest
@done:
    rts
@rest:
    jmp rest
@clapper:
    jmp clapper
@tears:
    jmp tears
@toll:
    jmp toll
@tidewarn:
    lda #HIGH
    jsr move_y
    lda #2
    jsr move_x
    dec boss_timer
    bne @done
    lda #24
; A = cuadros de balanceo antes del siguiente ataque
to_rest:
    sta boss_timer
    lda #B_REST
    sta boss_state
    rts

; A = y a la que va, a 2 px por cuadro. Z=1 si ya está.
move_y:
    sta tmp
    lda boss_y
    cmp tmp
    beq @done
    bcs @up
    adc #2
    cmp tmp
    bcc @store
    lda tmp
    bcs @store
@up:
    sbc #2
    cmp tmp
    bcs @store
    lda tmp
@store:
    sta boss_y
    cmp tmp
@done:
    rts

; A = velocidad: va hacia tgt. Z=1 si ha llegado.
move_x:
    sta tmp
    lda boss_x
    cmp tgt
    beq @done
    bcs @left
    adc tmp
    bcs @there
    cmp tgt
    bcc @store
@there:
    lda tgt
    jmp @store
@left:
    sbc tmp
    bcc @there
    cmp tgt
    bcc @there
@store:
    sta boss_x
    cmp tgt
@done:
    rts

; A = x deseada con signo en C (C=0, por debajo de cero) -> tgt dentro de la arena
clamp_tgt:
    bcs @low
    lda #MIN_X
@low:
    cmp #MIN_X
    bcs @high
    lda #MIN_X
@high:
    cmp #MAX_X+1
    bcc @set
    lda #MAX_X
@set:
    sta tgt
    rts

rest:
    lda pal_target         ; la furia deja el cielo rojo
    cmp #$0F
    beq @dark
    lda #$0F
    jsr boss_sky
@dark:
    lda #HANG
    jsr move_y
    lda frame
    and #1
    clc
    adc #1                 ; 1,5 px por cuadro
    sta tmp
    lda bdir
    bne @left
    lda boss_x
    clc
    adc tmp
    cmp #MAX_X
    bcc @store
    inc bdir
    lda #MAX_X
    bne @store
@left:
    lda boss_x
    sec
    sbc tmp
    cmp #MIN_X+1
    bcs @store
    lda #0
    sta bdir
    lda #MIN_X
@store:
    sta boss_x
    dec boss_timer
    beq next
    rts

; El siguiente de su tabla.
next:
    lda #0
    sta step
    sta boss_vy
    sta boss_vy+1
    sta boss_ysub
    ldy boss_attack
    lda boss_rage
    beq @calm
    tya
    clc
    adc #9
    tay
@calm:
    inc boss_attack
    lda boss_attack
    cmp #9
    bcc @keep
    lda #0
    sta boss_attack
@keep:
    lda #SFX_ALERT
    jsr play_sfx
    lda pattern,y
    sta boss_state
    cmp #B_TOLL
    beq @toll
    cmp #B_TEARS
    beq @tears
    cmp #B_TIDE
    beq @tide
    rts                    ; el badajo apunta en cada cuadro
@toll:
    lda #TOLL_WARN
    sta boss_timer
    lda px                 ; al lado contrario de Aria
    bmi @west
    lda #MAX_X
    sta tgt
    lda #1
    sta boss_dir
    rts
@west:
    lda #MIN_X
    sta tgt
    lda #0
    sta boss_dir
    rts
@tears:
    lda #EYES+78
    sta boss_timer
    lda px                 ; a 72 px de ella, hacia el centro
    bmi @east
    clc
    adc #72-11
    sec
    jmp clamp_tgt
@east:
    sec
    sbc #72+11
    jmp clamp_tgt
@tide:
    lda #TIDE_WET
    sta boss_timer
    lda #112
    sta tgt
    lda tide_on
    bne @on                ; ya hay marea: solo espera
    inc tide_on
    lda #0
    sta tide_t
    sta tide_t+1
@on:
    rts

; 0: sube y se pone sobre Aria; 1: vibra; 2: cae; 3: en el suelo; 4: vuelve a subir
clapper:
    lda step
    beq @aim
    cmp #1
    beq @shake
    cmp #2
    beq @fall
    cmp #3
    beq @floor
    lda #HANG
    jsr move_y
    bne @done
    lda #REST_FURY                ; y a media vida la marea no la deja descansar tanto
    ldx boss_rage
    bne @short
    lda #REST_CALM
@short:
    jmp to_rest
@aim:
    lda #TOP
    jsr move_y
    lda boss_y
    cmp #HIGH+1
    bcs @done              ; hasta que no está alta no pasa sobre ella
    lda px
    sec
    sbc #11                ; su centro sobre el de Aria
    jsr clamp_tgt
    lda #4
    jsr move_x
    bne @done
    lda boss_y
    cmp #TOP
    bne @done
    lda #VIBRATE
    sta boss_timer
    inc step
    lda #SFX_ALERT_FALL
    jmp play_sfx
@shake:
    dec boss_timer
    bne @done
    inc step
@done:
    rts
@fall:
    jsr boss_gravity
    bcc @done
    inc step
    lda #FLOOR_T
    sta boss_timer
    lda #16
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
    jmp waves
@floor:
    dec boss_timer
    bne @done
    inc step
    rts

; Una onda baja a cada lado
waves:
    lda #0
    sta tmp+2
    sta tmp+3
    sta tmp
    lda #162
    sta cy
    lda #0
    sta cy+1
    lda #>WAVE_V
    sta tmp+1
    lda boss_x
    clc
    adc #30
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #EB_BWAVE
    jsr ebullet_spawn
    lda #>(-WAVE_V)
    sta tmp+1
    lda boss_x
    sec
    sbc #6
    sta cx
    lda #EB_BWAVE
    jmp ebullet_spawn

tears:
    dec boss_timer
    beq @end
    lda boss_timer
    cmp #79
    bcc @drop
    lda #HIGH
    jsr move_y
    lda #6
    jmp move_x
@drop:
    cmp #78
    beq @tear
    cmp #54
    beq @tear
    cmp #30
    beq @tear
    rts
@end:
    lda #REST_FURY
    ldx boss_rage
    bne @short
    lda #REST_CALM
@short:
    jmp to_rest
@tear:
    jsr boss_face
    lda boss_x
    clc
    adc #12
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda boss_y
    clc
    adc #30
    sta cy
    lda #0
    sta cy+1
    sta tmp+2
    sta tmp+3
    lda #<TEAR_V
    sta tmp
    lda #>TEAR_V
    ldx boss_dir
    beq @right
    lda #<(-TEAR_V)
    sta tmp
    lda #>(-TEAR_V)
@right:
    sta tmp+1
    lda #EB_TEAR
    jsr ebullet_spawn
    lda #SFX_DROP
    jmp play_sfx

toll:
    lda step
    bne @after
    lda #8
    jsr move_x
    lda #HIGH
    ldx boss_timer
    cpx #14
    bcs @high
    lda #HANG              ; los últimos cuadros baja a tañer
@high:
    jsr move_y
    dec boss_timer
    bne @done
    inc step
    lda #50
    sta boss_timer
    lda #0
    sta tmp+2
    sta tmp+3
    sta cy+1
    lda #142
    sta cy
    lda #>MAX_CAM
    sta cx+1
    lda boss_x
    bmi @east
    clc
    adc #30
    sta cx
    lda #<RING_V
    sta tmp
    lda #>RING_V
    bne @ring
@east:
    sec
    sbc #6
    sta cx
    lda #<(-RING_V)
    sta tmp
    lda #>(-RING_V)
@ring:
    sta tmp+1
    lda #EB_RING
    jsr ebullet_spawn
    lda #SFX_BELL
    jmp play_sfx
@after:
    dec boss_timer
    bne @done
    lda #REST_FURY
    ldx boss_rage
    bne @short
    lda #REST_CALM
@short:
    jmp to_rest
@done:
    rts

; La marea, una columna por cuadro: el suelo se moja (0..15), sube (48..63) y, a los 300, se va.
tide:
    lda tide_on
    beq @done
    lda boss_state
    bpl @run
    lda tide_t+1           ; cambio de fase o vencida: se vacía ya
    bne @run
    lda #<TIDE_END
    sta tide_t
    lda #>TIDE_END
    sta tide_t+1
@run:
    lda tide_t+1
    bne @late
    lda tide_t
    cmp #16
    bcc @wet
    cmp #TIDE_WET
    bcs @fill
    jmp @count
@fill:
    cmp #TIDE_WET+16
    bcs @pull
    sec
    sbc #TIDE_WET
    tax
    cpx #15
    beq @pull
    jsr water_at
    lda #world13.BLOCK_bell_surf
    jsr block_put
    inc lvl_ptr
    lda #world13.BLOCK_bell_deep
    jsr block_put
    inc lvl_ptr
    lda #world13.BLOCK_bell_deep
    jsr block_put
    jmp @pull
@wet:
    tax
    cpx #15
    beq @count
    jsr water_at
    inc lvl_ptr
    inc lvl_ptr            ; la fila 10
    lda #world13.BLOCK_bell_surf
    jsr block_put
    jmp @count
@late:
    lda tide_t
    cmp #<TIDE_END
    bcc @pull
    sbc #<TIDE_END         ; C=1
    cmp #16
    bcs @off
    tax
    cpx #15
    beq @count
    jsr drain
    jmp @count
@off:
    lda #0
    sta tide_on
@done:
    rts
@pull:
    lda boss_state
    bmi @count
    lda px                 ; el remolino tira hacia el centro
    cmp #128-PW/2-1
    bcc @right
    cmp #128-PW/2+2
    bcc @count
    lda push
    sec
    sbc #<PULL
    sta push
    lda push+1
    sbc #>PULL
    sta push+1
    jmp @count
@right:
    lda push
    clc
    adc #<PULL
    sta push
    lda push+1
    adc #>PULL
    sta push+1
@count:
    inc tide_t
    bne @done
    inc tide_t+1
    rts

; X = columna: vuelve lo que había
drain:
    jsr water_at
    stx tmp+6
    txa
    asl a
    adc tmp+6
    tax
    lda #3
    sta tmp+7
@rows:
    lda under,x
    jsr block_put
    inc lvl_ptr
    inx
    dec tmp+7
    bne @rows
    rts

bank_draw:
    lda boss_state
    beq @done
    cmp #B_TEARS
    bne @body
    lda boss_timer
    cmp #79
    bcc @body
    lda #8                 ; los ojos se llenan, delante de la cara
    jsr @eye
    lda #16
    jsr @eye
@body:
    jsr at_boss
    lda boss_state
    cmp #B_CLAPPER
    bne @still
    lda step
    cmp #1
    bne @still
    lda frame              ; vibra
    and #2
    clc
    adc spr_x
    sta spr_x
    bcc @still
    inc spr_x+1
@still:
    ldy #MS_bell_idle
    lda boss_state
    cmp #B_TOLL
    bne @face
    ldy #MS_bell_tilt
    bne @paint
@face:
    cmp #B_TEARS
    bne @mood
    ldy #MS_bell_cry
    bne @paint
@mood:
    lda boss_rage
    beq @paint
    ldy #MS_bell_fury
@paint:
    jsr paint_boss
    lda boss_y             ; en el suelo el badajo queda dentro
    cmp #120
    bcs @hung
    lda #12                ; el badajo asoma por debajo
    ldx #46
    jsr offset
    ldy #MS_clapper
    jsr paint_boss
@hung:
    jmp chain
@done:
    rts
@eye:
    ldx #16
    jsr offset
    ldy #MS_eye
    jmp paint

; cx, cy = el jefe + (A, X)
offset:
    clc
    adc boss_x
    sta cx
    lda boss_x+1
    adc #0
    sta cx+1
    txa
    clc
    adc boss_y
    sta cy
    lda boss_y+1
    adc #0
    sta cy+1
    jmp screen_pos

at_boss:
    lda #0
    tax
    jsr offset
    lda boss_dir
    bne @left
    lda #$40
    sta spr_flip
@left:
    rts

; Y = metasprite, con el destello del golpe
paint_boss:
    lda boss_flash
    and #2
    beq @paint
    lda #2
    sta spr_pal
@paint:
    jmp paint

; Nueve eslabones, a ocho pasos, desde la bóveda (128, 16) hasta el asa de la campana
chain:
    lda boss_y+1
    bne @hidden
    lda boss_y
    cmp #24
    bcs @seen
@hidden:
    rts
@seen:
    sec
    sbc #16
    sta link_dy            ; paso en y = (y - 16) / 8 y en x = (centro - 128) / 8, los dos en 8.8
    lda #0
    sta link_dy+1
    lda boss_x
    sec
    sbc #128-16
    sta link_dx
    lda #0
    sbc #0
    sta link_dx+1
    ldx #5
@scale:
    asl link_dy
    rol link_dy+1
    asl link_dx
    rol link_dx+1
    dex
    bne @scale
    stx link_x
    stx link_y
    lda #124
    sta link_x+1
    lda #16
    sta link_y+1
    lda #9
    sta link_n
@link:
    lda link_x+1
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda link_y+1
    sec
    sbc #8
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    ldy #MS_chain
    jsr paint
    lda link_x
    clc
    adc link_dx
    sta link_x
    lda link_x+1
    adc link_dx+1
    sta link_x+1
    lda link_y
    clc
    adc link_dy
    sta link_y
    lda link_y+1
    adc link_dy+1
    sta link_y+1
    dec link_n
    bne @link
    rts

bullets:
    .byte 3, V_WATER, 1, 4, 6, 8, BF_FALL|BF_ROLL, MS_tear
    .byte 3, V_WATER, 1, 4, 5, 8, BF_FLIP, MS_ring
    .byte 3, 0, 0, 4, 8, 10, BF_GROUND|BF_STAY|BF_ANIM|BF_FLIP, MS_bwave0
