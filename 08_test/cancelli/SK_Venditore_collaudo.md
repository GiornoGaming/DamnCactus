# Esito del cancello: SK_Venditore, collaudo

Scritto da `_tools/cancello.ps1` il 2026-12-29 11:46.

| | |
|---|---|
| **Asset** | SK_Venditore |
| **Passaggio** | collaudo |
| **Data** | 2026-12-29 |
| **Esito** | verde sui controlli eseguiti; 3 voci non verificate, elencate sotto; 4 avvisi |
| **Giri di correzione** | 1 |
| **Bocciature dell'utente** | 0 |
| **Minuti dall'apertura** | non misurati: passaggio mai aperto con -Apri |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| Asset presente in ASSET_LIST.md | script (cancello.ps1) | presente | sì |
| Nome senza spazi, accenti, caratteri speciali: venditore_in_gioco.txt | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): venditore_in_gioco.txt | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 08_test/report/venditore_in_gioco.txt | script (cancello.ps1) | 272 byte, 2026-12-29 11:40 | sì |
| Nome senza spazi, accenti, caratteri speciali: vetrina_compra.txt | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): vetrina_compra.txt | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 08_test/report/vetrina_compra.txt | script (cancello.ps1) | 442 byte, 2026-12-29 11:45 | sì |
| Nome senza spazi, accenti, caratteri speciali: foglio.jpg | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): foglio.jpg | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 08_test/screenshot/venditore/foglio.jpg | script (cancello.ps1) | 257808 byte, 2026-12-29 11:40 | sì |
| Nome senza spazi, accenti, caratteri speciali: in_gioco.jpg | script (controlli/nomi.ps1) | a posto | sì |
| Nome secondo CONVENZIONI.md (pubblicato): in_gioco.jpg | script (controlli/nomi.ps1) | fuori convenzione | no (avviso) |
| File su disco: 08_test/screenshot/venditore_mani_stoffe/in_gioco.jpg | script (cancello.ps1) | 217166 byte, 2026-12-29 11:46 | sì |
| Piedi fermi in appoggio | a mano | al massimo 3.6 cm/s, prima 3.9 | sì |
| Attesa e vendita viste in sequenza | a mano | 1670 fotogrammi, strappo massimo 0.17 cm | sì |
| Acquisto da lontano, da vicino e a meta vendita | a mano | uguale alla versione approvata | sì |
| Stoffe e naso letti con la luce della vetrina | a mano | si distinguono, nero neutro | sì |

## Non verificato
- File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.
- Collaudo fisso del tipo di asset (scheda 12) con foglio allegato: nessuno script, e non registrato con -AMano.
- Nessun input esterno durante la prova: nessuno script, e non registrato con -AMano.

## Allegati
Nessuno.

## Note
mani, stoffe, naso nel barattolo, sguardo; tempo di fotogramma non misurato
