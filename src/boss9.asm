; Echo, el Centinela Carmesí reconstruido: se mueve como Aria y cada 300 cuadros canta la voz que vence a la suya.
; Disparo al pecho (se pasa agachada), derrape y cargado (se saltan) y, en la segunda fase, el especial de la voz que canta.
HIT_X     = 4                     ; de pie
HIT_Y     = 4
HIT_W     = 24
HIT_H     = 44
TOUCH_X   = 5
TOUCH_Y   = 8
TOUCH_W   = 22
TOUCH_H   = 40
TOUCH_DMG = 4
DMG       = 4
LIFE      = 128               ; con 64 el combate perfecto duraba 14 s
CALM_REST = 36
RAGE_REST = 24
CHAIN_REST = 2                ; furiosa: el segundo ataque sale pegado al primero
HARD_REST = 8                 ; en HARD cada golpe quita 6: respira más
EASE_LIFE = 80            ; la vida en EASY y NORMAL, antes de lo que le quita boss_life
EASE_REST = 24            ; cuadros más de descanso en EASY y NORMAL
STAND     = BOSS_FLOOR - 48
MAX_X     = MAX_CAM + 240 - 32
LEFT_END  = <BOSS_MIN_X           ; las x de la arena son su byte bajo
RIGHT_END = <MAX_X
.assert (MAX_CAM & $FF) == 0, "las x de la arena no son su byte bajo"

B_IDLE   = 2
B_AIM    = 3          ; levanta el brazo y dispara
B_SHOT   = 4
B_CROUCH = 5          ; se agacha y derrapa
B_SLIDE  = 6
B_CHARGE = 7          ; brilla y suelta el cargado
B_REST   = 8          ; lo que sigue a cada ataque
B_DWARN  = 9          ; FIRE: embestida
B_DASH   = 10
B_IWARN  = 11         ; ICE: tres esquirlas
B_WWARN  = 12         ; WIND: torbellino
B_WHIRL  = 13
B_TWARN  = 14         ; THUNDER: tres rayos
B_BOLT   = 15
B_VWARN  = 16         ; WATER: ola
B_PREHOP = 17         ; acorralado: salta al otro lado de Aria
B_HOP    = 18
SPECIAL  = $40        ; en pattern: el de la voz que canta

SING_TIME  = 300
SING_WARN  = 40
AIM_TIME   = 24
SHOT_TIME  = 20
CROUCH_TIME = 24
CHARGE_TIME = 45
AGAIN_TIME = 30       ; el segundo cargado
WARN_TIME  = 30
BOLT_TIME  = 16
WHIRL_LIFE = 100
NEAR       = 80       ; distancia entre centros que guarda
FAR        = 120
RUN        = $01C0    ; 1,75 px por cuadro
HOP_EVERY  = 40
DODGE_NEAR = 72
DODGE_UP   = $0500      ; 50 px de alto: pasa por encima de un tiro al pecho
SLIDE_PAST = 40

EB_SHOT  = EB_OWN
EB_BIG   = EB_OWN + 1
EB_SHARD = EB_OWN + 2
EB_WIND  = EB_OWN + 3
EB_BOLT  = EB_OWN + 4
EB_SURF  = EB_OWN + 5

sing_t   = level_vars+0   ; 2 bytes
next_el  = level_vars+2   ; lo que va a cantar
moving   = level_vars+3   ; 1 = corriendo, para el dibujo
walk_sub = level_vars+4
hop_t    = level_vars+5
twice    = level_vars+6   ; 1 = falta el segundo cargado
marks    = level_vars+7   ; la x de los tres rayos
wave_x   = level_vars+10
whirl_i  = level_vars+11  ; hueco de la bala del torbellino, o $FF
aria_c   = level_vars+12  ; centro de Aria, en la arena
echo_c   = level_vars+13  ; y el suyo
chain     = level_vars+14  ; furiosa: 1 = el siguiente va encadenado

; Ataques por turnos, en calma y furiosa: lo nuevo sale lo primero.
pattern:
    .byte B_AIM, B_CROUCH, B_CHARGE, B_AIM, B_CROUCH, B_AIM, B_CHARGE, B_CROUCH
    .byte SPECIAL, B_AIM, B_CROUCH, SPECIAL, B_CHARGE, B_AIM, SPECIAL, B_CROUCH
; el especial de cada elemento; sin voz, dos cargados
specials: .byte B_CHARGE, B_DWARN, B_IWARN, B_WWARN, B_TWARN, B_VWARN
; la voz que vence a la que Aria lleva
counter:  .byte 0, V_WATER, V_FIRE, V_ICE, V_WIND, V_THUNDER
; sprites 3 por elemento (y al final, el blanco del aviso cuando repite)
dark:     .byte $16, $16, $11, $1A, $18, $02, $10
light:    .byte $30, $27, $31, $2A, $28, $12, $30

bank_start:
    lda #0
    sta boss_elem
    lda #$FF
    sta whirl_i
    lda #LIFE
    ldx dif
    cpx #2                ; HARD
    beq @life
    lda #EASE_LIFE
@life:
    jsr boss_life
    lda #$0C              ; la sala del trono, en penumbra
    jsr boss_sky
    ldx #9
@colors:                  ; los de Aria para su cabeza, y el fondo sin las urnas, con el hielo en el color 2 de bg0
    lda pal_index,x
    tay
    lda pal_value,x
    sta pal_target,y
    sta pal_buf,y
    dex
    bpl @colors
    jsr echo_colors
    lda #<(MAX_X-16)
    sta boss_x
    lda #>(MAX_X-16)
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    rts
pal_index: .byte 25, 26, 27, 1, 2, 3, 9, 10, 11, 29
pal_value: .byte $0F, $16, $37, $16, $2C, $26, $06, $15, $27, $0F

bank_tick:
    lda boss_state
    beq @done
    bmi @off
    cmp #B_INTRO
    beq @run
    jsr sing
@run:
    jsr echo_colors
    jsr positions
    lda boss_state
    jsr @step
    jsr shards
    jmp set_boxes
@off:
    jsr echo_colors
    jsr boss_gravity
    jmp set_boxes
@step:
    asl a
    tax
    lda steps-1,x
    pha
    lda steps-2,x
    pha
@done:
    rts
steps:
    .word b_intro-1, b_idle-1, b_aim-1, b_shot-1, b_crouch-1, b_slide-1, b_charge-1, b_rest-1, b_dwarn-1, b_dash-1
    .word b_iwarn-1, b_wwarn-1, b_whirl-1, b_twarn-1, b_bolt-1, b_vwarn-1, b_prehop-1, b_hop-1

positions:
    lda px
    clc
    adc #PW/2
    sta aria_c
    lda boss_x
    clc
    adc #16
    sta echo_c
    rts

; Cada SING_TIME cuadros canta; SING_WARN antes elige la voz y el color empieza a parpadear.
sing:
    inc sing_t
    bne @count
    inc sing_t+1
@count:
    lda sing_t+1
    beq @done
    lda sing_t
    cmp #<(SING_TIME-SING_WARN)
    bne @sing
    ldx voice             ; con un traje, voice es CRIMSON
    lda counter,x
    sta next_el
    lda #SFX_ALERT
    jmp play_sfx
@sing:
    cmp #<SING_TIME
    bne @done
    lda #0
    sta sing_t
    sta sing_t+1
    lda next_el
    sta boss_elem
    lda #SFX_PIPE
    jmp play_sfx
@done:
    rts
.assert >(SING_TIME-SING_WARN) == 1, "el aviso pasa de 256 cuadros"

; C=1 mientras avisa que va a cantar
warning:
    lda sing_t+1
    beq @no
    lda sing_t
    cmp #<(SING_TIME-SING_WARN)
    rts
@no:
    clc
    rts

echo_colors:
    ldy boss_elem
    jsr warning
    bcc @set
    lda sing_t
    and #4
    bne @set
    ldy next_el
    cpy boss_elem
    bne @set
    ldy #6
@set:
    lda dark,y
    cmp pal_target+30
    bne @write
    lda light,y
    cmp pal_target+31
    beq @done
@write:
    lda dark,y
    sta pal_target+30
    sta pal_buf+30
    lda light,y
    sta pal_target+31
    sta pal_buf+31
    lda #1
    sta pal_dirty
@done:
    rts

; Las dos cajas según la postura.
set_boxes:
    ldx #7
    lda boss_state
    cmp #B_CROUCH
    beq @low
    cmp #B_PREHOP
    beq @low
    cmp #B_DWARN
    beq @low
    ldx #15
    cmp #B_CROUCH
    beq @low
    cmp #B_SLIDE
    beq @copy
    ldx #23
    cmp #B_DASH
    beq @copy
    ldx #7
    bne @copy
@low:
    ldx #31
@copy:
    ldy #7
@each:
    lda boxes,x
    sta boss_hit,y
    dex
    dey
    bpl @each
    rts
boxes:
    .byte HIT_X, HIT_Y, HIT_W, HIT_H, TOUCH_X, TOUCH_Y, TOUCH_W, TOUCH_H
    .byte 0, 20, 32, 28, 2, 20, 28, 28              ; derrape
    .byte 0, 24, 32, 24, 2, 24, 28, 24              ; embestida
    .byte HIT_X, 16, HIT_W, 32, TOUCH_X, 18, TOUCH_W, 30   ; agachado

; --------------------------------------------------------- reposo: correr, parar y saltar hacia los lados
rest:
    lda #B_IDLE
    sta boss_state
    lda #0
    sta hop_t
    lda boss_rage
    beq @calm
    lda chain
    eor #1
    sta chain
    beq @second
    lda #RAGE_REST
    bne @set
@second:
    lda #CHAIN_REST
    bne @set
@calm:
    lda #CALM_REST
@set:
    cmp #CHAIN_REST
    beq @store
    ldx dif
    cpx #2                ; HARD
    beq @hard
    adc #EASE_REST        ; C=0 tras el cpx
    bne @store
@hard:
    adc #HARD_REST-1      ; C=1 tras el cpx
@store:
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
    jmp rest
@done:
    rts

; C=1 si está en el aire
airborne:
    lda boss_y
    cmp boss_stand
    bne @yes
    lda boss_vy+1
    bmi @yes
    clc
    rts
@yes:
    sec
    rts

b_idle:
    lda #0
    sta moving
    jsr airborne
    bcc @ground
    jsr drift
    jsr boss_gravity
    bcc @air
    lda #0
    sta boss_vx
    sta boss_vx+1
@air:
    jmp countdown
@ground:
    jsr incoming          ; como Aria: salta los disparos que le vienen
    bcc @stay
    jsr leap
    jmp countdown
@stay:
    lda aria_c
    sec
    sbc echo_c            ; C=1: Aria a la derecha
    ldy #0
    bcs @side
    iny
    eor #$FF
    adc #1                ; C=0
@side:                    ; A = distancia, Y = de qué lado está (como boss_dir)
    sta tmp+4
    cmp #NEAR
    bcc @flee
    cmp #FAR+1
    bcs @far
    jsr boss_face
    inc hop_t
    lda hop_t
    cmp #HOP_EVERY
    bcs @little
    jmp countdown
@little:
    lda #0                ; un saltito a un lado o al otro
    sta hop_t
    lda #<(-$0380)
    sta boss_vy
    lda #>(-$0380)
    sta boss_vy+1
    lda tmp+4             ; a menos de 100 px salta hacia atrás; a más, hacia ella
    cmp #100
    lda #0
    rol a                 ; 1 = a más
    eor boss_dir
    bne @right
    lda boss_x            ; pegada a la pared saltaría en el sitio: entonces, al otro lado
    cmp #LEFT_END+16
    bcc @go_right
@go_left:
    lda #$40
    ldx #$FF
    bne @hop
@right:
    lda boss_x
    cmp #RIGHT_END-16
    bcs @go_left
@go_right:
    lda #$C0
    ldx #0
@hop:
    sta boss_vx
    stx boss_vx+1
    jmp countdown
@far:                         ; a quien se queda lejos le ataca antes
    lda boss_timer
    cmp #2
    bcc @chase
    dec boss_timer
@chase:
    sty boss_dir
    jsr run
    jmp countdown
@flee:
    tya
    eor #1
    sta boss_dir
    jsr run
    bcc countdown
    jsr boss_face         ; contra la pared: toma impulso
    lda #B_PREHOP
    sta boss_state
    lda #CROUCH_TIME
    sta boss_timer
    lda #SFX_ALERT_CHARGE
    jmp play_sfx

leap:
    lda #<(-DODGE_UP)
    sta boss_vy
    lda #>(-DODGE_UP)
    sta boss_vy+1
    lda #0
    sta boss_vx
    sta boss_vx+1
    rts

; en el respiro y tras disparar también salta: deja el respiro y vuelve al reposo, que le da la gravedad
dodge:
    jsr incoming
    bcc @done
    jsr rest
    jsr leap
@done:
    rts

; C=1 si un disparo de Aria viene hacia Echo y está a menos de DODGE_NEAR
incoming:
    ldx #MAX_SHOT-1
@shot:
    lda s_type,x
    beq @next
    lda s_xh,x
    cmp #>MAX_CAM
    bne @next
    lda s_x,x
    sec
    sbc echo_c
    ldy #0                ; a su izquierda tiene que ir hacia la derecha
    bcs @after
    eor #$FF
    adc #1
    bne @side
@after:
    iny
@side:
    cmp #DODGE_NEAR
    bcs @next
    tya
    cmp s_dir,x
    bne @next
    sec
    rts
@next:
    dex
    bpl @shot
    clc
    rts

countdown:
    dec boss_timer
    bne @done
    jsr airborne
    bcc attack
    inc boss_timer        ; en el aire no empieza nada
@done:
    rts

attack:
    lda #0
    sta moving
    sta twice
    sta boss_vx
    sta boss_vx+1
    lda boss_rage
    asl a
    asl a
    asl a
    ora boss_attack
    tax
    lda boss_attack
    clc
    adc #1
    and #7
    sta boss_attack
    jsr boss_face
    lda pattern,x
    cmp #SPECIAL
    bne @plain
    ldx boss_elem
    lda specials,x
    cpx #0
    bne @plain
    inc twice
@plain:
    sta boss_state
    cmp #B_AIM
    bne @crouch
    lda #AIM_TIME
    bne @set
@crouch:
    cmp #B_CROUCH
    bne @charge
    lda #CROUCH_TIME
    bne @set
@charge:
    cmp #B_CHARGE
    bne @warn
    lda #CHARGE_TIME
    bne @set
@warn:
    cmp #B_TWARN
    bne @wave
    jsr place_marks
@wave:
    lda boss_state
    cmp #B_VWARN
    bne @time
    lda echo_c            ; la ola sale de la pared que tiene detrás
    cmp aria_c
    lda #240
    bcs @edge
    lda #0
@edge:
    sta wave_x
@time:
    lda #WARN_TIME
@set:
    sta boss_timer
    lda #SFX_CHARGE
    jmp play_sfx

; Corre hacia boss_dir. C=1 si ya está en la pared.
run:
    lda boss_dir
    beq @right
    lda boss_x
    cmp #LEFT_END+1
    bcc @wall
    bcs @go
@right:
    lda boss_x
    cmp #RIGHT_END
    bcs @wall
@go:
    inc moving
    lda walk_sub
    clc
    adc #<RUN
    sta walk_sub
    lda #>RUN
    adc #0
    ldx boss_dir
    beq @move
    eor #$FF
    clc
    adc #1
@move:
    jsr shift
    clc
    rts
@wall:
    sec
    rts

; boss_x += A (con signo), sin salirse de la arena
shift:
    cmp #$80
    bcs @left
    clc
    adc boss_x
    bcs @far
    cmp #RIGHT_END
    bcc @set
@far:
    lda #RIGHT_END
    bne @set
@left:
    clc
    adc boss_x
    bcc @near
    cmp #LEFT_END
    bcs @set
@near:
    lda #LEFT_END
@set:
    sta boss_x
    rts

; suma boss_vx (8.8) a su x
drift:
    lda boss_xsub
    clc
    adc boss_vx
    sta boss_xsub
    lda boss_vx+1
    adc #0
    jmp shift

b_prehop:
    dec boss_timer
    bne @done
    lda aria_c            ; 100 px más allá de Aria
    cmp echo_c
    bcs @right
    sec
    sbc #116
    bcs @target
    lda #LEFT_END
    bne @target
@right:
    clc
    adc #84
    bcc @target
    lda #RIGHT_END
@target:
    cmp #LEFT_END
    bcs @low
    lda #LEFT_END
@low:
    cmp #RIGHT_END
    bcc @high
    lda #RIGHT_END
@high:                    ; vx = distancia * 8 / 256: la cubre en los 32 cuadros que pasa por encima de ella
    ldy #0
    sec
    sbc boss_x
    bcs @positive
    iny
    eor #$FF
    adc #1                ; C=0
@positive:
    sta tmp
    lda #0
    asl tmp
    rol a
    asl tmp
    rol a
    asl tmp
    rol a
    sta boss_vx+1
    lda tmp
    sta boss_vx
    cpy #0
    beq @go
    lda #0
    sec
    sbc boss_vx
    sta boss_vx
    lda #0
    sbc boss_vx+1
    sta boss_vx+1
@go:
    lda #<(-$0600)
    sta boss_vy
    lda #>(-$0600)
    sta boss_vy+1
    lda #B_HOP
    sta boss_state
@done:
    rts

b_hop:
    lda boss_y            ; primero sube: solo avanza cuando sus pies pasan por encima de Aria
    cmp #101
    bcs @rise
    jsr drift
@rise:
    jsr boss_gravity
    bcc @done
    lda #0
    sta boss_vx
    sta boss_vx+1
    jsr boss_face
    jsr rest
    lda #24
    sta boss_timer
@done:
    rts

; --------------------------------------------------------- ataques
; A = cuadros de respiro tras un ataque
pause:
    sta boss_timer
    lda #B_REST
    sta boss_state
    rts

b_rest:
    dec boss_timer
    bne @done
    jmp rest
@done:
    jmp dodge

; A = x en la arena, Y = y, con tmp y tmp+2 puestas -> la bala de tipo X. C=1 y X = su hueco si ha salido.
launch:
    sta cx
    lda #>MAX_CAM
    sta cx+1
    sty cy
    lda #0
    sta cy+1
    txa
    jmp ebullet_spawn

; tmp = vx: A = parte alta, Y = baja, mirando a la derecha; se vuelve hacia boss_dir. Sin vy.
aim_side:
    sta tmp+1
    sty tmp
    lda #0
    sta tmp+2
    sta tmp+3
    lda boss_dir
    beq @done
    lda #0
    sec
    sbc tmp
    sta tmp
    lda #0
    sbc tmp+1
    sta tmp+1
@done:
    rts

; A = dx hacia la izquierda (con signo), Y = hacia la derecha -> A = esa x junto a él, sin salirse
beside:
    ldx boss_dir
    bne @left
    tya
@left:
    cmp #$80
    bcs @negative
    clc
    adc boss_x
    bcc @done
    lda #248
    rts
@negative:
    clc
    adc boss_x
    bcs @done
    lda #0
@done:
    rts

b_aim:
    dec boss_timer
    bne @done
    lda #3                ; 3 px por cuadro, a la altura del pecho
    ldy #0
    jsr aim_side
    lda #<-6
    ldy #30
    jsr beside
    ldx #EB_SHOT
    ldy #BOSS_FLOOR-24
    jsr launch
    lda #SFX_ENEMY_SHOT
    jsr play_sfx
    lda #B_SHOT
    sta boss_state
    lda #SHOT_TIME
    sta boss_timer
@done:
    rts

b_shot:
    dec boss_timer
    bne @done
    jmp rest
@done:
    jmp dodge

b_crouch:
    dec boss_timer
    bne @done
    lda #B_SLIDE
    sta boss_state
    lda #SFX_DASH
    jmp play_sfx
@done:
    rts

; A 3 px por cuadro hasta la pared o 40 px más allá de Aria.
b_slide:
    lda #3
    jsr rush
    bcs @stop
    jsr positions
    lda boss_dir
    bne @left
    lda echo_c
    sec
    sbc aria_c
    bcc @done
    cmp #SLIDE_PAST
    bcs @stop
    rts
@left:
    lda aria_c
    sec
    sbc echo_c
    bcc @done
    cmp #SLIDE_PAST
    bcs @stop
@done:
    rts
@stop:
    lda #16
    jmp pause

; Avanza A px hacia boss_dir. C=1 si ha llegado a la pared.
rush:
    ldx boss_dir
    beq @move
    eor #$FF
    clc
    adc #1
@move:
    jsr shift
    lda boss_x
    ldx boss_dir
    bne @left
    cmp #RIGHT_END
    rts
@left:
    cmp #LEFT_END+1       ; C=0 en la pared
    bcc @wall
    clc
    rts
@wall:
    sec
    rts

b_charge:
    dec boss_timer
    bne @done
    lda #3
    ldy #0
    jsr aim_side
    lda #<-12
    ldy #28
    jsr beside
    ldx #EB_BIG
    ldy #BOSS_FLOOR-17
    jsr launch
    lda #SFX_BLAST
    jsr play_sfx
    lda twice
    beq @rest
    dec twice
    lda #AGAIN_TIME
    sta boss_timer
    jmp boss_face
@rest:
    lda #24
    jmp pause
@done:
    rts

b_dwarn:
    dec boss_timer
    bne @done
    lda #B_DASH
    sta boss_state
    lda #SFX_DASH
    jmp play_sfx
@done:
    rts

b_dash:
    lda #4
    jsr rush
    bcc @done
    lda #12
    sta shake
    lda #30
    jmp pause
@done:
    rts

; Tres esquirlas del techo: sobre Aria y a 48 px a cada lado.
b_iwarn:
    dec boss_timer
    bne @done
    lda #2
@each:
    pha
    tax
    lda shard_dx,x
    jsr near_aria
    ldx #0
    stx tmp
    stx tmp+1
    stx tmp+2
    ldx #3
    stx tmp+3
    ldx #EB_SHARD
    ldy #0
    jsr launch
    pla
    sec
    sbc #1
    bpl @each
    lda #SFX_FREEZE
    jsr play_sfx
    lda #60
    jmp pause
@done:
    rts
shard_dx: .byte <-48, 0, 48

; A = dx con signo desde el centro de Aria -> A = la x (de un dibujo de 8) sin salirse de la arena
near_aria:
    cmp #$80
    bcs @negative
    clc
    adc aria_c
    bcs @high
    sec
    sbc #4
    bcc @low
    cmp #249
    bcc @done
@high:
    lda #248
    rts
@negative:
    clc
    adc aria_c
    bcc @low
    sec
    sbc #4
    bcs @done
@low:
    lda #0
@done:
    rts

; Las esquirlas que llegan al suelo lo hielan un segundo.
shards:
    ldx #MAX_BULLET-1
@each:
    lda e_type,x
    cmp #EB_SHARD
    bne @next
    lda e_y,x
    cmp #BOSS_FLOOR-8
    bcc @next
    lda #0
    sta e_type,x
    lda e_x,x
    clc
    adc #4
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_FLOOR
    sta cy
    lda #0
    sta cy+1
    txa
    pha
    lda #world9.BLOCK_ice
    ldx #15               ; 60 cuadros
    jsr block_temp
    lda #SFX_SHARD
    jsr play_sfx
    pla
    tax
@next:
    dex
    bpl @each
    rts

b_wwarn:
    dec boss_timer
    bne @done
    jsr boss_face
    ldx #0
    stx tmp
    stx tmp+1
    stx tmp+2
    stx tmp+3
    jsr whirl_x
    ldx #EB_WIND
    ldy #BOSS_FLOOR-28
    jsr launch
    bcs @got
    ldx #$FF
@got:
    stx whirl_i
    lda #B_WHIRL
    sta boss_state
    lda #WHIRL_LIFE
    sta boss_timer
    lda #SFX_WHIRL
    jmp play_sfx
@done:
    rts

; A = dónde va el torbellino: 40 px de ancho centrados en él
whirl_x:
    lda boss_x
    sec
    sbc #4
    bcs @done
    lda #0
@done:
    rts

; Avanza un píxel por cuadro con el torbellino alrededor.
b_whirl:
    lda #1
    jsr rush
    ldx whirl_i
    bmi @count
    jsr whirl_x
    sta e_x,x
@count:
    dec boss_timer
    bne @done
    ldx whirl_i
    bmi @end
    lda #0
    sta e_type,x
@end:
    lda #20
    jmp pause
@done:
    rts

; Las tres marcas del suelo: sobre Aria y a 40 px a cada lado.
place_marks:
    ldx #2
@each:
    stx tmp
    lda mark_dx,x
    jsr near_aria
    ldx tmp
    sta marks,x
    dex
    bpl @each
    rts
mark_dx: .byte <-40, 0, 40

b_twarn:
    dec boss_timer
    bne @done
    lda #2
@each:
    pha
    tax
    lda marks,x
    ldx #0
    stx tmp
    stx tmp+1
    stx tmp+2
    stx tmp+3
    ldx #EB_BOLT
    ldy #0
    jsr launch
    bcc @full
    lda #BOLT_TIME+1
    sta e_time,x
@full:
    pla
    sec
    sbc #1
    bpl @each
    lda #8
    sta shake
    lda #SFX_BOLT
    jsr play_sfx
    lda #B_BOLT
    sta boss_state
    lda #BOLT_TIME
    sta boss_timer
@done:
    rts

b_bolt:
    dec boss_timer
    bne @done
    lda #20
    jmp pause
@done:
    rts

b_vwarn:
    dec boss_timer
    bne @done
    lda #2                ; 2,5 px por cuadro, hacia la otra pared
    sta tmp+1
    lda #$80
    sta tmp
    lda wave_x
    beq @go
    lda #<(-$0280)
    sta tmp
    lda #>(-$0280)
    sta tmp+1
@go:
    lda #0
    sta tmp+2
    sta tmp+3
    lda wave_x
    ldx #EB_SURF
    ldy #BOSS_FLOOR-16
    jsr launch
    lda #SFX_SPLASH
    jsr play_sfx
    lda #60
    jmp pause
@done:
    rts

; --------------------------------------------------------- dibujo
bank_draw:
    lda spr_pal
    bmi @pose
    lda #1                ; el golpe: en los colores de los objetos, que sp2 es su cabeza
    sta spr_pal
@pose:
    lda boss_state
    bmi @fallen
    asl a
    tax
    lda shows-1,x
    pha
    lda shows-2,x
    pha
    ldx boss_state
    ldy poses-1,x
    rts
@fallen:
    ldy #MS_boss_crouch
    cmp #B_RAGE
    bne @still
    ldy #MS_boss_sing
    bne shaking
@still:
    jmp paint
shaking:                  ; tiembla cuando avisa
    lda frame
    and #2
    beq body
    inc spr_x
    bne body
    inc spr_x+1
body:
    jsr paint
    jsr warning
    bcc @done
    lda #<-14             ; la nota, encima, mientras toma aire para cantar
    ldy #12
    jsr beside_me
    ldy #MS_echo_note0
    jmp paint
@done:
    rts
show_idle:
    ldy #MS_boss_jump
    jsr airborne
    bcs body
    ldy #MS_boss_idle
    lda moving
    beq body
    ldy #MS_boss_run0
    lda frame
    and #8
    beq body
    ldy #MS_boss_run1
    bne body
; qué se dibuja en cada estado, desde B_INTRO, y con qué postura
shows:
    .word body-1, show_idle-1, shaking-1, body-1, shaking-1, body-1, show_charge-1, body-1, show_dwarn-1, show_dash-1
    .word show_iwarn-1, show_wwarn-1, body-1, show_twarn-1, body-1, show_vwarn-1, shaking-1, body-1
poses:
    .byte MS_boss_jump, MS_boss_idle, MS_boss_shoot, MS_boss_shoot, MS_boss_crouch, MS_boss_slide, MS_boss_shoot, MS_boss_idle
    .byte MS_boss_crouch, MS_boss_slide, MS_boss_sing, MS_boss_sing, MS_boss_sing, MS_boss_sing, MS_boss_sing, MS_boss_sing
    .byte MS_boss_crouch, MS_boss_jump

; A = dy (con signo), Y = dx -> spr a ese sitio de la esquina del jefe
beside_me:
    pha
    sty tmp
    lda boss_x
    clc
    adc tmp
    sta cx
    lda boss_x+1
    adc #0
    sta cx+1
    pla
    clc
    adc boss_y
    sta cy
    lda #0
    sta cy+1
    jmp screen_pos

; A = x en la arena, Y = y
at_arena:
    sta cx
    lda #>MAX_CAM
    sta cx+1
    sty cy
    lda #0
    sta cy+1
    jmp screen_pos

show_charge:              ; tiembla, y el disparo le crece en la mano
    jsr shaking
    lda #<-12
    ldy #28
    jsr beside
    ldy #BOSS_FLOOR-17
    jsr at_arena
    ldy #MS_echo_big0
    lda boss_timer
    cmp #CHARGE_TIME/2
    bcc @grown
    ldy #MS_echo_shot0
@grown:
    lda frame
    and #2
    beq @done
    jmp paint
@done:
    rts

show_dwarn:               ; llamas a sus pies
    jsr shaking
    lda #<-8
    ldy #32
    jsr beside
    jmp flames
show_dash:
    jsr body
    lda #28               ; la estela, detrás
    ldy #<-12
    jsr beside
flames:
    ldy #BOSS_FLOOR-16
    jsr at_arena
    ldy #MS_echo_flame0
    lda frame
    and #4
    beq @paint
    iny
@paint:
    jmp paint

show_twarn:
    jsr body
    lda #2
@each:
    pha
    tax
    lda marks,x
    ldy #BOSS_FLOOR-16
    jsr at_arena
    lda frame
    and #4
    beq @off
    ldy #MS_echo_mark0
    jsr paint
@off:
    pla
    sec
    sbc #1
    bpl @each
    rts

show_iwarn:               ; las tres esquirlas, sobre su cabeza
    jsr body
    lda #2
@each:
    pha
    tax
    lda shard_at,x
    tay
    lda #<-14
    jsr beside_me
    ldy #MS_echo_shard0
    jsr paint
    pla
    sec
    sbc #1
    bpl @each
    rts
shard_at: .byte 0, 12, 24

show_wwarn:
    jsr body
    lda frame
    and #4
    beq @done
    jsr whirl_x
    ldy #BOSS_FLOOR-32
    jsr at_arena
    ldy #MS_echo_whirl0
    jmp paint
@done:
    rts

show_vwarn:               ; la ola asoma por la pared de la que va a salir
    jsr body
    lda wave_x
    ldy #BOSS_FLOOR-16
    jsr at_arena
    lda wave_x
    bne @left
    lda #$40
    sta spr_flip
@left:
    lda frame
    and #4
    beq @done
    ldy #MS_echo_wave0
    jmp paint
@done:
    rts

bullets:
    .byte DMG, 0, 1, 0, 6, 6, 0, MS_echo_shot0
    .byte DMG, 0, 1, 1, 14, 14, BF_ANIM, MS_echo_big0
    .byte DMG, V_ICE, 1, 0, 6, 9, BF_GHOST, MS_echo_shard0
    .byte DMG, V_WIND, 0, 0, 40, 28, BF_GHOST|BF_STAY|BF_ANIM, MS_echo_whirl0
    .byte DMG, V_THUNDER, 1, 0, 6, 176, BF_GHOST|BF_STAY, MS_echo_ray0
    .byte DMG, V_WATER, 0, 2, 16, 14, BF_GHOST|BF_STAY|BF_ANIM|BF_FLIP, MS_echo_wave0
