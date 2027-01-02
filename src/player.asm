; Aria: movimiento, salto, colisiones, daño, disparo y animación.
; (px, py) es la esquina superior izquierda de su caja de PW x PH.

player_spawn:
    lda loan
    beq @own
    lda #<(MAX_CAM+40)    ; a la entrada de una arena prestada
    sta px
    lda #>(MAX_CAM+40)
    sta px+1
    lda #BOSS_FLOOR-PH
    bne @y
@own:
    lda at_door
    beq @start
    lda #0
    sta at_door           ; de vuelta, ante su puerta
    lda door_x
    sta px
    lda door_x+1
    sta px+1
    lda door_y
    jmp @y
@start:
    ldx checkpoint        ; 0 la salida, 1 a 3 las balizas
    lda start_x,x
    sta px
    lda start_x+4,x
    sta px+1
    lda start_y,x
@y:
    sta py
    lda #0
    sta py+1
    sta px_sub
    sta py_sub
    sta pvx
    sta pvx+1
    sta pvy
    sta pvy+1
    sta facing
    sta hurt_timer
    sta shoot_timer
    sta charge
    sta dead_timer
    sta run_timer
    sta jumpbuf
    sta coyote
    sta anim_timer
    sta anim_frame
    sta p_frame
    sta duck
    sta slide_timer
    sta dash
    sta whirl
    sta ride
    sta env
    sta legs
    sta floor
    jsr player_dry
    lda #1
    sta grounded
    lda px
    sta safe_x
    lda px+1
    sta safe_x+1
    lda py
    sta safe_y
    lda max_hp
    sta hp
    lda #ENERGY_FULL
    sta energy
    lda #60
    sta invuln
    rts

; Nada la empuja.
player_dry:
    lda #0
    sta wet
    sta lift
    sta push
    sta push+1
    rts

player_update:
    lda dead_timer
    beq @alive
    jmp player_dying
@alive:
    lda invuln
    beq @t1
    dec invuln
@t1:
    lda hurt_timer
    beq @t2
    dec hurt_timer
@t2:
    lda shoot_timer
    beq @t3
    dec shoot_timer
@t3:
    lda whirl
    beq @t4
    dec whirl
@t4:
    jsr suit_tick
    jsr player_crouch
    jsr player_horizontal
    jsr player_jump
    jsr player_move_x
    jsr player_move_y
    lda dead_timer        ; pudo caer en un foso
    bne @done
    jsr player_env
    jsr player_hazards
    lda dead_timer
    bne @done
    jsr player_safe
    jsr player_shooting
    jmp player_animate
@done:
    rts

; ABAJO en el suelo agacha; ABAJO + A derrapa. Bajo un techo bajo no se puede poner de pie.
player_crouch:
    lda dash
    beq @walk
    jmp player_dash
@walk:
    lda hurt_timer
    beq @able
    jmp @stop
@able:
    lda slide_timer
    bne @sliding
    lda grounded
    beq @release
    lda buttons
    and #BTN_DOWN
    bne @down
@release:
    lda duck
    beq @done
    jsr ceiling
    bcs @trapped
    lda #0
    sta duck
@done:
    rts
@down:
    jsr swim_across       ; nadando en diagonal no se agacha
    bcs @release
    lda #1
    sta duck
@trapped:
    lda pressed
    and #BTN_A
    beq @done
    lda #SLIDE_TIME
    sta slide_timer
    lda #SFX_JUMP
    jsr play_sfx
    jmp @push
@sliding:
    lda grounded          ; sin suelo o contra una pared: termina
    beq @stop
    lda pvx
    ora pvx+1
    beq @stop
    lda buttons           ; la direccion contraria lo corta (bajo techo, da la vuelta)
    and #BTN_LEFT|BTN_RIGHT
    beq @same
    lsr a                 ; C = derecha
    lda #0
    adc #0
    eor #1                ; 0 derecha, 1 izquierda
    cmp facing
    beq @same
    sta facing
    jsr ceiling
    bcc @stop
    bcs @push
@same:
    jsr ceiling
    bcs @roof
    lda pressed
    and #BTN_A
    bne @stop             ; A lo cancela con un salto
    dec slide_timer
    bne @push
    beq @stop
@roof:                    ; bajo techo cuenta, pero ni se agota ni deja saltar
    lda slide_timer
    cmp #2
    bcc @push
    dec slide_timer
@push:
    lda #<SLIDE_VEL
    sta pvx
    lda #>SLIDE_VEL
    sta pvx+1
    lda facing
    beq @eat
    lda #<(-SLIDE_VEL)
    sta pvx
    lda #>(-SLIDE_VEL)
    sta pvx+1
@eat:
    lda pressed
    and #$7F              ; quita BTN_A: que no salte
    sta pressed
    rts
@stop:
    lda #0
    sta slide_timer
    jsr ceiling
    lda #0
    rol a
    sta duck
    rts

; C=1 si de pie chocaria con el techo.
ceiling:
    lda py
    sta cy
    lda py+1
    sta cy+1
    jmp probe_head

player_horizontal:
    lda hurt_timer        ; durante el retroceso no hay control
    ora slide_timer       ; y en el derrape y la embestida la velocidad es fija
    ora dash
    bne @fixed
    jsr suit_horizontal   ; C=1: nada o vuela
    bcc @pad
@fixed:
    rts
@pad:
    lda buttons
    and #BTN_LEFT|BTN_RIGHT
    cmp #BTN_RIGHT
    beq @right
    cmp #BTN_LEFT
    beq @left
@brake:
    lda run_timer         ; sin dirección, o agachada: frena, y la carrera se pierde poco a poco
    beq @still
    dec run_timer
@still:
    lda #0
    sta tmp
    sta tmp+1
    ldx #AIR_DECEL
    lda grounded
    beq @go
    ldx #DECEL
    jsr on_ice
    bcc @go
    ldx #ICE_DECEL
    bne @go
@right:
    lda #0
    sta facing
    lda duck
    bne @brake
    jsr max_speed
    jmp @held
@left:
    lda #1
    sta facing
    lda duck
    bne @brake
    jsr max_speed
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
    sta tmp+1
@held:
    ldx #ACCEL
    lda pvx
    ora pvx+1
    beq @count
    lda pvx+1
    eor tmp+1
    bpl @count
    ldx #TURN             ; cambia de sentido: frena más fuerte
    jsr on_ice
    bcc @grip
    ldx #ICE_TURN
@grip:
    lda #0
    sta run_timer
@count:
    lda grounded
    beq @go
    lda run_timer
    cmp #RUN_DELAY+RUN_GRACE
    bcs @go
    inc run_timer
@go:
    stx tmp+2
    jmp approach_vx
@done:
    rts

; C=1 si patina: hielo bajo los pies, y no lleva FIRE. Conserva X.
on_ice:
    lda voice
    cmp #V_FIRE
    clc
    beq @done
    lda floor
    cmp #K_ICE
    beq @done             ; C=1
    clc
@done:
    rts

; tmp = velocidad tope: andar, o correr tras RUN_DELAY cuadros seguidos. En el agua no se corre.
max_speed:
    lda lifted            ; tras el impulso de BREEZE casi no avanza
    beq @free
    ldx #<BREEZE_MAX
    ldy #>BREEZE_MAX
    lsr a                 ; C=0: el impulso ha sido ya cayendo
    bcs @lifted
    ldx #<BREEZE_SLOW
    ldy #>BREEZE_SLOW
@lifted:
    stx tmp
    sty tmp+1
    rts
@free:
    lda wet
    bne @walk
    lda run_timer
    cmp #RUN_DELAY
    bcs @run
@walk:
    lda #<WALK_MAX
    sta tmp
    lda #>WALK_MAX
    sta tmp+1
    rts
@run:
    lda #<RUN_MAX
    sta tmp
    lda #>RUN_MAX
    sta tmp+1
    rts

; Acerca pvx a tmp (con signo) en pasos de tmp+2.
approach_vx:
    lda pvx
    cmp tmp
    lda pvx+1
    sbc tmp+1
    bvc @c1
    eor #$80
@c1:
    bmi @up
    lda pvx
    sec
    sbc tmp+2
    sta pvx
    lda pvx+1
    sbc #0
    sta pvx+1
    lda pvx
    cmp tmp
    lda pvx+1
    sbc tmp+1
    bvc @c2
    eor #$80
@c2:
    bmi @snap
    rts
@up:
    lda pvx
    clc
    adc tmp+2
    sta pvx
    lda pvx+1
    adc #0
    sta pvx+1
    lda tmp
    cmp pvx
    lda tmp+1
    sbc pvx+1
    bvc @c3
    eor #$80
@c3:
    bmi @snap
    rts
@snap:
    lda tmp
    sta pvx
    lda tmp+1
    sta pvx+1
    rts

player_jump:
    lda pressed
    and #BTN_A
    beq @nobuffer
    lda #9                ; el salto se recuerda 8 cuadros antes de tocar suelo
    sta jumpbuf
@nobuffer:
    lda grounded
    beq @nocoyote
    lda #7                ; y se permite 6 cuadros después de salir del borde
    sta coyote
@nocoyote:
    lda jumpbuf
    beq @nojump
    lda coyote
    beq @nojump
    lda hurt_timer
    bne @nojump
    ldx #<(-JUMP_VEL)
    lda #>(-JUMP_VEL)
    ldy wet
    beq @dry
    ldx #<(-WET_JUMP)
    lda #>(-WET_JUMP)
@dry:
    stx pvy
    sta pvy+1
    lda #0
    sta grounded
    sta coyote
    sta jumpbuf
    lda #SFX_JUMP
    jsr play_sfx
    jsr suit_jump         ; LEAP y TIDE cambian este salto
    jmp @timers
@nojump:
    jsr suit_press        ; una A en el aire que usa el traje
@timers:
    lda jumpbuf
    beq @c
    dec jumpbuf
@c:
    lda coyote
    beq @variable
    dec coyote
@variable:
    jsr suit_vertical     ; C=1: nadando o volando no pesa
    bcc @weighs
    rts
@weighs:
    lda hurt_timer        ; el retroceso no es un salto, ni una corriente de aire: soltar A no los recorta
    ora lift
    ora lifted            ; ni el impulso de BREEZE
    bne gravity
    lda buttons           ; soltar A acorta el salto
    and #BTN_A
    bne gravity
    lda pvy+1
    bpl gravity
    lda pvy
    cmp #<(-JUMP_CUT)
    lda pvy+1
    sbc #>(-JUMP_CUT)
    bpl gravity
    lda #<(-JUMP_CUT)
    sta pvy
    lda #>(-JUMP_CUT)
    sta pvy+1
gravity:
    lda lift
    bne @lift
@fall:
    ldx #GRAVITY
    ldy #GRAV_FALL
    lda wet
    beq @dry
    ldx #WET_GRAVITY
    ldy #WET_FALL
@dry:
    lda pvy+1
    bmi @rising
    tya
    tax
@rising:
    txa
    clc
    adc pvy
    sta pvy
    lda pvy+1
    adc #0
    sta pvy+1
    bmi @done
    ldx #<TERMINAL
    ldy #>TERMINAL
    lda wet
    beq @glide
    ldx #<WET_TERMINAL
    ldy #>WET_TERMINAL
@glide:
    lda voice             ; con WIND y A apretada planea
    cmp #V_WIND
    bne @limit
    lda buttons
    and #BTN_A
    beq @limit
    lda hurt_timer
    ora dead_timer
    bne @limit
    ldx #<GLIDE
    ldy #>GLIDE
@limit:
    stx tmp
    sty tmp+1
    lda pvy
    cmp tmp
    lda pvy+1
    sbc tmp+1
    bmi @done
    stx pvy
    sty pvy+1
@done:
    rts
@lift:                    ; una corriente de aire: sube cada vez más, hasta LIFT_VEL
    lda pvy
    cmp #<(-LIFT_VEL)
    lda pvy+1
    sbc #>(-LIFT_VEL)
    bmi @fall             ; ya sube más deprisa, por un salto
    lda pvy
    sec
    sbc #$50
    sta pvy
    lda pvy+1
    sbc #0
    sta pvy+1
    lda pvy
    cmp #<(-LIFT_VEL)
    lda pvy+1
    sbc #>(-LIFT_VEL)
    bpl @done
    lda #<(-LIFT_VEL)
    sta pvy
    lda #>(-LIFT_VEL)
    sta pvy+1
    rts

probe_dy:
    .byte 0, 13, PH-1, DUCK_TOP, 20, PH-1

player_move_x:
    lda pvx               ; lo que anda más lo que la empujan
    clc
    adc push
    sta mvx
    lda pvx+1
    adc push+1
    sta mvx+1
    ora mvx
    bne @move
    jmp @clamp
@move:
    ldx #0
    lda mvx+1
    bpl @positive
    dex
@positive:
    lda px_sub
    clc
    adc mvx
    sta px_sub
    lda px
    adc mvx+1
    sta px
    txa
    adc px+1
    sta px+1
    lda mvx+1
    bmi @edge_left
    lda px
    clc
    adc #PW-1
    sta cx
    lda px+1
    adc #0
    sta cx+1
    jmp @probe
@edge_left:
    lda px
    sta cx
    lda px+1
    sta cx+1
@probe:
    ldx #0
    lda duck
    beq @point
    ldx #3
@point:
    stx tmp+3
    lda py
    clc
    adc probe_dy,x
    sta cy
    lda py+1
    adc #0
    sta cy+1
    bpl @low
    lda #0                ; por encima de la pantalla, las paredes y los techos de la fila 0 siguen
    sta cy
    sta cy+1
@low:
    jsr coll_at
    cmp #COL_SOLID
    beq @hit
    ldx tmp+3
    inx
    cpx #3
    beq @free
    cpx #6
    bne @point
@free:
    jmp @clamp
@hit:
    lda cx
    and #$F0              ; borde izquierdo del tile que frena
    sta cx
    lda mvx+1
    bmi @push_right
    lda cx
    sec
    sbc #PW
    sta px
    lda cx+1
    sbc #0
    sta px+1
    jmp @stop
@push_right:
    lda cx
    clc
    adc #16
    sta px
    lda cx+1
    adc #0
    sta px+1
@stop:
    lda #0
    sta px_sub
    lda pvx+1             ; si la han empujado contra la pared, puede seguir alejándose
    eor mvx+1
    bmi @clamp
    lda #0
    sta pvx
    sta pvx+1
    sta run_timer
@clamp:
    lda px+1
    bmi @min
    lda arena_locked      ; en la arena no se puede salir por la izquierda
    beq @right_limit
    lda cam_x
    clc
    adc #4
    sta tmp
    lda cam_x+1
    adc #0
    sta tmp+1
    lda px
    cmp tmp
    lda px+1
    sbc tmp+1
    bcs @right_limit
    lda tmp
    sta px
    lda tmp+1
    sta px+1
    jmp @halt
@min:
    lda #0
    sta px
    sta px+1
    jmp @halt
@right_limit:
    lda px
    cmp #<(LEVEL_PX-PW-4)
    lda px+1
    sbc #>(LEVEL_PX-PW-4)
    bcc @done
    lda #<(LEVEL_PX-PW-4)
    sta px
    lda #>(LEVEL_PX-PW-4)
    sta px+1
@halt:
    lda #0
    sta pvx
    sta pvx+1
@done:
    rts

player_move_y:
    lda py
    sta old_py
    lda py+1
    sta old_py+1
    ldx #0
    lda pvy+1
    bpl @positive
    dex
@positive:
    lda py_sub
    clc
    adc pvy
    sta py_sub
    lda py
    adc pvy+1
    sta py
    txa
    adc py+1
    sta py+1
    lda pvy+1
    bpl @falling
    lda #0                ; subiendo: solo importa la cabeza
    sta grounded
    sta ride
    lda duck              ; agachada no puede subir: la sonda es la de pie y la metería en el suelo
    bne @crouched
    jsr ceiling
    bcc @done
    lda py
    and #$F0
    clc
    adc #16
    sta py
@halt:
    lda #0
    sta py_sub
    sta pvy
    sta pvy+1
@done:
    rts
@crouched:
    lda old_py
    sta py
    lda old_py+1
    sta py+1
    jmp @halt
@falling:
    lda #0
    sta ride
    jsr solid_feet        ; C=1 si pisa una plataforma o un enemigo congelado
    bcs @stand
    lda py
    clc
    adc #PH
    sta cy
    lda py+1
    adc #0
    sta cy+1
    jsr probe_feet
    bcc @air
    lda grounded
    ora dead_timer
    ora arena_locked      ; en la arena la línea del suelo ya va llena de sprites
    bne @rest
    lda pvy+1             ; solo las caídas fuertes levantan polvo
    cmp #4
    bcc @rest
    lda cy
    pha
    lda cy+1
    pha
    jsr land_dust
    pla
    sta cy+1
    pla
    sta cy
@rest:
    lda cy
    and #$F0
    sec
    sbc #PH
    sta py
    lda cy+1
    sbc #0
    sta py+1
@stand:
    lda #0
    sta py_sub
    sta pvy
    sta pvy+1
    lda #1
    sta grounded
    rts
@air:
    lda #0
    sta grounded
    lda py+1
    bmi @done
    bne @pit
    lda py
    cmp #212
    bcc @done
@pit:
    jmp player_pit

; Dos nubes de polvo a los lados y un golpe sordo.
land_dust:
    lda cy
    and #$F0
    sec
    sbc #16
    sta cy
    lda px
    sec
    sbc #6
    sta cx
    lda px+1
    sbc #0
    sta cx+1
    lda #FX_DUST
    jsr fx_spawn
    lda #8
    jsr probe_x
    lda #FX_DUST
    jsr fx_spawn
    lda #SFX_LAND
    jmp play_sfx

; cx = px + A
probe_x:
    clc
    adc px
    sta cx
    lda px+1
    adc #0
    sta cx+1
    rts

; C=1 si la cabeza (cy) choca con algo sólido.
probe_head:
    lda #1
    jsr probe_x
    jsr coll_at
    cmp #COL_SOLID
    beq @yes
    lda #PW-2
    jsr probe_x
    jsr coll_at
    cmp #COL_SOLID
    beq @yes
    clc
    rts
@yes:
    sec
    rts

; C=1 si hay suelo bajo los pies (cy).
probe_feet:
    lda #1
    jsr probe_x
    jsr coll_at
    jsr floor_class
    bcs @done
    lda #PW-2
    jsr probe_x
    jsr coll_at
    jsr floor_class
@done:
    rts

floor_class:
    cmp #COL_SOLID
    beq @yes
    cmp #COL_PLATFORM
    bne @no
    lda old_py            ; las plataformas solo sostienen a quien venía de arriba
    clc
    adc #PH
    sta tmp+4
    lda old_py+1
    adc #0
    sta tmp+5
    lda cy
    and #$F0
    cmp tmp+4
    lda cy+1
    sbc tmp+5
    bmi @no
@yes:
    sec
    rts
@no:
    clc
    rts

player_pit:
    lda dead_timer
    bne @done
    lda dif               ; en EASY quita 4, sin bajar de 1, y la devuelve al último suelo firme
    cmp #1
    bne pit_fatal
    lda hp
    cmp #5
    bcs player_rescue
    lda #5                ; con 4 o menos le queda 1
    sec
    bcs player_rescue
@done:
    rts

pit_fatal:
    lda #0
    sta hp
    jsr player_die
    lda #0                ; cae sin el salto de la derrota
    sta pvy
    sta pvy+1
    lda #90
    sta dead_timer
    lda hud_dirty
    ora #HUD_D_HP
    sta hud_dirty
    rts

player_rescue:
    sbc #4                ; C=1
    sta hp
    lda hud_dirty
    ora #HUD_D_HP
    sta hud_dirty
    jsr player_dry
    sta pvx
    sta pvx+1
    sta pvy
    sta pvy+1
    sta py+1
    sta hurt_timer
    sta slide_timer
    sta dash
    sta duck
    sta run_timer
    lda safe_x
    sta px
    lda safe_x+1
    sta px+1
    lda safe_y
    sta py
    lda #1
    sta grounded
    lda #90
    sta invuln
    lda py                ; si ese suelo ya no está (hielo derretido), caería sin fin: ahí sí muere
    clc
    adc #PH
    sta cy
    lda #0
    sta cy+1
    lda #2
    jsr probe_x
    jsr coll_at
    bne @ground
    lda #PW-3
    jsr probe_x
    jsr coll_at
    beq pit_fatal
@ground:
    lda #SFX_HURT
    jmp play_sfx

player_hazards:
    lda py
    clc
    adc #PH-1
    sta cy
    lda py+1
    adc #0
    sta cy+1
    lda cy
    and #$0F
    cmp #8                ; las púas ocupan la mitad inferior del metatile
    bcc @done
    lda #2
    jsr probe_x
    jsr coll_at
    cmp #COL_HAZARD
    beq @hurt
    lda #PW-3
    jsr probe_x
    jsr coll_at
    cmp #COL_HAZARD
    bne @done
@hurt:
    lda #8                ; las púas quitan media vida
    jmp player_damage
@done:
    rts

; Lo que quita cada golpe en EASY y en HARD, según lo que quita en NORMAL
dmg_easy: .byte 0, 1, 1, 2, 2, 3, 3, 4, 4
dmg_hard: .byte 0, 2, 3, 5, 6, 8, 9, 11, 12

; A = puntos de vida que quita, 8 como mucho
player_damage:
    ldx #0
; X = elemento del golpe: la voz que lo vence recibe la mitad
player_damage_by:
    sta tmp+6
    lda dead_timer
    ora invuln
    ora dash
    bne @done
    txa
    beq @whole
    ldx voice
    cmp beats,x
    bne @whole
    lda tmp+6
    clc
    adc #1
    lsr a
    sta tmp+6
@whole:
    ldx tmp+6
    ldy dif
    beq @normal
    lda dmg_easy,x
    dey
    beq @scaled
    lda dmg_hard,x
@scaled:
    sta tmp+6
@normal:
    lda hud_dirty
    ora #HUD_D_HP
    sta hud_dirty
    lda hp
    sec
    sbc tmp+6
    bcs @store
    lda #0
@store:
    sta hp
    cmp #0
    beq player_die
    lda #STOP_HURT
    jsr freeze
    lda #24
    sta hurt_timer
    lda #90
    sta invuln
    lda #<(-$0100)        ; retroceso hacia atrás y arriba
    sta pvx
    lda #>(-$0100)
    sta pvx+1
    lda facing
    beq @kick
    lda #0
    sta pvx
    lda #1
    sta pvx+1
@kick:
    lda #<(-$0200)
    sta pvy
    lda #>(-$0200)
    sta pvy+1
    lda #0
    sta grounded
    sta charge
    sta run_timer
    lda #15
    sta p_frame
    lda #SFX_HURT
    jmp play_sfx
@done:
    rts

player_die:
    lda #150
    sta dead_timer
    lda #0
    sta pvx
    sta pvx+1
    sta charge
    sta hurt_timer
    sta shoot_timer
    sta grounded
    sta slide_timer
    sta dash
    sta whirl
    jsr player_dry
    lda #<(-$0300)
    sta pvy
    lda #>(-$0300)
    sta pvy+1
    jsr stop_music
    lda #SFX_DEATH
    jmp play_sfx

player_dying:
    dec dead_timer
    beq @finish
    lda dead_timer
    cmp #50
    bne @physics
    jsr death_sparks
@physics:
    jsr gravity
    jsr player_move_y
    lda #16               ; de rodillas y después tendida
    ldx dead_timer
    cpx #80
    bcs @pose
    lda #17
@pose:
    sta p_frame
    rts
@finish:
    lda boss_state
    cmp #B_DYING
    bcc @respawn
    inc dead_timer        ; doble KO: el jefe también cae, Aria sigue tendida hasta la victoria
    rts
@respawn:
    lda #1
    sta respawn_flag
    rts

player_shooting:
    lda hurt_timer
    bne @reset
    lda slide_timer       ; derrapando no se dispara, pero la carga se conserva
    ora dash
    beq @can
    lda buttons
    and #BTN_B
    bne @hold
    rts
@can:
    lda pressed
    and #BTN_B
    beq @hold
    jsr fire_shot
@hold:
    lda buttons
    and #BTN_B
    beq @release
    lda charge
    cmp charge_full
    bcs @done
    inc charge
    lda surge_timer       ; con Surge carga el doble de rápido
    ora surge_timer+1
    beq @cue
    inc charge
@cue:
    lda charge
    cmp charge_full
    bcs @full
    cmp #CHARGE_SOUND
    bcc @done
    and #$0E              ; 20, 36 y 52: entre medias se oye la música
    cmp #4
    bne @done
    lda #SFX_CHARGE
    jmp play_sfx
@full:
    lda #SFX_READY
    jmp play_sfx
@release:
    lda charge
    cmp charge_full
    bcc @early
    jsr fire_special      ; C=1: aún no puede salir y se guarda la carga
    bcs @done
@reset:
    lda #0
    sta charge
@done:
    rts
@early:
    cmp #CHARGE_SOUND     ; soltó a medias: que la carga no siga sonando
    bcc @reset
    jsr stop_charge_sfx
    jmp @reset

; Aria en el aire: A = su pose (nunca 0).
air_pose:
    lda wet               ; nadando, dos cuadros; volando, la pose de planeo
    beq @air
    lda frame
    and #8
    beq @swim
    lda #30
    rts
@swim:
    lda #29
    rts
@air:
    lda flying
    bne @glide
    lda pvy+1
    bmi @jump
    lda voice             ; con WIND y A apretada, la falda al viento
    cmp #V_WIND
    bne @fall
    lda buttons
    and #BTN_A
    beq @fall
@glide:
    lda #28
    rts
@fall:
    lda #11
    rts
@jump:
    lda #10
    rts

player_animate:
    lda hurt_timer
    beq @notHurt
    lda #15
    jmp @set
@notHurt:
    lda slide_timer
    beq @noSlide
    lda #19
    jmp @set
@noSlide:
    lda dash              ; la embestida es la pose de disparar corriendo
    beq @noDash
    lda #24
    jmp @set
@noDash:
    lda duck
    beq @noDuck
    lda #18
    jmp @set
@noDuck:
    lda shoot_timer
    beq @noShot
    lda grounded
    bne @ground           ; en el suelo decide la velocidad
    lda #13
    bne @setj
@noShot:
    lda grounded
    bne @ground
    jsr air_pose
    bne @set
@ground:
    lda pvx
    sta tmp
    lda pvx+1
    sta tmp+1
    bpl @abs
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
    sta tmp+1
@abs:
    lda tmp+1
    bne @fast
    lda tmp
    cmp #$30
    bcs @walk
    lda shoot_timer
    beq @calm
    lda #12
@setj:
    jmp @set
@calm:
    lda charge
    cmp #CHARGE_SOUND
    bcc @idle
    lda #14
    bne @set
@fast:
    cmp #2
    bcs @run
    lda tmp
    cmp #$80
    bcs @run
@walk:
    lda #7
    jsr tick_anim
    and #3
    clc
    adc #2
    bne @moving
@run:
    lda #5
    jsr tick_anim
    and #3
    clc
    adc #6
@moving:
    ldx shoot_timer       ; mismas piernas, brazos disparando
    beq @set
    clc
    adc #18
    bne @set
@idle:
    lda #32
    jsr tick_anim
    and #1
@set:
    sta p_frame
    rts

; A = cuadros por paso; devuelve el número de paso.
tick_anim:
    sta tmp+2
    inc anim_timer
    lda anim_timer
    cmp tmp+2
    bcc @same
    lda #0
    sta anim_timer
    inc anim_frame
@same:
    lda anim_frame
    rts
