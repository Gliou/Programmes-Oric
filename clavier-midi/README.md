# Clavier MIDI Oric — jouer sur l'Oric avec un Arturia KeyStep

*Créé le 2026-12-06 by GliouCNR©70*

Programme en assembleur 6502 qui transforme l'Oric Atmos en synthétiseur à
**3 voix** : on joue sur un clavier MIDI (Arturia KeyStep, ou tout clavier
USB-MIDI), la puce son AY-3-8912 de l'Oric joue les notes. L'écran montre la
note de chaque voix, son volume (barre) et le dernier message MIDI reçu.

![Clavier MIDI dans Oricutron : accord do-mi-sol](captures/clavier-midi.png)

## Comment les notes arrivent à l'Oric

```
KeyStep ──USB──► LOCI (vrai Oric)  ──┐
                                     ├──► ACIA 6551 en $0380 ──► 6502 ──► AY-3-8912
KeyStep ──USB──► Mac (Oricutron) ────┘
```

Le programme lit une **ACIA 6551** (circuit série) en `$0380` : l'état en
`$0381` (bit 3 = un octet est arrivé), l'octet en `$0380`. C'est l'adresse de
l'ACIA que la **LOCI** imite déjà sur le bus d'extension de l'Oric.

- **Dans Oricutron (Mac)** : la version d'Oricutron de la branche
  `MIDI-KeyStep` du dépôt des émulateurs a une ACIA « midi » qui reçoit tous
  les claviers MIDI du Mac par CoreMIDI. Elle crée aussi une entrée MIDI
  virtuelle « Oricutron » pour les logiciels du Mac.
- **Sur un vrai Oric avec la LOCI** : le firmware de la LOCI sait déjà
  passer une liaison série USB à son ACIA, mais pas encore le MIDI USB. Il
  faut lui ajouter un pilote MIDI (voir « La suite : la LOCI » plus bas).
  Le programme Oric, lui, ne changera pas.

## Fichiers

| Fichier | Rôle |
|---|---|
| `clavier-midi.s` | le source 6502 (assembleur `xa`), chargé en `$0800` |
| `tables_notes.py` | fabrique `tables_notes.s` : période AY de chaque note MIDI, nom et octave |
| `tables_notes.s` | les tables, incluses dans `clavier-midi.s` (fabriqué, ne pas modifier) |
| `faire.sh` | construit `clavier-midi.tap` et le copie dans les cassettes d'Oricutron |
| `clavier-midi.tap` | la cassette, prête à charger (démarre toute seule) |
| `captures/` | capture d'écran prise dans Oricutron |

## Construire

```bash
./faire.sh
```

Il faut `python3` et l'assembleur `xa` (`brew install xa`).

## Jouer dans Oricutron

1. Branche le KeyStep sur le Mac (USB). Il n'y a pas de pilote à installer.
2. Lance la version MIDI d'Oricutron avec l'ACIA en `$0380` :

   ```bash
   "…/Oricutron-MIDI/build/macos/Oricutron.app/Contents/MacOS/Oricutron" -m atmos --serial midi --serial_address 0x380 --turbotape on -t "$PWD/clavier-midi.tap"
   ```

   ou, dans `oricutron.cfg` : `serial = 'midi'` et `serial_address = $380`.
   `serial = 'midi:KeyStep'` ne garde que les sources dont le nom contient
   « KeyStep ».
3. La cassette se charge et démarre ; joue sur le KeyStep.
4. Une touche du clavier de l'Oric coupe le son et rend la main au BASIC.

## Ce que comprend le programme

| Message MIDI | Effet |
|---|---|
| `9n note vélocité` | note jouée ; vélocité 0 = note relâchée |
| `8n note vélocité` | note relâchée |
| `Bn 120` / `Bn 123` | tout se tait (All Sound Off / All Notes Off) |
| tout le reste | ignoré (horloge `F8` du KeyStep, molettes, SysEx…) |

- **Tous les canaux** MIDI sont joués.
- **« Running status »** compris : le KeyStep peut n'envoyer l'octet d'état
  qu'une fois pour plusieurs notes.
- **3 voix** (A, B, C de l'AY) : une note nouvelle prend une voix libre, de A
  à C ; s'il n'y en a plus, elle prend celle qui joue depuis le plus longtemps.
- **Volume** = vélocité ÷ 8 (1 à 15).
- **Période AY** = 62 500 / fréquence (l'AY de l'Oric reçoit 1 MHz) ; le la
  440 Hz (note 69) a la période 142. Octave à la française : le do du milieu
  (note 60) s'affiche `DO 3`.

Essayé le 2026-12-06 dans Oricutron avec des messages MIDI envoyés par un
petit programme du Mac : accord do-mi-sol, 4e note qui prend la voix la plus
ancienne, note relâchée, running status sur le canal 2, All Notes Off.

## La suite : la LOCI

Le firmware de la LOCI est libre (BSD) : https://github.com/sodiumlb/loci-firmware.
Ce qu'on y a trouvé (version 0.3.1) :

- son USB (TinyUSB) gère claviers, souris, manettes, clés et liaisons série,
  **pas le MIDI** ; mais il accepte des pilotes ajoutés (`usbh_app_driver_get_cb`),
  et un pilote MIDI tout fait existe : https://github.com/rppicomidi/usb_midi_host
  (licence MIT) ;
- `src/mia/oric/acia.c` passe déjà les octets d'une liaison série USB à
  l'ACIA imitée en `$0380-$0383` : il suffira d'y lire aussi le KeyStep.

Le fichier d'origine `loci-firmware-0.3.1-….uf2` permet de remettre la LOCI
comme avant à tout moment.
