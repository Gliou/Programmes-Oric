# Programmer l'Oric dans Sublime Text, tester dans Oricutron

*Créé le 2026-12-06 by GliouCNR©70 — modifié le 2026-12-06 : le BASIC est mis au propre avant l'envoi (`outils/oric_basic.py`)*

On écrit en **BASIC**, en **C** ou en **assembleur 6502** dans Sublime Text ;
**Cmd+B** construit la cassette `.tap` et la lance dans Oricutron, où le
programme démarre tout seul.

```
Sublime Text  ──Cmd+B──▶  outils/oric.py  ──▶  .tap  ──▶  Oricutron (CLOAD"" tout seul)
                              │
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
| Cmd+B | (par défaut) | construit la cassette et la lance dans un Oricutron neuf |
| Cmd+Maj+B | Construire seulement | fait la cassette sans lancer Oricutron |
| Cmd+Maj+B | Coller dans Oricutron (BASIC) | tape le programme dans Oricutron, comme au clavier, puis `RUN` |
| Cmd+Maj+B | Mettre le BASIC au propre (dans le fichier) | corrige le `.bas` lui-même (majuscules, `?` → `PRINT`, accents), sans rien lancer |
| Cmd+Maj+B | Déboguer dans Oricutron | Oricutron s'ouvre dans son débogueur, avec les étiquettes du programme |

Cmd+Maj+B choisit la variante ; Cmd+B refait ensuite la dernière choisie.

Deux touches directes (ajoutées le 2026-12-06 by GliouCNR©70), sans passer
par le choix de la variante :

| Touche | Ce qui se passe |
|---|---|
| **F5** | construit la cassette et la lance dans Oricutron (`.bas`, `.c`, `.s`) |
| **F6** | met le BASIC au propre dans le fichier (`.bas` seulement) |

Elles ne marchent que dans les fichiers Oric : ailleurs, F5 et F6 gardent
leur rôle habituel. Sur un clavier de Mac, il faut peut-être appuyer sur
**fn** en même temps (fn+F5), selon le réglage « Utiliser les touches F1, F2,
etc. comme des touches de fonction standard » (Réglages Système › Clavier).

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
| `../outils/oric_basic.py` | met le BASIC au propre avant l'envoi, et signale ce qui cloche |
| `Default (OSX).sublime-keymap` | les touches F5 et F6 |
| `Oric.sublime-build` | le système de construction de Sublime Text et ses variantes |
| `Oric BASIC.sublime-syntax` | couleurs du BASIC Atmos (`.bas`) |
| `6502 xa.sublime-syntax` | couleurs de l'assembleur 6502 de xa (`.s`, `.asm`, `.a65`) |
| `installer.sh` | branche le dossier dans Sublime Text |
| `../exemples/` | un « bonjour » dans chaque langage, pour essayer |

Ce qui est fabriqué : la cassette `NOM.tap` à côté du source, et dans
`compil/` (ignoré par git) les fichiers intermédiaires : `.bin`, la carte
mémoire `.map` de cc65 et les symboles `.sym` pour le débogueur.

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
  repart d'une machine propre.
- Si Oricutron affiche au démarrage l'avertissement « Certaines ROMs sont
  manquantes », il faut cliquer sur Continuer à chaque fois ; cocher « Ne
  plus me prévenir pour les ROMs optionnelles » le fait disparaître (les ROMs
  manquantes ne servent pas à l'Atmos).
