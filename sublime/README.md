# Programmer l'Oric dans Sublime Text, tester dans Oricutron

*Créé le 2026-12-06 by GliouCNR©70*

On écrit en **BASIC**, en **C** ou en **assembleur 6502** dans Sublime Text ;
**Cmd+B** construit la cassette `.tap` et la lance dans Oricutron, où le
programme démarre tout seul.

```
Sublime Text  ──Cmd+B──▶  outils/oric.py  ──▶  .tap  ──▶  Oricutron (CLOAD"" tout seul)
                              │
                              ├─ .bas         → oric_tap.py basic (tokenisé comme la ROM)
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
| Cmd+Maj+B | Déboguer dans Oricutron | Oricutron s'ouvre dans son débogueur, avec les étiquettes du programme |

Cmd+Maj+B choisit la variante ; Cmd+B refait ensuite la dernière choisie.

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

Un programme texte, une ligne = un numéro + des instructions, mots-clés en
MAJUSCULES. Les lignes qui commencent par `#` sont des commentaires, retirés
à la conversion. Deux façons de l'envoyer :

- **Cmd+B (cassette)** : rapide, fiable ; le programme est tokenisé par
  `oric_tap.py` comme le ferait la ROM.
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
