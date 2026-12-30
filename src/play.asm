; Partida: arranque del nivel, cámara y el bucle de cada cuadro.

new_game:
    lda #START_LIVES
    sta lives
    lda #0
    sta crystals
    sta total_crystals
    sta checkpoint
    sta world
    sta voice
    sta reach
    sta pages
    sta all_voices
    sta suit
    sta tanks
    sta unveil
    lda #LEVEL_COUNT
    sta open_levels
    lda #1                ; BREEZE se tiene desde el principio
    sta suits
; Un nivel que se empieza de nuevo: todo lo recogido vuelve a estar.
clear_spawns:
    lda #0
    ldx #MAX_SPAWNS-1
@loop:
    sta spawn_state,x
    dex
    bpl @loop
    rts

level_enter:
    jsr screen_off
    jsr level_load
    jsr perks
    jsr reset_actors
    jsr bk_start
    jsr player_spawn
    jsr camera_snap
    jsr clear_nametables
    jsr draw_level_full
    jsr hide_oam
    jsr hud_init
    lda #<level_palette
    sta ptr
    lda #>level_palette
    sta ptr+1
    jsr load_palette
    jsr voice_look
    lda #MAX_SPAWNS/16    ; 16 entradas por vuelta: puebla todo lo visible
    sta lv_n
@spawn:
    jsr spawn_update
    dec lv_n
    bne @spawn
    jsr draw_all
    lda #ST_PLAY
    sta state
    lda level_song
    jsr play_music
    lda #1
    sta split_on
    jmp show_faded

reset_actors:
    lda #0
    tax
@page:
    sta $0400,x           ; objetos, disparos y efectos; y todo lo que cambia en el nivel
    sta boss_elem,x
    inx
    bne @page
    ldx #o_ysub-e_type-1  ; las balas; lo demás lo pone a cero cada objeto al aparecer
@bullets:
    sta e_type,x
    dex
    bpl @bullets
    ldx #MAX_SPAWNS-1
@spawn:
    lda spawn_state,x
    cmp #3                ; lo recogido no reaparece, salvo las cápsulas de corazón
    bne @reset
    lda spawn_type,x
    cmp #OBJ_HEALTH
    bne @keep
@reset:
    lda #0
    sta spawn_state,x
@keep:
    dex
    bpl @spawn
    lda #0
    sta boss_state
    sta arena_locked
    sta shake
    sta surge_timer
    sta surge_timer+1
    sta respawn_flag
    sta spawn_cursor
    sta fan_timer
    sta live_timer
    lda #$FF
    ldx #31
@slots:
    sta col_slot,x
    dex
    bpl @slots
    rts

play_update:
    lda dead_timer
    bne @go
    lda pressed
    and #BTN_START
    beq @go
    jmp menu_enter
@go:
    jsr player_update
    lda respawn_flag
    bne respawn
    jsr camera_update
    jsr level_stream
    jsr blocks_update
    jsr spawn_update
    jsr objects_update
    jsr boss_update
    lda state             ; el jefe puede haber pasado a la victoria, que está en otro banco
    cmp #ST_PLAY
    bne @done
    jsr bk_tick
    jsr shots_update
    jsr ebullets_update
    jsr fx_update
    jsr surge_update
    jsr hud_update
    jmp draw_all
@done:
    rts

respawn:
    lda #0
    sta respawn_flag
    dec lives
    beq @over
    jsr fade_out
    jmp level_enter
@over:
    lda #SCR_GAMEOVER
    jmp open_screen

surge_update:
    lda surge_timer
    ora surge_timer+1
    beq @done
    lda surge_timer
    bne @low
    dec surge_timer+1
@low:
    dec surge_timer
    lda surge_timer       ; la barra baja una celda cada 64 cuadros
    and #$3F
    bne @done
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
@done:
    rts

; ---------------------------------------------------------------- cámara
camera_snap:
    lda px
    sec
    sbc #124
    sta cam_x
    lda px+1
    sbc #0
    sta cam_x+1
    jsr camera_clamp
    jmp camera_scroll

; Aria se mantiene entre 108 y 124 px del borde izquierdo; la cámara avanza como mucho 4 px.
camera_update:
    lda arena_locked
    bne camera_scroll
    lda px
    sec
    sbc cam_x
    tax
    lda px+1
    sbc cam_x+1
    bmi @left4
    bne @right4
    cpx #125
    bcs @right
    cpx #108
    bcc @left
    bcs camera_scroll
@right:
    txa
    sec
    sbc #124
    cmp #4
    bcc @add
@right4:
    lda #4
@add:
    clc
    adc cam_x
    sta cam_x
    bcc @clamp
    inc cam_x+1
    jmp @clamp
@left:
    stx tmp
    lda #108
    sec
    sbc tmp
    cmp #4
    bcc @sub
@left4:
    lda #4
@sub:
    sta tmp
    lda cam_x
    sec
    sbc tmp
    sta cam_x
    lda cam_x+1
    sbc #0
    sta cam_x+1
@clamp:
    jsr camera_clamp
camera_scroll:
    lda cam_x+1
    asl a
    asl a
    asl a
    asl a
    sta cam_col
    lda cam_x
    lsr a
    lsr a
    lsr a
    lsr a
    ora cam_col
    sta cam_col
    lda cam_x
    sta view_x
    lda cam_x+1
    sta view_x+1
    lda shake
    beq @done
    dec shake
    lda frame
    and #2
    beq @done
    lda view_x            ; temblor: 3 px hacia la izquierda
    sec
    sbc #3
    sta view_x
    bcs @done
    dec view_x+1
@done:
    lda view_x
    sta scroll_x
    lda view_x+1
    and #1
    sta scroll_nt
    rts

camera_clamp:
    lda cam_x+1
    bpl @positive
    lda #0
    sta cam_x
    sta cam_x+1
    rts
@positive:
    cmp #>MAX_CAM
    bcc @done
    bne @max
    lda cam_x
    cmp #<MAX_CAM
    bcc @done
@max:
    lda #<MAX_CAM
    sta cam_x
    lda #>MAX_CAM
    sta cam_x+1
@done:
    rts
