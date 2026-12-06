# Programmes Oric (Atmos) testés dans Oricutron

*Créé le 2026-11-21 by GliouCNR©70 — mis à jour le 2026-11-24 (une documentation par programme)*
*Modifié le 2026-11-27 by GliouCNR©70 — devenu un dépôt à part entière ; le Serpent en C rangé dans `serpent/c/`*
*Modifié le 2026-12-05 by GliouCNR©70 — renommé de `LISEZ-MOI.md` en `README.md`, pour que GitHub l'affiche sous la liste des fichiers*
*Modifié le 2026-12-06 by GliouCNR©70 — programmer dans Sublime Text et tester dans Oricutron (`sublime/`, `outils/oric.py`, `exemples/`)*
*Modifié le 2026-12-06 by GliouCNR©70 — clavier MIDI (`clavier-midi/`)*

Ce dépôt (https://github.com/Gliou/Programmes-Oric) ne contient que les programmes.
L'émulateur Oricutron pour Mac Apple Silicon, iPhone et iPad qui sert à les tester
est dans un dépôt séparé : https://github.com/Gliou/Oricutron-1.2-macOS-Silicon

Un dossier par programme, chacun avec sa propre documentation (`README.md`)
et ses captures d'écran (`captures/`) :

| Dossier | Langage | Contenu | Documentation |
|---|---|---|---|
| `serpent/` | BASIC et C (cc65) | jeu du serpent : 5 niveaux, Hall of Fame, cassette et disquette, écrans titre et victoire en HIRES, robot joueur ; refait en C et en HIRES dans `serpent/c/serpent-hires/` | [serpent/README.md](serpent/README.md), [serpent/c/README.md](serpent/c/README.md) |
| `demo-hires/` | BASIC | démo graphique HIRES : bandes de couleur, cercles, rayons, texte, son | [demo-hires/README.md](demo-hires/README.md) |
| `titre/` | assembleur 6502 | écran titre animé : double hauteur, arc-en-ciel, texte défilant | [titre/README.md](titre/README.md) |
| `musiques/` | 6502 (tables) | musiques pour la puce son de l'Oric (format du moteur de son du serpent) | [la-mineur-2-voix.s](musiques/la-mineur-2-voix.s), [comptine-serpent.s](musiques/comptine-serpent.s), [fanfare-serpent.s](musiques/fanfare-serpent.s) (ajoutées le 2026-11-26 by GliouCNR©70) ; [pastorale-beethoven-6.s](musiques/pastorale-beethoven-6.s) - Beethoven, Symphonie n° 6 « Pastorale », 1er mouvement, à 2 voix, faite avec [pastorale_tables.py](musiques/pastorale_tables.py), et [ode-a-la-joie.s](musiques/ode-a-la-joie.s) - Beethoven, Symphonie n° 9, « Ode à la joie », à 2 voix (ajoutées le 2026-11-26 by GliouCNR©70, réunies sur `main` le 2026-11-27 by GliouCNR©70) |
| `clavier-midi/` | assembleur 6502 | jouer sur l'Oric avec un clavier MIDI (Arturia KeyStep) : 3 voix sur la puce AY, notes lues par une ACIA en `$0380` (LOCI ou Oricutron avec CoreMIDI) | [clavier-midi/README.md](clavier-midi/README.md) |
| `sublime/` | Sublime Text | programmer en BASIC, C ou assembleur dans Sublime Text : Cmd+B construit la cassette et la lance dans Oricutron | [sublime/README.md](sublime/README.md) |
| `exemples/` | BASIC, C, 6502 | un « bonjour » dans chaque langage, pour essayer Sublime Text + Oricutron | [sublime/README.md](sublime/README.md) |
| `outils/` | Python, 6502 | outils communs : cassettes (`oric_tap.py`), disquettes (`oric_dsk.py`) et leur démarrage Microdisc | [outils/README.md](outils/README.md) |

Chaque programme existe en cassette `.tap` prête à charger ; le serpent aussi en
disquette `.dsk`. Les `.tap` et `.dsk` sont aussi copiés dans
`~/Library/Application Support/Oricutron/tapes` et `.../disks`.

## Lancer un programme

- Cassette : glisser le `.tap` sur la fenêtre d'Oricutron (ou Fichier › Insérer
  une cassette, puis taper `CLOAD""`). Les programmes démarrent tout seuls
  après le chargement. Depuis le Terminal :
  `/Applications/Oricutron.app/Contents/MacOS/Oricutron "$PWD/serpent/serpent.tap"`
- Disquette : il faut la ROM `microdis.rom` dans le dossier `roms` d'Oricutron,
  et le lecteur Microdisc :
  `/Applications/Oricutron.app/Contents/MacOS/Oricutron -k m -d "$PWD/serpent/serpent.dsk"`
  (ou, dans Oricutron, choisir le lecteur Microdisc puis insérer la disquette,
  et faire un reset).

La façon de refaire chaque cassette ou disquette est dans la documentation du
programme.

## Pièges rencontrés (utile pour écrire d'autres programmes)

- **Clavier** : `KEY$` ne voit une touche que si elle est encore enfoncée au moment
  où il est lu. Dans une boucle lente, un appui bref (clavier virtuel, écran tactile)
  passe inaperçu. Lire plutôt la dernière touche mémorisée par la ROM :
  `K=PEEK(735):IF K>127 THEN POKE 735,0:K=K-128` (flèches : 8 gauche, 9 droite,
  10 bas, 11 haut).
- **Noms de variables BASIC** : la ROM reconnaît les mots-clés partout, même au milieu
  d'un nom. Éviter les noms qui contiennent `TO`, `ON`, `OR`, `FN`, `IF`, `PI`, etc.
- **`WAIT 0`** (2026-11-23 by GliouCNR©70) : ce n'est pas « pas de pause ». Le
  compteur peut repasser de 0 à 65535 et le programme se fige 655 s (près de
  11 minutes). Le serpent se bloquait ainsi au niveau 5 (`WAIT WT` avec WT = 0) ;
  écrire `IF WT THEN WAIT WT`.
- **Mode HIRES** : la zone de texte du bas ne fait que 3 lignes ; un `PRINT` de trop
  fait défiler le texte et le fait disparaître.
- **Écran texte en assembleur** : le début de chaque ligne contient des attributs de
  couleur posés par la ROM. Les effacer change les couleurs du BASIC ; il vaut mieux
  sauvegarder l'écran et le remettre en sortant.
- **Cases couleur dans un jeu** : un attribut de couleur occupe une case et
  s'affiche comme une case vide ; un jeu qui teste les cases avec `SCRN` le
  prend pour du vide. Le serpent utilise plutôt la vidéo inverse (voir
  [serpent/README.md](serpent/README.md)).
- **HIRES et la mémoire** : la commande `HIRES` déplace le jeu de caractères en
  `$9800-$9FFF` ; tout ce qui est rangé là (2e étape du démarrage, tampon du
  Hall of Fame) est écrasé. L'image est donc copiée par une routine en `$0460`,
  et le Hall of Fame n'est lu qu'après le retour en `TEXT`.
- **Disquette Microdisc** et **assembleur xa** : voir
  [outils/README.md](outils/README.md).
