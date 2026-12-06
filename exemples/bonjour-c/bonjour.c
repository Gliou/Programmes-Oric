/* bonjour.c - exemple C (cc65) pour Sublime Text + Oricutron
** Créé le 2026-12-06 by GliouCNR©70
**
** Cmd+B : compile tous les .c du dossier (cl65 -t atmos) et lance la
** cassette bonjour.tap dans Oricutron.
*/
#include <conio.h>
#include <atmos.h>

int main(void)
{
    unsigned char i;

    clrscr();
    bgcolor(COLOR_BLUE);
    textcolor(COLOR_WHITE);
    gotoxy(5, 2);
    cputs("BONJOUR DEPUIS SUBLIME TEXT !");
    for (i = 0; i < 6; ++i) {
        gotoxy(2 + i * 3, 5 + i * 2);
        cputs("ORIC ATMOS EN C");
    }
    atmos_ping();
    gotoxy(5, 24);
    cputs("APPUYEZ SUR UNE TOUCHE");
    cgetc();
    bgcolor(COLOR_BLACK);
    clrscr();
    return 0;
}
