#!/usr/bin/env python3
"""Ejecuta la ROM sin ventana en un núcleo libretro de NES, con acceso a la RAM (la de la consola y la del cartucho) por nombre.

    emu = Emu("fceumm", rom, symbols)
    emu.run(60); emu.run(30, "RIGHT", "A"); emu["px", 2]; emu.screenshot("x.png")

Los núcleos se buscan en la variable NES_CORES o en las instalaciones habituales de RetroArch.
"""
import ctypes as ct
import os
from pathlib import Path

CORE_DIRS = [os.environ.get("NES_CORES", ""),
             os.path.expandvars(r"%APPDATA%\EmuDeck\Emulators\RetroArch\cores"),
             r"C:\Program Files (x86)\Steam\steamapps\common\RetroArch\cores",
             r"C:\RetroArch-Win64\cores"]
BUTTONS = {"B": 0, "SELECT": 2, "START": 3, "UP": 4, "DOWN": 5, "LEFT": 6, "RIGHT": 7, "A": 8}


def find_core(name):
    for d in CORE_DIRS:
        for ext in ("dll", "so"):         # .so, en Linux: basta con poner su carpeta en NES_CORES
            p = Path(d) / f"{name}_libretro.{ext}" if d else None
            if p and p.exists():
                return p
    return None


class GameInfo(ct.Structure):
    _fields_ = [("path", ct.c_char_p), ("data", ct.c_void_p), ("size", ct.c_size_t), ("meta", ct.c_char_p)]


class Variable(ct.Structure):
    _fields_ = [("key", ct.c_char_p), ("value", ct.c_char_p)]


class MemoryDescriptor(ct.Structure):
    _fields_ = [("flags", ct.c_uint64), ("ptr", ct.c_void_p), ("offset", ct.c_size_t), ("start", ct.c_size_t),
                ("select", ct.c_size_t), ("disconnect", ct.c_size_t), ("len", ct.c_size_t), ("space", ct.c_char_p)]


class MemoryMap(ct.Structure):
    _fields_ = [("items", ct.POINTER(MemoryDescriptor)), ("count", ct.c_uint)]


ENV = ct.CFUNCTYPE(ct.c_bool, ct.c_uint, ct.c_void_p)
VIDEO = ct.CFUNCTYPE(None, ct.c_void_p, ct.c_uint, ct.c_uint, ct.c_size_t)
AUDIO = ct.CFUNCTYPE(None, ct.c_int16, ct.c_int16)
BATCH = ct.CFUNCTYPE(ct.c_size_t, ct.POINTER(ct.c_int16), ct.c_size_t)
POLL = ct.CFUNCTYPE(None)
STATE = ct.CFUNCTYPE(ct.c_int16, ct.c_uint, ct.c_uint, ct.c_uint, ct.c_uint)


class Emu:
    def __init__(self, core, rom, symbols=None, options=None):
        path = find_core(core)
        if path is None:
            raise FileNotFoundError(f"no encuentro el núcleo {core}_libretro.dll")
        self.held, self.frame, self.pixel_format, self.raw = set(), None, 0, None
        self.audio_peak, self.wram_at = 0, None
        self.options = {k.encode(): v.encode() for k, v in (options or {}).items()}
        self.symbols, self.offsets = {}, {}     # valor de cada nombre y posición en la ROM de cada etiqueta
        if symbols:
            for line in Path(symbols).read_text().splitlines():
                name, value, *offset = line.split()
                self.symbols[name] = int(value)
                if offset:
                    self.offsets[name] = int(offset[0])
        self.dir = ct.c_char_p(str(Path(rom).parent).encode())
        self.lib = lib = ct.CDLL(str(path))
        lib.retro_get_memory_data.restype = ct.c_void_p
        lib.retro_get_memory_size.restype = ct.c_size_t
        lib.retro_load_game.restype = ct.c_bool
        lib.retro_serialize_size.restype = ct.c_size_t
        lib.retro_serialize.argtypes = lib.retro_unserialize.argtypes = [ct.c_void_p, ct.c_size_t]
        self.callbacks = (ENV(self._environment), VIDEO(self._video), AUDIO(lambda l, r: None),
                          BATCH(self._batch), POLL(lambda: None), STATE(self._input))
        lib.retro_set_environment(self.callbacks[0])
        lib.retro_init()          # Mesen exige iniciar antes de registrar el resto (como RetroArch)
        for setter, cb in zip(("video_refresh", "audio_sample", "audio_sample_batch",
                               "input_poll", "input_state"), self.callbacks[1:]):
            getattr(lib, f"retro_set_{setter}")(cb)
        data = bytearray(Path(rom).read_bytes())
        data[6] |= 2                      # como si tuviera pila: así Nestopia deja ver la RAM del cartucho
        data = bytes(data)
        self.rom_buffer = ct.create_string_buffer(data, len(data))
        info = GameInfo(str(rom).encode(), ct.cast(self.rom_buffer, ct.c_void_p), len(data), None)
        if not lib.retro_load_game(ct.byref(info)):
            raise RuntimeError(f"{core} no pudo cargar {rom}")
        assert lib.retro_get_memory_size(2) >= 2048
        self.ram = (ct.c_uint8 * 2048).from_address(lib.retro_get_memory_data(2))
        self.wram = (ct.c_uint8 * 8192).from_address(self.wram_at or lib.retro_get_memory_data(0))

    def _environment(self, cmd, data):
        if cmd == 3:                      # GET_CAN_DUPE
            ct.cast(data, ct.POINTER(ct.c_bool))[0] = True
        elif cmd in (9, 31):              # directorios
            ct.cast(data, ct.POINTER(ct.c_char_p))[0] = self.dir
        elif cmd == 10:                   # SET_PIXEL_FORMAT
            self.pixel_format = ct.cast(data, ct.POINTER(ct.c_int))[0]
        elif cmd == 15 and self.options:  # GET_VARIABLE: las opciones del núcleo que pida la prueba
            var = ct.cast(data, ct.POINTER(Variable))[0]
            if var.key not in self.options:
                return False
            ct.cast(data, ct.POINTER(Variable))[0].value = self.options[var.key]
        elif cmd == 17:                   # GET_VARIABLE_UPDATE
            ct.cast(data, ct.POINTER(ct.c_bool))[0] = False
        elif cmd & 0xFFFF == 36:          # SET_MEMORY_MAPS: FCEUmm y Mesen dicen aquí dónde está $6000
            regions = ct.cast(data, ct.POINTER(MemoryMap))[0]
            for item in regions.items[:regions.count]:
                if item.start == 0x6000:
                    self.wram_at = item.ptr + item.offset
        else:
            return False
        return True

    def _video(self, data, width, height, pitch):
        if data:
            self.raw = (ct.string_at(data, pitch * height), width, height, pitch)

    def _batch(self, data, frames):
        if frames:
            self.audio_peak = max(self.audio_peak, max(data[i] for i in range(0, frames * 2, 16)))
        return frames

    def _input(self, port, device, index, button):
        return 1 if port == 0 and button in self.held else 0

    def run(self, frames, *buttons):
        self.held = {BUTTONS[b] for b in buttons}
        for _ in range(frames):
            self.lib.retro_run()

    def press(self, button, after=4):
        self.run(3, button)
        self.run(after)

    def reset(self):
        self.lib.retro_reset()

    def save(self):
        buf = ct.create_string_buffer(self.lib.retro_serialize_size())
        assert self.lib.retro_serialize(buf, len(buf))
        return buf

    def load(self, state):
        assert self.lib.retro_unserialize(state, len(state))

    def _at(self, key):
        name, size = key if isinstance(key, tuple) else (key, 1)
        addr = self.symbols[name] if isinstance(name, str) else name
        return (self.wram, addr - 0x6000, size) if addr >= 0x6000 else (self.ram, addr, size)

    def __getitem__(self, key):
        memory, addr, size = self._at(key)
        return sum(memory[addr + i] << (8 * i) for i in range(size))

    def __setitem__(self, key, value):
        memory, addr, size = self._at(key)
        for i in range(size):
            memory[addr + i] = (value >> (8 * i)) & 255

    def image(self):
        from PIL import Image
        data, w, h, pitch = self.raw
        mode = {1: "BGRX", 2: "BGR;16", 0: "BGR;15"}[self.pixel_format]
        return Image.frombuffer("RGB", (w, h), data, "raw", mode, pitch, 1)

    def screenshot(self, path, scale=2):
        from PIL import Image
        img = self.image()
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        img.resize((img.width * scale, img.height * scale), Image.NEAREST).save(path)
