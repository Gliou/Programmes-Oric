#!/usr/bin/env python3
# tables_notes.py - fabrique tables_notes.s pour clavier-midi.s : la période
# de l'AY-3-8912 de chaque note MIDI (0 à 127), son nom et son octave.
# Créé le 2026-12-06 by GliouCNR©70
#
# Sur l'Oric, l'AY reçoit 1 MHz ; une voix de période P sonne à
# 1 000 000 / (16 x P) Hz, donc P = 62 500 / f. La période tient sur 12 bits
# (1 à 4095) : les notes plus graves que ~15 Hz sont ramenées à 4095.
# Octave à la française - le do du milieu du piano (note MIDI 60) est do3.

import os

NOMS = ["DO  ", "DO# ", "RE  ", "RE# ", "MI  ", "FA  ",
        "FA# ", "SOL ", "SOL#", "LA  ", "LA# ", "SI  "]


def periode(n):
    f = 440.0 * 2 ** ((n - 69) / 12)
    return max(1, min(4095, round(62500 / f)))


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
    texte.append("noms    .asc " + ",".join('"%s"' % s for s in NOMS))
    ici = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(ici, "tables_notes.s"), "w", encoding="utf-8") as f:
        f.write("\n".join(texte) + "\n")
    print("tables_notes.s : 128 notes, la 440 Hz = période", p[69])


if __name__ == "__main__":
    main()
