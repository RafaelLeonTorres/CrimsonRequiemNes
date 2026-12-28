; Aparición por columnas, enemigos (andante, dron, torreta) y objetos recogibles.
; (o_x, o_y) es la esquina superior izquierda del sprite.

;                walker drone turret guard crystal health surge oneup beacon
box_ox: .byte      2,     2,    1,     4,      0,      2,     2,    2,    0
box_oy: .byte      3,     3,    2,     2,      0,      2,     2,    2,    0
box_w:  .byte     12,    12,   14,    16,      8,     12,    12,   12,   16
box_h:  .byte     13,    10,   14,    30,     16,     12,    12,   12,   32

sine:
    .byte 0, 2, 5, 7, 8, 10, 11, 12, 12, 12, 11, 10, 8, 7, 5, 2
    .byte 0, -2, -5, -7, -8, -10, -11, -12, -12, -12, -11, -10, -8, -7, -5, -2

; Y = objeto -> b_ = su caja. Cambia X.
object_box:
    ldx o_type,y
    lda o_x,y
    clc
    adc box_ox-1,x
    sta b_x
    lda o_xh,y
    adc #0
    sta b_x+1
    lda o_y,y
    clc
    adc box_oy-1,x
    sta b_y
    lda #0
    adc #0
    sta b_y+1
    lda box_w-1,x
    sta b_w
    lda box_h-1,x
    sta b_h
    rts

; Revisa 16 entradas por cuadro: aparece lo que entra en pantalla.
spawn_update:
    ldy #16
    ldx spawn_cursor
@loop:
    lda spawn_col,x
    sec
    sbc cam_col
    clc
    adc #1
    cmp #19               ; de una columna antes a una después de la pantalla
    bcs @outside
    lda spawn_state,x
    bne @next
    lda arena_locked      ; en la arena no entran enemigos (su CHR no está cargada)
    beq @spawn
    lda spawn_type,x
    cmp #OBJ_CRYSTAL
    bcc @next
@spawn:
    sty tmp+7
    jsr spawn_object
    ldy tmp+7
    jmp @next
@outside:
    lda spawn_state,x
    cmp #2
    bne @next
    lda #0
    sta spawn_state,x
@next:
    inx
    cpx spawn_end         ; la lista da la vuelta dentro de su mundo
    bcc @ok
    ldx spawn_first
@ok:
    dey
    bne @loop
    stx spawn_cursor
    rts

; X = entrada de la lista (se conserva)
spawn_object:
    ldy #0
@find:
    lda o_type,y
    beq @free
    iny
    cpy #MAX_OBJ
    bne @find
    rts
@free:
    lda spawn_type,x
    sta o_type,y
    lda spawn_col,x
    asl a
    asl a
    asl a
    asl a
    sta o_x,y
    lda spawn_col,x
    lsr a
    lsr a
    lsr a
    lsr a
    sta o_xh,y
    lda spawn_row,x
    asl a
    asl a
    asl a
    asl a
    sta o_y,y
    txa
    sta o_spawn,y
    sec
    lda px
    sbc o_x,y             ; Aria a la derecha: 0, a la izquierda: 1
    lda px+1
    sbc o_xh,y
    bcs @face_right
    lda #1
    bne @face
@face_right:
    lda #0
@face:
    sta o_dir,y
    lda #1
    sta spawn_state,x
    lda #0
    sta o_xsub,y
    sta o_timer,y
    sta o_flash,y
    sta o_state,y
    lda spawn_param,x     ; vida del enemigo o número de checkpoint
    sta o_hp,y
    lda o_type,y
    cmp #OBJ_CRYSTAL
    bne @beacon
    lda o_x,y
    clc
    adc #4
    sta o_x,y
    jmp @base
@beacon:
    cmp #OBJ_BEACON
    bne @guard
    lda o_y,y
    sec
    sbc #16
    sta o_y,y
    jmp @base
@guard:
    cmp #OBJ_GUARD
    bne @base
    lda o_y,y
    sec
    sbc #16                 ; mide 32 de alto: sube 16 como la baliza
    sta o_y,y
    lda #1
    sta o_state,y           ; nace con escudo
@base:
    lda o_y,y
    sta o_base,y
    rts

objects_update:
    ldx #0
@loop:
    lda o_type,x
    beq @next
    stx obj_i
    jsr object_step
    ldx obj_i
@next:
    inx
    cpx #MAX_OBJ
    bne @loop
    rts

object_step:
    lda o_x,x             ; lejos de la pantalla (-48..303) se libera
    sec
    sbc cam_x
    sta tmp
    lda o_xh,x
    sbc cam_x+1
    beq @near
    cmp #$FF
    bne @right_side
    lda tmp
    cmp #$D0
    bcs @near
    bcc @far
@right_side:
    cmp #1
    bne @far
    lda tmp
    cmp #48
    bcc @near
@far:
    lda #0
    sta o_type,x
    ldy o_spawn,x
    bmi @done             ; $FF: botín soltado por un enemigo
    lda #2
    sta spawn_state,y
@done:
    rts
@near:
    lda o_flash,x
    beq @run
    dec o_flash,x
@run:
    jsr @dispatch
    ldx obj_i
    lda o_type,x
    bne object_touch
    rts
@dispatch:
    lda o_type,x
    asl a
    tay
    lda update_table-1,y
    pha
    lda update_table-2,y
    pha
    rts

update_table:
    .word upd_walker-1, upd_drone-1, upd_turret-1, upd_guard-1
    .word upd_item-1, upd_item-1, upd_item-1, upd_item-1, upd_beacon-1

object_touch:
    jsr player_box
    ldy obj_i
    jsr object_box
    ldx obj_i
    lda o_type,x
    cmp #OBJ_BEACON
    bne @test
    lda #0                ; la baliza cuenta a cualquier altura: no se puede saltar
    sta b_y
    sta b_y+1
    lda #208
    sta b_h
@test:
    jsr boxes_overlap
    ldx obj_i
    bcc @done
    lda o_type,x
    cmp #OBJ_CRYSTAL
    bcs collect
    lda #3
    jmp player_damage
@done:
    rts

; X = objeto tocado
collect:
    lda dead_timer
    bne @done
    lda o_type,x
    cmp #OBJ_BEACON
    bne @item
    jmp beacon_touch
@item:
    pha
    lda #0
    sta o_type,x
    ldy o_spawn,x
    bmi @taken
    lda #3
    sta spawn_state,y
@taken:
    pla
    cmp #OBJ_CRYSTAL
    bne @health
    inc total_crystals
    inc crystals
    lda crystals
    cmp #20               ; 20 cristales = vida extra
    bcc @chime
    lda #0
    sta crystals
    jsr gain_life
    jmp @count
@chime:
    lda #SFX_CRYSTAL
    jsr play_sfx
@count:
    lda hud_dirty
    ora #HUD_D_CRYSTALS
    sta hud_dirty
@done:
    rts
@health:
    cmp #OBJ_HEALTH
    bne @surge
    lda hp
    clc
    adc #6
    cmp #MAX_HP
    bcc @set
    lda #MAX_HP
@set:
    sta hp
    lda hud_dirty
    ora #HUD_D_HP
    sta hud_dirty
    lda #SFX_POWER
    jmp play_sfx
@surge:
    cmp #OBJ_SURGE
    bne @life
    lda #<SURGE_TIME
    sta surge_timer
    lda #>SURGE_TIME
    sta surge_timer+1
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
    lda #SFX_POWER
    jmp play_sfx
@life:
    jmp gain_life

gain_life:
    lda lives
    cmp #9
    bcs @full
    inc lives
@full:
    lda hud_dirty
    ora #HUD_D_LIVES
    sta hud_dirty
    lda #SFX_LIFE
    jmp play_sfx

beacon_touch:
    lda checkpoint
    cmp o_hp,x
    bcs @done             ; ya activado
    lda o_hp,x
    sta checkpoint
    lda o_x,x
    clc
    adc #4
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_y,x
    sta cy
    lda #0
    sta cy+1
    lda #FX_SPARK
    jsr fx_spawn
    lda #SFX_CHECKPOINT
    jmp play_sfx
@done:
    rts

upd_walker:
    ldx obj_i
    lda o_xsub,x          ; medio píxel por cuadro
    clc
    adc #$80
    sta o_xsub,x
    bcc @done
    lda o_dir,x
    bne @left
    inc o_x,x
    bne @check
    inc o_xh,x
    jmp @check
@left:
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
@check:
    lda #14
    ldy o_dir,x
    beq @front
    lda #1
@front:
    clc
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_y,x
    clc
    adc #8
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    cmp #COL_AIR          ; pared o púas delante: media vuelta
    bne @turn
    ldx obj_i
    lda o_y,x
    clc
    adc #16
    sta cy
    jsr coll_at
    cmp #COL_SOLID        ; sin suelo delante: media vuelta
    beq @done
    cmp #COL_PLATFORM
    beq @done
@turn:
    ldx obj_i
    lda o_dir,x
    eor #1
    sta o_dir,x
@done:
    rts

upd_drone:
    ldx obj_i
    lda o_state,x
    beq @patrol
    jmp @other            ; la patrulla es larga: las ramas no llegarían
@patrol:
    lda o_xsub,x          ; 0 descanso, 1 avisa, 2 baja, 3 sube
    beq @try_dive
    sec
    sbc #1
    sta o_xsub,x
@patrol_code:
    inc o_timer,x
    lda o_timer,x
    lsr a
    lsr a
    and #31
    tay
    lda o_base,x
    clc
    adc sine,y
    sta o_y,x
    lda o_timer,x
    and #1
    beq @done
    lda px                ; persigue en horizontal a media velocidad
    sec
    sbc o_x,x
    sta tmp
    lda px+1
    sbc o_xh,x
    bmi @left
    bne @right
    lda tmp
    cmp #10
    bcc @done
@right:
    lda #0
    sta o_dir,x
    inc o_x,x
    bne @done
    inc o_xh,x
    rts
@left:
    lda #1
    sta o_dir,x
    lda o_x,x
    bne @dec
    dec o_xh,x
@dec:
    dec o_x,x
@done:
    rts
@try_dive:
    lda px
    sec
    sbc o_x,x             ; dx = px - o_x entre -47 y 47
    sta tmp
    lda px+1
    sbc o_xh,x
    bne @dx_neg
    lda tmp
    cmp #48
    bcs @keep
    jmp @vert
@dx_neg:
    cmp #$FF
    bne @keep
    lda tmp
    cmp #$D1
    bcc @keep
@vert:
    lda py+1
    bne @keep
    lda o_y,x
    clc
    adc #8
    sta tmp+1
    lda py
    cmp tmp+1             ; Aria por debajo del dron
    bcc @keep
    lda #1
    sta o_state,x
    lda #20
    sta o_xsub,x
    lda #SFX_ALERT
    jsr play_sfx
    rts
@keep:
    jmp @patrol_code
@other:
    cmp #1
    beq @warn
    cmp #2
    beq @down
    jmp @up
@warn:
    lda o_xsub,x
    sec
    sbc #1
    sta o_xsub,x
    bne @wait
    lda py+1
    bne @abort
    lda py
    clc
    adc #12               ; altura de destino
    cmp o_y,x
    bcc @abort            ; ya está por debajo: cancela
    sta o_xsub,x
    lda #2
    sta o_state,x
    rts
@abort:
    lda #0
    sta o_state,x
    lda #60
    sta o_xsub,x
@wait:
    rts
@down:
    lda o_y,x
    clc
    adc #3
    sta o_y,x
    lda o_dir,x           ; 0 derecha, 1 izquierda
    bne @down_left
    inc o_x,x
    bne @down_chk
    inc o_xh,x
    jmp @down_chk
@down_left:
    lda o_x,x
    bne @ddec
    dec o_xh,x
@ddec:
    dec o_x,x
@down_chk:
    lda o_y,x
    cmp o_xsub,x
    bcs @clamp
    lda o_x,x
    clc
    adc #8                ; punto (o_x + 8, o_y + 14)
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_y,x
    clc
    adc #14
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    ldx obj_i
    cmp #COL_AIR
    bne @solid
@drone_done:
    rts
@solid:
    cmp #COL_SOLID
    bne @drone_done
    lda #3
    sta o_state,x
    rts
@clamp:
    lda o_xsub,x
    sta o_y,x
    lda #3
    sta o_state,x
    rts
@up:
    dec o_y,x
    lda o_y,x
    cmp o_base,x
    beq @land
    bcc @land             ; o_y <= o_base: vuelve a patrullar
    rts
@land:
    lda o_base,x
    sta o_y,x
    lda #0
    sta o_state,x
    sta o_timer,x
    lda #60
    sta o_xsub,x
    rts

upd_turret:
    ldx obj_i
    lda px
    sec
    sbc o_x,x
    sta tmp
    lda px+1
    sbc o_xh,x
    sta tmp+1
    bmi @face_left
    lda #0
    beq @face
@face_left:
    lda #1
@face:
    sta o_dir,x
    lda o_xsub,x          ; avisa antes de disparar: al acabar el apunte dispara
    beq @cooldown
    sec
    sbc #1
    sta o_xsub,x
    beq @fire
    rts
@cooldown:
    lda o_timer,x
    beq @ready
    dec o_timer,x
    rts
@ready:
    lda tmp+1             ; |dx| < 144
    beq @close
    cmp #$FF
    beq @negate
    rts
@negate:
    lda #0
    sec
    sbc tmp
    sta tmp
@close:
    lda tmp
    cmp #112              ; siempre dentro de pantalla
    bcc @aiming
    rts
@aiming:
    lda #20
    sta o_xsub,x          ; en vez de disparar empieza el apunte
    rts
@fire:
    lda #0                ; vy = 0 y vx = 2.0, o diagonal según la altura de Aria
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #2
    sta tmp+1
    lda py
    clc
    adc #34
    cmp o_y,x
    bcc @up
    lda o_y,x
    clc
    adc #14
    cmp py
    bcs @aim
    lda #$70              ; hacia abajo
    sta tmp
    sta tmp+2
    lda #1
    sta tmp+1
    sta tmp+3
    bne @aim
@up:
    lda #$70
    sta tmp
    lda #1
    sta tmp+1
    lda #<(-$0170)
    sta tmp+2
    lda #>(-$0170)
    sta tmp+3
@aim:
    lda #12
    ldy o_dir,x
    beq @muzzle
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
    sta tmp+1
    lda #<(-4)
@muzzle:
    clc                   ; x de la boca del cañón: +12 a la derecha, -4 a la izquierda
    bmi @back
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    jmp @shoot
@back:
    adc o_x,x
    sta cx
    lda o_xh,x
    adc #$FF
    sta cx+1
@shoot:
    lda o_y,x
    clc
    adc #3
    sta cy
    lda #90               ; recarga + apunte = el ritmo de antes
    sta o_timer,x
    lda #EB_ORB
    jsr ebullet_spawn
    lda #SFX_ENEMY_SHOT
    jsr play_sfx
@done:
    rts

upd_guard:
    ldx obj_i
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
    beq @no_shield
    lda #$60
    bne @sub
@no_shield:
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

upd_item:
    ldx obj_i
    lda o_spawn,x
    cmp #$FF              ; el botín desaparece a los 4 segundos
    bne upd_beacon
    dec o_timer,x
    beq @gone
    lda o_x,x
    clc
    adc #4                ; mira debajo del botín: si no hay nada, cae
    sta cx
    lda o_xh,x
    adc #0
    sta cx+1
    lda o_y,x
    clc
    adc #16
    sta cy
    lda #0
    sta cy+1
    jsr coll_at
    ldx obj_i
    cmp #COL_AIR
    bne @floor
    lda o_y,x
    clc
    adc #2
    sta o_y,x
    cmp #200              ; se fue del suelo del mundo
    bcc upd_beacon
@gone:
    lda #0
    sta o_type,x
    rts
@floor:
    lda o_y,x
    and #$F0              ; apoyado en su celda de 16
    sta o_y,x
upd_beacon:
    rts

; Y = enemigo, A = daño. C=1 si queda destruido.
obj_damage:
    sta tmp+4
    lda o_hp,y
    sec
    sbc tmp+4
    beq @die
    bcc @die
    sta o_hp,y
    lda #8
    sta o_flash,y
    lda #SFX_HIT
    jsr play_sfx
    clc
    rts
@die:
    lda o_x,y
    sta cx
    lda o_xh,y
    sta cx+1
    lda o_y,y
    sta cy
    lda #0
    sta cy+1
    lda o_type,y          ; el guardián mide 30 de alto: centra la explosión
    cmp #OBJ_GUARD
    bne @center_done
    lda cx
    clc
    adc #4
    sta cx
    lda cx+1
    adc #0
    sta cx+1
    lda cy
    clc
    adc #8
    sta cy
@center_done:
    ldx o_spawn,y
    bmi @free
    lda #2
    sta spawn_state,x
@free:
    lda #0
    sta o_type,y
    lda #FX_BOOM
    jsr fx_spawn
    lda #SFX_EXPLODE
    jsr play_sfx
    jsr random            ; 1 de cada 4 suelta un cristal o una cápsula
    and #7
    cmp #2
    bcs @gone
    clc
    adc #OBJ_CRYSTAL
    sta o_type,y
    lda #$FF
    sta o_spawn,y
    lda #240
    sta o_timer,y
    lda cx
    clc
    adc #4
    sta o_x,y
    lda cx+1
    adc #0
    sta o_xh,y
    lda cy
    sta o_y,y
@gone:
    sec
    rts
