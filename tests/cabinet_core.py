"""Exercise the complete.json solution with a locally compiled Cabinet core."""
import ctypes as c
import sys
from pathlib import Path
from types import SimpleNamespace
from PIL import Image
import full_game as run


class Game:
    def __init__(self, lib, handle):
        self.lib, self.handle = lib, handle
        self.mask = self.frame_count = 0
        self.screen = SimpleNamespace()

    def tick(self, count):
        for _ in range(count):
            if not self.lib.cab_frame(self.handle, self.mask):
                raise RuntimeError("Emulator stopped")
            self.frame_count += 1
        pixels = c.string_at(self.lib.cab_rgba(self.handle), 160 * 144 * 4)
        self.screen.image = Image.frombytes("RGBA", (160, 144), pixels)

    def button_press(self, key):
        buttons = ("a", "b", "select", "start", "right", "left", "up", "down")
        self.mask = 1 << buttons.index(key)

    def button_release(self, key):
        self.mask = 0


if __name__ == "__main__":
    rom = run.ROM.read_bytes()
    if run.sha256(rom).hexdigest() != run.SHA256:
        raise ValueError("Wrong build")
    core = c.CDLL(str(Path(sys.argv[1]).resolve(strict=True)))
    core.cab_new.argtypes = [c.c_char_p, c.c_size_t]
    core.cab_new.restype = c.c_void_p
    core.cab_frame.argtypes = [c.c_void_p, c.c_uint8]
    core.cab_frame.restype = c.c_bool
    core.cab_rgba.argtypes = [c.c_void_p]
    core.cab_rgba.restype = c.c_void_p
    core.cab_free.argtypes = [c.c_void_p]
    core.cab_free.restype = None
    handle = core.cab_new(rom, len(rom))
    if not handle:
        raise RuntimeError("Cabinet core rejected the ROM")
    try:
        run.replay(Game(core, handle), "cabinet-win.png")
    finally:
        core.cab_free(handle)
