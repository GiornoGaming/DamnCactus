"""Conti su acqua, recipienti e attrezzi che si consumano. python economia.py
Parte da curva_spine.py (velocita', durata delle zone, prezzi degli attrezzi nuovi) e gioca la condanna un minuto alla volta.
Domande: quanto si spende a ricomprare? si resta mai a secco? la riserva si riempie in tempo per il venditore?
Ipotesi da misurare in gioco: spine per pezzo, 30% del tempo fuori dal lavoro, quote di errori e di perfette."""
import curva_spine as C

CORPO = 1.0                                     # litri: il minimo e' 0, il massimo e' qui. Oltre comincia la riserva
SETE = {1: .15, 2: .2, 3: .25, 4: .3, 5: .4}    # litri al minuto (zona 1: pieno dura quasi 7 minuti; nel prototipo oggi sono 5, e chi e' alle prime armi restava a secco)
# zona: spine su un pezzo da cui si beve, litri se il pezzo e' ancora attaccato, litri se e' tagliato
PEZZI = {1: (42, .3, .6), 2: (72, .4, .8), 3: (1070, 1.5, 4), 4: (9600, 5, 15), 5: (12000, 8, 30)}
BORRACCIA = (2, 60)                             # litri, prezzo in spine: l'unica alla macchinetta
# dal venditore, pagati in acqua (scelta dell'utente, 2026-12-31): la fila di cio' che tiene l'acqua (litri che tiene, litri che costa) e quella delle spine (costo)
RECIPIENTI = [("secchio", 10, 2), ("tanica", 40, 10), ("cisterna", 200, 40)]
CONTENITORI = [("gilet", 1), ("marsupio", 4), ("zaino", 12), ("zaino grande", 25)]
# nome: zona, quanti usi, prezzo della confezione, pezzi nella confezione. La prima cannuccia, da sola, costa 5
PER_BERE = {1: ("carta", 1, 10, 5), 2: ("pieghevole", 10, 40, 1), 3: ("metallo", 20, 250, 1), 4: ("tubo", 20, 1500, 1), 5: ("pompa", 40, 6000, 1)}
# gesti prima di rompersi e prezzo del ricambio; quello nuovo costa come in curva_spine.py
RICAMBI = {"pinzette": (250, 20), "pettine": (170, 40), "nastro": (170, 80), "pinza": (125, 170), "rullo": (100, 350), "rasoio": (100, 750), "epilatore": (100, 1500), "decespugliatore": (85, 3300), "aspiraspine": (65, 7000)}
TAGLIO = {1: ("coltellino", 25, 50, 20), 3: ("sega", 15, 1200, 200), 5: ("motosega", 20, 32000, 5000)}       # tagli, prezzo da nuovo, ricambio
GIORNO = 10                                     # minuti: il venditore passa una volta al giorno
# velocita', premio medio delle monete, quota di errori, quota di perfette
GENTE = {"alle prime armi": (.7, 1.1, .35, .10), "normale": (1, 1.5, .15, .30), "bravo": (1.3, 2, .05, .60)}
def consumo(errori, perfette): return 1 - .5 * perfette     # una perfetta consuma la meta'. Un errore consuma come un gesto normale: costa gia' spine

def gioca(chi, dettagli=False):
    mano, premio, err, perf = GENTE[chi]; e = C.cerca(); usura = consumo(err, perf)
    corpo, riserva, capienza, secco, minuti = CORPO, 0., 0., 0, 0
    righe = []; presi = []; rec, cont = list(RECIPIENTI), list(CONTENITORI)
    taglio = None
    for i, (nome, z, durata, gesto) in enumerate(C.A):
        T = round(durata / mano); v = C.velocita(i, e) * C.UTILE * mano * 60        # spine al minuto
        guadagno = v * T * premio
        spine, attaccato, tagliato = PEZZI[z]; pezzi = v / spine
        spese = dict(cannucce=0., ricambi=0., lame=0.); una_tantum = 0
        if z in TAGLIO and (taglio is None or TAGLIO[z] != taglio) and nome != "mani nude": taglio = TAGLIO[z]; una_tantum += taglio[2]
        raccolta = persa = 0.; dry = 0; pieni = 0
        for m in range(T):
            minuti += 1
            if not capienza and nome != "mani nude" and m >= T // 4: capienza = BORRACCIA[0]; una_tantum += BORRACCIA[1]
            acqua = pezzi * (tagliato if taglio else attaccato); raccolta += acqua
            corpo -= SETE[z]
            if corpo < .3 and riserva > 0: b = min(riserva, CORPO - corpo); corpo += b; riserva -= b
            corpo += acqua
            if corpo > CORPO: riserva += corpo - CORPO; corpo = CORPO
            if riserva > capienza: persa += riserva - capienza; riserva = capienza
            if corpo <= 0: corpo = 0.; dry += 1
            n, usi, prezzo, conf = PER_BERE[z]; spese["cannucce"] += pezzi / usi * prezzo / conf
            if taglio: spese["lame"] += pezzi / taglio[1] * taglio[3]
            if nome in RICAMBI: g, p = RICAMBI[nome]; spese["ricambi"] += 60 * C.UTILE / gesto * usura / g * p
            if minuti % GIORNO == 0:                                                # il venditore: si compra sempre il meno caro che si puo' pagare, piu' cose per visita. Finita la merce, si porta via tutto
                pieni += riserva
                while capienza and (prossimi := sorted([(f[0][-1], f[0][0], f) for f in (rec, cont) if f], key=lambda x: x[0])) and riserva >= prossimi[0][0]:
                    costo, cosa, fila = prossimi[0]; riserva -= costo; presi.append((cosa, minuti, z)); voce = fila.pop(0); capienza = voce[1] if fila is rec else capienza
                if not rec and not cont: riserva = 0.
        secco += dry; tot = sum(spese.values())
        righe.append((nome, z, T, v, pezzi, 100 * tot / guadagno, *[100 * s / guadagno for s in spese.values()], 100 * una_tantum / guadagno, raccolta / T, SETE[z], capienza, pieni / max(1, T / GIORNO), dry))
    if dettagli:
        print(f"{'attrezzo':<16}zona min  spine/min pezzi/min | ricomprare%: tutto cannucce ricambi lame | nuovi% | acqua/min sete/min capienza  al venditore a visita  a secco")
        for r in righe: print(f"{r[0]:<16}{r[1]:>3}{r[2]:>5}{r[3]:>10.0f}{r[4]:>9.2f}  |{r[5]:>17.1f}{r[6]:>9.1f}{r[7]:>8.1f}{r[8]:>5.1f} |{r[9]:>6.1f} |{r[10]:>9.2f}{r[11]:>9.2f}{r[12]:>9.0f}{r[13]:>18.1f}{r[14]:>14}")
    if dettagli: print("dal venditore (visita ogni %d minuti): " % GIORNO + ", ".join(f"{c} al minuto {m} (zona {z})" for c, m, z in presi))
    return righe, secco, minuti

if __name__ == "__main__":
    for chi in GENTE:
        print(f"\n=== {chi} ==="); r, secco, minuti = gioca(chi, True)
        print(f"a secco {secco} minuti su {minuti}; il massimo speso a ricomprare: {max(x[5] for x in r):.0f}% del guadagno; massimo con gli acquisti nuovi (senza il prossimo attrezzo): {max(x[5] + x[9] for x in r):.0f}% (ne restano {100 * (1 - C.QUOTA):.0f})")
    print("\nQUANTO DURA UN ATTREZZO, in minuti di gioco, e quanto lavoro costa rifarlo:")
    e = C.cerca()
    for i, (n, z, _, g) in enumerate(C.A):
        if n in RICAMBI: print(f"  {n:<16}{RICAMBI[n][0] * g / C.UTILE / 60:5.1f} min   {60 * RICAMBI[n][1] / (C.velocita(i, e) * C.UTILE * 60 * C.PREMIO):4.0f} secondi")
