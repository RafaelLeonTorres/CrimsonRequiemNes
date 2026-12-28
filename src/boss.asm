; El centinela: 32x48, cuatro ataques (disparo, onda de choque, embestida y salto); a media vida se enfurece, el segundo ya lo está.

BOSS_FLOOR   = 176                ; y del suelo de la arena
BOSS_STAND   = BOSS_FLOOR - 48
BOSS_MIN_X   = MAX_CAM + 4        ; la embestida llega hasta quien se pega al borde
BOSS_MAX_X   = MAX_CAM + 240 - 32

boss_pattern:
    .byte B_SHOOT, B_SHOCK, B_WARN, B_SHOOT, B_WARN, B_SHOCK, B_SHOOT, B_SHOCK
    .byte B_LEAP, B_SHOOT, B_LEAP, B_WARN, B_SHOCK, B_LEAP, B_SHOOT, B_WARN
    .byte B_LEAP, B_SHOOT, B_LEAP, B_SHOCK, B_WARN, B_LEAP, B_SHOOT, B_WARN
BOSS_PATTERN_LEN = 8
; alturas sobre boss_y: 36 bajo (se salta), 8 alto (no saltes), 22 medio (agáchate)
volley:
    .byte 36, 8, 36
    .byte 22, 36, 22

boss_update:
    lda boss_state
    bne @run
    lda cam_x             ; la pelea empieza cuando la cámara llega al final
    cmp #<MAX_CAM
    bne @done
    lda cam_x+1
    cmp #>MAX_CAM
    bne @done
    jmp boss_start
@run:
    lda boss_flash
    beq @alive
    dec boss_flash
@alive:
    lda boss_state
    cmp #B_DYING
    bcs @dispatch
    jsr boss_contact
@dispatch:
    lda boss_state
    asl a
    tax
    lda boss_table-1,x
    pha
    lda boss_table-2,x
    pha
    rts
@done:
    rts

boss_table:
    .word b_intro-1, b_idle-1, b_shoot-1, b_shock-1, b_warn-1, b_charge-1, b_leap-1, b_rage-1, b_dying-1, b_dead-1

; A = color de fondo de las 8 paletas
boss_sky:
    ldx #28
@dark:
    sta pal_target,x
    sta pal_buf,x
    dex
    dex
    dex
    dex
    bpl @dark
    lda #1
    sta pal_dirty
    rts

boss_start:
    lda world             ; la arena se oscurece; en la catedral, más aún
    beq @sky
    lda #$06
    bne @paint
@sky:
    lda #$0C
@paint:
    jsr boss_sky
    lda world
    beq @vars
    lda #$00              ; su rojo pasa a gris
    sta pal_target+30
    sta pal_buf+30
@vars:
    lda #1
    sta arena_locked
    sta boss_dir
    lda #<(BOSS_MAX_X-16)
    sta boss_x
    lda #>(BOSS_MAX_X-16)
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    lda #0
    sta boss_ysub
    sta boss_vy
    sta boss_vy+1
    sta boss_attack
    sta boss_flash
    sta boss_xsub
    sta boss_vx
    sta boss_vx+1
    lda world             ; el centinela negro ya está furioso
    sta boss_rage
    ldx #MAX_OBJ-1        ; fuera los enemigos: el banco del jefe no tiene sus sprites
@clear:
    lda o_type,x
    cmp #OBJ_CRYSTAL
    bcs @keep
    lda #0
    sta o_type,x
@keep:
    dex
    bpl @clear
    lda #BOSS_HP
    sta boss_hp
    lda #B_INTRO
    sta boss_state
    lda #90
    sta boss_timer
    lda #2                ; banco CHR del jefe
    sta chr_bank
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
    lda #MUS_BOSS
    jmp play_music

; Aplica gravedad; C=1 si está apoyado en el suelo.
boss_gravity:
    lda boss_vy
    clc
    adc #$40
    sta boss_vy
    lda boss_vy+1
    adc #0
    sta boss_vy+1
    ldx #0
    lda boss_vy+1
    bpl @positive
    dex
@positive:
    lda boss_ysub
    clc
    adc boss_vy
    sta boss_ysub
    lda boss_y
    adc boss_vy+1
    sta boss_y
    txa
    adc boss_y+1
    sta boss_y+1
    bmi @air
    bne @land
    lda boss_y
    cmp #BOSS_STAND
    bcc @air
    lda boss_vy+1         ; solo aterriza si está cayendo
    bmi @air
@land:
    lda #BOSS_STAND
    sta boss_y
    lda #0
    sta boss_y+1
    sta boss_ysub
    sta boss_vy
    sta boss_vy+1
    sec
    rts
@air:
    clc
    rts

boss_face:
    lda boss_x
    clc
    adc #11
    sta tmp
    lda boss_x+1
    adc #0
    sta tmp+1
    lda px
    cmp tmp
    lda px+1
    sbc tmp+1
    bcc @left
    lda #0
    sta boss_dir
    rts
@left:
    lda #1
    sta boss_dir
    rts

boss_idle_start:
    lda #B_IDLE
    sta boss_state
    lda boss_rage
    beq @calm
    lda #24               ; furioso: menos pausa
    bne @set
@calm:
    lda #48
@set:
    sta boss_timer
    rts

b_intro:
    jsr boss_gravity
    bcc @done
    lda boss_timer
    cmp #90
    bne @wait
    lda #20
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
@wait:
    dec boss_timer
    bne @done
    jmp boss_idle_start
@done:
    rts

b_idle:
    jsr boss_face
    dec boss_timer
    bne @done
    lda boss_rage         ; la fila depende de la furia y del mundo
    clc
    adc world
    asl a
    asl a
    asl a
    ora boss_attack
    tax
    lda boss_attack
    clc
    adc #1
    and #BOSS_PATTERN_LEN-1
    sta boss_attack
    lda boss_pattern,x
    sta boss_state
    cmp #B_SHOOT
    bne @shock
    lda #96
    sta boss_timer
    rts
@shock:
    cmp #B_SHOCK
    bne @warn
    lda #0
    sta boss_timer
    lda #<(-$0500)
    sta boss_vy
    lda #>(-$0500)
    sta boss_vy+1
    rts
@warn:
    cmp #B_LEAP           ; el salto avisa un poco más
    beq @leapwarn
    lda #40
    bne @setwarn
@leapwarn:
    lda #44
@setwarn:
    sta boss_timer
@done:
    rts

; Tres disparos, con las alturas de volley.
b_shoot:
    dec boss_timer
    bne @fire
    jmp boss_idle_start
@fire:
    ldx #0
    lda boss_timer
    cmp #72
    beq @shot
    inx
    cmp #48
    beq @shot
    inx
    cmp #24
    beq @shot
    rts
@shot:
    lda boss_attack       ; las dos series se alternan
    lsr a
    bcc @first
    inx
    inx
    inx
@first:
    lda volley,x
    clc
    adc boss_y
    sta cy
    lda #$80              ; vx = 2.5
    sta tmp
    lda #2
    sta tmp+1
    lda #0
    sta tmp+2
    sta tmp+3
    lda boss_dir
    beq @right
    lda #<(-$0280)
    sta tmp
    lda #>(-$0280)
    sta tmp+1
    lda boss_x
    sec
    sbc #6
    sta cx
    lda boss_x+1
    sbc #0
    sta cx+1
    jmp @spawn
@right:
    lda boss_x
    clc
    adc #30
    sta cx
    lda boss_x+1
    adc #0
    sta cx+1
@spawn:
    lda #EB_ORB
    jsr ebullet_spawn
    lda #SFX_ENEMY_SHOT
    jmp play_sfx

b_shock:
    jsr boss_gravity
    bcc @done
    lda boss_timer
    bne @after
    lda #16
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
    lda #BOSS_FLOOR-16
    sta cy
    lda #0                ; solo la onda que va hacia Aria
    sta tmp
    sta tmp+2
    sta tmp+3
    lda boss_dir
    bne @left
    lda #2                ; derecha
    sta tmp+1
    lda boss_x
    clc
    adc #24
    sta cx
    lda boss_x+1
    adc #0
    sta cx+1
    jmp @wave
@left:
    lda #<(-2)            ; izquierda
    sta tmp+1
    lda boss_x
    sec
    sbc #8
    sta cx
    lda boss_x+1
    sbc #0
    sta cx+1
@wave:
    lda #EB_WAVE
    jsr ebullet_spawn
    lda #36
    sta boss_timer
    rts
@after:
    dec boss_timer
    bne @done
    jmp boss_idle_start
@done:
    rts

b_warn:
    dec boss_timer
    bne @done
    lda #B_CHARGE
    sta boss_state
@done:
    rts

b_charge:
    lda boss_dir
    bne @left
    lda boss_x
    clc
    adc #3
    sta boss_x
    lda boss_x+1
    adc #0
    sta boss_x+1
    lda boss_x
    cmp #<BOSS_MAX_X
    lda boss_x+1
    sbc #>BOSS_MAX_X
    bcc @done
    lda #<BOSS_MAX_X
    sta boss_x
    lda #>BOSS_MAX_X
    sta boss_x+1
    jmp @stop
@left:
    lda boss_x
    sec
    sbc #3
    sta boss_x
    lda boss_x+1
    sbc #0
    sta boss_x+1
    lda boss_x
    cmp #<BOSS_MIN_X
    lda boss_x+1
    sbc #>BOSS_MIN_X
    bcs @done
    lda #<BOSS_MIN_X
    sta boss_x
    lda #>BOSS_MIN_X
    sta boss_x+1
@stop:
    lda #12
    sta shake
    jmp boss_idle_start
@done:
    rts

; 44..24 avisa agachado, 24 en el aire, 23..0 descansa.
b_leap:
    lda boss_timer
    cmp #24
    beq @air
    dec boss_timer
    bne @landed
    jmp boss_idle_start
@landed:
    lda boss_timer
    cmp #24
    bne @done
    jsr boss_face
    lda #<(-$0500)
    sta boss_vy
    lda #>(-$0500)
    sta boss_vy+1
    lda #0
    sta boss_xsub
    lda px                ; tmp = centro de Aria - centro del jefe
    sec
    sbc boss_x
    sta tmp
    lda px+1
    sbc boss_x+1
    sta tmp+1
    lda tmp
    sec
    sbc #11
    sta tmp
    bcs @sign
    dec tmp+1
@sign:
    lda boss_dir
    beq @range
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
    sta tmp+1
@range:
    lda tmp+1
    bne @cap
    lda tmp
    cmp #128
    bcc @speed
@cap:
    lda #128
@speed:                   ; vx = distancia * 6 / 256: cae donde estaba Aria
    sta tmp
    lda #0
    sta tmp+1
    asl tmp
    rol tmp+1
    lda tmp
    ldx tmp+1
    asl a
    rol tmp+1
    clc
    adc tmp
    sta boss_vx
    txa
    adc tmp+1
    sta boss_vx+1
    lda boss_dir
    beq @done
    lda #0
    sec
    sbc boss_vx
    sta boss_vx
    lda #0
    sbc boss_vx+1
    sta boss_vx+1
@done:
    rts
@air:
    ldx #0
    lda boss_vx+1
    bpl @move
    dex
@move:
    lda boss_xsub
    clc
    adc boss_vx
    sta boss_xsub
    lda boss_x
    adc boss_vx+1
    sta boss_x
    txa
    adc boss_x+1
    sta boss_x+1
    lda boss_x
    cmp #<BOSS_MIN_X
    lda boss_x+1
    sbc #>BOSS_MIN_X
    bcs @max
    lda #<BOSS_MIN_X
    sta boss_x
    lda #>BOSS_MIN_X
    sta boss_x+1
@max:
    lda boss_x
    cmp #<BOSS_MAX_X
    lda boss_x+1
    sbc #>BOSS_MAX_X
    bcc @fall
    lda #<BOSS_MAX_X
    sta boss_x
    lda #>BOSS_MAX_X
    sta boss_x+1
@fall:
    jsr boss_gravity
    bcc @done
    lda #12
    sta shake
    lda #23
    sta boss_timer
    lda #SFX_SLAM
    jmp play_sfx

b_rage:
    jsr boss_gravity      ; puede empezar en el aire
    lda #2
    sta shake
    dec boss_timer
    beq @over
    ldy #$0C
    lda boss_timer
    and #4
    beq @sky
    ldy #$06
@sky:
    tya
    jmp boss_sky
@over:
    lda #$06              ; el cielo se queda rojo
    jsr boss_sky
    jmp boss_idle_start

b_dying:
    jsr boss_gravity      ; si cae a mitad de salto, termina en el suelo
    dec boss_timer
    beq @gone
    lda boss_timer
    and #7
    bne @done
    jsr random
    and #31
    clc
    adc boss_x
    sta cx
    lda boss_x+1
    adc #0
    sta cx+1
    lda cx
    sec
    sbc #8
    sta cx
    lda cx+1
    sbc #0
    sta cx+1
    jsr random
    and #31
    clc
    adc boss_y
    sta cy
    lda #FX_BOOM
    jsr fx_spawn
    lda #8
    sta shake
    lda #SFX_EXPLODE
    jmp play_sfx
@gone:
    lda #B_DEAD
    sta boss_state
    lda #100
    sta boss_timer
    lda #32
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
@done:
    rts

b_dead:
    dec boss_timer
    bne @done
    jsr fade_out
    jmp victory_enter
@done:
    rts

; b_ = caja del jefe; C=1 si puede recibir daño.
boss_box:
    lda boss_state
    beq @no
    cmp #B_INTRO
    beq @no
    cmp #B_RAGE
    bcs @no
    lda boss_x
    clc
    adc #4
    sta b_x
    lda boss_x+1
    adc #0
    sta b_x+1
    lda boss_y
    clc
    adc #4
    sta b_y
    lda boss_y+1
    adc #0
    sta b_y+1
    lda #24
    sta b_w
    lda #44
    sta b_h
    sec
    rts
@no:
    clc
    rts

boss_contact:
    lda dead_timer
    bne @done
    lda boss_x
    clc
    adc #5
    sta b_x
    lda boss_x+1
    adc #0
    sta b_x+1
    lda boss_y
    clc
    adc #8
    sta b_y
    lda boss_y+1
    adc #0
    sta b_y+1
    lda #22
    sta b_w
    lda #40
    sta b_h
    jsr player_box
    jsr boxes_overlap
    bcc @done
    lda #4
    jmp player_damage
@done:
    rts

; A = daño
boss_damage:
    ldx boss_flash
    cpx #6                ; recién golpeado: invulnerable un instante
    bcs @done
    sta tmp+4
    lda #22               ; 16 cuadros sin recibir daño
    sta boss_flash
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
    lda boss_hp
    sec
    sbc tmp+4
    beq @die
    bcc @die
    sta boss_hp
    ldx boss_rage
    bne @hit
    cmp #BOSS_HP/2+1
    bcs @hit
    inc boss_rage         ; a media vida se enfurece
    stx boss_attack
    jsr clear_ebullets
    lda #B_RAGE
    sta boss_state
    lda #60
    sta boss_timer
    lda #SFX_BLAST
    jmp play_sfx
@hit:
    lda #SFX_HIT
    jmp play_sfx
@die:
    lda #0
    sta boss_hp
    jsr clear_ebullets    ; sin balas al caer
    lda #B_DYING
    sta boss_state
    lda #180
    sta boss_timer
    jsr stop_music
    lda #SFX_EXPLODE
    jmp play_sfx
@done:
    rts

clear_ebullets:
    lda #0
    ldx #4
@clear:
    sta e_type,x
    dex
    bpl @clear
    rts
