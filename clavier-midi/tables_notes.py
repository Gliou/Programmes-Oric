#!/usr/bin/env python3
# tables_notes.py - fabrique tables_notes.s pour clavier-midi.s : la période
# de l'AY-3-8912 de chaque note MIDI (0 à 127), son nom et son octave.
# Créé le 2026-12-06 by GliouCNR©70
#
# Sur l'Oric, l'AY reçoit 1 MHz ; une voix de période P sonne à
# 1 000 000 / (16 x P) Hz, donc P = 62 500 / f. La période tient sur 12 bits
# (1 à 4095) : les notes plus graves que ~15 Hz sont ramenées à 4095.
# Octave à la française - le do du milieu du piano (note MIDI 60) est do3.
#
# Modifié le 2026-12-06 by GliouCNR©70 - table vel_vol : volume AY (0 à 15)
# de chaque vélocité. Le volume de l'AY n'est pas linéaire (environ 3 dB par
# pas) : vélocité / 8 rendait les notes jouées un peu moins fort presque
# muettes dans un accord. On prend le niveau AY dont l'amplitude est la plus
# proche de vélocité / 127 (niveaux de la puce, comme dans Oricutron).
#
# Modifié le 2026-12-06 by GliouCNR©70 - roues Pitch et Mod. Le décalage de
# hauteur se compte en 1/32 de demi-ton (environ 3 cents), de -80 à +79 :
# roue Pitch -64 à +63 (2 demi-tons de chaque côté), plus le vibrato de la
# roue Mod (jusqu'à un demi-ton). Tables -
#   fac_lo/fac_hi  facteur de la période, x 1024, pour chaque décalage
#                  (index décalage + 80) - période = période x facteur / 1024 ;
#   vib            vibrato signé - 16 amplitudes (roue Mod / 8) x 16 pas d'une
#                  sinusoïde (un pas toutes les 10 ms - 6,25 Hz).

import math
import os

NOMS = ["DO  ", "DO# ", "RE  ", "RE# ", "MI  ", "FA  ",
        "FA# ", "SOL ", "SOL#", "LA  ", "LA# ", "SI  "]


# Amplitude de chaque niveau de volume de l'AY-3-8912 (voltab d'Oricutron)
NIVEAUX = [0, 513, 828, 1239, 1923, 3238, 4926, 9110, 10344, 17876,
           24682, 30442, 38844, 47270, 56402, 65535]


def volume(v):
    if v == 0:
        return 0
    a = v / 127 * 65535
    return max(1, min(range(16), key=lambda i: abs(NIVEAUX[i] - a)))


def periode(n):
    f = 440.0 * 2 ** ((n - 69) / 12)
    return max(1, min(4095, round(62500 / f)))


def facteur(o):
    return round(1024 * 2 ** (-o / 384))


def vibrato(a, phase):
    return round(a / 15 * 16 * math.sin(2 * math.pi * phase / 16))


def lignes(nom, valeurs):
    sortie = [nom]
    for i in range(0, len(valeurs), 16):
        sortie.append("        .byt " + ",".join(str(v) for v in valeurs[i:i + 16]))
    return sortie


def main():
    p = [periode(n) for n in range(128)]
    texte = ["; tables_notes.s - FABRIQUÉ par tables_notes.py (ne pas modifier).",
             "; Périodes AY des notes MIDI 0 à 127, nom et octave. by GliouCNR©70", ""]
    texte += lignes("per_lo", [v & 255 for v in p])
    texte += lignes("per_hi", [v >> 8 for v in p])
    # index du nom (x 4 caractères) et chiffre de l'octave (code ASCII, '-' si < 0)
    texte += lignes("nom_idx", [(n % 12) * 4 for n in range(128)])
    texte += lignes("octave", [48 + n // 12 - 2 if n >= 24 else 45 for n in range(128)])
    texte += lignes("vel_vol", [volume(v) for v in range(128)])
    f = [facteur(o) for o in range(-80, 80)]
    texte += lignes("fac_lo", [v & 255 for v in f])
    texte += lignes("fac_hi", [v >> 8 for v in f])
    texte += lignes("vib", [vibrato(a, ph) & 255 for a in range(16) for ph in range(16)])
    texte.append("noms    .asc " + ",".join('"%s"' % s for s in NOMS))
    ici = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(ici, "tables_notes.s"), "w", encoding="utf-8") as f:
        f.write("\n".join(texte) + "\n")
    print("tables_notes.s : 128 notes, la 440 Hz = période", p[69],
          "; vélocité 64 = volume", volume(64))


if __name__ == "__main__":
    main()
