"""Run python tests/full_game.py with PyBoy 2.7.0 and Pillow. No save files."""

import json
import re
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image
from pyboy import PyBoy

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "dist/development/jam-starlace-ab63e9b7-a.gbc"
SHA256 = "ab63e9b792cfd8255f075e39c2c99323c13a172df529c26085d409957db90d54"
BUDGETS = (2, 4, 3, 5, 6, 8)


def font():
    # The text tiles have identical bitplanes. One plane gives a 1-bit mask.
    source = (ROOT / "src/main.c").read_text(encoding="utf-8")
    tiles = source.split("static const u8 tiles[]={", 1)[1].split("};", 1)[0]
    data = bytes(map(int, re.findall(r"\d+", tiles)))
    alphabet = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/<>+!"
    return {char: data[i * 16:(i + 1) * 16:2] for i, char in enumerate(alphabet)}


def expect(frame, glyphs, x, y, text):
    # Compare rendered pixels rather than reading emulated state. Foreground
    # palettes pulse, while the upper-left pixel of the first letter is ink.
    left, top = x * 8, y * 8
    region = frame.crop((left, top, left + 8 * len(text), top + 8))
    ink = region.getpixel((0, 0))
    mask = Image.new("1", region.size)
    mask.putdata([region.getpixel((x, y)) != ink
                  for y in range(8) for x in range(region.width)])
    expected = b"".join(bytes(row) for row in zip(*(glyphs[ch] for ch in text)))
    if mask.tobytes() != expected:
        raise AssertionError(f"Expected visible {text!r} at tile ({x}, {y})")


def replay(game, proof_name="full-game.png"):
    glyphs = font()
    route = json.loads((ROOT / "tests/complete.json").read_text())["complete"]
    if route[0][0]:
        raise ValueError("Cold boot must start with no input")
    game.tick(route[0][1])
    expect(game.screen.image, glyphs, 4, 15, "PRESS START")

    board = 0
    remaining = 0
    for (button, held), (idle, released) in zip(route[1::2], route[2::2], strict=True):
        if idle or button not in {"start", "a", "left", "right", "up", "down"}:
            raise ValueError("Expected a button press followed by an idle interval")
        game.button_press(button)
        game.tick(held)
        game.button_release(button)
        game.tick(released)
        frame = game.screen.image
        if remaining == 0:
            remaining = BUDGETS[board]
            board += 1
            expect(frame, glyphs, 0, 0, f"SKY {board}/6")
        elif button == "a":
            remaining -= 1
        expect(frame, glyphs, 18, 0, str(remaining))
        if remaining == 0:
            message = "ALL SIX STARS LIT" if board == 6 else "STAR CONNECTED!"
            expect(frame, glyphs, 2, 15, message)
            print(f"Sky {board}/6 — {message} at frame {game.frame_count}")

    if board != 6 or remaining:
        raise AssertionError("Incomplete playthrough")
    expect(frame, glyphs, 4, 17, "A PLAY AGAIN")
    proof = ROOT / "build" / proof_name
    proof.parent.mkdir(exist_ok=True)
    frame.save(proof)


def main():
    rom = ROM.read_bytes()
    digest = sha256(rom).hexdigest()
    if digest != SHA256:
        raise AssertionError(f"Wrong ROM SHA-256: {digest}")
    print(f"ROM SHA-256 {digest}")
    game = PyBoy(BytesIO(rom), window="null")
    try:
        game.set_emulation_speed(0)
        replay(game)
    finally:
        game.stop(save=False)


if __name__ == "__main__":
    main()
