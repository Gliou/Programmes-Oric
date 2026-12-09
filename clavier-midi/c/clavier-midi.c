/* clavier-midi.c - jouer sur l'Oric Atmos avec un clavier MIDI, en C (cc65).
** Créé le 2026-12-07 by GliouCNR©70
**
** Même programme que ../clavier-midi.s (assembleur), écrit en C :
**   ./faire.sh      (tables.h, puis cl65 -t atmos, cassette et disquette)
**
** Les octets MIDI arrivent par une ACIA 6551 en $0380 :
**   - sur un vrai Oric : la LOCI avec le firmware MIDI (branche midi) ;
**   - dans Oricutron : serial = 'midi' et serial_address = $380 (CoreMIDI).
** $0381 bit 3 = un octet est arrivé (lu en $0380), bit 4 = prêt à envoyer,
** bit 6 = DSR (0 = clavier relié à la LOCI).
**
** Messages compris (tous les canaux) : 9n note vélocité (vélocité 0 = note
** relâchée), 8n note relâchée, Bn 120 ou 123 tout se tait, Bn 01 ou 0A roue
** Mod (vibrato), En lsb msb roue Pitch (2 demi-tons). Les autres sont ignorés.
** 3 voix sur les canaux A, B, C de l'AY-3-8912 ; une note nouvelle prend une
** voix libre, sinon la plus ancienne. Flèches = volume général, ESC = sortir.
** Le nom du clavier vient de la demande d'identité MIDI (toutes les 2 s, et
** tout de suite quand la LOCI voit un clavier branché).
**
** Modifié le 2026-12-07 by GliouCNR©70 - roues au clavier de l'Oric, pour
** les claviers sans roues (Akai LPK25) : E / D tenues font monter / descendre
** la hauteur, qui revient au milieu quand on lâche (comme une roue Pitch) ;
** R / F tenues font monter / descendre la modulation, qui reste où on l'a
** laissée (comme une roue Mod). La ROM range la touche tenue en $0208.
** E D R F sont à la même place en QWERTY et en AZERTY - d'abord Q A W S, mais
** sur un clavier AZERTY W et Z, Q et A sont échangés (modifié le 2026-12-07
** by GliouCNR©70).
**
** Modifié le 2026-12-07 by GliouCNR©70 - touche V : vélocité OUI ou NON.
**
** Modifié le 2026-12-07 by GliouCNR©70 - vrai nom du clavier : la LOCI
** (firmware MIDI) et Oricutron répondent aussi à la demande d'identité par
** F0 7D 4E 41 4D 45 <nom> F7 ("NAME" - d'abord "NOM", modifié le 2026-12-09
** by GliouCNR©70 - avec le nom USB ou macOS du clavier, comme
** Logic l'affiche). Ce nom passe avant les tables, qui restent pour les
** anciens firmwares.
** Avec NON, toutes les notes jouent au volume 15 - pour l'Akai LPK25, qui
** envoie souvent des vélocités très basses (1 à 30, volume AY 1 à 9) dès qu'on
** joue un peu doucement. OUI au démarrage (nuances du KeyStep, du reface DX).
**
** Modifié le 2026-12-07 by GliouCNR©70 - pistes en boucle. Chaque voix A,
** B, C peut devenir une piste qui rejoue en boucle une séquence de 16 pas :
**   1, 2, 3   piste A, B, C : un appui lance l'enregistrement (les notes
**             jouées remplissent les pas l'un après l'autre, ESPACE met un
**             silence) ; au 16e pas, ou à un nouvel appui, la piste boucle ;
**             encore un appui : la piste s'arrête, sa voix redevient libre ;
**   + et -    tempo (un pas = une double croche ; 125 au départ).
** Les notes jouées en direct ne prennent que les voix libres. Les pistes
** démarrent toutes sur le même compteur de pas : elles restent en mesure.
** Chaque pas joue sa note pendant les 3/4 du pas (puis silence), avec le
** volume de la note enregistrée ; les roues Pitch et Mod agissent aussi.
**
** Différences avec la version assembleur :
**   - le programme est un binaire brut chargé en $0800, mis en cassette par
**     oric_tap.py comme la version assembleur, et relancé par CALL#800 après
**     ESC. clavier-midi.cfg met les variables après tout le programme, et
**     main() leur redonne leur valeur de départ. Modifié le 2026-12-07 by
**     GliouCNR©70 - la cassette faite par cc65 (ligne BASIC en $0501, relancée
**     par RUN) ne marchait pas sur le vrai Oric ;
**   - la demande d'identité est comptée en tops de 10 ms (200 = 2 s) et non
**     en tours de boucle, le C tournant moins vite que l'assembleur.
**
** Les registres de l'ACIA et de la VIA ne sont lus et écrits qu'à des
** adresses fixes (lda $0380, sta $0381...), jamais par un pointeur indexé :
** une lecture de trop en $0380 ferait perdre un octet MIDI.
*/
#include <6502.h>
#include "tables.h"

/* ----- Adresses -------------------------------------------------------- */
#define ADATA (*(volatile unsigned char *)0x0380)  /* octet reçu / à envoyer */
#define ASTAT (*(volatile unsigned char *)0x0381)  /* état ; écrire = remise à zéro */
#define ACMD  (*(volatile unsigned char *)0x0382)  /* commande */
#define ACTL  (*(volatile unsigned char *)0x0383)  /* contrôle */
#define T2L   (*(volatile unsigned char *)0x0308)  /* VIA timer 2, octet bas */
#define T2H   (*(volatile unsigned char *)0x0309)  /* octet haut (l'écrire le relance) */
#define PCR   (*(volatile unsigned char *)0x030C)  /* VIA : commande de l'AY */
#define IFR   (*(volatile unsigned char *)0x030D)  /* bit 5 = timer 2 arrivé à 0 */
#define ORA   (*(volatile unsigned char *)0x030F)  /* VIA port A : bus de l'AY */
#define KEY   (*(volatile unsigned char *)0x02DF)  /* touche de la ROM (bit 7 = nouvelle) */
#define FLAGS (*(volatile unsigned char *)0x026A)  /* bit 0 curseur, bit 3 sans bip */
#define TENUE (*(volatile unsigned char *)0x0208)  /* touche tenue (bit 7), $38 = aucune */

/* Touches tenues lues en $0208 (codes de la matrice du clavier, ROM 1.1) */
#define T_HAUT  0x9E                    /* E : roue Pitch vers le haut */
#define T_BAS   0xB9                    /* D : roue Pitch vers le bas */
#define T_PLUS  0x91                    /* R : roue Mod, plus */
#define T_MOINS 0x99                    /* F : roue Mod, moins */
#define PAS_PITCH  4                    /* par top de 10 ms : 0 à +63 en 0,16 s */
#define RETOUR     8                    /* retour au milieu, touche lâchée */
#define PAS_MOD    2                    /* 0 à 127 en 0,64 s */

#define TOP   10000                     /* 10 ms à 1 MHz */
#define ECRAN ((unsigned char *)0xBB80)
#define LIGNE(r) (ECRAN + 40 * (r))
#define LIBRE 0xFF                      /* voix sans note */

/* Pistes en boucle */
#define NPAS     16                     /* pas d'une séquence */
#define DIRECT   0                      /* voix libre, jouée en direct */
#define ENREG    1                      /* enregistrement en cours */
#define BOUCLE   2                      /* la piste rejoue sa séquence */
#define AUCUNE   0xFF                   /* aucune piste en enregistrement */
#define DUREE_MIN 6                     /* tops de 10 ms par pas : 250 à la noire */
#define DUREE_MAX 50                    /* 30 à la noire */

/* ----- Variables -------------------------------------------------------- */
static unsigned char oldflags;
static unsigned char status;            /* dernier octet d'état MIDI */
static unsigned char count;             /* octets de données déjà reçus */
static unsigned char d[2];              /* note (ou contrôleur), vélocité (ou valeur) */
static unsigned char horloge;           /* compte les notes, pour la plus ancienne */
static unsigned char velo;              /* 1 = vélocité OUI (touche V) */
static unsigned char vgen;              /* volume général, 0 à 15 (flèches) */
static signed char bendv;               /* roue Pitch, -64 à +63 */
static unsigned char modv;              /* roue Mod, 0 à 127 */
static unsigned char phase;             /* pas du vibrato, 0 à 15 */
static unsigned char oidx;              /* décalage de hauteur + 80 (index de fac) */
static unsigned char pending;           /* voix à remettre à la bonne hauteur (bits 0-2) */
static signed char bend_vu;             /* roues affichées */
static unsigned char mod_vu;
static unsigned char pitch_clavier;     /* 1 = la roue Pitch vient des touches E / D */
static unsigned char vnote[3];          /* note de chaque voix (LIBRE = rien) */
static unsigned char vvol[3];           /* volume de chaque voix */
static unsigned char vage[3];           /* « heure » du début de la note */
static unsigned char insx;              /* 1 = dans un SysEx (après F0) */
static unsigned char sxlen;             /* octets du SysEx rangés */
#define SXMAX 40
static unsigned char sxbuf[SXMAX];      /* le SysEx, sans F0 ni F7 (40 pour le nom) */
static unsigned char nomusb;            /* 1 = le nom vient de la LOCI ou d'Oricutron */
static unsigned char ident;             /* 1 = un clavier a répondu à la dernière demande */
static unsigned char manque;            /* demandes restées sans réponse (2 au plus) */
static unsigned char nomok;             /* 1 = un nom de clavier est affiché */
static unsigned char qui_id[7];         /* fabricant (3), famille et modèle (4) */
static unsigned char ancien[7];         /* le clavier affiché */
static unsigned char attente;           /* tops de 10 ms depuis la dernière demande */
static unsigned char dsr;               /* dernier DSR lu, bit 6 (0 = clavier relié) */
static unsigned char etat[3];           /* DIRECT, ENREG ou BOUCLE pour chaque voix */
static unsigned char seq[3][NPAS];      /* note de chaque pas (LIBRE = silence) */
static unsigned char svol[3][NPAS];     /* volume de chaque pas */
static unsigned char lon[3];            /* pas de la séquence (1 à 16) */
static unsigned char nrec;              /* pas déjà enregistrés */
static unsigned char rec;               /* piste en enregistrement (AUCUNE) */
static unsigned char duree;             /* tops de 10 ms par pas */
static unsigned char gate;              /* top où la note du pas se tait */
static unsigned char tic;               /* tops depuis le début du pas */
static unsigned int npas;               /* compteur de pas commun aux pistes */

static const char chiffres[] = "0123456789ABCDEF";
static const unsigned char voff[3] = { 0, 80, 160 };   /* lignes 6, 8 et 10 */

/* ----- Textes ----------------------------------------------------------- */
static const char x_aucun[] = "AUCUN CLAVIER";

struct texte { unsigned char *ou; const char *quoi; };
static const struct texte textes[] = {
    { LIGNE(1),      "\x10\x03" },      /* papier noir, encre jaune */
    { LIGNE(1) + 3,  "CLAVIER MIDI ORIC - 3 VOIX (C)" },
    { LIGNE(3),      "\x10\x07" },      /* encre blanche */
    { LIGNE(3) + 3,  "ACIA EN $0380 - LOCI OU ORICUTRON" },
    { LIGNE(4) + 3,  "CLAVIER" },
    { LIGNE(4) + 11, "PAS DE REPONSE" },
    { LIGNE(6),      "\x10\x06" },      /* encre cyan */
    { LIGNE(6) + 3,  "VOIX A" },
    { LIGNE(8),      "\x10\x06" },
    { LIGNE(8) + 3,  "VOIX B" },
    { LIGNE(10),     "\x10\x06" },
    { LIGNE(10) + 3, "VOIX C" },
    { LIGNE(12),     "\x10\x06" },
    { LIGNE(12) + 3, "PITCH" },
    { LIGNE(13),     "\x10\x06" },
    { LIGNE(13) + 3, "MOD" },
    { LIGNE(15),     "\x10\x07" },
    { LIGNE(15) + 3, "DERNIER MESSAGE MIDI" },
    { LIGNE(18),     "\x10\x06" },
    { LIGNE(18) + 3, "VOLUME" },
    { LIGNE(20),     "\x10\x07" },
    { LIGNE(20) + 3, "FLECHES - VOLUME   ESC - SORTIR" },
    { LIGNE(21),     "\x10\x07" },
    { LIGNE(21) + 3, "E/D - PITCH        R/F - MOD" },
    { LIGNE(22),     "\x10\x07" },
    { LIGNE(22) + 3, "V - VELOCITE" },
    { LIGNE(7),      "\x10\x02" },    /* pistes : encre verte */
    { LIGNE(9),      "\x10\x02" },
    { LIGNE(11),     "\x10\x02" },
    { LIGNE(24),     "\x10\x02" },
    { LIGNE(24) + 3, "1/2/3 - BOUCLES  ESPACE - SILENCE" },
    { LIGNE(25),     "\x10\x02" },
    { LIGNE(25) + 3, "+/- - TEMPO" },
};

/* Tables fabricants et modèles retirées le 2026-12-07 by GliouCNR©70 : le
** vrai nom vient de la LOCI (firmware MIDI nom) ou d'Oricutron ; sinon les
** codes de la réponse d'identité sont écrits en hexa. */

/* Demande d'identité, à tous les appareils (7F) puis à l'appareil 0 (Yamaha) */
static const unsigned char req_id[12] = {
    0xF0, 0x7E, 0x7F, 0x06, 0x01, 0xF7,
    0xF0, 0x7E, 0x00, 0x06, 0x01, 0xF7
};

/* ----- Puce son : registre r = v (comme WriteToAY de la ROM, $F590) ------
** Interruptions coupées : la ROM lit le clavier par les mêmes registres. */
static void ay(unsigned char r, unsigned char v)
{
    unsigned char p;
    if (r == 7) v |= 0x40;              /* port A en sortie : le clavier */
    SEI();
    ORA = r;
    p = PCR | 0xEE;                     /* choisit le registre */
    PCR = p;
    p = (p & 0x11) | 0xCC;              /* puis repos */
    PCR = p;
    ORA = v;
    PCR = p | 0xEC;                     /* écrit la valeur */
    PCR = p;
    CLI();
}

/* ----- Écran ------------------------------------------------------------ */
static void efface(void)
{
    unsigned int i;
    for (i = 0; i < 1120; ++i) ECRAN[i] = ' ';
}

/* Écrit s en p, rend la case qui suit. */
static unsigned char *ecris(unsigned char *p, const char *s)
{
    while (*s) *p++ = *s++;
    return p;
}

/* Écrit v en 2 chiffres hexa en p, rend p + 2. */
static unsigned char *hexa(unsigned char *p, unsigned char v)
{
    p[0] = chiffres[v >> 4];
    p[1] = chiffres[v & 15];
    return p + 2;
}

/* Barre de 15 cases en p : n cases « = », le reste en espaces. */
static void barre(unsigned char *p, unsigned char n)
{
    unsigned char i;
    for (i = 0; i < 15; ++i) p[i] = i < n ? '=' : ' ';
}

/* Une voix (x) : nom de la note, octave, barre de volume */
static void affiche(unsigned char x)
{
    unsigned char *p = LIGNE(6) + voff[x];
    unsigned char n = vnote[x];
    const char *nom;
    if (n == LIBRE) {
        p[10] = '-'; p[11] = '-';
        p[12] = ' '; p[13] = ' '; p[14] = ' ';
    } else {
        nom = noms + nom_idx[n];
        p[10] = nom[0]; p[11] = nom[1]; p[12] = nom[2]; p[13] = nom[3];
        p[14] = octave[n];
    }
    barre(p + 17, vvol[x]);
}

/* Dernier message reçu, en hexa */
static void montre(void)
{
    unsigned char *p = LIGNE(15) + 25;
    hexa(p, status);
    hexa(p + 3, d[0]);
    hexa(p + 6, d[1]);
}

static void aff_vol(void)
{
    barre(LIGNE(18) + 10, vgen);
}

static void aff_velo(void)
{
    ecris(LIGNE(22) + 18, velo ? "OUI" : "NON");
}

/* Une piste (t) sous sa voix : état et les 16 pas
** (o = note, . = silence, * = pas joué, + = prochain pas à enregistrer ;
** pas de _ : l'Oric l'affiche comme un £). */
static void aff_piste(unsigned char t)
{
    unsigned char *p = LIGNE(7) + voff[t];
    unsigned char i, c, pos;
    ecris(p + 3, etat[t] == ENREG ? "ENREG " : etat[t] == BOUCLE ? "BOUCLE" : "      ");
    pos = etat[t] == BOUCLE ? npas % lon[t] : 0xFF;
    for (i = 0; i < NPAS; ++i) {
        c = ' ';
        if (etat[t] == ENREG) {
            if (i < nrec) c = seq[t][i] == LIBRE ? '.' : 'o';
            else if (i == nrec) c = '+';
        } else if (etat[t] == BOUCLE && i < lon[t]) {
            c = i == pos ? '*' : seq[t][i] == LIBRE ? '.' : 'o';
        }
        p[10 + i] = c;
    }
}

/* Tempo en noires par minute : 1500 / tops par pas (un pas = 1/4 de noire) */
static void aff_tempo(void)
{
    unsigned char *p = LIGNE(25) + 15;
    unsigned char b = (unsigned char)(1500 / duree);
    p[0] = b >= 100 ? '0' + b / 100 : ' ';
    p[1] = '0' + (b / 10) % 10;
    p[2] = '0' + b % 10;
}

/* Roue Pitch : 17 cases, repère au milieu ; position = roue / 8, arrondie
** vers le haut au-dessus de 0 (+63 donne +8, la dernière case, comme -64
** donne -8). */
static void aff_pitch(void)
{
    unsigned char *p = LIGNE(12) + 10;
    unsigned char i;
    signed char pos;
    for (i = 0; i < 17; ++i) p[i] = '-';
    p[8] = '!';
    if (bendv >= 0) pos = (bendv + 7) >> 3;
    else pos = -((7 - bendv) >> 3);     /* -1 à -8 : vers le bas */
    p[8 + pos] = '*';
}

static void aff_mod(void)
{
    barre(LIGNE(13) + 10, modv >> 3);
}

/* ----- Voix ------------------------------------------------------------- */
/* Période d'une voix (x) avec le décalage : période x facteur / 1024. */
static void per_voix(unsigned char x)
{
    unsigned long r = (unsigned long)per[vnote[x]] * fac[oidx];
    unsigned int p = (unsigned int)(r >> 10);
    if (p > 0x0FFF) p = 0x0FFF;         /* la période tient sur 12 bits */
    ay(x << 1, (unsigned char)p);
    ay((x << 1) + 1, (unsigned char)(p >> 8));
}

/* Volume d'une voix (x) : volume de la note moins (15 - volume général). */
static void vol_voix(unsigned char x)
{
    unsigned char baisse = 15 - vgen;
    ay(8 + x, vvol[x] > baisse ? vvol[x] - baisse : 0);
}

/* Voix x libre et muette */
static void coupe(unsigned char x)
{
    vnote[x] = LIBRE;
    vvol[x] = 0;
    ay(8 + x, 0);
    affiche(x);
}

static void silence(void)
{
    coupe(2);
    coupe(1);
    coupe(0);
}

static void fin_enreg(void);

static void note_on(void)
{
    unsigned char x, v;
    v = velo ? vel_vol[d[1]] : 15;      /* vélocité NON : volume plein */
    if (rec != AUCUNE) {                /* enregistrement : la note va au pas suivant */
        x = rec;
        seq[x][nrec] = d[0];
        svol[x][nrec] = v;
        ++nrec;
        goto joue;                      /* on l'entend pendant qu'on la tient */
    }
    for (x = 3; x-- > 0; )              /* la note joue déjà ? on reprend sa voix */
        if (etat[x] == DIRECT && vnote[x] == d[0]) goto joue;
    for (x = 0; x < 3; ++x)             /* sinon une voix libre, de A à C */
        if (etat[x] == DIRECT && vnote[x] == LIBRE) goto joue;
    /* sinon la plus ancienne des voix jouées en direct (écart signé : l'horloge
    ** tourne sur 8 bits) ; aucune si les 3 pistes bouclent */
    v = AUCUNE;
    for (x = 0; x < 3; ++x)
        if (etat[x] == DIRECT &&
            (v == AUCUNE || (signed char)(vage[x] - vage[v]) < 0)) v = x;
    if (v == AUCUNE) return;
    x = v;
    v = velo ? vel_vol[d[1]] : 15;
joue:
    vnote[x] = d[0];
    vage[x] = ++horloge;
    vvol[x] = v;
    per_voix(x);
    vol_voix(x);
    affiche(x);
    if (rec != AUCUNE) {
        aff_piste(x);
        if (nrec == NPAS) fin_enreg();  /* 16 pas : la piste boucle */
    }
}

static void note_off(void)
{
    unsigned char x;
    for (x = 3; x-- > 0; )
        if (etat[x] != BOUCLE && vnote[x] == d[0]) {   /* pas les boucles */
            coupe(x);
            return;
        }
    /* note inconnue (déjà volée par une autre) */
}

/* Flèche (8 gauche, 9 droite, 10 bas, 11 haut) : volume général */
static void fleche(unsigned char k)
{
    if (k == 9 || k == 11) {
        if (vgen == 15) return;
        ++vgen;
    } else {
        if (vgen == 0) return;
        --vgen;
    }
    vol_voix(2);                        /* les voix qui jouent changent tout de suite */
    vol_voix(1);
    vol_voix(0);
    aff_vol();
}

/* ----- Pistes en boucle ------------------------------------------------- */
/* Fin de l'enregistrement : la piste boucle sur les pas enregistrés (aucun
** pas : elle redevient libre). */
static void fin_enreg(void)
{
    unsigned char t = rec;
    rec = AUCUNE;
    if (nrec) {
        lon[t] = nrec;
        etat[t] = BOUCLE;
    } else etat[t] = DIRECT;
    coupe(t);
    aff_piste(t);
}

/* Touche 1, 2 ou 3 : piste t */
static void piste(unsigned char t)
{
    if (etat[t] == ENREG) {             /* fin de l'enregistrement */
        fin_enreg();
        return;
    }
    if (etat[t] == BOUCLE) {            /* arrêt : la voix redevient libre */
        etat[t] = DIRECT;
    } else {                            /* enregistrement (une seule piste à la fois) */
        if (rec != AUCUNE) fin_enreg();
        etat[t] = ENREG;
        rec = t;
        nrec = 0;
    }
    coupe(t);
    aff_piste(t);
}

/* ESPACE pendant l'enregistrement : un pas de silence */
static void pas_silence(void)
{
    if (rec == AUCUNE) return;
    seq[rec][nrec] = LIBRE;
    svol[rec][nrec] = 0;
    ++nrec;
    aff_piste(rec);
    if (nrec == NPAS) fin_enreg();
}

/* + ou - : tempo */
static void tempo(signed char sens)
{
    if (sens > 0 && duree > DUREE_MIN) --duree;
    else if (sens < 0 && duree < DUREE_MAX) ++duree;
    gate = (unsigned char)(duree * 3 / 4);
    aff_tempo();
}

/* Pas suivant : chaque piste qui boucle joue la note de son pas */
static void pas_suivant(void)
{
    unsigned char t, n;
    ++npas;
    for (t = 0; t < 3; ++t) {
        if (etat[t] != BOUCLE) continue;
        n = (unsigned char)(npas % lon[t]);
        vnote[t] = seq[t][n];
        vvol[t] = svol[t][n];
        if (vnote[t] == LIBRE) ay(8 + t, 0);
        else {
            per_voix(t);
            vol_voix(t);
        }
        affiche(t);
        aff_piste(t);
    }
}

/* Aux 3/4 du pas : les notes des boucles se taisent (on entend chaque pas,
** même deux notes pareilles à la suite). */
static void fin_note(void)
{
    unsigned char t;
    for (t = 0; t < 3; ++t)
        if (etat[t] == BOUCLE && vnote[t] != LIBRE) ay(8 + t, 0);
}

/* ----- Nom du clavier --------------------------------------------------- */
/* Efface la place du nom (ligne 4, colonnes 11 à 39) */
static void nom_eff(void)
{
    unsigned char *p = LIGNE(4);
    unsigned char i;
    for (i = 11; i < 40; ++i) p[i] = ' ';
}

/* AUCUN CLAVIER affiché, et silence */
static void aucun(void)
{
    nomok = 0;
    nomusb = 0;
    silence();
    nom_eff();
    ecris(LIGNE(4) + 11, x_aucun);
}

/* Envoie b par l'ACIA, dès qu'elle est prête (bit 4 = registre d'envoi vide).
** Sans réponse après 256 essais (pas de clavier, pas d'ACIA) l'octet est perdu. */
static void envoi(unsigned char b)
{
    unsigned char n = 0;
    do {
        if (ASTAT & 0x10) {
            ADATA = b;
            return;
        }
    } while (--n);
}

static void demande(void)
{
    unsigned char i;
    for (i = 0; i < 12; ++i) envoi(req_id[i]);
}

/* Toutes les 2 s : le clavier a-t-il répondu à la demande d'avant ? */
static void qui(void)
{
    if (ident) {                        /* oui : on compte de nouveau */
        ident = 0;
        manque = 0;
    } else if (manque < 2) {            /* non */
        if (++manque == 2) aucun();     /* 2 fois sans réponse : débranché */
    }
    demande();
}

/* Réponse d'identité (sxbuf = les octets après F0, sans F7) :
**   7E dd 06 02 fabricant(1 ou 3 octets) famille(2) modèle(2) version(4) */
static void analyse(void)
{
    unsigned char i, x;
    unsigned char *p;
    /* Nom envoyé par la LOCI ou Oricutron : 7D 'N' 'A' 'M' 'E' nom */
    if (sxbuf[0] == 0x7D && sxbuf[1] == 'N' && sxbuf[2] == 'A' &&
        sxbuf[3] == 'M' && sxbuf[4] == 'E') {
        if (sxlen <= 5) return;
        ident = 1;
        nomok = 1;
        nomusb = 1;
        nom_eff();
        p = LIGNE(4) + 11;
        for (i = 5; i < sxlen && i < 5 + 29; ++i) *p++ = sxbuf[i];
        return;
    }
    if (sxbuf[0] != 0x7E || sxbuf[2] != 0x06 || sxbuf[3] != 0x02) return;
    qui_id[0] = sxbuf[4];               /* fabricant sur 1 octet, ou 00 + 2 octets */
    if (sxbuf[4] == 0) {
        qui_id[1] = sxbuf[5];
        qui_id[2] = sxbuf[6];
        x = 7;
    } else {
        qui_id[1] = 0;
        qui_id[2] = 0;
        x = 5;
    }
    for (i = 0; i < 4; ++i) qui_id[3 + i] = sxbuf[x + i];
    ident = 1;
    if (nomusb) return;                 /* le vrai nom est déjà affiché */
    /* même clavier que celui affiché ? alors rien à réécrire */
    if (nomok) {
        for (i = 0; i < 7; ++i)
            if (qui_id[i] != ancien[i]) break;
        if (i == 7) return;
    }
    for (i = 0; i < 7; ++i) ancien[i] = qui_id[i];
    nomok = 1;
    nom_eff();
    p = LIGNE(4) + 11;
    for (x = 0; x < 7; ++x)             /* les codes en hexa */
        p = hexa(p, qui_id[x]) + 1;
}

/* ----- Un octet MIDI ------------------------------------------------------ */
static void octet(unsigned char b)
{
    unsigned char s;
    if (b >= 0xF8) return;              /* temps réel (horloge, start...) : ignoré */
    if (b & 0x80) {                     /* octet d'état */
        if (b == 0xF7 && insx) analyse();   /* fin d'un SysEx */
        insx = (b == 0xF0);             /* un SysEx commence par F0 */
        sxlen = 0;
        status = b;                     /* gardé (« running status ») */
        count = 0;
        return;
    }
    if (insx) {                         /* dans un SysEx : on range l'octet */
        if (sxlen < SXMAX) sxbuf[sxlen++] = b;
        return;
    }
    d[count++] = b;
    s = status & 0xF0;
    if (s != 0xC0 && s != 0xD0 && count < 2) return;   /* il manque un octet */
    count = 0;
    if (s == 0xE0) {                    /* roue Pitch : msb - 64, signé */
        montre();
        bendv = (signed char)(d[1] - 64);
        pitch_clavier = 0;              /* la vraie roue reprend la main */
        return;
    }
    if (s >= 0xC0) return;              /* C0, D0, F0 : rien à jouer */
    montre();
    if (s == 0x90) {
        if (d[1]) note_on();
        else note_off();                /* vélocité 0 = note relâchée */
    } else if (s == 0x80) {
        note_off();
    } else if (s == 0xB0) {
        if (d[0] == 1 || d[0] == 10) modv = d[1];  /* roue Mod (10 : KeyStep 32) */
        else if (d[0] == 120 || d[0] == 123) silence();
    }
}

/* ----- Roues au clavier de l'Oric (touche tenue en $0208) -------------- */
static void roues_clavier(void)
{
    unsigned char t = TENUE;
    if (t == T_HAUT) {                     /* Pitch vers le haut */
        pitch_clavier = 1;
        bendv = bendv > 63 - PAS_PITCH ? 63 : bendv + PAS_PITCH;
    } else if (t == T_BAS) {              /* Pitch vers le bas */
        pitch_clavier = 1;
        bendv = bendv < -64 + PAS_PITCH ? -64 : bendv - PAS_PITCH;
    } else if (pitch_clavier) {         /* lâchée : retour au milieu */
        if (bendv > RETOUR) bendv -= RETOUR;
        else if (bendv < -RETOUR) bendv += RETOUR;
        else {
            bendv = 0;
            pitch_clavier = 0;
        }
    }
    if (t == T_PLUS) modv = modv > 127 - PAS_MOD ? 127 : modv + PAS_MOD;
    else if (t == T_MOINS) modv = modv < PAS_MOD ? 0 : modv - PAS_MOD;
}

/* ----- Top des 10 ms : vibrato, décalage de hauteur, roues, identité ----- */
static void top(void)
{
    unsigned char o;
    T2L = TOP & 255;                    /* relance le timer (efface le drapeau) */
    T2H = TOP >> 8;
    roues_clavier();
    if (++tic >= duree) {               /* horloge des pistes */
        tic = 0;
        pas_suivant();
    } else if (tic == gate) fin_note();
    phase = (phase + 1) & 15;
    o = (unsigned char)(vib[((modv << 1) & 0xF0) | phase] + bendv + 80);
    if (o != oidx) {                    /* décalage changé : les 3 voix à refaire */
        oidx = o;
        pending = 7;
    }
    if (bendv != bend_vu) {
        bend_vu = bendv;
        aff_pitch();
    }
    if (modv != mod_vu) {
        mod_vu = modv;
        aff_mod();
    }
    if (++attente >= 200) {             /* toutes les 2 s : qui est là ? */
        attente = 0;
        qui();
    }
}

/* ----- Programme -------------------------------------------------------- */
int main(void)
{
    unsigned char a, k, x;
    const struct texte *t;

    oldflags = FLAGS;
    FLAGS = (oldflags & 0xFE) | 0x08;   /* cache le curseur, coupe le bip des touches */
    KEY = 0;
    vgen = 15;                          /* volume général plein */
    velo = 1;                           /* vélocité OUI */
    rec = AUCUNE;                       /* pistes : toutes libres */
    duree = 12;                         /* 125 à la noire */
    gate = 9;
    oidx = 80;                          /* décalage de hauteur 0 */
    vnote[0] = vnote[1] = vnote[2] = LIBRE;
    pitch_clavier = 0;
    nomok = nomusb = 0;                 /* aucun nom affiché (aussi après CALL#800) */
    insx = 0;
    bend_vu = 0x7F;                     /* force le premier affichage des roues */
    mod_vu = 0xFF;
    T2L = TOP & 255;                    /* premier top dans 10 ms */
    T2H = TOP >> 8;
    efface();
    for (t = textes; t < textes + sizeof textes / sizeof textes[0]; ++t)
        ecris(t->ou, t->quoi);
    aff_vol();
    aff_velo();
    aff_tempo();

    /* ACIA : 19200 bauds, 8 bits, horloge interne ; DTR actif, sans interruption */
    ASTAT = 0;                          /* remise à zéro */
    ACTL = 0x1F;
    ACMD = 0x0B;
    dsr = ASTAT & 0x40;                 /* DSR de départ */

    ay(7, 0x38);                        /* 3 voix en son pur, pas de bruit */
    silence();
    demande();                          /* qui est là ? */

    for (;;) {
        k = KEY;
        if (k & 0x80) {                 /* touche nouvelle */
            KEY = 0;
            k &= 0x7F;
            if (k == 27) break;         /* ESC */
            if (k >= 8 && k < 12) fleche(k);
            else if ((k & 0xDF) == 'V') {   /* V ou v : vélocité OUI ou NON */
                velo ^= 1;
                aff_velo();
            }
            else if (k >= '1' && k <= '3') piste(k - '1');
            else if (k == ' ') pas_silence();
            else if (k == '+' || k == '=') tempo(1);
            else if (k == '-') tempo(-1);
        }
        a = ASTAT;
        if ((a & 0x40) != dsr) {        /* DSR a changé : clavier branché ou retiré */
            dsr = a & 0x40;
            if (dsr == 0) {             /* branché : on demande tout de suite */
                manque = 0;
                attente = 150;          /* et encore dans 0,5 s */
                demande();
            } else {                    /* retiré : AUCUN CLAVIER tout de suite */
                manque = 2;
                ident = 0;
                aucun();
            }
        }
        if (a & 0x08) {                 /* un octet MIDI */
            octet(ADATA);
            continue;
        }
        if (IFR & 0x20) top();
        if (pending) {                  /* une voix à remettre à la bonne hauteur */
            x = (pending & 4) ? 2 : (pending & 2) ? 1 : 0;
            pending &= ~(1 << x);
            if (vnote[x] != LIBRE) per_voix(x);
        }
    }

    silence();
    ACMD = 0x02;                        /* DTR coupé, interruptions toujours bloquées */
    KEY = 0;
    efface();
    FLAGS = oldflags;
    return 0;
}
