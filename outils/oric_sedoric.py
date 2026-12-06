#!/usr/bin/env python3
"""
oric_sedoric.py — met un programme sur une disquette Sedoric 4.11 qui le lance
toute seule au démarrage.
Créé le 2026-12-06 by GliouCNR©70

  python3 oric_sedoric.py programme.tap disquette.dsk [NOM]

Part d'une copie de la disquette Sedoric 4.11 vierge (sedoric/sedoric-4.11-
vierge.dsk, faite par INIT dans Oricutron), y écrit le programme de la
cassette sous le nom NOM.COM, et met NOM comme commande de démarrage
(INIST) : au démarrage, Sedoric tape NOM, ce qui charge et lance le programme.

  - programme BASIC (cassette BASIC, ou programme C de cc65) : fichier
    BASIC « AUTO » (type #81) chargé en $0501, que Sedoric lance par RUN ;
  - code machine (assembleur) : bloc « AUTO » (type #41) lancé à son adresse.

Format de la disquette (d'après « SEDORIC à nu », annexes) :
  piste 20 secteur 1     secteur système : nom de la disquette (#09-#1D),
                         commande de démarrage INIST (#1E-#59)
  piste 20 secteurs 2-3  bitmap : #02-03 secteurs libres, #04-05 nombre de
                         fichiers, puis 1 bit par secteur (1 = libre), à
                         partir de #10 ; le secteur 3 continue la bitmap
  piste 20 secteur 4     catalogue : #02 = place de la prochaine entrée,
                         entrées de 16 octets à partir de #10 : nom (9),
                         extension (3), piste et secteur du descripteur,
                         nombre de secteurs (LL, puis HH | #40)
  descripteur            #00-01 lien vers le descripteur suivant, #02 = #FF,
                         #03 type, #04 début, #06 fin, #08 lancement, #0A
                         nombre de secteurs de données, puis à partir de #0C
                         122 paires piste/secteur (127 à partir de #02 dans
                         les descripteurs suivants)
"""
import os
import re
import shutil
import sys

ICI = os.path.dirname(os.path.realpath(__file__))
VIERGE = os.path.join(ICI, 'sedoric', 'sedoric-4.11-vierge.dsk')

PISTE_SYS = 20
LONG_PISTE = 6400
TYPE_BASIC, TYPE_BLOC, AUTO = 0x80, 0x40, 0x01


def crc16(data, crc=0xFFFF):
    """CRC-CCITT du contrôleur WD1793 (marques A1 comprises)."""
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return crc


def lire_tap(chemin):
    """Premier programme d'une cassette .tap : (BASIC ?, début, données)."""
    d = open(chemin, 'rb').read()
    i = 0
    while i < len(d) and d[i] == 0x16:
        i += 1
    if i == 0 or i >= len(d) or d[i] != 0x24:
        raise ValueError('%s : ce n\'est pas une cassette Oric' % chemin)
    h = d[i + 1:i + 10]
    basic = h[2] == 0x00
    fin, debut = (h[4] << 8) | h[5], (h[6] << 8) | h[7]
    j = d.index(0, i + 10) + 1                 # après le nom
    donnees = d[j:j + fin - debut + 1]
    return basic, debut, donnees


class Disquette:
    """Image MFM_DISK d'Oricutron, lue et écrite secteur par secteur."""

    def __init__(self, chemin):
        self.d = bytearray(open(chemin, 'rb').read())
        if self.d[:8] != b'MFM_DISK':
            raise ValueError('%s : pas une image MFM_DISK' % chemin)
        self.pistes = int.from_bytes(self.d[12:16], 'little')
        self.place = {}                        # (face, piste, secteur) -> début des données
        for k in range((len(self.d) - 256) // LONG_PISTE):
            base = 256 + k * LONG_PISTE
            t = bytes(self.d[base:base + LONG_PISTE])
            for m in re.finditer(rb'\xa1\xa1\xa1\xfe(.)(.)(.)(.)', t, re.S):
                p = t.find(b'\xa1\xa1\xa1\xfb', m.end())
                if p > 0:
                    self.place[(m.group(2)[0], m.group(1)[0], m.group(3)[0])] = base + p + 4
        self.secteurs = max(s for (f, p, s) in self.place if f == 0 and p == 0)

    def lire(self, piste, secteur):
        o = self.place[(1 if piste & 0x80 else 0, piste & 0x7F, secteur)]
        return bytearray(self.d[o:o + 256])

    def ecrire(self, piste, secteur, donnees):
        donnees = bytes(donnees).ljust(256, b'\x00')
        o = self.place[(1 if piste & 0x80 else 0, piste & 0x7F, secteur)]
        self.d[o:o + 256] = donnees
        self.d[o + 256:o + 258] = crc16(b'\xa1\xa1\xa1\xfb' + donnees).to_bytes(2, 'big')

    def sauver(self, chemin):
        with open(chemin, 'wb') as f:
            f.write(self.d)

    # --- bitmap : 1 bit par secteur, 1 = libre (face 0 seulement ici) ---

    def prendre_secteurs(self, n):
        b2, b3 = self.lire(PISTE_SYS, 2), self.lire(PISTE_SYS, 3)
        pris = []
        for i in range(self.pistes * self.secteurs):    # face 0
            sect, o = (b2, 0x10 + i // 8) if i < 240 * 8 else (b3, 0x10 + (i - 240 * 8) // 8)
            if sect[o] & (1 << (i % 8)):
                sect[o] &= ~(1 << (i % 8)) & 0xFF
                pris.append((i // self.secteurs, i % self.secteurs + 1))
                if len(pris) == n:
                    break
        if len(pris) < n:
            raise ValueError('disquette pleine')
        libres = int.from_bytes(b2[2:4], 'little') - n
        b2[2:4] = libres.to_bytes(2, 'little')
        self.ecrire(PISTE_SYS, 2, b2)
        self.ecrire(PISTE_SYS, 3, b3)
        return pris

    def ajouter(self, nom, ext, typ, debut, donnees, lancement):
        """Écrit un fichier (descripteur(s), données, catalogue, bitmap)."""
        nb = max(1, (len(donnees) + 255) // 256)
        ndesc = 1 if nb <= 122 else 1 + (nb - 122 + 126) // 127
        places = self.prendre_secteurs(ndesc + nb)
        descs, datas = places[:ndesc], places[ndesc:]
        for (p, s), k in zip(datas, range(nb)):
            self.ecrire(p, s, donnees[k * 256:(k + 1) * 256])
        # descripteurs : le premier avec l'en-tête, les suivants en liste simple
        paires = [bytes(ps) for ps in datas]
        for n, (p, s) in enumerate(descs):
            lien = bytes(descs[n + 1]) if n + 1 < ndesc else b'\x00\x00'
            if n == 0:
                fin = debut + len(donnees) - 1
                corps = (b'\xff' + bytes([typ]) + debut.to_bytes(2, 'little')
                         + fin.to_bytes(2, 'little') + lancement.to_bytes(2, 'little')
                         + nb.to_bytes(2, 'little') + b''.join(paires[:122]))
                paires = paires[122:]
            else:
                corps = b''.join(paires[:127])
                paires = paires[127:]
            self.ecrire(p, s, lien + corps)
        # catalogue
        cat = self.lire(PISTE_SYS, 4)
        if cat[0]:
            raise ValueError('catalogue sur plusieurs secteurs : pas prévu')
        place = cat[2]
        if place < 0x10 or place > 0xF0:
            raise ValueError('catalogue plein')
        total = ndesc + nb
        cat[place:place + 16] = (nom.ljust(9).encode('ascii') + ext.ljust(3).encode('ascii')
                                 + bytes(descs[0]) + bytes([total & 0xFF, 0x40 | (total >> 8)]))
        cat[2] = place + 16 if place < 0xF0 else 0
        self.ecrire(PISTE_SYS, 4, cat)
        b2 = self.lire(PISTE_SYS, 2)
        b2[4:6] = (int.from_bytes(b2[4:6], 'little') + 1).to_bytes(2, 'little')
        self.ecrire(PISTE_SYS, 2, b2)
        return total

    def systeme(self, nom_disque, inist):
        """Nom de la disquette et commande de démarrage (INIST)."""
        s = self.lire(PISTE_SYS, 1)
        s[0x09:0x1E] = nom_disque[:21].ljust(21).encode('ascii')
        s[0x1E:0x5A] = inist[:60].ljust(60).encode('ascii')
        self.ecrire(PISTE_SYS, 1, s)


def nom_sedoric(nom):
    n = re.sub(r'[^A-Z0-9]', '', nom.upper())
    if not n or n[0].isdigit():
        n = 'P' + n
    return n[:9]


def faire(tap, dsk, nom):
    basic, debut, donnees = lire_tap(tap)
    nom = nom_sedoric(nom)
    disque = Disquette(VIERGE)
    if basic:
        typ, lancement = TYPE_BASIC | AUTO, 0
    else:
        typ, lancement = TYPE_BLOC | AUTO, debut
    total = disque.ajouter(nom, 'COM', typ, debut, donnees, lancement)
    disque.systeme(nom, nom)
    disque.sauver(dsk)
    return '%s : %s.COM (%s, %d octets en $%04X, %d secteurs), lancé au démarrage' % (
        os.path.basename(dsk), nom, 'BASIC' if basic else 'code machine',
        len(donnees), debut, total)


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    nom = argv[3] if len(argv) > 3 else os.path.splitext(os.path.basename(argv[1]))[0]
    print(faire(argv[1], argv[2], nom))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
