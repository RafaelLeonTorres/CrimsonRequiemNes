; Construcción de la OAM. El hueco 0 queda libre y Aria ocupa los huecos 1-8,
; fijos. El resto (9-63) se reparte empezando cada cuadro en otro sitio: si hay
; más de 8 sprites en una línea, los que se pierden van rotando.
ROT_FIRST = 36            ; hueco 9
ROT_COUNT = 55
ROT_STEP  = 52            ; 13 huecos, primo con 55: recorre todos
ROT_TURN  = 92            ; 23 huecos por cuadro
ROT_FIX   = 35            ; con el acarreo puesto suma ROT_FIRST

; Metasprite: ancho, luego (dx, dy, tile, atributo)... y $80.
; Entrada: ptr, spr_x/spr_y (con signo), spr_flip ($40 = espejado), spr_pal ($FF = propia).
draw_metasprite:
    ldy #0
    lda (ptr),y
    sta ms_w
    iny
    ldx oam_left
    bne @room
    rts                   ; OAM llena
@room:
    lda spr_x+1           ; casi siempre cabe entero a lo ancho y queda bajo el marcador: sin comprobar cada trozo
    ora spr_y+1
    bne @part
    lda spr_y
    cmp #24
    bcc @part
    lda spr_x
    clc
    adc ms_w
    bcs @part
    ldx spr_flip
    beq @straight
    sbc #6                ; reflejado, x = (spr_x + ancho - 8) - dx = (spr_x + ancho - 7) + (dx ^ $FF)
    ldx #$FF
    bne @base
@straight:
    lda spr_x
@base:
    stx tmp
    sta tmp+1
    ldx spr_y             ; la PPU dibuja una línea más abajo
    dex
    stx tmp+2
    ldx #$FF
    lda spr_pal
    bmi @palette          ; la suya
    ldx #$FC
    ora spr_flip
    bpl @attribute
@palette:
    lda spr_flip
@attribute:
    stx tmp+3
    sta tmp+4
    ldx oam_idx
@quick:
    lda (ptr),y
    bmi @end
    eor tmp
    clc
    adc tmp+1
    sta oam+3,x
    iny
    lda (ptr),y
    clc
    adc tmp+2
    bcs @below
    cmp #239
    bcs @below
    sta oam,x
    iny
    lda (ptr),y
    sta oam+1,x
    iny
    lda (ptr),y
    and tmp+3
    eor tmp+4
    sta oam+2,x
    iny
    txa
    clc
    adc oam_step
    bcc @slot
    adc #ROT_FIX
@slot:
    tax
    dec oam_left
    bne @quick
@end:
    stx oam_idx
    rts
@below:
    iny
    iny
    iny
    bne @quick
@part:
    lda (ptr),y
    cmp #$80
    beq @done
    sta tmp
    lda spr_flip
    beq @x
    lda ms_w
    sec
    sbc #8
    sec
    sbc tmp
    sta tmp
@x:
    lda spr_x
    clc
    adc tmp
    sta tmp+1
    lda spr_x+1
    adc #0
    bne @skip_x           ; fuera por los lados
    iny
    lda (ptr),y
    clc
    adc spr_y
    sta tmp+2
    lda spr_y+1
    adc #0
    bne @skip_y
    lda tmp+2
    cmp #24               ; no invadir el HUD
    bcc @skip_y
    cmp #240
    bcs @skip_y
    ldx oam_left
    beq @done             ; OAM llena
    dec oam_left
    ldx oam_idx
    sec
    sbc #1
    sta oam,x
    iny
    lda (ptr),y
    sta oam+1,x
    iny
    lda (ptr),y
    eor spr_flip
    sta oam+2,x
    lda spr_pal
    bmi @own
    lda oam+2,x
    and #$FC
    ora spr_pal
    sta oam+2,x
@own:
    lda tmp+1
    sta oam+3,x
    txa
    clc
    adc oam_step
    bcc @store
    adc #ROT_FIX
@store:
    sta oam_idx
    iny
    bne @part
@skip_x:
    iny
@skip_y:
    iny
    iny
    iny
    bne @part
@done:
    rts

; Y = dibujo (MS_x) del banco puesto en $A000, en spr_x y spr_y
paint_own:
    lda ms_ptr
    sta ptr
    lda ms_ptr+1
    sta ptr+1
    lda (ptr),y
    pha
    lda ms_ptr+2
    sta ptr
    lda ms_ptr+3
    sta ptr+1
    lda (ptr),y
    sta ptr+1
    pla
    sta ptr
    jmp draw_metasprite

draw_all:
    ldx #0                ; esconde todo
    lda #$FF
@hide:
    sta oam,x
    inx
    inx
    inx
    inx
    bne @hide
    jsr oam_fixed
    jsr draw_player
    lda oam_rot
    clc
    adc #ROT_TURN
    bcc @rot
    adc #ROT_FIX
@rot:
    cmp #ROT_FIRST
    bcs @set
    lda #ROT_FIRST
@set:
    sta oam_rot
    sta oam_idx
    lda #ROT_STEP
    sta oam_step
    lda #ROT_COUNT
    sta oam_left
    jsr draw_boss
    jsr draw_projectiles
    jmp draw_objects

voice_colors: .byte $16, $27, $21, $2A, $28, $12

; Los 8 huecos de Aria, en orden.
oam_fixed:
    lda #4
    sta oam_idx
    sta oam_step
    lda #8
    sta oam_left
    rts

; (cx, cy) en el nivel -> spr_x, spr_y en pantalla. Usa view_x (cámara con el
; temblor) para que los sprites tiemblen con el fondo. Deja spr_flip = 0 y spr_pal = $FF.
screen_pos:
    lda cx
    sec
    sbc view_x
    sta spr_x
    lda cx+1
    sbc view_x+1
    sta spr_x+1
    lda cy
    clc
    adc #PLAY_TOP
    sta spr_y
    lda cy+1
    adc #0
    sta spr_y+1
    lda #0
    sta spr_flip
    lda #$FF
    sta spr_pal
    rts

aria_frames:
    .word ms_aria_idle0, ms_aria_idle1
    .word ms_aria_walk0, ms_aria_walk1, ms_aria_walk2, ms_aria_walk3
    .word ms_aria_run0, ms_aria_run1, ms_aria_run2, ms_aria_run3
    .word ms_aria_jump, ms_aria_fall, ms_aria_shoot, ms_aria_shoot_air
    .word ms_aria_charge, ms_aria_hurt, ms_aria_dead0, ms_aria_dead1
    .word ms_aria_crouch, ms_aria_slide
    .word ms_aria_walk_shoot0, ms_aria_walk_shoot1, ms_aria_walk_shoot2, ms_aria_walk_shoot3
    .word ms_aria_run_shoot0, ms_aria_run_shoot1, ms_aria_run_shoot2, ms_aria_run_shoot3
    .word ms_aria_glide, ms_aria_swim0, ms_aria_swim1

orbit_dx: .byte 0, 12, 14, 2
orbit_dy: .byte 6, 2, 18, 22

draw_player:
    lda dead_timer
    bne @draw
    lda hurt_timer
    bne @draw
    lda invuln
    and #4                ; parpadeo mientras es invulnerable
    beq @draw
    rts
@draw:
    lda facing
    bne @left
    lda px                ; el cuerpo está en las columnas 8..23 del cuadro de 24
    sec
    sbc #11
    sta cx
    lda px+1
    sbc #0
    sta cx+1
    jmp @y
@left:
    ldx #3
    lda p_frame           ; el derrape mide 32 px de ancho, no 24
    cmp #19
    bne @narrow
    ldx #11
@narrow:
    stx tmp
    lda px
    sec
    sbc tmp
    sta cx
    lda px+1
    sbc #0
    sta cx+1
@y:
    lda py
    sec
    sbc #4
    sta cy
    lda py+1
    sbc #0
    sta cy+1
    lda p_frame           ; al andar y correr el cuerpo sube 1 px en los pasos impares
    lsr a
    bcc @flat
    cmp #1                ; mitad del cuadro: 1 a 4 (cuadros 2 a 9) y 10 a 13 (20 a 27)
    bcc @flat
    cmp #5
    bcc @bob
    cmp #10
    bcc @flat
    cmp #14
    bcs @flat
@bob:
    lda cy
    bne @low
    dec cy+1
@low:
    dec cy
@flat:
    jsr screen_pos
    lda facing
    beq @palette
    lda #$40
    sta spr_flip
@palette:
    lda charge            ; destello cuando la carga está lista
    cmp charge_full
    bcc @surge
    lda frame
    and #4
    beq @ready
    lda #1
    sta spr_pal
    bne @ready
@surge:
    lda surge_timer+1
    ora surge_timer
    beq @ready
    lda frame
    and #16
    beq @ready
    lda #3
    sta spr_pal
@ready:
    ldx p_frame           ; las poses se reparten en dos páginas de gráficos
    lda aria_page,x
    sta chr_r+2
    txa
    asl a
    tax
    lda aria_frames,x
    sta ptr
    lda aria_frames+1,x
    sta ptr+1
    jsr draw_metasprite
    lda dead_timer
    bne @done
    lda charge
    cmp #CHARGE_SOUND
    bcc @done
    lda frame             ; partículas que giran mientras carga
    lsr a
    lsr a
    and #3
    tax
    lda orbit_dx,x
    clc
    adc px
    sta cx
    lda px+1
    adc #0
    sta cx+1
    lda cx
    sec
    sbc #4
    sta cx
    lda cx+1
    sbc #0
    sta cx+1
    lda orbit_dy,x
    clc
    adc py
    sta cy
    lda py+1
    adc #0
    sta cy+1
    jsr screen_pos
    lda #<ms_spark0
    sta ptr
    lda #>ms_spark0
    sta ptr+1
    lda frame
    and #4
    beq @spark
    lda #<ms_spark1
    sta ptr
    lda #>ms_spark1
    sta ptr+1
@spark:
    jsr draw_metasprite
@done:
    rts

draw_boss:
    lda boss_state
    beq @paint            ; sin jefe, el nivel puede pintar lo suyo
    cmp #B_DEAD
    beq @hidden
    cmp #B_DYING
    bne @visible
    lda boss_timer
    and #2
    beq @visible
@hidden:
    rts
@visible:
    lda boss_x
    sta cx
    lda boss_x+1
    sta cx+1
    lda boss_y
    sta cy
    lda boss_y+1
    sta cy+1
    jsr screen_pos
    lda boss_dir          ; el arte mira a la izquierda
    bne @facing
    lda #$40
    sta spr_flip
@facing:
    lda boss_flash
    and #2
    beq @paint
    lda #2                ; destello gris al recibir un golpe
    sta spr_pal
@paint:
    jmp bk_paint

draw_objects:
    lda frame
    and #2
    bne @reverse
    ldx #0
@forward:
    jsr draw_object
    inx
    cpx #MAX_OBJ
    bne @forward
    rts
@reverse:
    ldx #MAX_OBJ-1
@backward:
    jsr draw_object
    dex
    bpl @backward
    rts

; X = objeto (se conserva)
draw_object:
    lda o_type,x
    beq @hidden
    lda o_spawn,x         ; botín a punto de irse: parpadea
    cmp #$FF
    bne @visible
    lda o_timer,x
    cmp #60
    bcs @visible
    lda frame
    and #4
    beq @visible
@hidden:
    rts
@visible:
    lda o_x,x
    sta cx
    lda o_xh,x
    sta cx+1
    lda o_y,x
    sta cy
    lda #0
    sta cy+1
    stx obj_draw
    jsr screen_pos
    lda o_flash,x
    and #2
    beq @noflash
    lda #1                ; golpeado: destello, ya no desaparece
    sta spr_pal
@noflash:
    lda o_ice,x           ; congelado: del color del hielo, y parpadea cuando va a soltarse
    beq @warm
    cmp #60
    bcs @cold
    lda frame
    and #4
    bne @warm
@cold:
    lda #1
    sta spr_pal
@warm:
    lda o_type,x
    cmp #OBJ_CRYSTAL
    bcs @item
    lda o_dir,x           ; los enemigos miran a la izquierda en el arte
    bne @foe
    lda #$40
    sta spr_flip
@foe:
    jsr bk_draw
    ldx obj_draw
    rts
@item:
    ldy #0                ; Y = cuadro A o B: el cristal se mueve y la baliza se enciende
    cmp #OBJ_CRYSTAL
    bne @beacon
    lda frame
    and #16
    beq @frame
    iny
    bne @frame
@beacon:
    cmp #OBJ_BEACON
    bne @frame
    lda checkpoint
    cmp o_hp,x
    bcc @frame
    iny
@frame:
    sty tmp
    lda o_type,x
    asl a
    sbc #OBJ_CRYSTAL*2-1  ; C=0 tras asl: resta uno más
    ora tmp
    asl a
    tay
    lda item_frames,y
    sta ptr
    lda item_frames+1,y
    sta ptr+1
    jsr draw_metasprite
    ldx obj_draw
    rts

; Cuadros A y B de cada objeto, desde OBJ_CRYSTAL
item_frames:
    .word ms_crystal0, ms_crystal1, ms_health, ms_health, ms_surge, ms_surge
    .word ms_oneup, ms_oneup, ms_beacon_off, ms_beacon_on, ms_page, ms_page
    .word ms_tank, ms_tank, ms_hound, ms_hound

draw_projectiles:
    jsr draw_shots
    ldx #MAX_BULLET-1
@bullet:
    lda e_type,x
    bne @shown
    jmp @next_bullet
@shown:
    stx obj_draw
    lda e_x,x
    sta cx
    lda e_xh,x
    sta cx+1
    lda e_y,x
    sta cy
    lda #0
    sta cy+1
    lda e_type,x
    cmp #EB_ORB
    bne @place
    lda cy                ; el orbe está centrado en su sprite de 8x16
    sec
    sbc #5
    sta cy
    bcs @place
    dec cy+1
@place:
    jsr screen_pos
    lda e_type,x
    cmp #EB_OWN
    bcs @own
    cmp #EB_WAVE
    beq @wave
    lda #<ms_orb
    sta ptr
    lda #>ms_orb
    sta ptr+1
    jmp @draw_bullet
@wave:
    lda e_vxh,x
    bmi @wave_frame
    lda #$40
    sta spr_flip
@wave_frame:
    lda #<ms_wave0
    sta ptr
    lda #>ms_wave0
    sta ptr+1
    lda frame
    and #4
    beq @draw_bullet
    lda #<ms_wave1
    sta ptr
    lda #>ms_wave1
    sta ptr+1
@draw_bullet:
    jsr draw_metasprite
    jmp @drawn
@own:
    jsr bullet_data
    ldy #6
    lda (ptr2),y
    sta tmp
    and #BF_FLIP
    beq @straight
    lda e_vxh,x
    bmi @straight
    lda #$40
    sta spr_flip
@straight:
    ldy #7
    lda (ptr2),y
    tay
    lda tmp
    and #BF_ANIM
    beq @still
    lda frame
    and #4
    beq @still
    iny
@still:
    jsr paint_own
@drawn:
    ldx obj_draw
@next_bullet:
    dex
    bmi @effects
    jmp @bullet
@effects:

    ldx #MAX_FX-1
@effect:
    lda f_type,x
    beq @next_effect
    txa                   ; en cuadros alternos: el parpadeo se lo llevan los efectos
    eor frame
    lsr a
    bcs @next_effect
    stx obj_draw
    lda f_x,x
    sta cx
    lda f_xh,x
    sta cx+1
    lda f_y,x
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    lda f_timer,x         ; dos cuadros de 8
    and #8
    lsr a
    lsr a
    tay
    lda f_type,x
    cmp #FX_BOOM
    beq @boom
    cmp #FX_DUST
    beq @dust
    lda spark_frames,y
    sta ptr
    lda spark_frames+1,y
    sta ptr+1
    jmp @draw_effect
@dust:
    lda dust_frames,y
    sta ptr
    lda dust_frames+1,y
    sta ptr+1
    jmp @draw_effect
@boom:
    lda boom_frames,y
    sta ptr
    lda boom_frames+1,y
    sta ptr+1
@draw_effect:
    jsr draw_metasprite
    ldx obj_draw
@next_effect:
    dex
    bpl @effect
    rts

spark_frames: .word ms_spark0, ms_spark1
boom_frames:  .word ms_boom0, ms_boom1
dust_frames:  .word ms_dust0, ms_dust1
