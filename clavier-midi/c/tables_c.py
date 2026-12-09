#!/usr/bin/env python3
# tables_c.py - fabrique tables.h pour clavier-midi.c (version C) : les mêmes
# tables que tables_notes.s de la version assembleur, calculées par les mêmes
# fonctions (../tables_notes.py).
# Créé le 2026-12-07 by GliouCNR©70

import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
import tables_notes as t  # noqa: E402


def tableau(type_c, nom, valeurs):
    lignes = ["static const %s %s[%d] = {" % (type_c, nom, len(valeurs))]
    for i in range(0, len(valeurs), 16):
        lignes.append("    " + ",".join(str(v) for v in valeurs[i:i + 16]) + ",")
    lignes.append("};")
    return lignes


def main():
    texte = ["/* tables.h - FABRIQUÉ par tables_c.py (ne pas modifier).",
             "** Périodes AY des notes MIDI, noms, volumes, roues. by GliouCNR©70 */", ""]
    texte += tableau("unsigned int", "per", [t.periode(n) for n in range(128)])
    texte += tableau("unsigned char", "nom_idx", [(n % 12) * 4 for n in range(128)])
    texte += tableau("unsigned char", "octave",
                     [48 + n // 12 - 2 if n >= 24 else 45 for n in range(128)])
    texte += tableau("unsigned char", "vel_vol", [t.volume(v) for v in range(128)])
    texte += tableau("unsigned int", "fac", [t.facteur(o) for o in range(-80, 80)])
    texte += tableau("signed char", "vib",
                     [t.vibrato(a, ph) for a in range(16) for ph in range(16)])
    texte.append('static const char noms[] = "%s";' % "".join(t.NOMS))
    with open(os.path.join(ICI, "tables.h"), "w", encoding="utf-8") as f:
        f.write("\n".join(texte) + "\n")
    print("tables.h : 128 notes, 160 décalages, 256 pas de vibrato")


if __name__ == "__main__":
    main()
