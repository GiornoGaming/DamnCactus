"""Conti sulla progressione: quanto ci vuole per un milione di spine, zona per zona. python curva_spine.py
Ipotesi da misurare nel prototipo: a mani nude 0,4 spine al secondo; il 30% del tempo va in cammino, acqua e depositi.
Per la pena una spina vale sempre 1. Bravura e pinzetta d'oro valgono solo monete."""
BASE, UTILE, META, PASSO = .4, .7, 1_000_000, 2
# nome, zona, minuti voluti, secondi di un gesto
A = [("mani nude", 1, 10, 2.5), ("pinzette", 1, 25, 2), ("pettine", 2, 25, 3), ("nastro", 2, 25, 3), ("pinza", 3, 30, 4), ("rullo", 3, 35, 5), ("rasoio", 4, 35, 5), ("epilatore", 4, 35, 5), ("decespugliatore", 5, 40, 6), ("aspiraspine", 5, 40, 8)]
N = len(A)
def velocita(i, extra): return BASE * PASSO ** i * extra ** (i / (N - 1))
def totale(extra): return sum(velocita(i, extra) * UTILE * m * 60 for i, (_, _, m, _) in enumerate(A))
def cerca():
    a, b = 1, 20
    for _ in range(60):
        c = (a + b) / 2; a, b = (c, b) if totale(c) < META else (a, c)
    return a
def gioca(prezzi, extra, mano, premio):
    """mano = quanto e' svelto chi gioca rispetto alla media; premio = moltiplicatore medio delle monete. Restituisce le ore."""
    t = tot = 0
    for i in range(N):
        v = velocita(i, extra) * UTILE * mano; s = (META - tot) / v if i == N - 1 else min((META - tot) / v, prezzi[i] / (v * premio * QUOTA)); tot += v * s; t += s
    return t / 3600
QUOTA, PREMIO = .6, 1.5      # parte delle monete che va nel prossimo attrezzo; premio medio di chi gioca normale
if __name__ == "__main__":
    e = cerca(); print(f"aiutanti e bonus alla fine: x{e:.2f}; attrezzi x{PASSO ** (N - 1)}; velocita' finale {velocita(N - 1, e):.0f}/s; ore {sum(a[2] for a in A) / 60:.1f}")
    tot = t = 0; prezzi, fine = [], {}
    print(f"{'attrezzo':<16}zona  min  spine/s  per gesto     fatte  totale%   ore  prezzo del prossimo")
    for i, (a, z, m, g) in enumerate(A):
        v = velocita(i, e); f = v * UTILE * m * 60; tot += f; t += m; prezzi.append(f * PREMIO * QUOTA); fine[z] = (f + fine.get(z, (0, 0, 0))[0], tot, t); print(f"{a:<16}{z:>3} {m:>5} {v:8.1f} {v * g:9.0f} {f:10.0f} {100 * tot / META:7.2f} {t / 60:6.2f} {prezzi[-1]:10.0f}")
    print("\nZONE (cactus: spine su un cactus x spine per ciuffo, ipotesi; tutti contati tranne la botte)")
    for (z, (f, T, m)), (q, k) in zip(fine.items(), ((334, 1), (360, 1), (1070, 4), (800, 12), (1000, 12))): print(f"  zona {z}: {f:8.0f} spine, totale {T:8.0f}, a {m / 60:.2f} h; {f / q / k:5.0f} cactus")
    print("\nCHI GIOCA (ore):", {n: round(gioca(prezzi, e, x, p), 1) for n, x, p in (("alle prime armi", .7, 1.1), ("normale", 1, 1.5), ("bravo", 1.3, 3), ("bravissimo", 1.5, 5))})
    print("se il premio valesse anche per la pena:", {n: round(gioca(prezzi, e, x * p / 1.5, 1.5), 1) for n, x, p in (("alle prime armi", .7, 1.1), ("normale", 1, 1.5), ("bravo", 1.3, 3), ("bravissimo", 1.5, 5))})
    fin = velocita(N - 1, e) * UTILE; print("\nRECIDIVO pena x3:", [f"{META * 3 ** c / fin / 3600:.0f}h" for c in range(1, 8)]); print("pena x2 e velocita' +60% a ciclo:", [f"{META * 2 ** c / (fin * 1.6 ** c) / 3600:.1f}h" for c in range(1, 8)])
    print("\nSACCA per 5 minuti di lavoro:", [f"{velocita(i, e) * UTILE * 300:.0f}" for i in range(N)])
