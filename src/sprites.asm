; Construcción de la OAM. El sprite 0 marca la división del HUD y Aria ocupa los
; huecos 1-8, fijos. El resto (9-63) se reparte empezando cada cuadro en otro
; sitio: si hay más de 8 sprites en una línea, los que se pierden van rotando.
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

draw_all:
    ldx #4                ; esconde todo menos el sprite 0
    lda #$FF
@hide:
    sta oam,x
    inx
    inx
    inx
    inx
    bne @hide
    lda #23               ; sprite 0 sobre la línea del HUD
    sta oam
    lda #SPR_SPLIT
    sta oam+1
    lda #$20              ; detrás del fondo
    sta oam+2
    lda #24
    sta oam+3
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

; Los 8 huecos que siguen al sprite 0, en orden.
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
    cmp #CHARGE_FULL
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
    lda p_frame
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
    beq @hidden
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
    beq @pose
    lda #2                ; destello gris al recibir un golpe
    sta spr_pal
@pose:
    ldx #0                ; 0 reposo, 1 disparo, 2 golpe, 3 embestida
    lda boss_state
    cmp #B_SHOOT
    bne @shock
    ldx #1
@shock:
    cmp #B_SHOCK
    bne @warn
    ldx #2
@warn:
    cmp #B_WARN
    bne @leap
    ldx #3
    bne @shake
@leap:
    cmp #B_LEAP
    bne @rage
    ldx #2
    lda boss_timer
    cmp #24
    bcc @frame
    bne @shake
    inx                   ; en el aire
    bne @frame
@rage:
    cmp #B_RAGE
    bne @charge
    ldx #2
    lda frame
    and #8
    beq @shake
    dex
@shake:
    lda frame             ; tiembla cuando avisa
    and #2
    beq @frame
    inc spr_x
    bne @frame
    inc spr_x+1
    jmp @frame
@charge:
    cmp #B_CHARGE
    bne @frame
    ldx #3
@frame:
    txa
    asl a
    tax
    lda boss_frames,x
    sta ptr
    lda boss_frames+1,x
    sta ptr+1
    jmp draw_metasprite

boss_frames:
    .word ms_boss_idle, ms_boss_shoot, ms_boss_slam, ms_boss_charge

; Cuadros A/B por tipo: andante, dron, torreta, guardián, cristal, cápsula, surge, vida, baliza.
obj_frames:
    .word ms_walker0, ms_walker1, ms_drone0, ms_drone1, ms_turret0, ms_turret1
    .word ms_guard0, ms_guard1
    .word ms_crystal0, ms_crystal1, ms_health, ms_health, ms_surge, ms_surge
    .word ms_oneup, ms_oneup, ms_beacon_off, ms_beacon_on
guard_bare_frames:
    .word ms_guard_bare0, ms_guard_bare1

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
    lda o_type,x
    cmp #OBJ_DRONE        ; el dron avisa antes de bajar
    bne @orient
    lda o_state,x
    cmp #1
    bne @orient
    lda #3
    sta spr_pal
    lda frame
    and #2
    beq @orient
    inc spr_x
    bne @orient
    inc spr_x+1
@orient:
    lda o_type,x
    cmp #OBJ_CRYSTAL
    bcs @pick
    ldy o_dir,x           ; los enemigos miran a la izquierda en el arte
    bne @pick
    lda #$40
    sta spr_flip
@pick:
    ldy #0                ; Y = cuadro A o B
    lda o_type,x
    cmp #OBJ_WALKER
    bne @drone
    lda frame
    and #8
    jmp @bit
@drone:
    cmp #OBJ_DRONE
    bne @turret
    lda frame
    and #4
    jmp @bit
@turret:
    cmp #OBJ_TURRET
    bne @guard
    lda o_timer,x         ; recién disparado o apuntando: cuadro B
    cmp #82
    bcs @aim
    lda o_xsub,x
    beq @frame
    lda frame
    and #4
    jmp @bit
@aim:
    iny
    bne @frame
@guard:
    cmp #OBJ_GUARD
    bne @crystal
    lda o_x,x             ; los pies siguen al movimiento
    and #4
    jmp @bit
@crystal:
    cmp #OBJ_CRYSTAL
    bne @beacon
    lda frame
    and #16
    jmp @bit
@beacon:
    cmp #OBJ_BEACON
    bne @frame
    lda checkpoint
    cmp o_hp,x
    bcc @frame
    iny
    bne @frame
@bit:
    beq @frame
    iny
@frame:
    sty tmp
    lda o_type,x
    cmp #OBJ_GUARD
    bne @idx
    lda o_state,x
    bne @idx
    lda tmp               ; guardián sin escudo: cuadro del cuerpo
    asl a
    tay
    lda guard_bare_frames,y
    sta ptr
    lda guard_bare_frames+1,y
    sta ptr+1
    jmp @draw
@idx:
    lda o_type,x
    asl a
    sec
    sbc #2
    ora tmp
    asl a
    tay
    lda obj_frames,y
    sta ptr
    lda obj_frames+1,y
    sta ptr+1
@draw:
    jsr draw_metasprite
    ldx obj_draw
    rts

draw_projectiles:
    ldx #3
@shot:
    lda s_type,x
    beq @next_shot
    stx obj_draw
    lda s_x,x
    sta cx
    lda s_xh,x
    sta cx+1
    lda s_y,x
    sec
    sbc #5                ; el rayo está centrado en el sprite de 8x16
    ldy s_type,x
    cpy #SHOT_CHARGE
    bne @sy
    lda s_y,x
    sec
    sbc #2
@sy:
    sta cy
    lda #0
    sta cy+1
    jsr screen_pos
    lda s_dir,x
    beq @kind
    lda #$40
    sta spr_flip
@kind:
    lda s_type,x
    cmp #SHOT_CHARGE
    beq @big
    cmp #SHOT_SURGE
    bne @bolt
    lda #0                ; rayo carmesí con Surge
    sta spr_pal
@bolt:
    lda #<ms_shot
    sta ptr
    lda #>ms_shot
    sta ptr+1
    jmp @draw_shot
@big:
    lda #<ms_charged0
    sta ptr
    lda #>ms_charged0
    sta ptr+1
    lda frame
    and #4
    beq @draw_shot
    lda #<ms_charged1
    sta ptr
    lda #>ms_charged1
    sta ptr+1
@draw_shot:
    jsr draw_metasprite
    ldx obj_draw
@next_shot:
    dex
    bpl @shot

    ldx #4
@bullet:
    lda e_type,x
    beq @next_bullet
    stx obj_draw
    lda e_x,x
    sta cx
    lda e_xh,x
    sta cx+1
    lda #0
    sta cy+1
    lda e_type,x
    cmp #EB_WAVE
    beq @wave
    lda e_y,x
    sec
    sbc #5
    sta cy
    jsr screen_pos
    lda #<ms_orb
    sta ptr
    lda #>ms_orb
    sta ptr+1
    jmp @draw_bullet
@wave:
    lda e_y,x
    sta cy
    jsr screen_pos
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
    ldx obj_draw
@next_bullet:
    dex
    bpl @bullet

    ldx #5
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
