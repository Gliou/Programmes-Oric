# Clavier MIDI Oric — jouer sur l'Oric avec un Arturia KeyStep

*[English version: README.en.md](README.en.md)*

*Créé le 2026-12-06 by GliouCNR©70*
*Modifié le 2026-12-06 by GliouCNR©70 — nom du clavier connecté (demande d'identité MIDI)*
*Modifié le 2026-12-06 by GliouCNR©70 — volume des accords équilibré (table vélocité → volume AY)*
*Modifié le 2026-12-06 by GliouCNR©70 — clavier débranché ou changé en cours de jeu*
*Modifié le 2026-12-06 by GliouCNR©70 — modèle Akai LPK25 Wireless reconnu*
*Modifié le 2026-12-06 by GliouCNR©70 — aussi sur disquette Sedoric 4.11*
*Modifié le 2026-12-06 by GliouCNR©70 — Yamaha reface DX reconnu (demande d'identité aussi à l'appareil 0)*
*Modifié le 2026-12-06 by GliouCNR©70 — roues Pitch et Mod (vibrato)*
*Modifié le 2026-12-07 by GliouCNR©70 — volume général réglé avec les flèches de l'Oric*
*Modifié le 2026-12-07 by GliouCNR©70 — vidéo d'une mélodie jouée à deux claviers*
*Modifié le 2026-12-07 by GliouCNR©70 — joue sur un vrai Oric avec la LOCI ; bip des touches coupé*
*Modifié le 2026-12-07 by GliouCNR©70 — avec la LOCI, clavier branché ou retiré vu tout de suite (ligne DSR)*
*Modifié le 2026-12-07 by GliouCNR©70 — aussi une version en C (dossier `c/`)*
*Modifié le 2026-12-07 by GliouCNR©70 — roues Pitch et Mod aussi aux touches E, D, R, F de l'Oric (claviers sans roues)*
*Modifié le 2026-12-07 by GliouCNR©70 — touche V : vélocité OUI ou NON*
*Modifié le 2026-12-07 by GliouCNR©70 — modèle Akai LPK25 retiré de la table des noms*
*Modifié le 2026-12-07 by GliouCNR©70 — vrai nom du clavier, donné par la LOCI ou Oricutron*
*Modifié le 2026-12-07 by GliouCNR©70 — tables des fabricants et des modèles retirées*
*Modifié le 2026-12-09 by GliouCNR©70 — message NAME au lieu de NOM ; version anglaise README.en.md*
*Modifié le 2026-12-09 by GliouCNR©70 — section « Développement en cours » (idées pour la suite)*
*Modifié le 2026-12-14 by GliouCNR©70 — sur quel ordinateur (Mac, Windows, Linux)*

Programme en assembleur 6502 qui transforme l'Oric Atmos en synthétiseur à
**3 voix** : on joue sur un clavier MIDI (Arturia KeyStep, ou tout clavier
USB-MIDI), la puce son AY-3-8912 de l'Oric joue les notes. L'écran montre le
**nom du clavier connecté**, la note de chaque voix, son volume (barre) et le
dernier message MIDI reçu.

![Clavier MIDI dans Oricutron avec le KeyStep 32](captures/clavier-midi.png)

> **Développement en cours.** Le programme marche, mais d'autres options
> sont prévues : voir [Développement en cours](#développement-en-cours) à la
> fin. Les idées des musiciens Oric sont les bienvenues !

## Sur quel ordinateur ? (Mac, Windows, Linux)

*Ajouté le 2026-12-14 by GliouCNR©70*

| | Mac | Windows | Linux |
|---|---|---|---|
| **Vrai Oric + LOCI** (firmware MIDI) | oui | oui | oui |
| **Oricutron avec le MIDI** (émulateur) | oui (Apple Silicon) | pas encore | pas encore |

- **Sur un vrai Oric avec la LOCI, l'ordinateur ne sert presque à rien.**
  Le clavier MIDI se branche directement sur la LOCI. L'ordinateur sert
  seulement deux fois :
  - pour **flasher la LOCI** : on copie le fichier `.uf2` sur le disque
    `RPI-RP2` qui apparaît, comme sur une clé USB. Ça marche pareil avec un
    Mac, un PC Windows ou un PC Linux ;
  - pour **copier `clavier-midi.tap`** (ou le `.dsk`) sur la clé USB de la
    LOCI : n'importe quel ordinateur convient.
- **Dans un émulateur, seul Oricutron pour Mac a le MIDI pour l'instant.**
  Il passe par CoreMIDI, le MIDI de macOS. Les Oricutron pour Windows et
  Linux ne le savent pas encore : il faudrait écrire la même partie avec le
  MIDI de Windows (WinMM) ou de Linux (ALSA). C'est faisable, et c'est dans
  la liste [Développement en cours](#développement-en-cours). Une aide d'un
  développeur Windows ou Linux serait la bienvenue.
- Les autres émulateurs qui imitent une carte MIDI (Phosphoric, avec la
  carte Mageco ou l'Oric-Con) imitent une autre puce, à une autre adresse :
  clavier-midi, qui parle à une ACIA 6551 en `$0380`, n'y marche pas.

## La vidéo

[▶ Voir la vidéo (27 s, image et son d'Oricutron)](captures/clavier-midi.mp4)

Filmé dans **Oricutron** sur le Mac (pas sur un vrai Oric) : deux claviers
MIDI branchés en USB sur le Mac jouent en même temps sur l'Oric émulé :

- l'**Arturia KeyStep 32** joue une **séquence** (son séquenceur intégré) ;
- un **accord de 2 notes** est joué sur l'**Akai LPK25 Wireless** ;
- pendant ce temps, les roues de **modulation** (vibrato) et de **pitch** du KeyStep
  sont touchées : on voit bouger les lignes `MOD` et `PITCH` de l'écran, et on
  entend les notes onduler et glisser.

Les 3 voix de l'AY-3-8912 émulé se partagent les notes des deux claviers. Enregistré
le 2026-12-07 avec l'enregistreur d'Oricutron (touche F10 : image 240 × 224 et
son de l'AY), puis converti en MP4 par `ffmpeg`, image agrandie 4 fois sans
flou :

```bash
ffmpeg -i video00.avi -vf "scale=960:896:flags=neighbor,format=yuv420p" \
       -c:v libx264 -crf 18 -tune animation -c:a aac -b:a 160k \
       -movflags +faststart captures/clavier-midi.mp4
```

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
  `MIDI` du dépôt des émulateurs a une ACIA « midi » qui reçoit tous
  les claviers MIDI du Mac par CoreMIDI. Elle crée aussi une entrée MIDI
  virtuelle « Oricutron » pour les logiciels du Mac.
- **Sur un vrai Oric avec la LOCI** : avec le firmware LOCI modifié (branche
  `midi`, voir « La LOCI » plus bas), le clavier USB-MIDI branché sur la LOCI
  arrive dans son ACIA. Essayé avec l'Arturia KeyStep 32, l'Akai LPK25 et le
  Yamaha reface DX : les trois marchent.

## Fichiers

| Fichier | Rôle |
|---|---|
| `clavier-midi.s` | le source 6502 (assembleur `xa`), chargé en `$0800` |
| `tables_notes.py` | fabrique `tables_notes.s` : période AY de chaque note MIDI, nom et octave |
| `tables_notes.s` | les tables, incluses dans `clavier-midi.s` (fabriqué, ne pas modifier) |
| `faire.sh` | construit `clavier-midi.tap` et `clavier-midi.dsk`, et les copie dans les dossiers d'Oricutron |
| `clavier-midi.tap` | la cassette, prête à charger (démarre toute seule) |
| `clavier-midi.dsk` | la disquette Sedoric 4.11 qui lance le programme au démarrage (fabriquée par `faire.sh`, pas gardée dans git : 1 Mo) |
| `captures/` | capture d'écran prise dans Oricutron |
| `c/` | le même programme écrit en C (cc65), avec en plus les pistes en boucle : voir [`c/README.md`](c/README.md) |

## Construire

```bash
./faire.sh
```

Il faut `python3` et l'assembleur `xa` (`brew install xa`).

## Jouer sur un vrai Oric avec la LOCI

*Ajouté le 2026-12-09 by GliouCNR©70*

Il faut la LOCI avec le firmware MIDI (voir « La LOCI » plus bas). La
méthode sûre, sans hub USB :

1. Copier `clavier-midi.tap` (ou `clavier-midi-c.tap`, la version C) sur
   une clé USB.
2. Brancher la clé sur le port USB-C de la LOCI (avec un adaptateur si la
   clé est en USB-A), sans clavier ni hub.
3. Allumer l'Oric, choisir la cassette dans le menu de la LOCI et la charger
   comme d'habitude. Le programme démarre tout seul.
4. Une fois le programme à l'écran, **retirer la clé**. Ne pas la retirer
   pendant le chargement.
5. **Brancher le clavier USB-MIDI** sur le même port de la LOCI. Son nom
   s'affiche en quelques secondes.
6. Jouer. ESC rend la main au BASIC ; `CALL#800` relance le programme, sans
   rien recharger.

### Pourquoi retirer la clé plutôt que prendre un hub

- **Le courant vient de l'Oric.** Le port USB-C de la LOCI n'a pas
  d'alimentation à lui : son 5 V vient de l'alimentation de l'Oric, par le
  port d'extension et la LOCI. Ce courant est limité.
- **Avec un hub non alimenté**, la clé, le hub et le clavier se partagent ce
  même courant. Un clavier gourmand (beaucoup de LED, un écran, une batterie
  à recharger…) en demande trop : la tension baisse, et les appareils USB se
  déconnectent ou ne sont pas reconnus. C'est ce qui est arrivé aux essais :
  avec un vieux hub, ça n'a marché qu'une fois, et la clé n'était pas
  toujours vue.
- **La clé ne sert qu'au chargement.** Une fois la cassette chargée, tout le
  programme est dans la mémoire de l'Oric : on peut retirer la clé et
  laisser tout le courant au clavier.
- **Le changement se fait sans rien relancer.** La LOCI voit un clavier
  branché ou retiré à tout moment, et le signale au programme (ligne DSR de
  l'ACIA) : son nom s'affiche dès qu'il est monté.
- **Pour garder clé et clavier ensemble** (par exemple pour la disquette
  `.dsk`), il faut un **hub alimenté** par son propre bloc secteur : c'est
  lui qui fournit le courant. Les hubs simples marchent mieux avec la LOCI
  que les hubs récents à beaucoup de ports.
- **Un clavier qui a sa propre alimentation** (bloc secteur ou piles, comme
  le reface DX) soulage aussi la LOCI.

## Jouer dans Oricutron

**Télécharger Oricutron avec le MIDI** (Mac Apple Silicon) :
https://github.com/Gliou/Oricutron-1.2-macOS-Silicon/releases/tag/v1.2.0-midi-20261214
(dézipper, glisser Oricutron dans Applications, puis clic droit > Ouvrir
la première fois ; ajouté le 2026-12-14 by GliouCNR©70). Dans
`oricutron.cfg` : `serial = 'midi'` et `serial_address = $380`.

1. Branche le KeyStep sur le Mac (USB). Il n'y a pas de pilote à installer.
2. Lance la version MIDI d'Oricutron avec l'ACIA en `$0380`, sur la
   **disquette** (Sedoric 4.11 démarre et lance `CLAVIER` tout seul) :

   ```bash
   "…/Oricutron-MIDI/build/macos/Oricutron.app/Contents/MacOS/Oricutron" -m atmos -k m -d "$PWD/clavier-midi.dsk" --serial midi --serial_address 0x380
   ```

   ou sur la **cassette** :

   ```bash
   "…/Oricutron-MIDI/build/macos/Oricutron.app/Contents/MacOS/Oricutron" -m atmos --serial midi --serial_address 0x380 --turbotape on -t "$PWD/clavier-midi.tap"
   ```

   ou, dans `oricutron.cfg` : `serial = 'midi'` et `serial_address = $380`.
   `serial = 'midi:KeyStep'` ne garde que les sources dont le nom contient
   « KeyStep ».
3. Le programme se charge et démarre ; joue sur le KeyStep.
4. La touche **ESC** de l'Oric coupe le son et rend la main au BASIC (à
   Sedoric si on est parti de la disquette : `CLAVIER` le relance) ; les autres
   touches sont ignorées (avant le 2026-12-06, une touche quelconque arrêtait le
   programme, même reçue sans le vouloir).
5. Le bip des touches de l'Oric (CTRL-F) est coupé pendant le programme et
   remis en sortant : la ROM le fait sonner sur la puce AY, et sur un vrai
   Oric il coupait les notes à chaque flèche.

## Le nom du clavier

Le nom n'arrive pas avec les notes : l'Oric le **demande** au clavier. Il envoie
la *demande d'identité* MIDI standard (Universal SysEx `F0 7E 7F 06 01 F7`) par
l'ACIA au démarrage, puis toutes les 2 secondes environ, tout le temps. Le clavier répond avec son fabricant, sa famille, son modèle et sa
version. Réponse de l'Arturia KeyStep 32 (relevée le 2026-12-06) :

```
F0 7E 7F 06 02  00 20 6B  02 00  08 00  1C 00 01 01  F7
                Arturia   famille modèle version
```

**Tables retirées le 2026-12-07 by GliouCNR©70.** Le programme est distribué
avec le firmware « MIDI name » de la LOCI, qui donne le vrai nom du clavier
(voir plus bas). Sans ce nom, il écrit maintenant les 7 codes de la réponse
en hexadécimal, par exemple `CLAVIER 47 00 00 3E 00 19 00`. Le texte qui suit
décrit les anciennes tables.

Le programme cherchait le fabricant puis le modèle dans ses tables
(`fabricants` et `modeles` à la fin de `clavier-midi.s`) et écrit
`CLAVIER ARTURIA KEYSTEP 32`. Modèles connus : Arturia KeyStep 32 et Yamaha
reface DX (réponse `43 00 41 53 06`), relevées le 2026-12-06. L'Akai LPK25
Wireless (réponse `47 3E 00 19 00`) a été retiré de la table le 2026-12-07 by
GliouCNR©70 : il s'affiche `AKAI 3E 00 19 00`.

La demande part en fait **deux fois** : à tous les appareils (`F0 7E 7F 06 01
F7`), puis à l'appareil 0 (`F0 7E 00 06 01 F7`). Le Yamaha reface DX ne répond
pas à la première : il veut un numéro d'appareil (0 à 15). Un clavier qui
répond aux deux est affiché une seule fois. Fabricants connus : Arturia, Novation, Native
Instruments, Behringer, Elektron, Roland, Korg, Yamaha, Casio, Akai, Kawai,
Sequential, Moog. Pour un fabricant ou un modèle inconnu, il écrit les codes en
hexadécimal (par exemple `CLAVIER ROLAND 12 34 56 78`) : il suffit alors
d'ajouter une ligne à la table `modeles`. Tant que personne n'a répondu, il
affiche `PAS DE REPONSE`.

## Débrancher, changer de clavier

On peut débrancher le clavier et en brancher un autre sans relancer quoi que
ce soit :

- **Oricutron** relit la liste des claviers MIDI du Mac **une fois par
  seconde** et relie tout seul ceux qui sont nouveaux (les avis de macOS
  « appareil ajouté » n'arrivent pas toujours à l'émulateur). C'est quelques
  microsecondes par seconde : rien à voir sur le temps de calcul.
- **Le programme Oric** redemande l'identité toutes les 2 secondes (6 octets).
  Sans réponse 2 fois de suite, il écrit `AUCUN CLAVIER` et coupe le son ; dès
  qu'un clavier répond, son nom s'affiche (il n'est réécrit que s'il change).
- **Avec la LOCI**, c'est plus rapide : son ACIA met la ligne DSR (bit 6 de
  `$0381`) à 0 dès qu'un clavier USB-MIDI est monté, et à 1 dès qu'il est
  retiré. Le programme la surveille : clavier branché, la demande part
  aussitôt (et encore 0,5 s après) ; clavier retiré, `AUCUN CLAVIER` et
  silence aussitôt. Le branchement prend surtout le temps que l'USB monte le
  clavier. Oricutron laisse DSR à 0 : rien n'y change.

Essayé le 2026-12-06 avec un faux clavier MIDI virtuel (réponse Roland) branché
après le démarrage, débranché, puis rebranché.

Il faut donc que l'ACIA sache aussi **envoyer** du MIDI : dans Oricutron, les
octets écrits par l'Oric partent vers tous les claviers du Mac.

### Le vrai nom, donné par la LOCI ou Oricutron

*Ajouté le 2026-12-07 by GliouCNR©70*

Les tables ne connaissent que quelques claviers. Logic Pro, lui, ne garde
pas de liste : il affiche le nom que le clavier donne de lui-même quand on
le branche en USB (ses chaînes « fabricant » et « produit »). Le programme
fait maintenant pareil, grâce à la LOCI ou à Oricutron :

- Quand l'Oric envoie la demande d'identité, la LOCI (firmware MIDI du
  2026-12-09, fichier `loci-firmware-0.3.1-midi-name-20261209.uf2`) ajoute à
  la réponse un message à elle :
  `F0 7D 4E 41 4D 45 <nom en ASCII> F7`. `7D` est le code de fabricant
  réservé aux usages non commerciaux, et `4E 41 4D 45` s'écrit `NAME`.
  (Jusqu'au 2026-12-09, c'était `NOM`, `4E 4F 4D` : changé en anglais pour
  l'auteur de la LOCI. Le firmware `…-midi-nom-20261207.uf2` n'est donc plus
  reconnu, il faut flasher le nouveau.)
- Oricutron fait la même chose, avec le nom que macOS donne au clavier.
- Le nom est mis en majuscules, sans accents, et coupé à 29 lettres, la
  place qu'il y a sur la ligne. Exemple : `AKAI LPK25 WIRELESS`.
- Ce nom passe **avant** la réponse d'identité. Avec un ancien firmware de
  la LOCI, le message n'arrive pas, et le programme écrit les codes en
  hexadécimal (les tables des noms ont été retirées le 2026-12-07 by
  GliouCNR©70).
- Un clavier sans entrée MIDI, qui ne peut pas répondre à la demande, a
  quand même son nom.

Essayé le 2026-12-07 dans Oricutron, avec l'Akai LPK25 Wireless branché sur
le Mac. La version assembleur comme la version C affichent
`AKAI LPK25 WIRELESS`, alors que l'Akai n'est plus dans la table.
Essayé aussi le 2026-12-08 sur le vrai Oric, avec la LOCI et le firmware
`loci-firmware-0.3.1-midi-nom-20261207.uf2` (message `NOM`) : l'Akai LPK25
Wireless s'affiche bien. Le message `NAME` a été essayé le 2026-12-09 dans
Oricutron (asm et C) avec un clavier MIDI virtuel : `CLAVIER ESSAI 25`,
puis le même jour sur le vrai Oric avec la LOCI et le firmware
`loci-firmware-0.3.1-midi-name-20261209.uf2` : le nom s'affiche. Attention :
une cassette d'avant le 2026-12-09 (qui attend `NOM`) n'affiche que les codes
en hexa avec ce firmware.

## Ce que comprend le programme

| Message MIDI | Effet |
|---|---|
| `9n note vélocité` | note jouée ; vélocité 0 = note relâchée |
| `8n note vélocité` | note relâchée |
| `En lsb msb` | roue Pitch : toutes les notes montent ou descendent, jusqu'à 2 demi-tons |
| `Bn 01 valeur` | roue Mod : vibrato, jusqu'à un demi-ton |
| `Bn 0A valeur` | pareil : la roue de modulation du KeyStep 32 envoie le contrôleur 10 (relevé le 2026-12-06), pas le 1 |
| `Bn 120` / `Bn 123` | tout se tait (All Sound Off / All Notes Off) |
| `F0 7E dd 06 02 … F7` | réponse d'identité : nom du clavier |
| `F0 7D 4E 41 4D 45 … F7` | vrai nom du clavier (`NAME`), envoyé par la LOCI ou Oricutron (passe avant la réponse d'identité) |
| tout le reste | ignoré (horloge `F8` du KeyStep, molettes, SysEx…) |

- **Tous les canaux** MIDI sont joués.
- **« Running status »** compris : le KeyStep peut n'envoyer l'octet d'état
  qu'une fois pour plusieurs notes.
- **3 voix** (A, B, C de l'AY) : une note nouvelle prend une voix libre, de A
  à C ; s'il n'y en a plus, elle prend celle qui joue depuis le plus longtemps.
- **Volume** (1 à 15) selon la vélocité, par la table `vel_vol` faite par
  `tables_notes.py` sur les vrais niveaux de l'AY : vélocité 30 → 9, 52 → 10,
  64 → 11, 81 → 12, 100 → 13, 127 → 15. Le volume de l'AY n'est pas linéaire
  (environ 3 dB par pas) : avec l'ancien calcul (vélocité ÷ 8, jusqu'au
  2026-12-06), une note d'un accord plaquée un peu moins fort (vélocité 52 →
  volume 6) sortait 5 fois plus faible que les autres et semblait manquer.
- **Période AY** = 62 500 / fréquence (l'AY de l'Oric reçoit 1 MHz) ; le la
  440 Hz (note 69) a la période 142. Octave à la française : le do du milieu
  (note 60) s'affiche `DO 3`.

Essayé le 2026-12-06 dans Oricutron avec des messages MIDI envoyés par un
petit programme du Mac : accord do-mi-sol, 4e note qui prend la voix la plus
ancienne, note relâchée, running status sur le canal 2, All Notes Off. Nom du
clavier essayé avec le vrai KeyStep 32 branché sur le Mac, et avec une fausse
réponse Roland pour un modèle inconnu.

## Le volume général (flèches de l'Oric)

Un vrai Oric n'a pas de bouton de volume : le son sort tel que l'AY le
fabrique. Les **flèches** du clavier de l'Oric règlent donc un volume général,
montré par la barre `VOLUME` (15 cases = plein, au démarrage) :

- flèche **droite** ou **haut** : plus fort ;
- flèche **gauche** ou **bas** : moins fort, jusqu'au silence.

Chaque cran retire 1 au volume AY de chaque note (environ 3 dB, l'échelle de
l'AY n'étant pas linéaire) ; les notes qui jouent changent tout de suite.

Essayé le 2026-12-07 dans Oricutron : 5 appuis sur la flèche gauche du clavier
à l'écran, barre de 15 à 10 cases.

## Les roues Pitch et Mod

Les lignes `PITCH` et `MOD` de l'écran montrent les deux roues : un repère `*`
sur une échelle dont le milieu est `!`, et une barre.

- **Pitch** : seul l'octet fort compte (`msb`, 0 à 127, milieu 64). Chaque pas
  vaut 1/32 de demi-ton (environ 3 cents) : de -2 à +2 demi-tons.
- **Mod** : vibrato sinusoïdal à 6,25 Hz, d'amplitude roue / 8 (jusqu'à ± un
  demi-ton au maximum).
- **Comment** : l'AY n'a ni vibrato ni réglage fin, il faut changer la période
  des voix. Le timer 2 de la VIA (la ROM ne s'en sert pas) donne un top toutes
  les 10 ms. À chaque top, le programme fait la somme roue Pitch + vibrato
  (de -80 à +79 trente-deuxièmes de demi-ton). Si elle a changé, il refait la
  période de chaque voix qui joue : période de la note × facteur ÷ 1024. Les
  tables `fac_lo`/`fac_hi` (facteurs) et `vib` (16 amplitudes × 16 pas de
  sinusoïde) sont faites par `tables_notes.py`.
- **Temps de calcul** : une multiplication 16 × 16 bits par voix, moins d'une
  milliseconde. Les voix sont refaites une à une, en lisant l'ACIA entre
  chacune : un octet MIDI n'attend jamais plus d'une voix.
- La précision vient de l'AY : la période est un nombre entier, donc dans
  les aigus (petites périodes), la hauteur avance par crans.

Essayé le 2026-12-06 : le calcul de `per_voix` refait en Python (la 440 Hz
donne 494 Hz à +2 demi-tons, 392 Hz à -2), et dans Oricutron les deux roues
envoyées par un petit programme du Mac s'affichent.

## La vélocité (touche V de l'Oric)

*Ajouté le 2026-12-07 by GliouCNR©70*

La touche **V** de l'Oric allume ou éteint la vélocité. L'écran montre
`V - VELOCITE   OUI` ou `NON`.

- **OUI** (au démarrage) : le volume de chaque note suit la force de la
  frappe (table `vel_vol`). Les nuances du KeyStep et du reface DX restent.
- **NON** : toutes les notes jouent au volume 15. C'est le bon réglage pour
  l'**Akai LPK25**, qui envoie souvent des vélocités très basses dès qu'on
  joue un peu doucement. Ses notes sortaient alors presque muettes :

| Vélocité | Volume AY (sur 15) |
|---|---|
| 1 | 1 |
| 30 | 9 |
| 50 | 10 |
| 76 | 12 |
| 127 | 15 |

Le changement vaut pour les notes jouées ensuite. Le volume général (les
flèches) s'applique toujours par-dessus.

Relevé le 2026-12-07 sur l'Akai LPK25 Wireless : `90 30 01`, `90 34 01`,
`90 3C 1E`… Essayé dans Oricutron : une note de vélocité 1 donne une case,
puis 15 cases après V.

## Les roues au clavier de l'Oric (E, D, R, F)

*Ajouté le 2026-12-07 by GliouCNR©70*
*Modifié le 2026-12-07 by GliouCNR©70 — touches E, D, R, F au lieu de Q, A, W, S (AZERTY)*

Pour les claviers MIDI sans roues, comme l'Akai LPK25, quatre touches de
l'Oric jouent le rôle des roues :

| Touche tenue | Effet |
|---|---|
| **E** | roue Pitch vers le haut (+2 demi-tons au bout de 0,16 s) |
| **D** | roue Pitch vers le bas (-2 demi-tons) |
| **R** | plus de vibrato (roue Mod au maximum en 0,64 s) |
| **F** | moins de vibrato |

- **Pitch** : quand on lâche E ou D, la hauteur **revient au milieu**
  toute seule, en moins d'une seconde, comme une vraie roue Pitch à ressort.
- **Mod** : la modulation **reste** là où on l'a laissée, comme une vraie
  roue Mod. On la ramène à zéro en tenant F.
- **Avec un clavier qui a des roues** (KeyStep, reface DX), les deux
  marchent : la vraie roue Pitch reprend la main dès qu'elle bouge.
- On joue les notes d'une main sur le clavier MIDI, et les roues de l'autre
  main sur l'Oric. Une seule touche de roue à la fois : la ROM ne retient que
  la dernière touche tenue.

**Pourquoi E, D, R, F** : ces touches sont à la même place en QWERTY et en
AZERTY. Les premières touches choisies, Q, A, W et S, ne marchaient pas sur
un Mac AZERTY avec Oricutron. Oricutron y envoie les touches **par
position**, donc la touche W du Mac arrive comme le Z de l'Oric, et A et Q
sont échangées.

Le programme lit la touche **tenue** en `$0208`. La ROM de l'Atmos l'y
range à chaque lecture du clavier : bit 7 = 1 et le code de la touche dans
la matrice, ou `$38` s'il n'y a aucune touche. Les codes `$9E` (E), `$B9` (D),
`$91` (R) et `$99` (F) viennent de la table de la ROM 1.1 en `$FF78`. La
lecture se fait à chaque top de 10 ms.

Essayé le 2026-12-07 dans Oricutron (version assembleur) :

- roue Pitch MIDI à -6 cases, E tenue : la barre revient au milieu ;
- roue au bout, D tenue : pareil ;
- R fait monter la barre MOD et elle reste ;
- F la fait redescendre à zéro.

Pas encore essayé sur le vrai Oric.

## La LOCI

Le firmware de la LOCI est libre (BSD) : https://github.com/sodiumlb/loci-firmware.
Il gérait claviers, souris, clés et liaisons série USB, pas le MIDI. La
branche `midi` du fork https://github.com/Gliou/loci-firmware/tree/midi y
ajoute le pilote https://github.com/rppicomidi/usb_midi_host (MIT) : sans
modem USB branché, l'ACIA imitée en `$0380` se relie au premier clavier
USB-MIDI. Tout est expliqué dans `MIDI.fr.md` (en français) et `MIDI.md`
(en anglais) de cette branche : flasher, revenir au firmware d'origine,
recompiler.

- `ORIC/LOCI/loci-firmware-0.3.1-midi-name-20261214.uf2` : le firmware MIDI
  à distribuer, avec le nom du clavier, la ROM LOCI et la ROM de diagnostic
  de Mike Brown (modifié le 2026-12-14 by GliouCNR©70). Sodiumlightbaby et
  Mike Brown sont d'accord pour la distribution. ROM de diagnostic, projet
  d'origine : https://oric.signal11.org.uk/html/diagrom.htm ;
- `ORIC/LOCI/loci-firmware-0.3.1-0.3.0-20250427.uf2` : celui d'origine, pour
  remettre la LOCI comme avant à tout moment.

Sur le vrai Oric, la méthode sûre : charger `clavier-midi.tap` depuis la clé,
retirer la clé, brancher le clavier sur la LOCI. Clé et clavier ensemble (la
disquette) demandent un hub USB alimenté : un vieux hub non alimenté ne
marchait qu'une fois sur deux.

## Développement en cours

*Ajouté le 2026-12-09 by GliouCNR©70*

Le programme est toujours en développement. Voici les idées pour la suite.
**Aucune n'est encore faite.** Toutes sont possibles sur l'Oric, dans les
limites de la puce AY et d'un 6502 à 1 MHz.

**Enregistrer et sauver**

- Sauver les pistes en boucle sur disquette (Sedoric) et les recharger.
- Enregistrer « en direct » tout ce qu'on joue, avec le rythme exact (heure
  de chaque note, au top de 10 ms), puis le rejouer, le sauver et le
  recharger. L'enregistrement se fait en mémoire : écrire sur la disquette
  pendant qu'on joue ferait des trous dans le son. On sauve à la fin.

**Régler le son de chaque voix**

- Enveloppe ADSR (attaque, déclin, maintien, relâchement) faite par le
  programme, différente pour chaque voix.
- Bruit mélangé au son, pour des percussions ou du souffle. Le mélange se
  règle voix par voix, mais la hauteur du bruit est commune aux 3 voix.
- Transposition (octave) et léger désaccord, voix par voix.
- Vibrato propre à chaque voix.
- Arpèges : un accord joué très vite sur une seule voix, le son typique des
  musiques de jeux.
- Sons préréglés, à sauver et recharger.

**MIDI**

- Un canal MIDI par voix : jouer les 3 voix depuis 3 claviers ou un
  séquenceur.
- Partager le clavier MIDI en deux zones (basse et mélodie).
- Le MIDI dans Oricutron pour Windows (WinMM) et Linux (ALSA) : pour
  l'instant, seul Oricutron pour Mac l'a.

**Limites à connaître**

- L'enveloppe matérielle de l'AY est unique pour les 3 voix : les
  enveloppes par voix doivent donc être faites par le programme.
- La mémoire et la vitesse du 6502 limitent ce qu'on peut faire en même
  temps. Les ajouts lourds iront plutôt dans la version assembleur, plus
  rapide et plus petite que la version C.
- Chaque option demande des touches et de la place à l'écran.
