; CRIMSON REQUIEM: acción y plataformas original para NES.
; Mapper 3 (CNROM): 32 KB de PRG y 4 bancos CHR de 8 KB. Se construye con: python build.py

.include "defs.asm"
.include "../build/gen/constants.asm"

.org $8000
.include "system.asm"
.include "screens.asm"
.include "play.asm"
.include "level.asm"
.include "player.asm"
.include "shots.asm"
.include "objects.asm"
.include "boss.asm"
.include "sprites.asm"
.include "hud.asm"
.include "audio.asm"
.include "../build/gen/data.asm"
.include "../build/gen/audio_data.asm"
.include "../build/gen/level_data.asm"

.org $FFFA
    .word nmi, reset, irq
