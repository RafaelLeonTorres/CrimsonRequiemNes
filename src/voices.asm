; Las seis voces: toques, especiales, daño por elementos y dibujo. Va en el banco de pantallas, que en la partida está
; siempre en $8000. Un disparo se reconoce por k = voz*2, más 1 si es el especial.

; por k:          CRIMSON    FIRE       ICE        WIND       THUNDER    WATER
shot_vlo:  .byte $00, $00,  $00, $00,  $80, $00,  $00, $00,  $00, $00,  $00, $00    ; velocidad (8.8)
shot_vhi:  .byte   4,   4,    4,   0,    2,   3,    4,   0,    6,   0,    2,   3
shot_life: .byte   0,   0,   16,   0,    0,  32,   20,   0,    0,   0,    0,   0    ; cuadros que dura; 0 = hasta salir
shot_dmg:  .byte   1,   4,    1,   4,    1,   4,    1,   2,    1,   4,    1,   4
shot_w:    .byte   8,  14,   14,  20,   14,  16,   14,  44,   14,   0,   10,  28    ; caja
shot_h:    .byte  10,  14,   10,  24,   10,  28,   14,  44,   10,   0,   10,  14
shot_rise: .byte  10,   5,    7,   0,    8,   0,    4,   0,    8,   0,    7,  13    ; y de la caja, desde py
shot_low:  .byte   8,   8,    8,   0,    8,   0,    8,   0,    8,   0,    6,   0    ; cuánto baja si Aria está agachada
shot_mid:  .byte   3,   3,    5,   0,    5,  14,    7,   0,    5,   0,    5,   7    ; y del punto que choca con los bloques
shot_back: .byte   8,  16,   16,   0,   16,  16,   16,   0,   16,   0,   12,  32    ; hacia la izquierda, dónde nace
shot_dy:   .byte   5,   2,    3,   0,    3,   2,    1,   0,    3,   0,    2,   2    ; el dibujo empieza así de más arriba
shot_goes: .byte   0,   2,    1,   1,    0,   1,    1,   1,    0,   1,    0,   1    ; 1 atraviesa enemigos; 2 solo si los destruye

beats:     .byte 0, V_ICE, V_WIND, V_THUNDER, V_WATER, V_FIRE                       ; a quién vence cada voz
hit_bit:   .byte 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4                               ; objetos 0 a 9 y el jefe
BOSS_HIT = 10
BODY     = 4                      ; el disparo que hace de Aria cuando ella es el golpe

tap_sfx:   .byte SFX_SHOOT, SFX_FLAME, SFX_SHARD, SFX_BLADE, SFX_ZAP, SFX_DROP

; Un toque: tres a la vez como mucho; de la cuchilla, dos.
fire_shot:
    lda py+1
    bne @done
    ldy #3
    lda voice
    cmp #V_WIND
    bne @slots
    dey
@slots:
    sty tmp
    ldx #0
@find:
    lda s_type,x
    beq @free
    inx
    cpx tmp
    bne @find
@done:
    rts
@free:
    lda #SHOT_NORMAL
    ldy surge_timer
    bne @surge
    ldy surge_timer+1
    beq @type
@surge:
    lda #SHOT_SURGE
@type:
    sta s_type,x
    lda voice
    asl a
    tay
    jsr shot_place
    cpy #V_WATER*2
    bne @sound
    lda #<(-$0080)        ; la gota sale un poco hacia arriba
    sta s_vyl,x
    lda #>(-$0080)
    sta s_vyh,x
@sound:
    lda #14
    sta shoot_timer
    ldy voice
    lda tap_sfx,y
    jmp play_sfx

; X = hueco, Y = k: lo coloca delante de Aria. Conserva los dos.
shot_place:
    lda #0
    sta s_xsub,x
    sta s_ysub,x
    sta s_vyl,x
    sta s_vyh,x
    sta s_hit,x
    sta s_hith,x
    lda shot_life,y
    sta s_time,x
    lda facing
    sta s_dir,x
    bne @left
    lda px
    clc
    adc #PW
    sta s_x,x
    lda px+1
    adc #0
    sta s_xh,x
    jmp @y
@left:
    lda px
    sec
    sbc shot_back,y
    sta s_x,x
    lda px+1
    sbc #0
    sta s_xh,x
@y:
    lda py
    clc
    adc shot_rise,y
    sta s_y,x
    lda duck
    beq @done
    lda s_y,x
    clc
    adc shot_low,y
    sta s_y,x
@done:
    rts

; Suelta el especial de la voz. C=1 si aún no puede salir: la carga se guarda.
fire_special:
    lda py+1
    bne @wait
    ldx voice
    beq @crimson
    lda energy
    cmp #SPECIAL_COST
    bcs @enough
@nothing:
    lda #SFX_CLINK        ; sin barra no sale nada
    jsr play_sfx
    clc
    rts
@crimson:
    ldy #SFX_BLAST
    lda s_type+3          ; el anterior sigue en pantalla
    beq @throw
    bne @wait
@enough:
    dex
    beq @fire
    dex
    beq @ice
    dex
    beq @wind
    dex
    beq @thunder
    ldy #SFX_SURF
    bne @thrown
@ice:
    ldy #SFX_FROST
@thrown:
    lda s_type+3
    bne @wait
    jsr spend_energy
@throw:
    lda #SHOT_CHARGE
    sta s_type+3
    tya
    pha
    lda voice
    asl a
    ora #1
    tay
    ldx #3
    jsr shot_place
    pla
    jmp @sound
@wait:
    sec
    rts
@fire:
    lda grounded          ; solo en el suelo: si no, cruzaría los vacíos que piden WIND
    beq @wait
    lda duck
    beq @run
    jsr ceiling
    bcs @wait
    lda #0
    sta duck
@run:
    lda #DASH_TIME+1
    sta dash
    jsr dash_speed
    jsr spend_energy
    lda #0
    sta s_hit+BODY
    sta s_hith+BODY
    lda #SFX_DASH
    jsr play_sfx
    clc
    rts
@wind:
    lda whirl
    bne @keep
    lda #WHIRL_TIME
    sta whirl
    jsr spend_energy
    lda #SFX_WHIRL
    jmp @sound
@thunder:
    jsr bolts
    bcs @hit
    jmp @nothing          ; no hay a quién darle
@hit:
    jsr spend_energy
    lda #SFX_BOLT
@sound:
    jsr play_sfx
    lda #18
    sta shoot_timer
    clc
    rts
@keep:
    sec
    rts

; Conserva X e Y.
spend_energy:
    lda energy
    sec
    sbc #SPECIAL_COST
    sta energy
voice_dirty:
    lda hud_dirty
    ora #HUD_D_VOICE
    sta hud_dirty
    rts

; Conserva X e Y.
energy_fill:
    lda #ENERGY_FULL
    sta energy
    bne voice_dirty

; Un cuadro de embestida. Se acaba sola, saltando, contra una pared o al quedarse sin suelo.
player_dash:
    dec dash
    beq @end
    lda grounded
    beq @end
    lda pvx
    ora pvx+1
    beq @end
    lda pressed
    and #BTN_A
    beq dash_speed
@end:
    lda #0
    sta dash
    lda invuln            ; un respiro, por si acaba encima de alguien
    cmp #12
    bcs @run
    lda #12
    sta invuln
@run:
    lda #RUN_DELAY        ; sigue a la velocidad de carrera
    sta run_timer
    lda pvx
    ora pvx+1
    beq @done
    lda #<RUN_MAX
    ldx #>RUN_MAX
    ldy facing
    beq @set
    lda #<(-RUN_MAX)
    ldx #>(-RUN_MAX)
@set:
    sta pvx
    stx pvx+1
@done:
    rts
dash_speed:
    lda #<DASH_VEL
    ldx #>DASH_VEL
    ldy facing
    beq @go
    lda #<(-DASH_VEL)
    ldx #>(-DASH_VEL)
@go:
    sta pvx
    stx pvx+1
    rts

; ---------------------------------------------------------------- movimiento
; Actualiza los disparos y, después, lo que Aria golpea con el cuerpo.
shots_update:
    ldx #3
@loop:
    stx shot_i
    lda s_type,x
    beq @next
    jsr shot_kind
    jsr move_shot
    ldx shot_i
    lda s_type,x
    beq @next
    jsr shot_box
    jsr shot_hits
@next:
    ldx shot_i
    dex
    bpl @loop
    lda bolt_timer
    beq @body
    dec bolt_timer
@body:
    jmp body_step

; X = disparo (se conserva) -> shot_k, también en Y
shot_kind:
    lda voice
    asl a
    ldy s_type,x
    cpy #SHOT_CHARGE
    bne @tap
    ora #1
@tap:
    sta shot_k
    tay
    rts

move_shot:
    cpy #V_WIND*2
    beq @blade
    cpy #V_WATER*2
    beq @drop
    cpy #V_WATER*2+1
    bne @go
    jsr surf_step
    jmp @moved
@blade:
    jsr blade_step
    jmp @moved
@drop:
    jsr drop_step
@moved:
    ldx shot_i
    lda s_type,x
    beq @done
    ldy shot_k
@go:
    lda s_dir,x
    bne @left
    lda s_xsub,x
    clc
    adc shot_vlo,y
    sta s_xsub,x
    lda s_x,x
    adc shot_vhi,y
    sta s_x,x
    bcc @check
    inc s_xh,x
    jmp @check
@left:
    lda s_xsub,x
    sec
    sbc shot_vlo,y
    sta s_xsub,x
    lda s_x,x
    sbc shot_vhi,y
    sta s_x,x
    bcs @check
    dec s_xh,x
@check:
    lda s_time,x
    beq @forever
    dec s_time,x
    beq @kill
@forever:
    lda s_x,x             ; se apaga fuera de [-16, 255] respecto a la cámara
    sec
    sbc cam_x
    sta tmp
    lda s_xh,x
    sbc cam_x+1
    beq @inside
    cmp #$FF
    bne @kill
    lda tmp
    cmp #$F0
    bcs @inside
@kill:
    lda #0
    sta s_type,x
@done:
    rts
@inside:
    lda shot_w,y
    lsr a
    clc
    adc s_x,x
    sta cx
    lda s_xh,x
    adc #0
    sta cx+1
    lda s_y,x
    clc
    adc shot_mid,y
    sta cy
    lda #0
    sta cy+1
    tax                   ; si cae fuera del mapa, coll_at no toca X: el bloque 0 no hace nada
    jsr coll_at
    ldy mt_kind,x
    cmp #COL_SOLID
    beq @wall
    cpy #K_FLAME          ; WATER apaga las llamas
    bne @done
    lda voice
    cmp #V_WATER
    bne @done
    jsr douse
    ldx shot_i
    lda s_type,x
    cmp #SHOT_CHARGE
    beq @done
    jmp shot_spend
@wall:
    cpy #K_GRATE          ; por las rejas pasan los disparos
    beq @done
    jsr shot_block
    ldx shot_i
    lda shot_k
    cmp #V_WIND*2
    bne @spend
    lda s_vyh,x           ; la cuchilla da la vuelta en las paredes, y al volver no la paran
    beq blade_turn
    rts
@spend:
    jmp shot_spend

; La cuchilla va 80 px y vuelve hacia Aria; al girar puede dar otra vez a los mismos. s_vyh = 1 a la vuelta.
blade_turn:
    lda #1
    sta s_vyh,x
    lda #0
    sta s_hit,x
    sta s_hith,x
    lda #90
    sta s_time,x
    rts

blade_step:
    lda s_vyh,x
    bne @back
    lda s_time,x
    cmp #1
    beq blade_turn
    rts
@back:
    lda px                ; hacia ella, y a su altura
    sec
    sbc s_x,x
    sta tmp
    lda px+1
    sbc s_xh,x
    ldy #0
    bcs @right
    iny
    eor #$FF              ; distancia, para saber si ya la tiene
    sta tmp+1
    lda tmp
    eor #$FF
    sta tmp
    lda tmp+1
@right:
    ora #0
    bne @far
    lda tmp
    cmp #8
    bcc @caught
@far:
    tya
    sta s_dir,x
    lda py+1
    bne @done
    lda py
    clc
    adc #6
    cmp s_y,x
    beq @done
    bcc @up
    inc s_y,x
    inc s_y,x
    rts
@up:
    dec s_y,x
    dec s_y,x
@done:
    rts
@caught:
    lda #0
    sta s_type,x
    rts

; La gota cae en arco y luego rueda. s_time empieza a contar cuando toca el suelo.
drop_step:
    lda s_vyl,x
    clc
    adc #$28
    sta s_vyl,x
    lda s_vyh,x
    adc #0
    sta s_vyh,x
    bmi @move
    cmp #4
    bcc @move
    lda #4
    sta s_vyh,x
    lda #0
    sta s_vyl,x
@move:
    lda s_ysub,x
    clc
    adc s_vyl,x
    sta s_ysub,x
    lda s_y,x
    adc s_vyh,x
    sta s_y,x
    cmp #224              ; también cubre la salida por arriba
    bcs @gone
    lda #5
    jsr shot_below
    ldx shot_i
    cpy #K_LAVA
    beq @lava
    cmp #COL_SOLID
    beq @floor
    cmp #COL_PLATFORM
    bne @done
@floor:
    lda s_vyh,x
    bmi @done             ; subiendo no se posa
    lda cy
    and #$F0
    sec
    sbc #10
    sta s_y,x
    lda #0
    sta s_vyl,x
    sta s_vyh,x
    sta s_ysub,x
    lda s_time,x
    bne @done
    lda #96
    sta s_time,x
@done:
    rts
@lava:
    jsr cool              ; un bloque de lava pasa a ser roca
    ldx shot_i
    jmp shot_spend
@gone:
    lda #0
    sta s_type,x
    rts

; A = distancia al borde izquierdo: mira el punto justo debajo de la caja -> A = clase, Y = efecto. Cambia X.
shot_below:
    clc
    adc s_x,x
    sta cx
    lda s_xh,x
    adc #0
    sta cx+1
    ldy shot_k
    lda s_y,x
    clc
    adc shot_h,y
    sta cy
    lda #0
    sta cy+1
    tax
    jsr coll_at
    ldy mt_kind,x
    rts

; La ola va pegada al suelo; donde se acaba, cae.
surf_step:
    lda #14
    jsr shot_below
    ldx shot_i
    cmp #COL_SOLID
    beq @floor
    cmp #COL_PLATFORM
    beq @floor
    lda s_y,x
    clc
    adc #4
    sta s_y,x
    cmp #208
    bcc @done
    lda #0
    sta s_type,x
    rts
@floor:
    lda cy
    and #$F0
    sec
    sbc #14
    sta s_y,x
@done:
    rts

; X = disparo (se conserva): se gasta con su chispa.
shot_spend:
    lda #0
    sta s_type,x
shot_poof:
    lda s_x,x
    sta cx
    lda s_xh,x
    sta cx+1
    lda s_y,x
    sec
    sbc #5
    sta cy
    lda #0
    sta cy+1
    stx tmp+6
    lda #FX_POOF
    jsr fx_spawn
    ldx tmp+6
    rts

; ------------------------------------------------------------------- golpes
; X = disparo, shot_k puesto -> a_ = su caja
shot_box:
    ldy shot_k
    lda s_x,x
    sta a_x
    lda s_xh,x
    sta a_x+1
    lda s_y,x
    sta a_y
    lda #0
    sta a_y+1
    lda shot_w,y
    sta a_w
    lda shot_h,y
    sta a_h
    rts

; C=1 si un disparo de Aria toca la caja b_; si no es de los que atraviesan, se gasta. Conserva X.
shot_pops:
    stx hit_i
    ldx #3
@shot:
    lda s_type,x
    beq @next
    jsr shot_kind
    jsr shot_box
    jsr boxes_overlap
    bcc @next
    ldy shot_k
    lda shot_goes,y
    cmp #1
    beq @hit
    jsr shot_spend
@hit:
    ldx hit_i
    sec
    rts
@next:
    dex
    bpl @shot
    ldx hit_i
    clc
    rts

; a_ = lo que cubre el torbellino. Conserva X e Y.
whirl_box:
    lda px
    sec
    sbc #17
    sta a_x
    lda px+1
    sbc #0
    sta a_x+1
    lda py
    sec
    sbc #8
    sta a_y
    lda py+1
    sbc #0
    sta a_y+1
    lda #44
    sta a_w
    sta a_h
    rts

; a_ = lo que cubre la ola de WATER. Conserva X.
wave_box:
    lda s_x+3
    sta a_x
    lda s_xh+3
    sta a_x+1
    lda s_y+3
    sta a_y
    lda #0
    sta a_y+1
    lda #28
    sta a_w
    lda #14
    sta a_h
    rts

; El disparo shot_i, con su caja en a_, contra los enemigos y el jefe. A cada uno le da una vez.
shot_hits:
    ldy #0
@enemy:
    lda o_type,y
    beq @skip
    cmp #OBJ_CRYSTAL
    bcs @skip
    tax
    lda o_x,y             ; si está lejos no hace falta mirar más: ninguna caja pasa de 48 px
    sec
    sbc a_x
    clc
    adc #48
    cmp #96
    bcs @skip
    lda foe_hp-1,x        ; sin vida no se rompe: plataformas, prensas...
    beq @skip
    jsr was_hit
    bne @skip
    jsr object_box
    jsr boxes_overlap
    bcc @skip
    jsr mark_hit
    jsr strike
    bcc @done
@skip:
    iny
    cpy #MAX_OBJ
    bne @enemy
    jsr was_hit           ; Y = BOSS_HIT
    bne @done
    jsr boss_box          ; C=1 si el jefe está en combate; deja su caja en b_
    bcc @done
    jsr boxes_overlap
    bcc @done
    jmp strike_boss
@done:
    rts

; Z=0 si shot_i ya ha dado a Y. Cambia X.
was_hit:
    ldx shot_i
    lda s_hit,x
    cpy #8
    bcc @low
    lda s_hith,x
@low:
    and hit_bit,y
    rts

mark_hit:
    ldx shot_i
    lda hit_bit,y
    cpy #8
    bcs @high
    ora s_hit,x
    sta s_hit,x
    rts
@high:
    ora s_hith,x
    sta s_hith,x
    rts

; El disparo shot_i da al enemigo Y (se conserva). C=1 si el disparo sigue su camino.
strike:
    sty hit_i
    ldx shot_i
    jsr bk_hit            ; C=1: el enemigo ya lo ha resuelto (un escudo)
    ldy hit_i
    bcs @alive
    jsr foe_power
    cmp #0
    beq @bounce
    ldx shot_k
    cpx #V_ICE*2+1
    beq @freeze
    jsr obj_damage
    jsr hit_stop
    ldy hit_i
    ldx shot_k
    lda shot_goes,x
    beq @spend
    cmp #1
    beq @alive
    ldx shot_i            ; el cargado de CRIMSON solo atraviesa a los que destruye
    lda o_type,y
    beq @alive
    cmp #OBJ_CRYSTAL
    bcs @alive
@spend:
    ldx shot_i
    jsr shot_spend
@alive:
    ldy hit_i
    ldx shot_i
    lda s_type,x
    cmp #1                ; C=1 si no se ha gastado
    rts
@bounce:
    jsr clink
    ldx shot_k
    lda shot_goes,x
    beq @spend
    bne @alive
@freeze:
    sta tmp+4             ; la escarcha nunca remata: le deja 1 de vida y lo congela
    lda o_hp,y
    sec
    sbc tmp+4
    beq @one
    bcs @left
@one:
    lda #1
@left:
    sta o_hp,y
    lda #ICE_TIME
    sta o_ice,y
    lda o_solid,y         ; y se vuelve un escalón
    bne @step
    lda #2
    sta o_solid,y
@step:
    lda #8
    sta o_flash,y
    jsr hit_stop
    lda #SFX_FREEZE
    jsr play_sfx
    jmp @alive

clink:
    lda #SFX_CLINK
    jmp play_sfx

; Y = enemigo (se conserva) -> A = lo que le quita el golpe actual, con el Surge y los elementos. Cambia X.
foe_power:
    lda o_elem,y
; A = elemento de quien lo recibe
power:
    sta tmp+4
    lda #0
    sta weak_hit
    ldx shot_k
    lda shot_dmg,x
    sta tmp+5
    ldx shot_i
    lda s_type,x
    cmp #SHOT_SURGE
    bne @tap
    asl tmp+5
@tap:
    lda tmp+4
    beq @plain
    ldx voice
    beq @plain            ; CRIMSON no tiene elemento
    cmp voice
    beq @none
    cmp beats,x
    bne @plain
    asl tmp+5
    inc weak_hit
@plain:
    lda tmp+5
    ldx white
    beq @once
    asl a
@once:
    rts
@none:
    lda #0
    rts

strike_boss:
    ldy #BOSS_HIT
    jsr mark_hit
    lda boss_weak
    beq @power
    ldx voice
    lda beats,x
    cmp boss_elem
    beq @power
    inc boss_weak         ; el banco lo ve y avisa
    bne @bounce
@power:
    lda boss_elem
    jsr power
    cmp #0
    bne @hurt
@bounce:
    jsr clink
    jmp @after
@hurt:
    jsr boss_damage
@after:
    ldx shot_k
    lda shot_goes,x
    cmp #1
    beq @through
    ldx shot_i
    jmp shot_spend
@through:
    rts

; Cuando Aria es el golpe: la embestida de FIRE y el torbellino de WIND.
body_step:
    lda dash
    bne @dash
    lda whirl
    bne @whirl
@done:
    rts
@dash:
    ldx #V_FIRE*2+1
    lda #5
    ldy #2
    bne @strike
@whirl:
    and #31               ; repite el golpe a quien siga dentro cada 32 cuadros
    bne @box
    sta s_hit+BODY
    sta s_hith+BODY
@box:
    ldx #V_WIND*2+1
    lda #17
    ldy #256-8
@strike:
    stx shot_k            ; A = lo que la caja sobresale de Aria por la izquierda, Y = y de la caja desde py
    sta tmp
    sty tmp+1
    lda py+1
    bne @done
    lda px
    sec
    sbc tmp
    sta s_x+BODY
    lda px+1
    sbc #0
    sta s_xh+BODY
    lda py
    clc
    adc tmp+1
    sta s_y+BODY
    lda facing
    sta s_dir+BODY
    lda #SHOT_CHARGE
    sta s_type+BODY
    ldx #BODY
    stx shot_i
    jsr shot_box
    jsr shot_hits
    lda #0
    sta s_type+BODY
    lda dash
    beq @done
    lda #14               ; la embestida también derrite
    jsr ahead_kind
    cmp #K_MELT
    bne @done
    jmp melt

; A = altura desde py: el efecto del bloque que Aria tiene delante, a 8 px. Deja (cx, cy) en él.
ahead_kind:
    clc
    adc py
    sta cy
    lda py+1
    adc #0
    sta cy+1
    lda #PW+8
    ldx facing
    beq @right
    lda px
    sec
    sbc #8
    sta cx
    lda px+1
    sbc #0
    sta cx+1
    jmp kind_at
@right:
    jsr probe_x
    jmp kind_at

; THUNDER: un rayo a cada uno de los 3 enemigos más cercanos que se vean, el jefe incluido. C=1 si hay alguno.
bolts:
    lda #0
    sta s_hit+BODY
    sta s_hith+BODY
    sta tmp+6             ; cuántos van
    lda facing
    sta s_dir+BODY
    lda #SHOT_CHARGE
    sta s_type+BODY
    lda #V_THUNDER*2+1
    sta shot_k
    lda #BODY
    sta shot_i
@next:
    lda #$FF
    sta tmp+2             ; el más cercano hasta ahora: quién y a qué distancia
    sta tmp+3
    ldy #MAX_OBJ-1
@each:
    lda o_type,y
    beq @skip
    cmp #OBJ_CRYSTAL
    bcs @skip
    tax
    lda foe_hp-1,x
    beq @skip
    jsr was_hit
    bne @skip
    lda o_x,y
    sta b_x
    lda o_xh,y
    sta b_x+1
    jsr bolt_near
@skip:
    dey
    bpl @each
    ldy #BOSS_HIT
    jsr was_hit
    bne @chosen
    jsr boss_box
    bcc @chosen
    ldy #BOSS_HIT
    jsr bolt_near
@chosen:
    ldy tmp+2
    bmi @over
    cpy #BOSS_HIT
    beq @boss
    jsr object_box
    jsr bolt_mark
    jsr mark_hit
    lda tmp+6
    pha
    jsr strike
    pla
    sta tmp+6
    jmp @count
@boss:
    jsr boss_box
    jsr bolt_mark
    lda tmp+6
    pha
    jsr strike_boss
    pla
    sta tmp+6
@count:
    lda #SHOT_CHARGE      ; un escudo puede haberlo gastado
    sta s_type+BODY
    inc tmp+6
    lda tmp+6
    cmp #3
    bne @next
@over:
    lda #0
    sta s_type+BODY
    lda tmp+6
    cmp #1                ; C=1 si ha caído alguno
    rts

; b_x = dónde está el candidato Y: se queda con él si se ve y es el más cercano. Conserva Y.
bolt_near:
    lda b_x
    sec
    sbc cam_x
    lda b_x+1
    sbc cam_x+1
    bne @no
    lda b_x
    sec
    sbc px
    sta tmp
    lda b_x+1
    sbc px+1
    bcs @right
    lda tmp
    eor #$FF
    sta tmp
@right:
    lda tmp
    cmp tmp+3
    bcs @no
    sta tmp+3
    sty tmp+2
@no:
    rts

; Apunta dónde cae el rayo número tmp+6: sobre el centro de b_. Conserva Y.
bolt_mark:
    ldx tmp+6
    lda b_w
    lsr a
    clc
    adc b_x
    sta bolt_x,x
    lda b_x+1
    adc #0
    sta bolt_xh,x
    lda bolt_x,x
    sec
    sbc #4
    sta bolt_x,x
    bcs @y
    dec bolt_xh,x
@y:
    lda b_y
    sta bolt_y,x
    lda #0                ; los que no se usen quedan sin dibujar
@clear:
    inx
    cpx #3
    bcs @done
    sta bolt_y,x
    bcc @clear
@done:
    lda #14
    sta bolt_timer
    rts

; ------------------------------------------------------------------- dibujo
; Cuatro cuadros por k, uno cada 4
shot_frames:
    .word ms_shot, ms_shot, ms_shot, ms_shot
    .word ms_charged0, ms_charged1, ms_charged0, ms_charged1
    .word ms_flame0, ms_flame1, ms_flame0, ms_flame1
    .word ms_dash0, ms_dash1, ms_dash0, ms_dash1
    .word ms_shard0, ms_shard1, ms_shard0, ms_shard1
    .word ms_frost0, ms_frost1, ms_frost0, ms_frost1
    .word ms_blade0, ms_whirl1, ms_whirl0, ms_blade1
    .word ms_blade0, ms_whirl1, ms_whirl0, ms_blade1
    .word ms_zap0, ms_zap1, ms_zap0, ms_zap1
    .word ms_bolt0, ms_bolt1, ms_bolt0, ms_bolt1
    .word ms_drop0, ms_drop0, ms_drop1, ms_drop1
    .word ms_surf0, ms_surf1, ms_surf0, ms_surf1

; Y = k*4 + cuadro: lo dibuja en spr_x, spr_y
draw_frame:
    tya
    asl a
    tay
    lda shot_frames,y
    sta ptr
    lda shot_frames+1,y
    sta ptr+1
    jmp draw_metasprite

; A = k -> Y = k*4 + el cuadro que toca
anim_frame4:
    asl a
    asl a
    sta tmp
    lda frame
    lsr a
    lsr a
    and #3
    ora tmp
    tay
    rts

draw_shots:
    jsr draw_suit
    ldx #3
@shot:
    lda s_type,x
    beq @next
    stx obj_draw
    jsr shot_kind
    lda s_x,x
    sta cx
    lda s_xh,x
    sta cx+1
    lda s_y,x
    sec
    sbc shot_dy,y
    sta cy
    lda #0
    sbc #0
    sta cy+1
    jsr screen_pos
    lda s_dir,x
    beq @kind
    lda #$40
    sta spr_flip
@kind:
    lda s_type,x          ; con Surge, el toque destella
    cmp #SHOT_SURGE
    bne @frame
    lda frame
    and #4
    beq @frame
    lda #1
    sta spr_pal
@frame:
    lda shot_k
    jsr anim_frame4
    lda shot_k
    cmp #V_WATER*2
    bne @draw
    ldy #V_WATER*2*4      ; la gota: cayendo, o rodando
    lda s_time,x
    beq @draw
    iny
    iny
@draw:
    jsr draw_frame
    ldx obj_draw
@next:
    dex
    bpl @shot
    lda dash
    bne draw_dash
    lda whirl
    bne draw_whirl
    lda bolt_timer
    bne draw_bolts
    rts

; El fuego que deja detrás la embestida
draw_dash:
    ldx #14
    lda facing
    beq @right
    ldx #256-8
@right:
    txa
    ldy #256-6
    jsr around_aria
    lda facing
    beq @draw
    lda #$40
    sta spr_flip
@draw:
    lda #V_FIRE*2+1
    jsr anim_frame4
    jmp draw_frame

; Dos cuchillas opuestas que giran a su alrededor; al acabarse parpadean.
whirl_dx: .byte 256-19, 256-13, 3, 19, 25, 19, 3, 256-13    ; lo que se resta a px y a py
whirl_dy: .byte 256-6, 256-22, 256-28, 256-22, 256-6, 10, 16, 10
draw_whirl:
    cmp #40
    bcs @on
    and #2
    bne @off
@on:
    lda frame
    lsr a
    and #7
    pha
    jsr @piece
    pla
    eor #4
@piece:
    tax
    pha
    lda whirl_dy,x
    tay
    lda whirl_dx,x
    jsr around_aria
    pla
    lsr a                 ; derecha, abajo, izquierda y arriba
    clc
    adc #V_WIND*2*4
    tay
    jmp draw_frame
@off:
    rts

; Cuatro trozos de 16 px por encima de cada enemigo tocado. Tiemblan: un cuadro sí y otro no, y no todos a la vez.
draw_bolts:
    ldx #2
@bolt:
    txa
    eor frame
    lsr a
    bcs @next
    lda bolt_y,x
    beq @next
    stx obj_draw
    sta cy
    lda #0
    sta cy+1
    lda bolt_x,x
    sta cx
    lda bolt_xh,x
    sta cx+1
    jsr screen_pos
    ldx #4
@piece:
    lda spr_y
    sec
    sbc #16
    sta spr_y
    bcc @next_reload
    stx tmp+6
    lda #V_THUNDER*2+1
    jsr anim_frame4
    jsr draw_frame
    ldx tmp+6
    dex
    bne @piece
@next_reload:
    ldx obj_draw
@next:
    dex
    bpl @bolt
    rts

; Prepara un dibujo en (px - A, py - Y), con signo.
around_aria:
    ldx #0
    cmp #$80
    bcc @x
    ldx #$FF
@x:
    stx tmp+1
    sta tmp
    sty tmp+2
    lda px
    sec
    sbc tmp
    sta cx
    lda px+1
    sbc tmp+1
    sta cx+1
    ldx #0
    cpy #$80
    bcc @y
    ldx #$FF
@y:
    stx tmp+1
    lda py
    sec
    sbc tmp+2
    sta cy
    lda py+1
    sbc tmp+1
    sta cy+1
    jmp screen_pos

; ------------------------------------------------------------ color y ventajas
voice_names:
    .text "CRIMSON "
    .text "FIRE    "
    .text "ICE     "
    .text "WIND    "
    .text "THUNDER "
    .text "WATER   "
    .text "------- "              ; las que aún no tiene
    .text "BREEZE  "              ; los trajes, desde el 7
    .text "LEAP    "
    .text "TIDE    "
    .text "WING    "
suit_colors: .byte $24, $18, $1C, $33

; Colores de Aria y dibujos de sus disparos según la voz. También en el objetivo del fundido.
voice_look:
    ldx voice
    lda voice_colors,x
    ldx suit              ; con un traje, su color (y voice es CRIMSON)
    beq @color
    lda suit_colors-1,x
@color:
    ldx white
    beq @tint
    lda #$30
@tint:
    ldx voice
    sta pal_target+18
    sta pal_buf+18
    txa
    clc
    adc #CHR_VOICE
    sta chr_r+3
    lda #1
    sta pal_dirty
    rts

; Cambia a la voz X: lo que hubiera en el aire era de la otra.
voice_set:
    stx voice
    lda #0
    sta suit
    sta flying
    sta kick
    sta grace
    sta puff_t            ; sus dibujos solo están en la página de CRIMSON
    sta bub_t
    ldx #MAX_SHOT-1
@clear:
    sta s_type,x
    dex
    bpl @clear
    sta dash
    sta whirl
    sta bolt_timer
    sta charge
    jsr voice_dirty
    jmp voice_look

; Lo que Aria ha ganado al llegar a este nivel: voces, vida y carga.
perks:
    lda world
    cmp #10
    bcc @level
    lda #10               ; la sala de pruebas cuenta como el juego entero
@level:
    cmp reach
    bcc @known
    sta reach
@known:
    lda reach
    ldx all_voices
    bne @six
    cmp #1
    bcs @count
    lda #1
@count:
    cmp #6
    bcc @voices
@six:
    lda #6
@voices:
    sta voice_count
    ldx #16
    lda reach
    cmp #7
    bcc @hp
    ldx #20
@hp:
    stx max_hp
    ldx #60
    cmp #8
    bcc @charge
    ldx #40
@charge:
    stx charge_full
    rts

.include "suits.asm"
