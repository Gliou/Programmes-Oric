# Clavier MIDI Oric, version C (cc65)

*[English version: README.en.md](README.en.md)*

*Créé le 2026-12-07 by GliouCNR©70*
*Modifié le 2026-12-07 by GliouCNR©70 — pistes en boucle (séquences de 16 pas), seulement dans la version C pour l'instant*
*Modifié le 2026-12-07 by GliouCNR©70 — vrai nom du clavier, donné par la LOCI ou Oricutron (voir le README du dossier parent)*
*Modifié le 2026-12-09 by GliouCNR©70 — message NAME au lieu de NOM ; version anglaise README.en.md*
*Modifié le 2026-12-07 by GliouCNR©70 — tables des fabricants et des modèles retirées (sans le vrai nom : codes en hexa)*
*Modifié le 2026-12-07 by GliouCNR©70 — chargé en `$0800` et relancé par `CALL#800`, comme la version assembleur (la cassette de cc65 ne marchait pas sur le vrai Oric)*

Le même programme que `../clavier-midi.s`, mais écrit en **C** et compilé
avec **cc65**. Ce qui ne change pas :

- l'écran et les 3 voix ;
- le nom du clavier (le vrai nom USB si la LOCI ou Oricutron le donne), les
  roues Pitch et Mod, le volume réglé aux flèches ;
- la détection d'un clavier branché ou retiré sur la LOCI (DSR) ;
- les roues au clavier de l'Oric : E / D pour Pitch, R / F pour Mod, et V pour la
  vélocité OUI ou NON (ajoutés le 2026-12-07 by GliouCNR©70, voir le README
  du dossier parent).

Voir le `README.md` du dossier parent pour l'utilisation, la LOCI et
Oricutron. Le titre affiche `(C)` pour qu'on reconnaisse cette version.

## Pistes en boucle (version C seulement, pour l'instant)

*Ajouté le 2026-12-07 by GliouCNR©70*

Chaque voix de l'AY (A, B, C) peut devenir une **piste** qui rejoue à
l'infini une séquence de **16 pas**. L'Oric peut ainsi jouer seul une, deux
ou trois pistes, et tu peux jouer par-dessus sur les voix restées libres.

| Touche | Effet |
|---|---|
| **1**, **2**, **3** | piste A, B ou C (voir le cycle ci-dessous) |
| **ESPACE** | pendant l'enregistrement : un pas de silence |
| **+** (ou **=**) | tempo plus rapide |
| **-** | tempo plus lent |

Chaque appui sur 1, 2 ou 3 fait passer la piste à l'étape suivante :

1. **Enregistrement** (`ENREG`) : chaque note jouée sur le clavier MIDI
   remplit le pas suivant. Le rythme de la frappe ne compte pas. On entend
   la note tant qu'on la tient.
2. **Boucle** (`BOUCLE`) : la piste rejoue sa séquence en boucle. Elle y
   passe toute seule au 16e pas, ou plus tôt si on appuie de nouveau sur la
   touche : la boucle est alors plus courte, par exemple 4 pas.
3. **Arrêt** : la piste se tait, et sa voix redevient libre pour jouer en
   direct.

- **Une seule piste s'enregistre à la fois.** En lancer une autre termine la
  première, qui se met à boucler.
- **Pendant l'enregistrement**, toutes les notes du clavier vont dans la
  piste.
- **Les notes jouées en direct** ne prennent que les voix libres. Si les 3
  pistes bouclent, le clavier ne joue plus rien.
- **Tempo** : un pas vaut une double croche, et 16 pas font une mesure en
  4/4. Il va de 30 à 250 à la noire, et vaut 125 au départ.
- **Toutes les pistes suivent le même compteur de pas.** Une piste lancée
  en cours de route reste donc en mesure avec les autres.
- **Chaque pas** joue sa note pendant les 3/4 de sa durée, puis se tait. On
  entend ainsi deux notes pareilles à la suite. Chaque note garde le volume
  enregistré (vélocité, ou 15 avec V à NON).
- **Les roues Pitch et Mod** (ou E/D et R/F) agissent aussi sur les pistes.
- **À l'écran**, sous chaque voix : `o` = note, `.` = silence, `*` = pas
  joué, `+` = prochain pas à enregistrer. Le `_` n'est pas utilisé car
  l'Oric l'affiche comme un `£`.

Essayé le 2026-12-07 dans Oricutron :

- piste A : 4 notes et un silence, arrêtée à 5 pas ;
- piste B : 16 notes, elle boucle toute seule ;
- les deux pistes jouent en mesure ;
- les notes jouées en direct vont sur la voix C ;
- tempo 125, puis 100, puis 107 ;
- chaque appui sur 2 enchaîne bien boucle, arrêt, enregistrement.

Pas encore essayé sur le vrai Oric.

## Fichiers

| Fichier | Rôle |
|---|---|
| `clavier-midi.c` | le programme en C |
| `tables_c.py` | fabrique `tables.h` avec les fonctions de `../tables_notes.py` (mêmes valeurs que la version assembleur) |
| `tables.h` | périodes AY, noms des notes, volumes, roues (fabriqué, ne pas modifier) |
| `clavier-midi.cfg` | d'après `atmos.cfg` de cc65 : binaire brut en `$0800`, variables après le programme (voir plus bas) |
| `faire.sh` | construit `clavier-midi-c.tap` et `clavier-midi-c.dsk` et les copie dans les dossiers d'Oricutron (`./faire.sh asm` garde aussi le 6502 produit) |
| `clavier-midi-c.tap` | la cassette (code machine en `$0800`, faite par `oric_tap.py`), qui démarre toute seule |
| `clavier-midi-c.dsk` | la disquette Sedoric 4.11, qui lance `CLAVIERC` au démarrage (pas gardée dans git) |
| `clavier-midi-c.map` | la carte mémoire produite par l'éditeur de liens |

## Construire

```bash
./faire.sh
```

Il faut `python3` et cc65 (`brew install cc65`).

## Différences avec la version assembleur

| | Assembleur | C |
|---|---|---|
| Adresse | `$0800` | `$0800` aussi |
| Relancer après ESC | `CALL#800` | `CALL#800` aussi (`CLAVIERC` depuis la disquette) |
| Taille | ~3,5 Ko | ~7,2 Ko |
| Demande d'identité | toutes les 65 536 boucles (~2 s) | tous les 200 tops de 10 ms (2 s) |
| Puce son | routine de la ROM `$F590` | fonction `ay()` qui écrit la VIA comme la ROM, interruptions coupées |
| Pistes en boucle | non (pas encore) | oui (touches 1, 2, 3) |

- **Les registres de l'ACIA** (`$0380-$0383`) ne sont lus et écrits qu'à des
  adresses fixes (`lda $0381`, `sta $0380`), jamais par un pointeur indexé.
  Lire `$0380` une fois de trop ferait perdre un octet MIDI à la LOCI (voir
  le fil du forum Defence Force sur l'ACIA de la LOCI). Pour le vérifier :
  `./faire.sh asm`, puis `grep '\$038' clavier-midi-c.s`.
- **La cassette** : au début, `cl65` fabriquait lui-même la cassette, avec
  une ligne BASIC en `$0501` qui lançait le programme. Elle marchait dans
  Oricutron mais pas sur le vrai Oric avec la LOCI. Son en-tête différait
  de celui des cassettes qui marchent : 3 octets de synchro au lieu de 4, un
  programme BASIC et un nom fabriqué par cc65. Maintenant, `cl65` produit
  un binaire brut en `$0800`, et `oric_tap.py` en fait la cassette, comme
  pour la version assembleur.
- **`CALL#800` après ESC** : avec l'`atmos.cfg` d'origine, cc65 place les
  variables par-dessus son code de démarrage (segment `ONCE`), qui ne sert
  qu'une fois : relancer le programme le faisait planter.
  `clavier-midi.cfg` les met après tout le programme. `main()` redonne
  aussi leur valeur de départ aux variables (volume 15, décalage 0).

## Essais

Essayé le 2026-12-07 dans Oricutron (branche MIDI), sur la cassette et sur la
disquette, avec des messages MIDI envoyés par un petit programme du Mac et
l'Akai LPK25 branché sur le Mac :

- accord do-mi-sol sur les 3 voix ;
- note relâchée, aussi en « running status » ;
- roue Pitch au maximum (dernière case) et roue Mod ;
- nom du clavier (`AKAI LPK25 WIRELESS` à ce moment-là ; le modèle LPK25 a
  été retiré de la table le 2026-12-07 by GliouCNR©70, l'Akai s'affiche
  maintenant `AKAI 3E 00 19 00`) ;
- volume baissé avec la flèche gauche ;
- ESC, puis `CALL#800`.

Première cassette (celle de cc65) : ne marchait pas sur le vrai Oric avec la
LOCI. La nouvelle, en `$0800`, n'y est pas encore essayée.
