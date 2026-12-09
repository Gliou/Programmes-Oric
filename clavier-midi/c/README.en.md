# Clavier MIDI Oric, C version (cc65)

*Créé le 2026-12-09 by GliouCNR©70 — English translation of [README.md](README.md) (version française)*

The same program as `../clavier-midi.s`, but written in **C** and compiled
with **cc65**. What stays the same:

- the screen and the 3 voices;
- the keyboard name (the real USB name when LOCI or Oricutron gives it),
  the Pitch and Mod wheels, the volume set with the arrow keys;
- detection of a keyboard plugged into or removed from LOCI (DSR);
- the wheels on the Oric keyboard: E / D for Pitch, R / F for Mod, and V
  to switch velocity on or off.

See the parent folder's [`README.en.md`](../README.en.md) for usage, LOCI
and Oricutron. The title shows `(C)` so you can tell this version apart.

## Looping tracks (C version only, for now)

Each AY voice (A, B, C) can become a **track** that replays a **16-step**
sequence forever. The Oric can play one, two or three tracks on its own,
and you can play live on the voices left free.

| Key | Effect |
|---|---|
| **1**, **2**, **3** | track A, B or C (see the cycle below) |
| **SPACE** | while recording: a silent step |
| **+** (or **=**) | faster tempo |
| **-** | slower tempo |

Each press of 1, 2 or 3 moves the track to the next stage:

1. **Recording** (`ENREG`): each note played on the MIDI keyboard fills the
   next step. The timing of your playing does not matter. You hear the
   note while you hold it.
2. **Loop** (`BOUCLE`): the track replays its sequence in a loop. It gets
   there by itself at the 16th step, or earlier if you press the key again:
   the loop is then shorter, for example 4 steps.
3. **Stop**: the track goes silent, and its voice is free again for live
   playing.

- **Only one track records at a time.** Starting another one ends the
  first, which starts looping.
- **While recording**, all the keyboard's notes go into the track.
- **Notes played live** only take the free voices. If all 3 tracks are
  looping, the keyboard plays nothing.
- **Tempo**: a step is a sixteenth note, and 16 steps make a 4/4 bar. It
  goes from 30 to 250 BPM, and is 125 at startup.
- **All tracks follow the same step counter.** A track started midway
  stays in time with the others.
- **Each step** plays its note for 3/4 of its length, then stops, so two
  identical notes in a row are both heard. Each note keeps its recorded
  volume (velocity, or 15 with V set to NON).
- **The Pitch and Mod wheels** (or E/D and R/F) also act on the tracks.
- **On screen**, under each voice: `o` = note, `.` = silence, `*` = step
  being played, `+` = next step to record. `_` is not used because the
  Oric shows it as `£`.

Tested on 2026-12-07 in Oricutron:

- track A: 4 notes and a silence, stopped at 5 steps;
- track B: 16 notes, it loops by itself;
- both tracks play in time;
- notes played live go to voice C;
- tempo 125, then 100, then 107;
- each press of 2 goes through loop, stop, recording.

Not yet tested on a real Oric.

## Files

| File | Purpose |
|---|---|
| `clavier-midi.c` | the C program |
| `tables_c.py` | builds `tables.h` with the functions of `../tables_notes.py` (same values as the assembly version) |
| `tables.h` | AY periods, note names, volumes, wheels (generated, do not edit) |
| `clavier-midi.cfg` | based on cc65's `atmos.cfg`: raw binary at `$0800`, variables after the program (see below) |
| `faire.sh` | builds `clavier-midi-c.tap` and `clavier-midi-c.dsk` and copies them to Oricutron's folders (`./faire.sh asm` also keeps the generated 6502) |
| `clavier-midi-c.tap` | the tape (machine code at `$0800`, made by `oric_tap.py`), which starts by itself |
| `clavier-midi-c.dsk` | the Sedoric 4.11 disk, which starts `CLAVIERC` at boot (not kept in git) |
| `clavier-midi-c.map` | the memory map produced by the linker |

## Building

```bash
./faire.sh
```

You need `python3` and cc65 (`brew install cc65`).

## Differences from the assembly version

| | Assembly | C |
|---|---|---|
| Address | `$0800` | `$0800` too |
| Restart after ESC | `CALL#800` | `CALL#800` too (`CLAVIERC` from the disk) |
| Size | ~3.5 KB | ~7.2 KB |
| Identity request | every 65,536 loops (~2 s) | every 200 ticks of 10 ms (2 s) |
| Sound chip | ROM routine at `$F590` | `ay()` function that writes the VIA like the ROM, interrupts off |
| Looping tracks | no (not yet) | yes (keys 1, 2, 3) |

- **The ACIA registers** (`$0380-$0383`) are only read and written at fixed
  addresses (`lda $0381`, `sta $0380`), never through an indexed pointer.
  Reading `$0380` once too often would make LOCI lose a MIDI byte (see the
  Defence Force forum thread about the LOCI ACIA). To check it:
  `./faire.sh asm`, then `grep '\$038' clavier-midi-c.s`.
- **The tape**: at first, `cl65` built the tape itself, with a BASIC line at
  `$0501` that started the program. It worked in Oricutron but not on the
  real Oric with LOCI. Now `cl65` produces a raw binary at `$0800`, and
  `oric_tap.py` turns it into a tape, as for the assembly version.
- **`CALL#800` after ESC**: with the original `atmos.cfg`, cc65 places the
  variables over its startup code (`ONCE` segment), which is only used
  once: restarting the program crashed. `clavier-midi.cfg` puts them after
  the whole program, and `main()` also resets the variables to their
  starting values.
