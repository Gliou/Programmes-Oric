# Programmer l'Oric dans Sublime Text, tester dans Oricutron

*Créé le 2026-12-06 by GliouCNR©70 — modifié le 2026-12-06 : le BASIC est mis au propre avant l'envoi (`outils/oric_basic.py`) ; les programmes sont lancés à partir d'une disquette Sedoric 4.11 (`outils/oric_sedoric.py`)*

On écrit en **BASIC**, en **C** ou en **assembleur 6502** dans Sublime Text ;
**Cmd+B** construit le programme, le met sur une **disquette Sedoric 4.11**,
et démarre Oricutron sur cette disquette : Sedoric démarre, puis lance le
programme tout seul.

```
Sublime Text ─Cmd+B─▶ outils/oric.py ─▶ .tap ─▶ oric_sedoric.py ─▶ disquette Sedoric 4.11 ─▶ Oricutron
                              │                                    (NOM.COM « AUTO »,          (lecteur Microdisc,
                              │                                     INIST = NOM)                démarre dessus)
                              ├─ .bas         → oric_basic.py (mis au propre), puis oric_tap.py basic
                              ├─ .c           → cl65 -t atmos (tous les .c du dossier)
                              ├─ .s .asm .a65 → xa, puis oric_tap.py bin
                              └─ faire.sh     → s'il existe dans le dossier, c'est lui qui construit
```

## Installation (une fois)

```bash
sh sublime/installer.sh
```

Le script fait du dossier `sublime/` un paquet de Sublime Text nommé
« Oric » (lien symbolique `Packages/Oric` → `sublime/`) et vérifie les outils :
`python3`, `cl65` (cc65), `xa`, et `/Applications/Oricutron.app`.
S'il en manque : `brew install cc65 xa`.

Puis, dans Sublime Text : **Tools › Build System › Oric**.

## Utilisation

| Touche | Variante | Ce qui se passe |
|---|---|---|
| Cmd+B | (par défaut) | construit la disquette Sedoric et démarre un Oricutron neuf dessus |
| Cmd+Maj+B | Lancer dans Oricutron | la même chose, sous un nom (c'est celle des touches directes) |
| Cmd+Maj+B | Construire seulement | fait la cassette et la disquette sans lancer Oricutron |
| Cmd+Maj+B | Coller dans Oricutron (BASIC) | tape le programme dans Oricutron, comme au clavier, puis `RUN` |
| Cmd+Maj+B | Mettre le BASIC au propre (dans le fichier) | corrige le `.bas` lui-même (majuscules, `?` → `PRINT`, accents), sans rien lancer |
| Cmd+Maj+B | Déboguer dans Oricutron | Oricutron s'ouvre dans son débogueur, avec les étiquettes du programme |

Cmd+Maj+B choisit la variante ; Cmd+B refait ensuite la dernière choisie.

Touches directes (ajoutées le 2026-12-06 by GliouCNR©70), sans passer par
le choix de la variante :

| Touche | Ce qui se passe |
|---|---|
| **Ctrl+Option+R** (ou fn+F5) | construit la disquette Sedoric et la lance dans Oricutron (`.bas`, `.c`, `.s`) |
| **Ctrl+Option+P** (ou fn+F6) | met le BASIC au propre dans le fichier (`.bas` seulement) |

Elles ne marchent que dans les fichiers Oric : ailleurs, ces touches gardent
leur rôle habituel. Sur un Mac, F5 et F6 seules font la dictée, la luminosité...
et n'arrivent pas à Sublime Text : il faut fn+F5, ou cocher « Utiliser les
touches F1, F2, etc. comme des touches de fonction standard » (Réglages
Système › Clavier › Raccourcis clavier › Touches de fonction). Ctrl+Option+R
et Ctrl+Option+P marchent sans rien régler.

Le curseur doit être **dans le texte du programme** : après un clic dans le
panneau du bas, les touches font autre chose (F5 lance la construction d'un
autre paquet, comme Kick Assembler, F6 la vérification orthographique).
Recliquer dans le programme, puis appuyer.

Chaque touche demande sa variante par son nom (« Lancer dans Oricutron »,
« Mettre le BASIC au propre ») : elle fait toujours la même chose, quelle
que soit la dernière variante choisie avec Cmd+Maj+B.

Les erreurs de cc65 et de xa s'affichent dans le panneau du bas ; F4 va à
l'erreur suivante (le fichier s'ouvre à la bonne ligne).

Le même outil marche dans le Terminal :

```bash
python3 outils/oric.py lancer exemples/bonjour-c/bonjour.c
```

## Les fichiers

| Fichier | Rôle |
|---|---|
| `../outils/oric.py` | le moteur : construit selon l'extension, lance Oricutron |
| `../outils/oric_sedoric.py` | met le programme sur une disquette Sedoric 4.11 qui le lance au démarrage |
| `../outils/sedoric/sedoric-4.11-vierge.dsk` | la disquette Sedoric 4.11 vierge qui sert de modèle |
| `../outils/oric_basic.py` | met le BASIC au propre avant l'envoi, et signale ce qui cloche |
| `Default (OSX).sublime-keymap` | les touches directes (Ctrl+Option+R/P, F5/F6) |
| `Oric.sublime-build` | le système de construction de Sublime Text et ses variantes |
| `Oric BASIC.sublime-syntax` | couleurs du BASIC Atmos (`.bas`) |
| `6502 xa.sublime-syntax` | couleurs de l'assembleur 6502 de xa (`.s`, `.asm`, `.a65`) |
| `installer.sh` | branche le dossier dans Sublime Text |
| `../exemples/` | un « bonjour » dans chaque langage, pour essayer |

Ce qui est fabriqué : la cassette `NOM.tap` à côté du source, et dans
`compil/` (ignoré par git) la disquette Sedoric `NOM.dsk` et les fichiers
intermédiaires : `.bin`, la carte mémoire `.map` de cc65 et les symboles
`.sym` pour le débogueur. (La disquette est dans `compil/` pour ne pas
écraser celle qu'un `faire.sh` fabrique, comme `serpent-c.dsk` et son Hall
of Fame.)

## La disquette Sedoric 4.11

Ajouté le 2026-12-06 by GliouCNR©70. `outils/oric_sedoric.py` part d'une
copie de `outils/sedoric/sedoric-4.11-vierge.dsk` (une disquette Sedoric
V4.11 vierge, 2 faces, 80 pistes, faite par INIT dans Oricutron) et :

- y écrit le programme sous le nom `NOM.COM` (9 lettres au plus), en
  fichier « AUTO » : BASIC (type `#81`, chargé en `$0501` et lancé par RUN)
  pour un `.bas` ou un programme C, bloc de code (type `#41`, lancé à son
  adresse) pour l'assembleur ;
- donne à la disquette le nom `NOM`, et met `NOM` comme commande de
  démarrage (INIST) : au démarrage, Sedoric tape `NOM`, ce qui charge et
  lance le programme.

Oricutron démarre avec le lecteur Microdisc (`-k m -d compil/NOM.dsk`) ; il
faut la ROM `microdis.rom` dans son dossier `roms` (déjà là). Après le
programme, on est sous Sedoric : `DIR`, `SAVE`, etc. marchent.

Le format a été écrit d'après « SEDORIC à nu » (qui décrit Sedoric 3.0) et
**vérifié sur Sedoric 4.11** : un programme BASIC et un bloc de code
sauvegardés par Sedoric 4.11 lui-même dans Oricutron donnent exactement les
mêmes descripteurs, catalogue et bitmap que ceux écrits par l'outil.

Le collage du BASIC, quand Oricutron n'est pas déjà ouvert, démarre lui
aussi sur une disquette Sedoric 4.11 vierge (copiée dans `compil/`).

## Chaque langage

### BASIC (`.bas`)

Un programme texte, une ligne = un numéro + des instructions. Les lignes qui
commencent par `#` sont des commentaires, retirés à la conversion.

**Mise au propre avant l'envoi** (`outils/oric_basic.py`) : on peut écrire
comme on veut sur le Mac, le programme envoyé à l'Oric est corrigé :

- mots-clés et variables en MAJUSCULES (`print` → `PRINT`) ; rien ne change
  entre guillemets, après `REM` ni dans les `DATA` ;
- `?` devient `PRINT` ;
- accents retirés (`é` → `e`), l'Oric ne connaît que l'ASCII ;
- lignes remises dans l'ordre des numéros ; une ligne en double remplace la
  précédente et un numéro seul efface la ligne, comme au clavier de l'Oric.

Il signale aussi dans le panneau du bas (F4 va à la ligne) :

- **erreur**, rien n'est envoyé : ligne sans numéro, numéro plus grand que 63999 ;
- **attention** : mot-clé caché dans un nom de variable (`SCORE` est lu
  `SC OR E`, `COLOR` est lu `COL OR`), guillemet non fermé, ligne en double ;
  en collage seulement, ligne de plus de 78 caractères (trop longue pour
  être tapée sur l'Oric).

Le fichier `.bas` n'est pas modifié : la version corrigée est dans `compil/`.
Pour corriger le fichier lui-même : variante « Mettre le BASIC au propre ».

Deux façons de l'envoyer :

- **Cmd+B (cassette)** : rapide, fiable ; le programme est tokenisé par
  `oric_tap.py` comme le ferait la ROM. Attention : un programme qui charge
  d'autres pièces de la même cassette (le Serpent, avec son moteur de son et
  ses images) a besoin d'un `faire.sh` dans son dossier, sinon la cassette
  faite par Cmd+B n'aura que le programme BASIC.
- **Coller** : le texte passe par le presse-papiers et Oricutron le tape
  (sa touche F12). C'est plus lent (on voit les lignes s'écrire) mais c'est
  exactement comme si on le tapait sur l'Oric : la ROM elle-même vérifie
  chaque ligne. Si Oricutron est déjà ouvert, le programme est collé dedans
  (précédé de `NEW`) sans redémarrer la machine. Les accents sont retirés.

  Il faut que Sublime Text ait le droit d'envoyer la touche F12 :
  Réglages Système › Confidentialité et sécurité › Accessibilité › autoriser
  Sublime Text. Sinon, le message le dit : appuyer soi-même sur F12 (fn+F12)
  dans Oricutron.

### C (`.c`)

Un programme C = un dossier. Cmd+B depuis n'importe quel `.c` du dossier
compile **tous** les `.c` ensemble (`cl65 -t atmos -O`) ; la cassette prend
le nom du fichier qui contient `main()`. Elle démarre seule après le
chargement (`__AUTORUN__=$C7`).

Pour des réglages particuliers (mémoire, images, disquette...), mettre un
`faire.sh` dans le dossier : c'est alors lui qui construit, et la cassette
lancée est la plus récente du dossier (exemple :
[le Serpent en C](../serpent/c/serpent-hires/faire.sh)).

### Assembleur 6502 (`.s`, `.asm`, `.a65`)

Syntaxe de **xa** (comme [titre.s](../titre/titre.s)). L'adresse de
chargement et de lancement est celle du premier `* = $xxxx` du source
(`$0800` s'il n'y en a pas). Un `rts` rend la main au BASIC.

**Piège de xa** : pas de deux-points `:` dans les commentaires, xa les prend
pour une fin d'instruction et signale une « Syntax error » sur la ligne.

En variante « Déboguer », les étiquettes (`debut`, `boucle`...) apparaissent
dans le désassemblage du débogueur d'Oricutron (F2 pour y entrer ou en sortir).

## Bon à savoir

- À chaque Cmd+B, l'Oricutron ouvert est fermé et un neuf est lancé : on
  repart d'une machine propre, qui démarre sur la disquette Sedoric.
- Si Oricutron affiche au démarrage l'avertissement « Certaines ROMs sont
  manquantes », il faut cliquer sur Continuer à chaque fois ; cocher « Ne
  plus me prévenir pour les ROMs optionnelles » le fait disparaître (les ROMs
  manquantes ne servent pas à l'Atmos).
