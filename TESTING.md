# Verification

Verified matching GBDK builds and controller replays in PyBoy and the Cabinet core.

Expected SHA-256 is `ab63e9b792cfd8255f075e39c2c99323c13a172df529c26085d409957db90d54`.

The progress, setback and retry routes start from power-on with PyBoy 2.7.0. Each pair in tests/traces.json contains held buttons and a frame count. An empty button string represents idle input. The check compares rendered RGB pixels against the captured frames listed in tests/keyframes.json. A changed ROM needs fresh evidence. Physical cartridge boot, controls and sound have not been tested.

## Full solution

Run python3 tests/full_game.py with the same Python environment. The six skies clear at frames 402, 718, 1025, 1388, 1798 and 2302. The title illustration is promotional artwork generated with AI. The screenshots are actual frames.

The optional tests/cabinet_core.py accepts a path to a trusted locally compiled Cabinet CBinjGB dynamic library and repeats the solution in the native emulator core.
