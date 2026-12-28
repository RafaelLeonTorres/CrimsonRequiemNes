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
ST_PAUSE    = 3
ST_GAMEOVER = 4
ST_VICTORY  = 5

OBJ_WALKER  = 1
OBJ_DRONE   = 2
OBJ_TURRET  = 3
OBJ_GUARD   = 4       ; con escudo: solo lo rompe el disparo cargado
OBJ_CRYSTAL = 5       ; del 5 en adelante son objetos recogibles
OBJ_HEALTH  = 6
OBJ_SURGE   = 7
OBJ_ONEUP   = 8
OBJ_BEACON  = 9
MAX_OBJ     = 10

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
MAX_HP      = 16
START_LIVES = 3
CHARGE_SOUND = 18
CHARGE_FULL  = 60
SURGE_TIME   = $0200

BOSS_HP = 48
B_INTRO  = 1
B_IDLE   = 2
B_SHOOT  = 3
B_SHOCK  = 4
B_WARN   = 5
B_CHARGE = 6
B_LEAP   = 7          ; salto hacia Aria: se pasa por debajo derrapando
B_RAGE   = 8          ; cambio de fase, a media vida; desde aquí no recibe daño
B_DYING  = 9
B_DEAD   = 10

HUD_D_HP       = 1
HUD_D_LIVES    = 2
HUD_D_CRYSTALS = 4
HUD_D_STATUS   = 8
HUD_D_ALL      = 15

SHOT_NORMAL = 1
SHOT_SURGE  = 2
SHOT_CHARGE = 3
EB_ORB  = 1
EB_WAVE = 2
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
scroll_nt:    .res 1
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
chr_bank:     .res 1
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
world:        .res 1     ; 0 bosque, 1 catedral
map_lo:       .res 2     ; mapa del mundo: un puntero a col_pool por columna
map_hi:       .res 2
spawn_first:  .res 1     ; tramo de la lista de objetos que es de este mundo
spawn_end:    .res 1
col_ptr:      .res 2     ; columnas que se están preparando
col_ptr2:     .res 2
boss_xsub:    .res 1
boss_vx:      .res 2     ; velocidad del salto (8.8, con signo)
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
o_state: .res MAX_OBJ    ; dron: 0 patrulla, 1 avisa, 2 baja, 3 sube; guardián: 1 con escudo
s_type:  .res 4          ; disparos de Aria: 0-2 normales, 3 cargado
s_x:     .res 4
s_xh:    .res 4
s_y:     .res 4
s_dir:   .res 4
e_type:  .res 5          ; balas enemigas
e_x:     .res 5
e_xh:    .res 5
e_xsub:  .res 5
e_y:     .res 5
e_ysub:  .res 5
e_vxl:   .res 5
e_vxh:   .res 5
e_vyl:   .res 5
e_vyh:   .res 5
f_type:  .res 6          ; efectos
f_x:     .res 6
f_xh:    .res 6
f_y:     .res 6
f_timer: .res 6
.assert * <= $0500, "página $04 llena"
.ende

.enum $0500
spawn_state: .res 128    ; 0 libre, 1 activo, 2 eliminado (vuelve al salir de rango), 3 recogido
.ende

.enum $0600
mus_on:       .res 1
mus_paused:   .res 1
mus_tempo:    .res 1
mus_tick:     .res 1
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
.ende
