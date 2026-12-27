"""Nastro telato: strati sui fianchi, trama sul dorso, giunte dei giri, sabbia; cartone con carta stampata illeggibile; spine color paglia."""
na, ct, sp_ = (cl == classe(k) for k in ("Nastro", "Cartone", "Spina")); r_ = np.hypot(pos[:, 0], pos[:, 2] - .0675); an = np.arctan2(pos[:, 2] - .0675, pos[:, 0]); lem = ob == nomi.index("lembo"); y = pos[:, 1]
fianco = na & ~lem & (np.abs(nor[:, 1]) > .6); q1 = lambda v, f, s, n=2: fbm(np.stack([v, np.zeros(N), np.zeros(N)], 1), f, s, n)
rs = r_ + .0007 * (rum(np.stack([np.cos(an), np.sin(an), y * 0], 1), 2.2, 5) - .5)      # strati appena irregolari, senza salto a fine giro
fili = q1(rs, 3600, 7, 2); larghi = q1(rs, 700, 9, 2); C = lin(np.array([[146, 140, 130.]])).repeat(N, 0) * (1 + .20 * (largo - .5) + .10 * (fine - .5))[:, None]
C = np.where(fianco[:, None], lin(np.array([176, 172, 160.]))[None] * (.62 + .62 * sm(.30, .62, fili) * (.55 + .8 * larghi))[:, None], C)
dorso = na & ~fianco; C = np.where(dorso[:, None], C * lin(np.array([246, 226, 200.])), C); C = np.where(lem[:, None], C * .72, C); trama = .5 + .5 * np.sin(y * 2 * np.pi / .00085); ordito = .5 + .5 * np.sin(np.where(lem, pos[:, 0], an * .0675) * 2 * np.pi / .0021)
C = C * (1 + dorso * (.09 * (trama - .5) + .05 * (ordito - .5)))[:, None]
for g, w in ((-38, .0006), (-52, .0005), (-19, .0004)):      # giunte: dove finisce un giro
    d = np.abs(np.arctan2(np.sin(an - np.radians(g)), np.cos(an - np.radians(g)))) * .0675; C = mix(C, lin(np.array([74, 70, 64.])), dorso * ~lem * sm(w, w * .3, d) * .75)
terra = sm(.40, .66, fbm(pr, 34, 61, 4)) * dorso * (.55 + .4 * sm(.45, .7, medio)); C = mix(C, lin(np.array([142, 96, 62.])), terra * .75)
punti = sm(.80, .86, fbm(pr, 620, 65, 2)) * fianco; C = mix(C, lin(np.array([120, 72, 44.])), punti * .8)
dentro = ct & (r_ < .0405) & (np.abs(nor[:, 1]) < .5); C = np.where(ct[:, None], lin(np.array([194, 146, 100.]))[None] * (.86 + .28 * fbm(pr * [1, 5, 1], 260, 31, 3))[:, None], C)
C = np.where(dentro[:, None], lin(np.array([222, 212, 200.]))[None] * (.90 + .18 * largo + .06 * fine)[:, None], C)      # carta
s = an * .0398; passo = .00235; riga = np.floor(y / passo); f_ = y / passo - riga; blocco = np.floor(s / .036); cas = lambda a, b, k: np.modf(np.abs(np.sin(a * 12.9898 + b * 78.233 + k * 37.7) * 43758.5453))[0]
fin = blocco * .036 + .006 + .026 * (.45 + .55 * cas(blocco, riga, 1)); u_ = s / .00062 + 7 * cas(riga, blocco, 2); lettera = cas(np.floor(u_), riga, 3); parola = cas(np.floor(u_ / 5.3), riga, 4)
corpo_ = (np.modf(np.abs(u_))[0] > .28) & (f_ > .30) & (f_ < np.where(lettera > .72, .74, .60)) & (parola > .16); scritto = dentro & (s > blocco * .036 + .004) & (s < fin) & (np.abs(y) < .0205) & (cas(riga, blocco, 6) > .16) & corpo_
C = mix(C, lin(np.array([92, 86, 92.])), scritto * .72)
C = np.where(sp_[:, None], lin(np.array([233, 210, 156.]))[None] * (.84 + .30 * fbm(pr, 300, 77, 3))[:, None], C); base_ = sm(.0705, .0675, r_) * sp_; C = mix(C, lin(np.array([164, 110, 66.])), base_ * .6)
sporco = np.where(sp_, .05, np.where(dentro, sporco * .5, np.clip(sporco * .8 + terra * .5, 0, 1)))
