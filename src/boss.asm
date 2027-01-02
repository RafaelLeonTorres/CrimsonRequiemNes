; El combate: lo común a todos los jefes. La entrada, los ataques y el dibujo de cada uno están en su banco (boss1.asm...).

BOSS_FLOOR   = 176                ; y del suelo de la arena
BOSS_MIN_X   = MAX_CAM + 4        ; los ataques llegan hasta quien se pega al borde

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
    bcc @fight
    bne @dead
    jmp b_dying
@dead:
    jmp b_dead
@fight:
    jsr boss_contact
    lda boss_state
    cmp #B_RAGE
    bne @done
    jmp b_rage
@done:
    rts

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
    lda #1
    sta arena_locked
    sta boss_dir
    lda #0
    sta boss_ysub
    sta boss_vy
    sta boss_vy+1
    sta boss_attack
    sta boss_flash
    sta boss_xsub
    sta boss_vx
    sta boss_vx+1
    sta boss_rage
    sta boss_more         ; los pone el banco que los use
    sta boss_weak
    ldx #MAX_OBJ-1        ; fuera los enemigos: su código y sus dibujos dejan sitio a los del jefe
@clear:
    lda o_type,x
    cmp #OBJ_CRYSTAL
    bcs @keep
    lda #0
    sta o_type,x
@keep:
    dex
    bpl @clear
    ldx #$7F
    lda #0
@vars:
    sta level_vars,x
    dex
    bpl @vars
    jsr clear_ebullets    ; las del nivel ya no tienen su tabla a la vista
    lda #$06              ; el cielo de la furia: rojo, salvo que el banco ponga otro
    sta boss_tint
    lda #48
    jsr boss_life
    lda #B_INTRO
    sta boss_state
    lda #90
    sta boss_timer
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
    ldx loan              ; su nombre, mientras entra; en un portal es el jefe de su nivel
    dex
    bpl @number
    ldx world
@number:
    cpx #14
    bcs @unnamed
    txa
    clc
    adc #HINT_BOSS
    jsr hint_show
    lda boss_timer
    sta hint_t
@unnamed:
    lda level_boss_chr
    jsr chr_foes
    lda level_boss_song
    pha
    lda level_boss
    jsr bank_b
    ldx #9
@boxes:
    lda bank_info,x
    sta boss_hit,x
    dex
    bpl @boxes
    jsr bk_start
    pla
    jmp play_music

; A = vida del jefe en NORMAL, múltiplo de 16: la ajusta a la dificultad, con su barra y el momento en que se enfurece.
boss_life:
    sta boss_hp
    lsr a
    lsr a
    sta tmp               ; un cuarto
    lsr a
    lsr a
    sta boss_half         ; la barra son 16 medias celdas
    ldx loan              ; un jefe prestado por la sala de portales ya está vencido: tres octavos menos
    beq @own
    lda tmp
    lsr a
    eor #$FF
    sec
    adc boss_hp           ; quita el octavo y deja C=1
    sbc tmp
    sta boss_hp
@own:
    ldx dif
    dex
    bne @half             ; en EASY, tres cuartos
    lda boss_hp
    sec
    sbc tmp
    sta boss_hp
@half:
    lda boss_hp
    lsr a                 ; se enfurece a media vida; en HARD, con tres cuartos
    dex
    bne @set
    clc
    adc tmp
@set:
    clc
    adc #1
    sta boss_rage_at
    rts

; Cambio de fase: el cielo parpadea y se queda rojo. Al acabar, el jefe vuelve a su estado 2.
b_rage:
    lda #2
    sta shake
    dec boss_timer
    beq @over
    ldy #$0C
    lda boss_timer
    and #8                ; menos de 4 destellos por segundo
    beq @sky
    ldy boss_tint
@sky:
    tya
    jmp boss_sky
@over:
    dec mus_tempo         ; la segunda fase, un tempo más deprisa
    lda #2
    sta boss_state
    lda #24
    sta boss_timer
    lda boss_tint
    jmp boss_sky

b_dying:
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
    lda loan              ; el de una arena prestada no acaba el nivel
    bne @back
    jsr fade_out
    ldx #SCR_VICTORY
    lda world
    cmp #LAST_STAGE       ; el de la última etapa acaba el juego
    bne @open
    ldx #SCR_ENDING
@open:
    txa
    jmp open_screen
@back:
    lda #3
    sta respawn_flag
@done:
    rts
LAST_STAGE = 13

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
    cmp boss_stand
    bcc @air
    lda boss_vy+1         ; solo aterriza si está cayendo
    bmi @air
@land:
    lda boss_stand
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

TURN_NEAR = 80                 ; px de centro a centro: menos es «cerca»

; X = la entrada de pattern que toca (fila * 8 + turno): la 0 en calma; en la furia, la 1 con Aria lejos y la 2 cerca
boss_turn:
    ldx boss_rage
    beq @row
    jsr boss_face         ; deja en tmp la x de Aria centrada en el jefe
    ldx #1
    lda px
    sec
    sbc tmp
    tay
    lda px+1
    sbc tmp+1
    beq @right
    cmp #$FF
    bne @row
    cpy #256-TURN_NEAR+1
    bcc @row
    inx
    bne @row
@right:
    cpy #TURN_NEAR
    bcs @row
    inx
@row:
    txa
    asl a
    asl a
    asl a
    ora boss_attack
    tax
    rts

; Mira hacia Aria.
boss_face:
    lda boss_hit+2        ; centro de la caja, menos media Aria
    lsr a
    clc
    adc boss_hit
    sec
    sbc #PW/2
    clc
    adc boss_x
    sta tmp
    lda boss_x+1
    adc #0
    sta tmp+1
    lda px
    cmp tmp
    lda px+1
    sbc tmp+1
    lda #0
    bcs @set
    lda #1
@set:
    sta boss_dir
    rts

; b_ = caja del jefe; C=1 si puede recibir daño.
boss_box:
    lda boss_state
    cmp #B_INTRO+1
    bcc @no
    cmp #B_RAGE
    bcs @no
    ldx #0
    jsr boss_area
    sec
    rts
@no:
    clc
    rts

; X = 0 la caja que recibe daño, 4 la que lo hace -> b_
boss_area:
    lda boss_x
    clc
    adc boss_hit,x
    sta b_x
    lda boss_x+1
    adc #0
    sta b_x+1
    lda boss_y
    clc
    adc boss_hit+1,x
    sta b_y
    lda boss_y+1
    adc #0
    sta b_y+1
    lda boss_hit+2,x
    sta b_w
    lda boss_hit+3,x
    sta b_h
    rts

boss_contact:
    lda dead_timer
    bne @done
    ldx #4
    jsr boss_area
    jsr player_box
    jsr boxes_overlap
    bcc @done
    lda boss_touch
    beq @done
    ldx boss_elem
    jmp player_damage_by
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
    lda shot_k
    sta boss_by
    jsr hit_stop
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
    cmp boss_rage_at
    bcs @hit
    inc boss_rage         ; a media vida se enfurece y empieza otra ronda de ataques
    stx boss_attack
    jsr clear_ebullets
    lda #B_RAGE
    sta boss_state
    lda #60
    sta boss_timer
    lda #SFX_BLAST
    jmp play_sfx
@hit:
    jmp hit_sound
@die:
    lda boss_more
    beq boss_fall
    dec boss_more         ; tiene otra barra: cambio de fase, como la furia
    inc boss_rage
    lda #0
    sta boss_hp
    jsr clear_ebullets
    lda #B_RAGE
    sta boss_state
    lda #60
    sta boss_timer
    lda #SFX_BLAST
    jmp play_sfx
@done:
    rts

boss_fall:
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

clear_ebullets:
    lda #0
    ldx #MAX_BULLET-1
@clear:
    sta e_type,x
    dex
    bpl @clear
    rts
