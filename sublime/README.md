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

Les touches ne marchent que dans un fichier reconnu comme Oric : la
coloration, en bas à droite de la fenêtre, doit être « Oric BASIC »,
« 6502 (xa) » ou « C ». Le paquet Kick Assembler (C64) réclame aussi les
`.s` et les `.asm` ; pour les fichiers rangés **dans ce dépôt**,
`oric_syntaxe.py` les remet en « 6502 (xa) » à l'ouverture (ajouté le
2026-12-13 by GliouCNR©70). Ailleurs, Kick Assembler garde ses fichiers
C64. Un fichier assembleur Oric rangé hors du dépôt : cliquer sur le nom de
la coloration en bas à droite et choisir « 6502 (xa) ».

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
| `oric_syntaxe.py` | dans le dépôt, ouvre les `.s`, `.asm` et `.a65` en « 6502 (xa) » plutôt qu'en Kick Assembler (C64) |
| `Oric BASIC.sublime-completions` | autocomplétion des mots-clés du BASIC, avec leurs paramètres |
| `Oric BASIC.sublime-settings` | en BASIC, la liste des étiquettes s'ouvre dès qu'on tape `@` |
| `oric_numeros.py` | en BASIC sans numéros, affiche en gris le numéro Oric de chaque ligne |
| `.python-version` | les modules Python du paquet tournent en Python 3.8 |
| `Mariana.sublime-color-scheme` | couleurs propres au BASIC : instructions, fonctions, étiquettes |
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

**Couleurs et autocomplétion** (ajoutées le 2026-12-13 by GliouCNR©70) :

- les **instructions** (`PRINT`, `CLS`, `INK`, `GOTO`, `FOR`…) sont en
  turquoise gras, les **fonctions** (`PEEK`, `CHR$`…) en bleu, les
  **étiquettes** `@nom` en orange italique ; en minuscules aussi. Pour
  changer une couleur : `sublime/Mariana.sublime-color-scheme`, valeur
  `foreground` (pris en compte à l'enregistrement). Ces couleurs ne valent
  que pour le thème Mariana, celui de Sublime Text par défaut ;
- en tapant le début d'un mot-clé (`pri`, `ink`, `chr`…), Sublime propose la
  liste avec une explication en français ; Tab ou Entrée l'écrit avec ses
  paramètres (`INK 7`, `PLOT X,Y,"TEXTE"`, `FOR I=1 TO 10`…), et Tab passe
  d'un paramètre au suivant. `FOR … NEXT` écrit la boucle entière ;
- après `@`, la liste des étiquettes du fichier s'ouvre (`GOTO @me` →
  `@menu`).

**Sans numéros de ligne** (ajouté le 2026-12-13 by GliouCNR©70) : on peut
écrire le programme sans aucun numéro. À la construction (F5,
Ctrl+Option+R, Cmd+B, collage), les lignes sont numérotées **0, 10, 20…**
Pour sauter à une ligne, on pose une **étiquette** `@nom`, seule sur la
ligne juste avant, et on l'appelle par son nom :

```
@menu                                   0 CLS
cls                                     10 INPUT "CHOIX";C
input "CHOIX";c              devient    20 ON C GOTO 40,50
on c goto @un,@deux                     30 GOTO 0
goto @menu                              40 PRINT "UN":GOTO 0
@un                                     50 END
? "UN":goto @menu
@deux
end
```

- les étiquettes sont remplacées après `GOTO`, `GOSUB`, `THEN`, `ELSE`,
  `RESTORE` et dans la liste d'un `ON … GOTO` / `GOSUB` ; pas entre
  guillemets ni après `REM` ;
- les lignes vides et les commentaires `#` ne prennent pas de numéro ;
- un programme qui a déjà ses numéros les garde, tel quel ; mélanger lignes
  avec et sans numéro est une **erreur** ;
- **erreur** aussi : étiquette inconnue, définie deux fois, ou placée à la
  fin sans ligne après elle ;
- la mise au propre (Ctrl+Option+P, F6) laisse le fichier sans numéros et
  garde les `@étiquettes` ;
- `@` sans `GOTO` devant n'est pas touché : `PRINT @5,5;"X"` reste tel quel.

Exemple : `exemples/etiquettes-basic/etiquettes.bas`.

**Les numéros Oric dans Sublime** : dans un programme sans numéros, Sublime
affiche en gris, devant chaque ligne, le numéro qu'elle aura sur l'Oric, et
au bout de chaque étiquette le numéro qu'elle vaut (`@menu  = 0`). Ils
suivent la frappe et ne sont pas écrits dans le fichier. Quand l'Oric dit
`?SYNTAX ERROR IN 40`, on trouve la ligne d'un coup d'œil. Pour les cacher :
`"oric_numeros": false` dans `sublime/Oric BASIC.sublime-settings`.

**Mise au propre avant l'envoi** (`outils/oric_basic.py`) : on peut écrire
comme on veut sur le Mac, le programme envoyé à l'Oric est corrigé :

- mots-clés et variables en MAJUSCULES (`print` → `PRINT`) ; rien ne change
  entre guillemets, après `REM` ni dans les `DATA` ;
- `?` devient `PRINT` ;
- accents retirés (`é` → `e`), l'Oric ne connaît que l'ASCII ;
- lignes remises dans l'ordre des numéros ; une ligne en double remplace la
  précédente et un numéro seul efface la ligne, comme au clavier de l'Oric.

Il signale aussi dans le panneau du bas (F4 va à la ligne) :

- **erreur**, rien n'est envoyé : lignes avec et sans numéro mélangées,
  numéro plus grand que 63999, étiquette inconnue ou en double ;
- **attention** : deux noms de variable qui sont la même pour l'Oric ;
  seules les 2 premières lettres comptent, donc `SCORE` et `SCALE` sont
  toutes deux `SC`, `COMPTE` et `COMPTEUR` toutes deux `CO` (`NOM$` et
  `NOMBRE` restent différentes : l'une est une chaîne) ;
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
