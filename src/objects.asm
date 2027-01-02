; Aparición por columnas, daño a los enemigos y objetos recogibles. Los enemigos están en foe_*.asm y world*.asm.
; (o_x, o_y) es la esquina superior izquierda del sprite.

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
    lda spawn_type,x
    cmp #OBJ_SUIT         ; el traje que ya se tiene no aparece
    bne @wanted
    stx tmp+6
    jsr suit_owned
    php
    ldx tmp+6
    plp
    bcs @next
@wanted:
    lda arena_locked      ; en la arena no entran enemigos: su banco ya no está puesto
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
    cpx spawn_end
    bcc @ok
    ldx #0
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
    jsr object_new
    lda box_oy-1,x        ; el dibujo cuya caja pasa de 16 px sube para que los pies toquen el suelo
    clc
    adc box_h-1,x
    sec
    sbc #16
    bcc @fits
    sta tmp
    lda o_y,y
    sec
    sbc tmp
    sta o_y,y
@fits:
    lda o_y,y
    sta o_base,y
    cpx #OBJ_CRYSTAL
    bcs @item
    ldx o_spawn,y
    lda spawn_param,x     ; en las plataformas, su número: la primera M del mapa es la 1
    sta o_aux,y
    rts
@item:
    bne @param
    lda o_x,y             ; el cristal mide 8 de ancho: centrado
    clc
    adc #4
    sta o_x,y
@param:
    ldx o_spawn,y
    lda spawn_param,x     ; el número de la baliza
    sta o_hp,y
    rts

; Y = objeto, con su tipo ya puesto: lo demás a cero, menos la vida y el elemento, que son los de su tipo. Deja X = tipo.
object_new:
    lda #0
    sta o_xsub,y
    sta o_timer,y
    sta o_flash,y
    sta o_state,y
    sta o_ysub,y
    sta o_vxl,y
    sta o_vxh,y
    sta o_vyl,y
    sta o_vyh,y
    sta o_aux,y
    sta o_elem,y
    sta o_ice,y
    sta o_solid,y
    ldx o_type,y
    cpx #OBJ_CRYSTAL
    bcs @done
    lda foe_hp-1,x
    sta o_hp,y
    lda foe_elem-1,x
    sta o_elem,y
@done:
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
    lda o_type,x
    cmp #OBJ_CRYSTAL
    bcs @item
    lda o_ice,x
    beq @live
    dec o_ice,x           ; congelado: quieto, y se puede pisar
    bne @moved
    lda o_solid,x
    cmp #2                ; 2 = solo lo era por el hielo
    bne @moved
    lda #0
    sta o_solid,x
    beq @moved
@live:
    ldy ride
    dey
    cpy obj_i
    beq @carry
    jsr bk_update
    jmp @moved
@carry:                   ; lleva a Aria encima: ella se mueve lo mismo
    lda o_x,x
    pha
    jsr bk_update
    pla
    jsr carry
    jmp @moved
@item:
    jsr upd_item
@moved:
    ldx obj_i
    lda o_type,x
    bne object_touch
    rts

object_touch:
    lda o_x,x             ; si está lejos no hace falta mirar más: ninguna caja pasa de 48 px
    sec
    sbc px
    clc
    adc #48
    cmp #96
    bcs @far
    jsr player_box
    ldy obj_i
    jsr object_box
    ldx obj_i
    lda o_type,x
    cmp #OBJ_BEACON
    bne @test
    lda #0                ; la baliza cuenta a cualquier altura, hasta por encima de la pantalla: no se puede saltar
    sta b_y
    sta b_y+1
    sta a_y
    sta a_y+1
    lda #208
    sta b_h
@test:
    jsr boxes_overlap
    ldx obj_i
    bcc @done
    lda o_type,x
    cmp #OBJ_CRYSTAL
    bcs collect
    tay
    lda o_ice,x
    bne @done
    lda foe_dmg-1,y
    beq @done
    pha
    lda o_elem,x
    tax
    pla
    jmp player_damage_by
@far:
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
    ldy energy            ; un cristal, una unidad de la barra de voz
    cpy #ENERGY_FULL
    bcs @full
    inc energy
    jsr voice_dirty
@full:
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
    ldy dif
    lda hp
    cmp max_hp
    bcc @heal
    cpy #2                ; con la vida llena, en EASY y NORMAL, una vida
    beq @heal
    ldy fallen            ; si no ha muerto ya en el nivel: la cápsula vuelve a salir cada vez
    bne @set
    jsr energy_fill
    jmp gain_life
@heal:
    clc
    adc capsule,y
    cmp max_hp
    bcc @set
    lda max_hp
@set:
    sta hp
    jsr energy_fill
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
    cmp #OBJ_ONEUP
    beq gain_life
    cmp #OBJ_TANK
    beq @tank
    cmp #OBJ_SUIT
    bne @page
    jmp suit_take
@tank:
    lda tanks
    cmp #MAX_TANKS
    bcs @chime_life
    inc tanks
    jmp @chime_life
@page:
    ldx world             ; un fragmento de la última página: el del nivel 2 es el bit 0
    lda page_bit-1,x
    ora pages
    sta pages
    lda #HINT_PAGE
    jsr hint_show
@chime_life:
    lda #SFX_LIFE
    jmp play_sfx
capsule:  .byte 6, 20, 4          ; NORMAL, EASY y HARD
page_bit: .byte 1, 2, 4, 8, 16, 32, 64, 128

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
    jsr energy_fill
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

upd_item:
    lda o_spawn,x
    bpl @done             ; solo el botín se mueve, y desaparece a los 4 segundos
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
    bcc @done
@gone:
    lda #0
    sta o_type,x
    rts
@floor:
    lda o_y,x
    and #$F0              ; apoyado en su celda de 16
    sta o_y,x
@done:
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
    jsr hit_sound
    clc
    rts
@die:
    jsr object_box        ; la explosión, de 16x16, sale en el centro de la caja
    lda b_x
    sec
    sbc #8
    sta cx
    lda b_x+1
    sbc #0
    sta cx+1
    lda b_w
    lsr a
    clc
    adc cx
    sta cx
    bcc @half
    inc cx+1
@half:
    lda b_h
    lsr a
    clc
    adc b_y
    sec
    sbc #8
    sta cy
    lda #0
    sta cy+1
    ldx o_spawn,y
    bmi @free
    lda #2
    sta spawn_state,x
@free:
    lda #0
    sta o_type,y
    sta o_ice,y
    sta o_solid,y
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
