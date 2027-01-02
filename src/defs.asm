; Registros, constantes y mapa de memoria.

PPUCTRL   = $2000
PPUMASK   = $2001
PPUSTATUS = $2002
OAMADDR   = $2003
PPUSCROLL = $2005
PPUADDR   = $2006
PPUDATA   = $2007
SQ1_VOL   = $4000
SQ1_SWEEP = $4001
SQ1_LO    = $4002
SQ1_HI    = $4003
SQ2_VOL   = $4004
SQ2_SWEEP = $4005
SQ2_LO    = $4006
SQ2_HI    = $4007
TRI_LIN   = $4008
TRI_LO    = $400A
TRI_HI    = $400B
NOI_VOL   = $400C
NOI_PER   = $400E
NOI_LEN   = $400F
DMC_CTRL  = $4010
OAMDMA    = $4014
APUSTATUS = $4015
JOY1      = $4016
APUFRAME  = $4017
; MMC3: MMC_SEL elige registro (0-5 gráficos, 6 banco de $8000, 7 banco de $A000) y MMC_DATA le da valor
MMC_SEL    = $8000
MMC_DATA   = $8001
MMC_MIRROR = $A000
MMC_WRAM   = $A001
IRQ_LATCH  = $C000
IRQ_RELOAD = $C001
IRQ_OFF    = $E000
IRQ_ON     = $E001
HUD_END    = 30           ; línea tras la que salta la interrupción que separa el marcador

BTN_A      = $80
BTN_B      = $40
BTN_SELECT = $20
BTN_START  = $10
BTN_UP     = $08
BTN_DOWN   = $04
BTN_LEFT   = $02
BTN_RIGHT  = $01

ST_TITLE    = 0
ST_INTRO    = 1
ST_PLAY     = 2
ST_MENU     = 3
ST_GAMEOVER = 4
ST_VICTORY  = 5
ST_MODE     = 6          ; elegir la dificultad
ST_STORY    = 7
ST_SONG     = 8          ; la melodía que guarda la partida
ST_SING     = 9          ; CONTINUE: cantarla de vuelta
ST_BOARD    = 10         ; el tablero de jefes
ST_MAP      = 11         ; y el mapa del nivel oculto

BOARD_SONG = MUS_SELECT
MAP_SONG   = MUS_SCORE

SCR_TITLE    = 0         ; las pantallas que abre el motor, con open_screen
SCR_GAMEOVER = 1
SCR_VICTORY  = 2
SCR_STORY    = 3         ; la intro
SCR_NEXT     = 4         ; lo que sigue a un nivel vencido
SCR_BOARD    = 5         ; el tablero; con los diez jefes vencidos, el mapa
SCR_CARD     = 6         ; el rótulo del nivel `world`, y el nivel
SCR_ENDING   = 7         ; el final: lo abre el jefe de la última etapa

; del 1 al 11, los enemigos y las plataformas (OBJ_W, OBJ_D... OBJ_M): su código está en el banco del nivel
OBJ_CRYSTAL = 12      ; de aquí en adelante, objetos que lleva el motor
OBJ_HEALTH  = 13
OBJ_SURGE   = 14
OBJ_ONEUP   = 15
OBJ_BEACON  = 16
OBJ_PAGE    = 17      ; fragmento de la última página
MAX_OBJ     = 10
MAX_SHOT    = 5       ; 0-2 toques, 3 especial, 4 el cuerpo de Aria cuando ella es el golpe
MAX_BULLET  = 8
MAX_FX      = 6
MAX_TEMP    = 12      ; bloques cambiados por un rato
MAX_QUEUE   = 32      ; columnas por volver a subir (potencia de 2): caben las 31 de las nametables que pueden cambiar a la vez

COL_AIR      = 0
COL_SOLID    = 1
COL_PLATFORM = 2
COL_HAZARD   = 3

; Física en punto fijo 8.8 (píxeles por cuadro)
WALK_MAX  = $0140
RUN_MAX   = $0220
ACCEL     = $30
DECEL     = $28
TURN      = $40
AIR_DECEL = $10
GRAVITY   = $0038
GRAV_FALL = $0058      ; cae mas deprisa de lo que sube
JUMP_VEL  = $04E0
WET_GRAVITY = $1C      ; dentro del agua sube más y cae despacio
WET_FALL    = $2C
WET_JUMP    = $0420
WET_TERMINAL = $0200
GLIDE     = $0100      ; caída con WIND y A apretada
LIFT_VEL  = $0180      ; subida en una corriente de aire
ICE_DECEL = $0A        ; 58 px de patinazo
ICE_TURN  = $14
GUST      = $0140      ; empujones (8.8): ráfaga, ventilador, cinta y corriente de agua
BLOW      = $0300
BELT      = $0100
STREAM    = $00C0
DASH_VEL  = $0400      ; la embestida de FIRE: 24 cuadros, 96 px
DASH_TIME = 24
WHIRL_TIME = 180
ICE_TIME  = 240
FAN_TIME  = 75         ; de 4 en 4 cuadros: 5 segundos
LIVE_ON   = 60         ; el agua electrificada, encendida 1 segundo de cada 3
LIVE_CYCLE = 180
JUMP_CUT  = $0120
TERMINAL  = $0500
RUN_DELAY = 14
RUN_GRACE = 8         ; cuadros sin direccion que no pierden la carrera

PW = 10               ; caja de colisión de Aria
PH = 28
SLIDE_VEL  = $0280    ; 2.5 px por cuadro, como Mega Man 3 y 4
SLIDE_TIME = 26       ; 65 px
DUCK_TOP   = 14       ; agachada, la caja pierde 14 px por arriba y cabe en huecos de 16
PLAY_TOP = 32         ; el campo de juego empieza bajo el HUD
START_LIVES = 3
MAX_TANKS   = 4
S_BREEZE    = 1          ; trajes; el bit n-1 de suits dice si se tiene
S_LEAP      = 2
S_TIDE      = 3
S_WING      = 4
CHARGE_SOUND = 18
SURGE_TIME   = $0200
BREEZE_LATE  = 4         ; hasta esta velocidad de caída aún impulsa
BREEZE_MAX   = $0100     ; lo que puede correr desde el impulso hasta tocar suelo
BREEZE_SLOW  = $0040     ; y si lo ha dado cayendo
LEAP_VEL     = $0826     ; 9 bloques
SWIM_VEL     = $0180     ; TIDE
SWIM_ACCEL   = $20
FLY_VEL      = $0180     ; WING
FLY_TIME     = 12        ; cuadros por unidad de la barra
HINT_TIME    = 150
HINT_FAN     = 5
HINT_W       = 26          ; letras de un aviso (hints.asm)
HINT_TIP     = 7           ; 7 a 10: los consejos del primer nivel
HINT_PAGE    = 11
HINT_OWN     = 12
HINT_LEAVE   = 13
HINT_MENU    = 14          ; 14 a 20: CRIMSON, las cinco voces y el bote
HINT_BOSS    = 21          ; 21 a 34: los jefes
LOW_HP       = 2           ; con esta vida o menos, las celdas parpadean
LOW_WAIT     = 24          ; el aviso suena cuando ya ha acabado el del golpe
STOP_HIT     = 3           ; cuadros que se congela la acción al acertar un cargado o un especial
STOP_HURT    = 4           ; y al recibir daño
FILL_TIME    = 3         ; el bote da un punto cada 3 cuadros
ENERGY_FULL  = 16
SPECIAL_COST = 4
B_INTRO  = 1          ; entra: aún no recibe daño. Del 2 al 127, los estados de cada jefe; el 2, siempre el de reposo
B_RAGE   = $80        ; cambio de fase, a media vida; desde aquí no recibe daño
B_DYING  = $81
B_DEAD   = $82

LEVEL_WIDTH = 192     ; columnas de 16 px; todos los niveles miden lo mismo
LEVEL_PX    = LEVEL_WIDTH*16
MAX_CAM     = LEVEL_PX-256
FINAL_WORLD = 13              ; la etapa IV: donde se reaparece al morir contra el jefe final, delante de su portal
FINAL_X     = $0AB0
FINAL_Y     = 148

; Banco del nivel o del jefe, en $A000: seis entradas y las tablas que declara tools/assets.py
bk_update = $A000     ; X = enemigo: un cuadro de su vida
bk_draw   = $A003     ; X = enemigo: lo dibuja con spr_x, spr_y, spr_flip y spr_pal ya puestos
bk_hit    = $A006     ; X = disparo, Y = enemigo: C=1 si lo resuelve a su manera y no recibe daño
bk_start  = $A009     ; al empezar el nivel o el combate
bk_tick   = $A00C     ; una vez por cuadro
bk_paint  = $A00F     ; dibuja lo que no sean enemigos: el jefe
level_bg        = bank_info+0     ; en un banco de nivel: páginas del fondo y de los enemigos...
level_foes      = bank_info+1
level_song      = bank_info+2
level_spawns    = bank_info+3     ; ...cuántos objetos hay en el mapa...
level_boss      = bank_info+4     ; ...y el banco, los dibujos y la música de su jefe
level_boss_chr  = bank_info+5
level_boss_song = bank_info+6

HUD_D_HP       = 1
HUD_D_LIVES    = 2
HUD_D_CRYSTALS = 4
HUD_D_STATUS   = 8
HUD_D_VOICE    = 16
HUD_D_ALL      = 31
HUD_D_HINT     = 32      ; la línea que enseña a usar el traje

SHOT_NORMAL = 1
SHOT_SURGE  = 2
SHOT_CHARGE = 3       ; el especial de cualquier voz
EB_ORB  = 1
EB_WAVE = 2
EB_OWN  = 3           ; desde aquí, las que declara el banco en `bullets`: 8 bytes cada una, y sus marcas:
BF_GHOST = 1          ; atraviesa paredes
BF_FALL  = 2          ; le pesa
BF_ROLL  = 4          ; al llegar al suelo sigue rodando
BF_ANIM  = 8          ; alterna su dibujo con el siguiente
BF_FLIP  = 16         ; el dibujo mira a la izquierda: se refleja si va a la derecha
BF_STAY  = 32         ; no se gasta al tocar a Aria
BF_POP   = 64         ; un disparo de Aria la revienta
BF_GROUND = 128       ; corre por el suelo: muere contra una pared o donde se acaba
FX_BOOM  = 1
FX_POOF  = 2
FX_SPARK = 3
FX_DUST  = 4

; ---------------------------------------------------------------- página cero
.enum $0000
tmp:          .res 8
ptr:          .res 2
ptr2:         .res 2
lvl_ptr:      .res 2
nmi_ready:    .res 1     ; el bucle principal terminó un cuadro
nmi_count:    .res 1
frame:        .res 1
ppuctrl:      .res 1
ppumask:      .res 1
scroll_x:     .res 1
scroll_nt:    .res 1     ; bit 0, la pantalla de la derecha; bit 1, la de abajo
scroll_y:     .res 1     ; solo en las escenas
nmi_sx:       .res 1     ; scroll ya confirmado, el que usa la NMI
nmi_snt:      .res 1
split_on:     .res 1
ppu_busy:     .res 1     ; el bucle principal escribe en el PPU: la NMI no lo toca
vram_len:     .res 1
vq_y:         .res 1
buttons:      .res 1
prev_buttons: .res 1
pressed:      .res 1
state:        .res 1
state_timer:  .res 1
cam_x:        .res 2
cam_col:      .res 1
view_x:       .res 2     ; la cámara que se ve: cam_x con el temblor
chr_r:        .res 6     ; páginas de gráficos de 1 KB: fondo (2 de 2 KB), Aria, objetos y enemigos (2)
mmc_sel:      .res 1     ; último registro elegido: la NMI lo deja como estaba
prg_a:        .res 1     ; bancos puestos en $8000 y en $A000
prg_b:        .res 1
pal_dirty:    .res 1
fade_lvl:     .res 1
col_pending:  .res 1
col_addr_hi:  .res 1
col_addr_lo:  .res 1
col_attr_hi:  .res 1
col_attr_lo:  .res 1
pc_col:       .res 1
pc_row:       .res 1
pc_i:         .res 1
lv_col:       .res 1
lv_n:         .res 1
rng_seed:     .res 1
lag_count:    .res 1
oam_idx:      .res 1
oam_step:     .res 1     ; salto entre huecos de OAM
oam_left:     .res 1     ; huecos libres
oam_rot:      .res 1     ; primer hueco del grupo rotatorio
respawn_flag: .res 1
spawn_cursor: .res 1
obj_i:        .res 1
obj_draw:     .res 1
shot_i:       .res 1
hud_dirty:    .res 1
; Aria
px_sub:       .res 1
px:           .res 2
py_sub:       .res 1
py:           .res 2
pvx:          .res 2
pvy:          .res 2
old_py:       .res 2
facing:       .res 1     ; 0 derecha, 1 izquierda
grounded:     .res 1
coyote:       .res 1
jumpbuf:      .res 1
run_timer:    .res 1
anim_timer:   .res 1
anim_frame:   .res 1
p_frame:      .res 1
hurt_timer:   .res 1
invuln:       .res 1
shoot_timer:  .res 1
charge:       .res 1
dead_timer:   .res 1
hp:           .res 1
lives:        .res 1
fallen:       .res 1     ; 1 = ya ha muerto en este nivel: las cápsulas dejan de dar vidas
crystals:     .res 1
total_crystals: .res 1
surge_timer:  .res 2
checkpoint:   .res 1
; jefe
boss_state:   .res 1
boss_x:       .res 2
boss_y:       .res 2
boss_ysub:    .res 1
boss_vy:      .res 2
boss_hp:      .res 1
boss_timer:   .res 1
boss_flash:   .res 1
boss_dir:     .res 1
boss_attack:  .res 1
arena_locked: .res 1
shake:        .res 1
; dibujo
spr_x:        .res 2
spr_y:        .res 2
spr_flip:     .res 1
spr_pal:      .res 1     ; $FF = paleta propia del sprite
ms_w:         .res 1
; colisiones
cx:           .res 2
cy:           .res 2
a_x:          .res 2
a_y:          .res 2
a_w:          .res 1
a_h:          .res 1
b_x:          .res 2
b_y:          .res 2
b_w:          .res 1
b_h:          .res 1
ov_t:         .res 2
; sonido
mus_ptr:      .res 8
sfx_ptr:      .res 4
snd_ptr:      .res 2
snd_tmp:      .res 2
duck:         .res 1     ; 1 = caja baja
slide_timer:  .res 1     ; cuadros de derrape que quedan
boss_rage:    .res 1     ; 1 = segunda fase
world:        .res 1     ; nivel actual, desde 0
spawn_end:    .res 1     ; cuántos objetos tiene el nivel
col_ptr:      .res 2     ; columna que se está preparando
boss_xsub:    .res 1
boss_vx:      .res 2     ; velocidad del salto (8.8, con signo)
; lo que se conserva entre niveles
voice:        .res 1     ; voz puesta: V_CRIMSON, V_FIRE...
energy:       .res 1     ; 0 a 16
reach:        .res 1     ; niveles vencidos en orden (el más alto al que se ha llegado, desde 0), hasta 14
voice_count:  .res 1     ; esto sale de reach: voces para elegir, vida máxima y cuadros de carga
max_hp:       .res 1
charge_full:  .res 1
all_voices:   .res 1     ; 1 = la melodía secreta: las seis desde el principio
dif:          .res 1     ; 0 NORMAL, 1 EASY, 2 HARD
pages:        .res 1     ; fragmentos de la última página: bit 0 = el del nivel 2
; Aria y lo que la rodea
dash:         .res 1     ; cuadros que quedan de embestida
whirl:        .res 1     ; y de torbellino
env:          .res 1     ; efecto (K_x) del bloque a la altura del pecho...
legs:         .res 1     ; ...de las piernas...
floor:        .res 1     ; ...y del suelo que pisa
wet:          .res 1     ; 1 = dentro del agua
lift:         .res 1     ; 1 = una corriente de aire la sube
push:         .res 2     ; lo que la empujan (8.8)
mvx:          .res 2     ; pvx + push
ride:         .res 1     ; el objeto que la lleva, más 1
fan_timer:    .res 1     ; ventiladores parados, de 4 en 4 cuadros
live_timer:   .res 1     ; ciclo del agua electrificada
shot_k:       .res 1     ; voz*2 + especial, del disparo que se está moviendo
hit_i:        .res 1     ; el enemigo al que está dando
.assert * <= $0100, "página cero llena"
.ende

oam = $0200

.enum $0300
vram_buf:     .res 96
pal_buf:      .res 32
pal_target:   .res 32
col_buf_l:    .res 26
col_buf_r:    .res 26
col_attr:     .res 7
col_slot:     .res 32    ; qué columna del nivel hay en cada columna de las nametables
.assert * <= $0400, "página $03 llena"
.ende

.enum $0400              ; todo lo de esta página se borra al empezar el nivel
o_type:  .res MAX_OBJ
o_x:     .res MAX_OBJ
o_xh:    .res MAX_OBJ
o_xsub:  .res MAX_OBJ
o_y:     .res MAX_OBJ
o_hp:    .res MAX_OBJ
o_dir:   .res MAX_OBJ
o_timer: .res MAX_OBJ
o_flash: .res MAX_OBJ
o_spawn: .res MAX_OBJ
o_base:  .res MAX_OBJ
o_state: .res MAX_OBJ    ; lo que quiera cada enemigo; al aparecer, 0
o_elem:  .res MAX_OBJ    ; su elemento: al aparecer, el de su tipo
o_ice:   .res MAX_OBJ    ; cuadros que le quedan congelado
o_solid: .res MAX_OBJ    ; 1 = se puede pisar por arriba; 2 = solo mientras esté congelado
s_type:  .res MAX_SHOT   ; disparos de Aria
s_x:     .res MAX_SHOT
s_xh:    .res MAX_SHOT
s_y:     .res MAX_SHOT
s_dir:   .res MAX_SHOT
s_xsub:  .res MAX_SHOT
s_ysub:  .res MAX_SHOT
s_vyl:   .res MAX_SHOT
s_vyh:   .res MAX_SHOT
s_time:  .res MAX_SHOT
s_hit:   .res MAX_SHOT   ; a quién ha dado ya: objetos 0 a 7...
s_hith:  .res MAX_SHOT   ; ...8, 9 y, en el bit 2, el jefe
f_type:  .res MAX_FX     ; efectos
f_x:     .res MAX_FX
f_xh:    .res MAX_FX
f_y:     .res MAX_FX
f_timer: .res MAX_FX
tips:        .res 1      ; consejos del primer nivel ya dichos
low_t:       .res 1      ; con poca vida, cuadros hasta que suena; $80 = ya sonó
hud_elem:    .res 1      ; elemento del jefe que enseña el marcador
stop_t:      .res 1      ; cuadros que quedan de acción congelada
stop_keys:   .res 1      ; lo pulsado mientras tanto, para no perderlo
weak_hit:    .res 1      ; 1 = el golpe que se calcula es a su punto débil
.assert * <= $0500, "página $04 llena"
.ende

.enum $0500
spawn_state: .res MAX_SPAWNS    ; 0 libre, 1 activo, 2 eliminado (vuelve al salir de rango), 3 recogido
e_type:  .res MAX_BULLET ; balas enemigas; desde aquí, la página se borra al empezar el nivel
e_x:     .res MAX_BULLET
e_xh:    .res MAX_BULLET
e_xsub:  .res MAX_BULLET
e_y:     .res MAX_BULLET
e_ysub:  .res MAX_BULLET
e_vxl:   .res MAX_BULLET
e_vxh:   .res MAX_BULLET
e_vyl:   .res MAX_BULLET
e_vyh:   .res MAX_BULLET
e_time:  .res MAX_BULLET ; cuadros que le quedan; 0 = sin límite
o_ysub:  .res MAX_OBJ    ; para el movimiento de los enemigos: fracción de y y velocidades (8.8)
o_vxl:   .res MAX_OBJ
o_vxh:   .res MAX_OBJ
o_vyl:   .res MAX_OBJ
o_vyh:   .res MAX_OBJ
o_aux:   .res MAX_OBJ    ; otra variable a su gusto; al aparecer una plataforma, su número
col_queue: .res MAX_QUEUE  ; columnas cambiadas que esperan su turno para subir
.assert * <= $0600, "página $05 llena"
.ende

.enum $0700              ; también se borra al empezar el nivel
boss_elem:   .res 1      ; elemento del jefe
boss_half:   .res 1      ; puntos por media celda de su barra
boss_rage_at: .res 1     ; se enfurece cuando su vida baja de aquí
boss_hit:    .res 8      ; sus dos cajas (dx, dy, ancho, alto): la que recibe daño y la que lo hace. Copia de las de su banco, que las cambia con la postura
boss_touch:  .res 1      ; lo que quita al tocarlo
boss_stand:  .res 1      ; su y en el suelo
boss_by:     .res 1      ; con qué se le ha dado el último golpe: voz*2, +1 si es el especial
gust_dir:    .res 1      ; ráfagas K_GUST_LEVEL: 0 calma, 1 a la derecha, 2 a la izquierda. La pone el nivel
grates_own:  .res 1      ; 1 = el nivel abre sus rejas; el motor solo enciende los conductores
lit_col:     .res 1      ; último conductor encendido (0 = ninguno desde que el nivel lo borró)
lit_row:     .res 1
safe_x:      .res 2      ; último suelo firme, para EASY
safe_y:      .res 1
safe_n:      .res 1
bolt_timer:  .res 1      ; rayos de THUNDER a la vista
bolt_x:      .res 3
bolt_xh:     .res 3
bolt_y:      .res 3
queue_in:    .res 1
queue_out:   .res 1
tb_time:     .res MAX_TEMP   ; bloques cambiados por un rato: cuadros/4, posición y lo que había
tb_lo:       .res MAX_TEMP
tb_hi:       .res MAX_TEMP
tb_old:      .res MAX_TEMP
menu_col:    .res 1      ; columna del nivel donde empieza la ventana
menu_step:   .res 1      ; 0 a 5 abriendo, 6 abierta, 7 a 12 cerrando
menu_sel:    .res 1      ; dónde está la flecha: 0 a 5 voces, 6 a 9 trajes, 10 el bote
menu_voice:  .res 1      ; la voz y el traje que llevaba al abrir
menu_suit:   .res 1
filling:     .res 1      ; 1 = un bote está llenando la vida
fill_t:      .res 1
hint_t:      .res 1      ; cuadros que quedan del aviso de la segunda línea
hint_n:      .res 1      ; cuál: 1 a 4, cómo se usa el traje; HINT_FAN, con qué se para un ventilador
; lo que hacen los trajes
lifted:      .res 1      ; BREEZE ya ha impulsado en este salto: 1 subiendo, 2 cayendo
jump_y:      .res 1      ; la y del último suelo
leapt:       .res 1      ; 1 = este salto ha sido de LEAP, hasta pisar suelo
flying:      .res 1      ; 1 = WING en vuelo
fly_t:       .res 1
kick:        .res 1      ; 1 = TIDE en un impulso de A: manda la gravedad hasta que deja de subir
grace:       .res 1      ; cuadros desde que nadaba en los que A todavía impulsa
puff_t:      .res 1      ; la ráfaga de BREEZE: cuadros y sitio
puff_x:      .res 2
puff_y:      .res 1
bub_clock:   .res 1
bub_t:       .res 1      ; la burbuja de TIDE: cuadros y sitio
bub_x:       .res 2
bub_y:       .res 1
boss_more:   .res 1      ; 1 = al vaciarse su barra no cae: cambia de fase y tiene otra (la pone el banco)
white:       .res 1      ; 1 = Aria canta con todas las voces: blanca, pega doble y su barra no baja (la pone el banco del jefe)
boss_tint:   .res 1      ; color del cielo de la furia
.assert * <= $0780, "la página $07 invade lo que es de los niveles"
.ende

level_vars = $0780       ; 128 bytes para el código del nivel o del jefe: a cero al empezar cada uno

; RAM del cartucho: el nivel que se está jugando, copiado de su banco
level_ram   = $6000   ; 192 columnas de 16 bytes: 13 bloques y 3 libres
mt_tl       = $6C00   ; por bloque: sus cuatro dibujos, su paleta y su colisión
mt_tr       = $6C80
mt_bl       = $6D00
mt_br       = $6D80
mt_pal      = $6E00
mt_coll     = $6E80
spawn_col   = $6F00   ; objetos del mapa: columna, fila, tipo y parámetro
spawn_row   = $6F40
spawn_type  = $6F80
spawn_param = $6FC0
mt_kind     = $7000   ; por bloque: su efecto (K_x), 0 si no tiene
spawn_kept  = $7080   ; lo recogido en la etapa, mientras hay una arena prestada

.enum $0600
mus_on:       .res 1
mus_now:      .res 1     ; la última canción puesta; $FF = ninguna
mus_bank:     .res 1
mus_paused:   .res 1
mus_tempo:    .res 1
mus_tick:     .res 1
; el reloj de la música: sale del mismo contador que lo que suena
mus_beat:     .res 1     ; paso del compás, 0 a 15
mus_bar:      .res 1     ; compás, 0 a 255
mus_frame:    .res 1     ; cuadro del compás: de 0 a 16*mus_tempo-1
mus_wait:     .res 4
mus_inst:     .res 4
mus_vol:      .res 4
mus_decay:    .res 4
mus_note:     .res 4     ; $80 = silencio
mus_new:      .res 4
mus_start:    .res 8
sq2_hi:       .res 1
sfx_on:       .res 2     ; 0 pulso 2, 1 ruido
sfx_prio:     .res 2
sfx_first:    .res 1
snd_lock:     .res 1
tv_pal:       .res 1     ; 1 = consola de 50 Hz (PAL o Dendy)
tv_skip:      .res 1
mus_mute:     .res 1     ; canales callados de la música: bit 0 pulso 1, bit 1 pulso 2, bit 3 ruido
; lo que se conserva entre niveles y en la contraseña (esta página no se borra al empezar un nivel)
suit:         .res 1     ; traje puesto: 0 ninguno, S_BREEZE... Con un traje, voice es V_CRIMSON
suits:        .res 1     ; los que tiene: bit 0 BREEZE (siempre), 1 LEAP, 2 TIDE, 3 WING
tanks:        .res 1     ; botes de vida guardados, de 0 a MAX_TANKS
finale:       .res 1     ; 1 = la melodía que viene es la de un final: Start vuelve al título
unveil:       .res 1     ; 1 = se acaba de vencer por primera vez: el tablero o el mapa lo enseñan
open_levels:  .res 1     ; LEVEL_COUNT: los que se ven en el tablero (las pruebas lo suben para ver lo que vendrá)
boss_weak:    .res 1     ; 1 = al jefe solo le hiere la voz que vence a boss_elem; el motor suma 1 si se le da con otra
boss_part:    .res 1     ; 1 = el jefe 10 va por su segunda barra (se vuelve ahí al morir, y se olvida al salir del nivel) o el 14 por su tercera fase (se olvida al morir)
; los portales de la etapa IV, que llevan a la arena de otro nivel (arena_borrow)
loan:         .res 1     ; el nivel prestado, de 1 a 9; 0 = ninguno. world sigue siendo la etapa
sealed:       .res 2     ; puertas con el jefe ya vencido: bit 0 = el del nivel 1, byte 1 bit 0 = el del 9. Se olvidan al entrar de nuevo
at_door:      .res 1     ; 1 = al empezar, Aria sale de door_x, door_y y no de la baliza
door_x:       .res 2
door_y:       .res 1
.ende
