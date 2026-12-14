# Clavier MIDI Oric — play the Oric from a USB-MIDI keyboard

*Créé le 2026-12-09 by GliouCNR©70 — English translation of [README.md](README.md) (version française)*

A 6502 assembly program that turns the Oric Atmos into a **3-voice**
synthesizer: you play a MIDI keyboard (Arturia KeyStep, Akai LPK25, Yamaha
reface DX, or any USB-MIDI keyboard) and the Oric's AY-3-8912 sound chip
plays the notes. The screen shows the **name of the connected keyboard**,
the note of each voice, its volume (bar) and the last MIDI message received.

The program's screen texts are in French: `CLAVIER` = keyboard,
`AUCUN CLAVIER` = no keyboard, `PAS DE REPONSE` = no answer, `VOIX` = voice,
`VELOCITE` = velocity, `OUI` / `NON` = yes / no, `SORTIR` = quit.

> **Work in progress.** The program works, but more options are planned:
> see [Work in progress](#work-in-progress) at the end. Ideas from Oric
> musicians are very welcome!

## Which computer? (Mac, Windows, Linux)

| | Mac | Windows | Linux |
|---|---|---|---|
| **Real Oric + LOCI** (MIDI firmware) | yes | yes | yes |
| **Oricutron with MIDI** (emulator) | yes (Apple Silicon) | not yet | not yet |

- **On a real Oric with LOCI, the computer is hardly needed.** The MIDI
  keyboard plugs straight into LOCI. The computer is only used twice:
  - to **flash LOCI**: copy the `.uf2` file onto the `RPI-RP2` drive that
    appears, like a USB stick. It works the same from a Mac, a Windows PC
    or a Linux PC;
  - to **copy `clavier-midi.tap`** (or the `.dsk`) onto LOCI's USB stick:
    any computer will do.
- **In an emulator, only Oricutron for Mac has MIDI for now.** It uses
  CoreMIDI, macOS's MIDI. Oricutron for Windows and Linux can't do it yet:
  the same part would have to be written with Windows MIDI (WinMM) or Linux
  MIDI (ALSA). It is doable, and it is in the
  [Work in progress](#work-in-progress) list. Help from a Windows or Linux
  developer would be very welcome.
- Other emulators that emulate a MIDI card (Phosphoric, with the Mageco
  card or the Oric-Con) emulate another chip at another address:
  clavier-midi, which talks to a 6551 ACIA at `$0380`, does not work there.

![Clavier MIDI in Oricutron with the KeyStep 32](captures/clavier-midi.png)

## The video

[▶ Watch the video (27 s, Oricutron picture and sound)](captures/clavier-midi.mp4)

Filmed in **Oricutron** on the Mac (not on a real Oric): two MIDI keyboards
plugged into the Mac by USB play the emulated Oric at the same time:

- the **Arturia KeyStep 32** plays a **sequence** (its built-in sequencer);
- a **2-note chord** is played on the **Akai LPK25 Wireless**;
- meanwhile, the KeyStep's **modulation** (vibrato) and **pitch** wheels are
  moved: the `MOD` and `PITCH` lines move on screen, and the notes wobble
  and slide.

The 3 voices of the emulated AY share the notes of both keyboards. Recorded
on 2026-12-07 with Oricutron's recorder (F10 key), then converted to MP4
with `ffmpeg`, picture scaled up 4 times without blur:

```bash
ffmpeg -i video00.avi -vf "scale=960:896:flags=neighbor,format=yuv420p" \
       -c:v libx264 -crf 18 -tune animation -c:a aac -b:a 160k \
       -movflags +faststart captures/clavier-midi.mp4
```

## How the notes reach the Oric

```
Keyboard ──USB──► LOCI (real Oric)  ──┐
                                      ├──► 6551 ACIA at $0380 ──► 6502 ──► AY-3-8912
Keyboard ──USB──► Mac (Oricutron) ────┘
```

The program reads a **6551 ACIA** (serial chip) at `$0380`: status at
`$0381` (bit 3 = a byte has arrived), the byte at `$0380`. This is the
address of the ACIA that **LOCI** already emulates on the Oric's expansion
bus.

- **In Oricutron (Mac)**: the Oricutron build from the `MIDI` branch of
  https://github.com/Gliou/Oricutron-1.2-macOS-Silicon has a "midi" ACIA
  that receives every MIDI keyboard connected to the Mac through CoreMIDI.
  It also creates a virtual "Oricutron" MIDI input for Mac software.
- **On a real Oric with LOCI**: with the modified LOCI firmware (`midi`
  branch, see "LOCI" below), the USB-MIDI keyboard plugged into LOCI
  reaches its ACIA. Tested with the Arturia KeyStep 32, the Akai LPK25 and
  the Yamaha reface DX: all three work.

## Files

| File | Purpose |
|---|---|
| `clavier-midi.s` | the 6502 source (`xa` assembler), loaded at `$0800` |
| `tables_notes.py` | builds `tables_notes.s`: AY period of each MIDI note, name and octave |
| `tables_notes.s` | the tables, included in `clavier-midi.s` (generated, do not edit) |
| `faire.sh` | builds `clavier-midi.tap` and `clavier-midi.dsk`, and copies them to Oricutron's folders |
| `clavier-midi.tap` | the tape, ready to load (starts by itself) |
| `clavier-midi.dsk` | the Sedoric 4.11 disk that starts the program at boot (built by `faire.sh`, not kept in git: 1 MB) |
| `captures/` | screenshot and video taken in Oricutron |
| `c/` | the same program written in C (cc65), plus looping tracks: see [`c/README.en.md`](c/README.en.md) |

## Building

```bash
./faire.sh
```

You need `python3` and the `xa` assembler (`brew install xa`).

## Playing on a real Oric with LOCI

You need LOCI with the MIDI firmware (see "LOCI" below). The safe method,
with no USB hub:

1. Copy `clavier-midi.tap` (or `clavier-midi-c.tap`, the C version) onto a
   USB stick.
2. Plug the stick into LOCI's USB-C port (with an adapter if the stick is
   USB-A), with no keyboard and no hub.
3. Switch the Oric on, choose the tape in the LOCI menu and load it as
   usual. The program starts by itself.
4. Once the program is on screen, **remove the stick**. Do not remove it
   while loading.
5. **Plug the USB-MIDI keyboard** into the same LOCI port. Its name appears
   within a few seconds.
6. Play. ESC returns to BASIC; `CALL#800` restarts the program without
   reloading anything.

### Why remove the stick instead of using a hub

- **The power comes from the Oric.** LOCI's USB-C port has no power supply
  of its own: its 5 V comes from the Oric's power supply, through the
  expansion port and LOCI. This current is limited.
- **With an unpowered hub**, the stick, the hub and the keyboard share that
  same current. A power-hungry keyboard (many LEDs, a display, a battery to
  charge…) asks for too much: the voltage drops, and the USB devices
  disconnect or are not recognised. This is what happened during the tests:
  with an old hub, it only worked once, and the stick was not always seen.
- **The stick is only needed for loading.** Once the tape is loaded, the
  whole program is in the Oric's memory: the stick can be removed, leaving
  all the current to the keyboard.
- **The swap needs no restart.** LOCI sees a keyboard plugged in or removed
  at any time and tells the program (the ACIA's DSR line): the name is
  displayed as soon as the keyboard is mounted.
- **To keep stick and keyboard together** (for example for the `.dsk`
  disk), you need a **powered hub** with its own mains adapter: it supplies
  the current itself. Simple hubs work better with LOCI than recent
  many-port hubs.
- **A keyboard with its own power** (mains adapter or batteries, like the
  reface DX) also eases the load on LOCI.

## Playing in Oricutron

**Download Oricutron with MIDI** (Apple Silicon Mac):
https://github.com/Gliou/Oricutron-1.2-macOS-Silicon/releases/tag/v1.2.0-midi-20261214
(unzip, drag Oricutron to Applications, then right-click > Open the first
time). In `oricutron.cfg`: `serial = 'midi'` and `serial_address = $380`.

1. Plug the keyboard into the Mac (USB). No driver to install.
2. Start the MIDI build of Oricutron with the ACIA at `$0380`, on the
   **disk** (Sedoric 4.11 boots and starts `CLAVIER` by itself):

   ```bash
   ".../Oricutron.app/Contents/MacOS/Oricutron" -m atmos -k m -d "$PWD/clavier-midi.dsk" --serial midi --serial_address 0x380
   ```

   or on the **tape**:

   ```bash
   ".../Oricutron.app/Contents/MacOS/Oricutron" -m atmos --serial midi --serial_address 0x380 --turbotape on -t "$PWD/clavier-midi.tap"
   ```

   or, in `oricutron.cfg`: `serial = 'midi'` and `serial_address = $380`.
   `serial = 'midi:KeyStep'` keeps only the sources whose name contains
   "KeyStep".
3. The program loads and starts; play on the keyboard.
4. The Oric's **ESC** key stops the sound and returns to BASIC (to Sedoric
   if started from the disk: `CLAVIER` restarts it; from the tape,
   `CALL#800`). Other keys are ignored, except the ones described below.
5. The Oric's key click (CTRL-F) is switched off while the program runs and
   restored on exit: the ROM plays it on the AY chip, and on a real Oric it
   cut the notes at each arrow key.

## The keyboard name

The name does not come with the notes: the Oric **asks** the keyboard. It
sends the standard MIDI *Identity Request* (Universal SysEx
`F0 7E 7F 06 01 F7`) through the ACIA at startup, then about every
2 seconds, all the time. The keyboard answers with its manufacturer,
family, model and version. Answer of the Arturia KeyStep 32 (recorded on
2026-12-06):

```
F0 7E 7F 06 02  00 20 6B  02 00  08 00  1C 00 01 01  F7
                Arturia   family model  version
```

The request is actually sent **twice**: to all devices (`F0 7E 7F 06 01
F7`), then to device 0 (`F0 7E 00 06 01 F7`). The Yamaha reface DX does not
answer the first one: it wants a device number (0 to 15). A keyboard that
answers both is displayed only once. Until someone answers, the screen
shows `PAS DE REPONSE` (no answer).

### The real name, given by LOCI or Oricutron

An Oric program cannot know every keyboard in the world. Logic Pro on the
Mac does not keep a list either: it shows the name the keyboard gives
itself when it is plugged in by USB (its "manufacturer" and "product"
strings). The program now does the same, thanks to LOCI or Oricutron:

- When the Oric sends the identity request, LOCI (MIDI firmware, `midi`
  branch) adds a message of its own to the answer:
  `F0 7D 4E 41 4D 45 <name in ASCII> F7`. `7D` is the manufacturer ID
  reserved for non-commercial use, and `4E 41 4D 45` spells `NAME`.
- Oricutron does the same, with the name macOS gives the keyboard.
- The name is upper-cased, without accents, and cut to 29 characters, the
  room left on the line. Example: `AKAI LPK25 WIRELESS`.
- This name has priority over the identity reply. With an older LOCI
  firmware, the message does not arrive, and the program shows the 7 codes
  of the identity reply in hexadecimal, for example
  `CLAVIER 47 00 00 3E 00 19 00`.
- A keyboard with no MIDI input, which cannot answer the request, still
  gets its name.

Tested on a real Oric on 2026-12-08 with LOCI and the Akai LPK25 Wireless:
`AKAI LPK25 WIRELESS` is displayed (with the first version of the message,
`NOM`, renamed `NAME` on 2026-12-09). The `NAME` message was tested on
2026-12-09 in Oricutron (assembly and C versions) with a virtual MIDI
keyboard, then the same day on a real Oric with LOCI: the name is
displayed. Note: a tape built before 2026-12-09 (expecting `NOM`) only
shows the hexadecimal codes with this firmware.

## Unplugging, changing keyboards

You can unplug the keyboard and plug in another one without restarting
anything:

- **Oricutron** rescans the Mac's MIDI keyboards **once per second** and
  connects new ones by itself.
- **The Oric program** asks for the identity every 2 seconds. With no
  answer twice in a row, it shows `AUCUN CLAVIER` (no keyboard) and stops
  the sound; as soon as a keyboard answers, its name is displayed.
- **With LOCI**, it is faster: its ACIA sets the DSR line (bit 6 of
  `$0381`) to 0 as soon as a USB-MIDI keyboard is mounted, and to 1 as soon
  as it is removed. The program watches it: keyboard plugged in, the
  request goes out at once (and again 0.5 s later); keyboard removed,
  `AUCUN CLAVIER` and silence at once.

The ACIA must therefore also **send** MIDI: in Oricutron, the bytes written
by the Oric go out to all of the Mac's keyboards.

## What the program understands

| MIDI message | Effect |
|---|---|
| `9n note velocity` | note on; velocity 0 = note off |
| `8n note velocity` | note off |
| `En lsb msb` | Pitch wheel: all notes go up or down, up to 2 semitones |
| `Bn 01 value` | Mod wheel: vibrato, up to one semitone |
| `Bn 0A value` | same: the KeyStep 32's modulation strip sends controller 10, not 1 |
| `Bn 120` / `Bn 123` | everything stops (All Sound Off / All Notes Off) |
| `F0 7E dd 06 02 … F7` | identity reply: keyboard codes |
| `F0 7D 4E 41 4D 45 … F7` | real keyboard name (`NAME`), sent by LOCI or Oricutron |
| everything else | ignored (KeyStep's `F8` clock, other SysEx…) |

- **All MIDI channels** are played.
- **Running status** is understood: the KeyStep may send the status byte
  only once for several notes.
- **3 voices** (A, B, C of the AY): a new note takes a free voice, from A
  to C; if there is none left, it takes the one playing the longest.
- **Volume** (1 to 15) follows the velocity, through the `vel_vol` table
  built by `tables_notes.py` from the real AY levels: velocity 30 → 9,
  52 → 10, 64 → 11, 81 → 12, 100 → 13, 127 → 15. The AY volume is not
  linear (about 3 dB per step).
- **AY period** = 62,500 / frequency (the Oric's AY runs at 1 MHz); A
  440 Hz (note 69) has period 142. French octave numbering: middle C
  (note 60) is shown as `DO 3`.

## Master volume (Oric arrow keys)

A real Oric has no volume knob. The Oric's **arrow keys** set a master
volume, shown by the `VOLUME` bar (15 blocks = full, at startup):

- **right** or **up** arrow: louder;
- **left** or **down** arrow: softer, down to silence.

Each step takes 1 off the AY volume of each note (about 3 dB); notes that
are playing change at once.

## Pitch and Mod wheels

The `PITCH` and `MOD` lines show both wheels: a `*` marker on a scale whose
middle is `!`, and a bar.

- **Pitch**: only the high byte counts (`msb`, 0 to 127, middle 64). Each
  step is 1/32 of a semitone (about 3 cents): from -2 to +2 semitones.
- **Mod**: sine vibrato at 6.25 Hz, with an amplitude of wheel / 8 (up to
  ± one semitone).
- **How**: the AY has neither vibrato nor fine tuning, so the voice periods
  must change. The VIA's timer 2 (unused by the ROM) gives a tick every
  10 ms. At each tick, the program adds Pitch wheel + vibrato; if the sum
  has changed, it recomputes the period of each playing voice: note period
  × factor ÷ 1024. The `fac_lo`/`fac_hi` (factors) and `vib` tables are
  built by `tables_notes.py`.
- The voices are updated one by one, reading the ACIA in between: a MIDI
  byte never waits more than one voice.
- Precision comes from the AY: the period is an integer, so in the high
  notes (small periods) the pitch moves in steps.

## Velocity (Oric V key)

The Oric's **V** key switches velocity on or off. The screen shows
`V - VELOCITE   OUI` (yes) or `NON` (no).

- **OUI** (at startup): each note's volume follows how hard it is played.
- **NON**: all notes play at volume 15. This is the right setting for the
  **Akai LPK25**, which often sends very low velocities (1 to 30, AY volume
  1 to 9) as soon as you play a little softly.

The change applies to the next notes. The master volume (arrow keys) always
applies on top.

## Wheels on the Oric keyboard (E, D, R, F)

For MIDI keyboards without wheels, such as the Akai LPK25, four Oric keys
act as wheels:

| Key held | Effect |
|---|---|
| **E** | Pitch wheel up (+2 semitones after 0.16 s) |
| **D** | Pitch wheel down (-2 semitones) |
| **R** | more vibrato (Mod wheel at maximum in 0.64 s) |
| **F** | less vibrato |

- **Pitch**: when E or D is released, the pitch **returns to the middle**
  by itself, like a real spring-loaded Pitch wheel.
- **Mod**: the modulation **stays** where you left it, like a real Mod
  wheel. Hold F to bring it back to zero.
- **With a keyboard that has wheels** (KeyStep, reface DX), both work: the
  real Pitch wheel takes over as soon as it moves.
- Only one wheel key at a time: the ROM only remembers the last key held.

**Why E, D, R, F**: these keys are in the same place in QWERTY and AZERTY.
The first keys chosen, Q, A, W and S, did not work on an AZERTY Mac with
Oricutron, which sends keys **by position**.

The program reads the key **held** at `$0208`. The Atmos ROM stores it
there at each keyboard scan: bit 7 = 1 and the key's matrix code, or `$38`
if no key is held. The codes `$9E` (E), `$B9` (D), `$91` (R) and `$99` (F)
come from the ROM 1.1 table at `$FF78`.

## LOCI

The LOCI firmware is open source (BSD): https://github.com/sodiumlb/loci-firmware.
It handled USB keyboards, mice, sticks and serial links, but not MIDI. The
`midi` branch of the fork https://github.com/Gliou/loci-firmware/tree/midi
adds the https://github.com/rppicomidi/usb_midi_host driver (MIT): when no
USB modem is plugged in, the ACIA emulated at `$0380` attaches to the first
USB-MIDI keyboard. Everything is explained in `MIDI.md` (English) and
`MIDI.fr.md` (French) in that branch: flashing, going back to the official
firmware, building. Sodiumlightbaby, author of LOCI, agreed to the
distribution of builds, and Mike Brown agreed to the inclusion of his
diagnostic ROM (original project: https://oric.signal11.org.uk/html/diagrom.htm).

On a real Oric, the safe method: load `clavier-midi.tap` from the USB
stick, remove the stick, plug the keyboard into LOCI. Stick and keyboard
together (for the disk) need a powered USB hub: an old unpowered hub only
worked one time out of two.

## Work in progress

The program is still being developed. Here are the ideas for what comes
next. **None of them is done yet.** All are possible on the Oric, within the
limits of the AY chip and a 1 MHz 6502.

**Recording and saving**

- Save the looping tracks to disk (Sedoric) and load them back.
- Record everything you play "live", with the exact timing (time of each
  note, on the 10 ms tick), then replay it, save it and load it back.
  Recording goes to memory: writing to disk while playing would cause gaps
  in the sound. Saving happens at the end.

**Per-voice sound settings**

- ADSR envelope (attack, decay, sustain, release) done in software,
  different for each voice.
- Noise mixed with the tone, for percussion or breath. The mix is set per
  voice, but the noise pitch is shared by the 3 voices.
- Transposition (octave) and slight detune, per voice.
- Per-voice vibrato.
- Arpeggios: a chord played very fast on a single voice, the typical sound
  of game music.
- Sound presets, to save and load.

**MIDI**

- One MIDI channel per voice: play the 3 voices from 3 keyboards or a
  sequencer.
- Split the MIDI keyboard into two zones (bass and melody).
- MIDI in Oricutron for Windows (WinMM) and Linux (ALSA): for now, only
  Oricutron for Mac has it.

**Limits to keep in mind**

- The AY's hardware envelope is shared by the 3 voices, so per-voice
  envelopes must be done in software.
- The 6502's memory and speed limit what can run at the same time. Heavy
  additions will rather go into the assembly version, which is faster and
  smaller than the C version.
- Each option needs keys and room on the screen.
