; Bloques con efecto: lo que le hacen a Aria y cómo los cambian los disparos. Va en el banco de pantallas.

; Empujón de cada efecto (8.8), desde K_ICE
push_lo:  .byte 0, <BELT, <(-BELT), 0, 0, 0, 0, 0, <GUST, <(-GUST), 0, 0, <BLOW, <(-BLOW), 0, 0, <STREAM, <(-STREAM), 0, 0
push_hi:  .byte 0, >BELT, >(-BELT), 0, 0, 0, 0, 0, >GUST, >(-GUST), 0, 0, >BLOW, >(-BLOW), 0, 0, >STREAM, >(-STREAM), 0, 0

; Tras moverse: qué bloques tiene Aria en el pecho, en las piernas y debajo, y lo que le hacen.
player_env:
    lda #0
    sta push
    sta push+1
    sta lift
    lda #8
    ldx duck
    beq @chest
    lda #DUCK_TOP+4
@chest:
    jsr aria_kind
    sta env
    lda #20
    jsr aria_kind
    sta legs
    lda #0
    sta floor
    lda grounded
    beq @air
    lda ride
    bne @air
    lda #PH
    jsr aria_kind         ; manda lo que hay bajo su centro; en un borde, lo que haya bajo un pie
    ldy mt_coll,x
    bne @floor
    lda #1
    jsr probe_x
    jsr kind_at
    ldy mt_coll,x
    bne @floor
    lda #PW-2
    jsr probe_x
    jsr kind_at
@floor:
    sta floor
    tax
    jsr add_push          ; cintas
@air:
    ldx env
    jsr wind
    lda env               ; si el pecho y las piernas están en el mismo aire, cuenta una vez
    cmp legs
    beq @water
    ldx legs
    jsr legs_wind
@water:
    lda env               ; con el agua por los tobillos no flota
    jsr is_water
    lda #0
    rol a
    cmp wet
    beq @same
    sta wet
    lda #SFX_SPLASH
    jsr play_sfx
@same:
    lda legs
    cmp #K_LAVA
    bne @flame
    jmp player_pit
@flame:
    cmp #K_FLAME
    beq @burn
    cmp #K_LIVE
    beq @live
    lda env
    cmp #K_LIVE
    bne @hot
@live:
    lda live_timer
    cmp #LIVE_ON
    bcs @hot
    lda voice
    cmp #V_THUNDER
    beq @hot
    lda #2
    ldx #V_THUNDER
    jmp player_damage_by
@hot:
    lda floor
    cmp #K_HOT
    bne @done
    lda voice
    cmp #V_WATER
    beq @done
@burn:
    lda #2
    ldx #V_FIRE
    jmp player_damage_by
@done:
    rts

; C=1 si A es un bloque de agua
is_water:
    cmp #K_WATER
    bcc @no
    cmp #K_STREAM_LEFT+1
    bcs @no
    sec
    rts
@no:
    clc
    rts

; X = efecto: el aire que mueve a Aria. ICE la sujeta al suelo ante las ráfagas, no ante un ventilador.
legs_wind:
    cpx #K_WATER          ; en las piernas solo cuenta el aire
    bcs wind_done
wind:
    cpx #K_GUST_RIGHT
    bcc wind_done
    cpx #K_BLOW_RIGHT
    bcs @blow
    lda voice
    cmp #V_ICE
    bne @gust
    lda grounded
    bne wind_done
@gust:
    cpx #K_GUST_UP
    beq @up
    cpx #K_GUST_LEVEL     ; esta la dirige el nivel
    bne add_push
    lda gust_dir
    beq wind_done
    clc
    adc #K_GUST_RIGHT-1
    tax
    bne add_push
@up:
    inc lift
    rts
@blow:
    cpx #K_BLOW_LEFT+1
    bcc @fan
    lda suit              ; corrientes de agua: con TIDE no la mueven
    cmp #S_TIDE
    beq wind_done
    bne add_push
@fan:
    lda fan_timer
    bne wind_done
    lda voice             ; un ventilador empuja a quien no sabe con qué se para: se dice
    cmp #V_ICE
    beq add_push
    lda hint_t
    bne add_push
    lda #HINT_FAN
    jsr hint_show
; X = efecto: suma su empujón
add_push:
    cpx #0
    beq wind_done
    lda push_lo-1,x
    clc
    adc push
    sta push
    lda push_hi-1,x
    adc push+1
    sta push+1
wind_done:
    rts

; A = altura desde py: efecto del bloque que hay en el centro de Aria
aria_kind:
    clc
    adc py
    sta cy
    lda py+1
    adc #0
    sta cy+1
    lda #PW/2
    jsr probe_x
; Efecto (K_x) del bloque de (cx, cy) -> A; en X, su número. Cambia Y.
kind_at:
    ldx #0                ; coll_at no toca X si el punto cae fuera: el bloque 0 no hace nada
    jsr coll_at
    lda mt_kind,x
    rts

; Relojes de los bloques: el agua electrificada, los ventiladores parados y los cambios que se deshacen.
blocks_update:
    inc live_timer
    lda live_timer
    cmp #LIVE_CYCLE
    bcc @cycle
    lda #0
    sta live_timer
@cycle:
    lda frame
    and #3
    bne @done
    lda fan_timer
    beq @temp
    dec fan_timer
@temp:
    ldx #MAX_TEMP-1
@each:
    lda tb_time,x
    beq @next
    dec tb_time,x
    bne @next
    lda tb_lo,x           ; se acabó: vuelve lo que había
    sta lvl_ptr
    lda tb_hi,x
    sta lvl_ptr+1
    lda tb_old,x
    stx tmp
    jsr block_put
    ldx tmp
@next:
    dex
    bpl @each
@done:
    rts

; ------------------------------------------------------- objetos que se pisan
; Aria cae: C=1 si aterriza en un objeto con o_solid; la deja encima y apunta quién la lleva.
solid_feet:
    ldy #MAX_OBJ-1
@each:
    lda o_type,y
    beq @next
    lda o_solid,y
    bne @check
@next:
    dey
    bpl @each
    clc
    rts
@check:
    jsr object_box
    lda px                ; un pie dentro: -(PW-2) < px - b_x < ancho
    sec
    sbc b_x
    tax
    lda px+1
    sbc b_x+1
    beq @right
    cmp #$FF
    bne @next
    cpx #256-PW+3
    bcc @next
    bcs @height
@right:
    cpx b_w
    bcs @next
@height:
    lda b_y               ; antes tenía los pies encima, o hasta 6 px por debajo si sube
    sec
    sbc old_py
    tax
    lda b_y+1
    sbc old_py+1
    bne @next
    cpx #PH-6
    bcc @next
    lda b_y               ; y ahora han llegado
    sec
    sbc py
    tax
    lda b_y+1
    sbc py+1
    bmi @land
    bne @next
    cpx #PH+1
    bcs @next
@land:
    iny
    sty ride
stand_on:                 ; b_ = lo que pisa
    lda b_y
    sec
    sbc #PH
    sta py
    lda b_y+1
    sbc #0
    sta py+1
    sec
    rts

; El objeto obj_i, que lleva a Aria, se ha movido; A = su o_x de antes.
carry:
    sta tmp
    ldy obj_i
    lda o_type,y
    beq @done
    lda o_solid,y
    beq @done
    lda o_x,y             ; en horizontal la empuja, y así no atraviesa paredes
    sec
    sbc tmp
    clc
    adc push+1
    sta push+1
    jsr object_box
    jmp stand_on
@done:
    rts

; Apunta el último suelo firme, para las caídas en EASY: 8 cuadros seguidos en un bloque que no haga daño.
player_safe:
    lda grounded
    beq @reset
    lda ride
    ora duck
    ora slide_timer
    ora dash
    ora hurt_timer
    bne @reset
    lda floor
    cmp #K_ICE+1
    bcs @reset
    inc safe_n
    lda safe_n
    cmp #8
    bcc @done
    lda px
    sta safe_x
    lda px+1
    sta safe_x+1
    lda py
    sta safe_y
@reset:
    lda #0
    sta safe_n
@done:
    rts

; ---------------------------------------------------------- cambiar bloques
; A = bloque nuevo para el punto (cx, cy), que tiene que caer dentro del mapa. Cambia X e Y.
block_set:
    pha
    jsr coll_at           ; deja lvl_ptr en su sitio
    pla
; A = bloque nuevo para lvl_ptr: lo escribe y pide que se vuelva a subir su columna
block_put:
    ldy #0
    sta (lvl_ptr),y
    lda lvl_ptr           ; columna = (lvl_ptr - level_ram) / 16
    lsr a
    lsr a
    lsr a
    lsr a
    sta lv_col
    lda lvl_ptr+1
    asl a
    asl a
    asl a
    asl a
    ora lv_col
    sta lv_col
    and #31
    tay
    lda col_slot,y        ; si no está en la nametable, subirá cuando le toque
    cmp lv_col
    bne @done
    ldy queue_out         ; ¿ya espera turno?
@find:
    cpy queue_in
    beq @add
    lda col_queue,y
    cmp lv_col
    beq @done
    iny
    tya
    and #MAX_QUEUE-1
    tay
    jmp @find
@add:
    lda lv_col
    sta col_queue,y
    iny
    tya
    and #MAX_QUEUE-1
    cmp queue_out         ; llena: no cabe
    beq @done
    sta queue_in
@done:
    rts

; Igual que block_set, pero lo que había vuelve a los X*4 cuadros.
block_temp:
    pha
    txa
    pha
    jsr coll_at
    pla
    tax
    pla
; Lo mismo para lvl_ptr
temp_put:
    stx tmp+1
    sta tmp
    ldx #MAX_TEMP-1       ; si ya estaba cambiado, solo se alarga
@same:
    lda tb_time,x
    beq @other
    lda tb_lo,x
    cmp lvl_ptr
    bne @other
    lda tb_hi,x
    cmp lvl_ptr+1
    beq @time
@other:
    dex
    bpl @same
    ldx #MAX_TEMP-1
@free:
    lda tb_time,x
    beq @store
    dex
    bpl @free
    rts                   ; sin sitio: se queda como está
@store:
    lda lvl_ptr
    sta tb_lo,x
    lda lvl_ptr+1
    sta tb_hi,x
    ldy #0
    lda (lvl_ptr),y
    sta tb_old,x
@time:
    lda tmp+1
    sta tb_time,x
    lda tmp
    jmp block_put

; Y = efecto del bloque de (cx, cy) que ha parado un disparo: lo que le hace la voz.
shot_block:
    lda voice
    cmp #V_FIRE
    beq @fire
    cmp #V_ICE
    beq @ice
    cmp #V_THUNDER
    bne @done
    cpy #K_CONDUCTOR
    bne @done
    jmp conduct
@fire:
    cpy #K_MELT
    bne @done
    jmp melt
@ice:
    cpy #K_FAN
    bne @done
    jmp fans_stop
@done:
    rts

; El hielo o la madera de (cx, cy): desaparece la columna entera.
melt:
    lda #SFX_MELT
    jsr play_sfx
    lda #K_MELT
; A = efecto: vacía todos los bloques seguidos con ese efecto, hacia arriba y hacia abajo de (cx, cy)
clear_column:
    sta tmp+3
@top:
    lda cy                ; sube hasta el primero
    sec
    sbc #16
    bcc @each
    sta cy
    jsr kind_at
    cmp tmp+3
    beq @top
    lda cy
    clc
    adc #16
    sta cy
@each:
    jsr kind_at
    cmp tmp+3
    bne @done
    jsr empty_block
    jsr block_puff
    lda cy
    clc
    adc #16
    sta cy
    jmp @each
@done:
    rts

; Deja en (cx, cy) el aire que tenga al lado: el de la izquierda, el de la derecha o el bloque 0.
empty_block:
    lda cx
    sec
    sbc #16
    sta cx
    bcs @left
    dec cx+1
@left:
    jsr plain_air
    bcc @found
    lda cx
    clc
    adc #32
    sta cx
    bcc @right
    inc cx+1
@right:
    jsr plain_air
    bcc @take
    lda #0
@take:
    pha
    lda cx
    sec
    sbc #32
    sta cx
    bcs @back
    dec cx+1
@back:
    pla
@found:
    pha
    lda cx
    clc
    adc #16
    sta cx
    bcc @here
    inc cx+1
@here:
    pla
    jmp block_set

; C=0 y A = el bloque de (cx, cy) si es aire sin efecto o agua
plain_air:
    ldx #0
    jsr coll_at
    ora mt_kind,x
    cmp #1
    bcc @done
    sbc #K_WATER          ; las cuatro clases de agua van seguidas
    cmp #K_STREAM_LEFT+1-K_WATER
@done:
    txa
    rts

; Humo en el bloque de (cx, cy). Conserva cx y cy.
block_puff:
    lda cx
    pha
    and #$F0
    ora #4
    sta cx
    lda #FX_POOF
    jsr fx_spawn
    pla
    sta cx
    rts

; Recorre tmp+3 columnas desde lvl_ptr buscando el efecto tmp+2. C=1 si lo encuentra: lvl_ptr = su columna, Y = su fila,
; X = su bloque. Para seguir buscando desde ahí, scan_next.
scan:
    lda lvl_ptr+1
    cmp #>(level_ram+LEVEL_PX)
    bcs scan_none         ; se acabó el mapa
    ldy #12
scan_row:
    lda (lvl_ptr),y
    tax
    lda mt_kind,x
    cmp tmp+2
    beq scan_found        ; C=1
scan_next:
    dey
    bpl scan_row
    lda lvl_ptr
    clc
    adc #16
    sta lvl_ptr
    bcc @same
    inc lvl_ptr+1
@same:
    dec tmp+3
    bne scan
scan_none:
    clc
scan_found:
    rts

; ICE: se paran 5 segundos todos los ventiladores que se ven. Cada uno pasa al bloque siguiente del archivo.
fans_stop:
    lda #SFX_FREEZE
    jsr play_sfx
    lda #FAN_TIME
    sta fan_timer
    lda cam_col
    jsr column_ptr
    lda col_ptr
    sta lvl_ptr
    lda col_ptr+1
    sta lvl_ptr+1
    lda #K_FAN
    sta tmp+2
    lda #17
    sta tmp+3
    jsr scan
@each:
    bcc @done
    tya
    pha
    ora lvl_ptr
    sta lvl_ptr
    inx
    txa
    ldx #FAN_TIME
    jsr temp_put
    lda lvl_ptr
    and #$F0
    sta lvl_ptr
    pla
    tay
    jsr scan_next
    jmp @each
@done:
    rts

; THUNDER: el conductor de (cx, cy) se enciende y abre la primera reja que haya a su derecha, a 16 bloques como mucho.
conduct:
    lda #SFX_BOLT
    jsr play_sfx
    jsr kind_at
    inx                   ; encendido es el bloque siguiente
    txa
    jsr block_set
    lda lv_col            ; por si el nivel quiere saberlo
    sta lit_col
    lda lvl_ptr
    and #$0F
    sta lit_row
    lda grates_own
    bne @done
    lda lvl_ptr
    and #$F0
    sta lvl_ptr
    lda #K_GRATE
    sta tmp+2
    lda #17
    sta tmp+3
    jsr scan
    bcc @done
    lda lvl_ptr           ; level_ram es $6000: la columna por 16 sale del puntero
    sta cx
    lda lvl_ptr+1
    and #$0F
    sta cx+1
    tya
    asl a
    asl a
    asl a
    asl a
    sta cy
    lda #SFX_GRATE
    jsr play_sfx
    lda #K_GRATE
    jmp clear_column
@done:
    rts

; WATER: la lava de (cx, cy) pasa a ser roca, que es el bloque siguiente.
cool:
    lda #SFX_MELT
    jsr play_sfx
    jsr kind_at
    inx
    txa
    jsr block_set
    jmp block_puff

; WATER apaga la llama de (cx, cy) y las que tenga encima y debajo.
douse:
    lda #SFX_MELT
    jsr play_sfx
    lda #K_FLAME
    jmp clear_column
