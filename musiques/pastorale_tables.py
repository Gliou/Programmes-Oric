#!/usr/bin/env python3
"""
pastorale_tables.py — fabrique les tables de pastorale-beethoven-6.s (mélodie
et basse au format du moteur de son du serpent) à partir d'un fichier MIDI du
1er mouvement de la Symphonie n° 6 de Beethoven (11 pistes, pistes 6 premiers
violons, 2 hautbois, 3 clarinettes, 7 seconds violons, 8 altos, 9
violoncelles, 10 contrebasses).
Créé le 2026-11-26 by GliouCNR©70

  python3 pastorale_tables.py pastorale.mid [v] > tables.s

Le fichier MIDI n'est pas dans le dépôt (celui qui a servi vient de
mfiles.co.uk, « Download MIDI file » de la page du 1er mouvement). Avec « v »,
la liste lisible des notes est écrite sur la sortie d'erreur.
"""
import sys, subprocess, struct

FIN = 106.0           # temps (noires) : accord de fa du tutti (105), un temps de silence
NOIRE = 44            # centièmes par noire
NOMS = ['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']

def lire(fichier):
    d = open(fichier, 'rb').read()
    def vlq(i):
        v = 0
        while True:
            b = d[i]; i += 1; v = (v << 7) | (b & 0x7f)
            if b < 0x80: return v, i
    fmt, ntr, div = struct.unpack('>HHH', d[8:14]); i = 14; pistes = []
    for t in range(ntr):
        ln = struct.unpack('>I', d[i+4:i+8])[0]; j = i + 8; end = j + ln; i = end
        tick = 0; run = 0; on = {}; notes = []
        while j < end:
            dt, j = vlq(j); tick += dt; st = d[j]
            if st < 0x80: st = run
            else: j += 1
            if st == 0xFF:
                j += 1; l, j = vlq(j); j += l
            elif st in (0xF0, 0xF7):
                l, j = vlq(j); j += l
            else:
                run = st; k = st & 0xF0
                if k in (0xC0, 0xD0): j += 1; continue
                a, b = d[j], d[j+1]; j += 2
                if k == 0x90 and b > 0: on[a] = tick
                elif k in (0x80, 0x90) and a in on:
                    s = on.pop(a); notes.append((s / div, a, (tick - s) / div))
        notes.sort(); pistes.append(notes)
    return pistes

P = lire(sys.argv[1])
V1, HB, CL, V2, VA, VC, CB = P[6], P[2], P[3], P[7], P[8], P[9], P[10]

def sonne(voix, t):
    """note la plus aiguë qui commence en t (à 1/100 près) dans voix"""
    c = [p for s, p, d in voix if abs(s - t) < 0.01]
    return max(c) if c else None

def couvre(voix, t):
    return any(s - 0.01 <= t < s + d - 0.01 for s, p, d in voix)

# --- mélodie : grille de doubles croches, priorité V1, hautbois, clarinette, V2
mel = []                                  # (début, hauteur, durée)
t = 0.0
while t < FIN - 1e-6:
    p = None
    if t == 0.0:
        p = 65                            # le fa initial (absent du fichier MIDI)
    for voix, tr in ((V1, 0), (HB, 0), (CL, 0), (V2, 12)):
        if p is not None: break
        if voix is not V1 and couvre(V1, t): break
        q = sonne(voix, t)
        if q is not None:
            p = q + (tr if (q < 60 or 9 <= t < 11.5) else 0)
    if p is not None:
        # durée : celle de la note d'origine
        d = next((d for s, q, d in V1 + HB + CL + V2 if abs(s - t) < 0.01), 0.5)
        if t == 0.0: d = 0.5
        mel.append([t, p, d])
    t = round(t + 0.25, 2)
# chaque note dure jusqu'à la suivante si l'écart est court, sinon silence
out_m = []
for k, (s, p, d) in enumerate(mel):
    nxt = mel[k + 1][0] if k + 1 < len(mel) else FIN
    fin = nxt if nxt - (s + d) < 0.3 else s + max(d, 0.25)
    out_m.append((s, p, fin))
    if fin < nxt - 1e-6:
        out_m.append((fin, None, nxt))
# point d'orgue de la mesure 4 : le sol du temps 3 tenu un temps de plus
# (absent du MIDI) ; tout ce qui suit est décalé d'un temps
ORGUE, ALLONGE = 3.0, 1.0
def decale(x): return x + ALLONGE if x > ORGUE + 0.01 else x
out_m = [(decale(s), p, decale(e)) for s, p, e in out_m]
FIN_M = decale(FIN)
def per(p):  # période AY d'une hauteur MIDI (1 MHz / 16 / f)
    f = 440 * 2 ** ((p - 69) / 12); return round(1e6 / 16 / f)

octets = []
for s, p, e in out_m:
    a, b = round(s * NOIRE), round(e * NOIRE)
    dur = b - a
    while dur > 0:
        x = min(dur, 255)
        octets += [1 if p is None else per(p), x]; dur -= x
octets.append(0)
assert all(o <= 255 for o in octets)

# --- basse : violoncelles ; notes d'au moins une croche telles quelles,
# bourdon rapide (fa-do en doubles croches) remplacé par sa note la plus grave
bas = []
t = 0.0
while t < FIN - 1e-6:
    longues = [(s, p, d) for s, p, d in VC if abs(s - t) < 0.01 and d >= 0.45]
    if longues:
        s, p, d = min(longues, key=lambda x: x[1])
        pas = max(0.5, round(d * 4) / 4)
        bas.append([t, p, t + pas]); t = round(t + pas, 2); continue
    if abs(t - round(t)) < 0.01:
        rapides = [p for s, p, d in VC if t - 0.01 <= s < t + 0.99]
        if not rapides:                       # violoncelles muets : les altos
            rapides = [p - 12 if p >= 60 else p for s, p, d in VA if t - 0.01 <= s < t + 0.99]
        if rapides:
            p = min(rapides)
            if bas and bas[-1][1] == p and abs(bas[-1][2] - t) < 0.01 and bas[-1][2] - bas[-1][0] < 2:
                bas[-1][2] = t + 1
            else:
                bas.append([t, p, t + 1])
            t = round(t + 1, 2); continue
    t = round(t + 0.25, 2)
# trou des temps 49-57 (violoncelles et altos se taisent) : do, si bémol, do
bas += [[50.0, 48, 53.0], [53.0, 46, 55.0], [55.0, 48, 57.0]]
bas.sort()
for k in range(len(bas) - 1):                 # pas de chevauchement
    bas[k][2] = min(bas[k][2], bas[k + 1][0])
bas[-1][2] = min(bas[-1][2], FIN)
bas = [[decale(a), q, decale(b)] for a, q, b in bas]
FIN = FIN_M
oct_b = []
fin_prec = 0.0
for s, p, e in bas:
    if s > fin_prec + 1e-6:              # trou -> silence
        oct_b += [1, 0, round(s * NOIRE) - round(fin_prec * NOIRE)]
    a, b = round(s * NOIRE), round(e * NOIRE)
    pr = round(1e6 / 16 / (440 * 2 ** ((p - 69) / 12)))
    dur = b - a
    while dur > 0:
        x = min(dur, 255)
        oct_b += [pr & 255, pr >> 8, x]; dur -= x
    fin_prec = e
if fin_prec < FIN:
    oct_b += [1, 0, round(FIN * NOIRE) - round(fin_prec * NOIRE)]
oct_b.append(0)

tm = sum(octets[1::2]); tb = sum(oct_b[2::3])
print(f"; mélodie {len(octets)} octets ({(len(octets)-1)//2} notes), {tm} tops ; "
      f"basse {len(oct_b)} octets, {tb} tops", file=sys.stderr)
def lignes(nom, v, n):
    r = []
    for i in range(0, len(v), n):
        r.append(f"{nom if i == 0 else '':<8}.byt " + ",".join(map(str, v[i:i+n])))
    return "\n".join(r)
print(lignes("pastor", octets, 20))
print(lignes("pbas6", oct_b, 21))
# vérification lisible
if len(sys.argv) > 2:
    for s, p, e in out_m:
        print(f"; {s:6.2f} {'-' if p is None else NOMS[p%12]+str(p//12-1):5} {e-s:.2f}", file=sys.stderr)
    for s, p, e in bas:
        print(f"; B {s:6.2f} {NOMS[p%12]}{p//12-1} {e-s:.2f}", file=sys.stderr)
