"""Acciaio satinato: righe di spazzolatura per il lungo, solchi scuri, ruggine calda alle punte, al tallone e a macchie."""
ac = cl == classe("Acciaio"); C = np.where(ac[:, None], lin(BASE)[cl], C)
spazzola = fbm(pr * [1, 1, .06], 900, 61, 3); C = C * (1 + ac * (.26 * (spazzola - .5) + .22 * (largo - .5)))[:, None]
C = mix(C, lin(np.array([226, 218, 206.])), ac * sm(.0006, .0001, dist) * (.30 + .25 * largo))
C = mix(C, lin(np.array([74, 58, 46.])), ac * sm(.95, .55, ao) * .65)
rug = sm(.52, .70, fbm(pr, 95, 71, 4)); dove = np.clip(sm(.150, .168, Z) * .8 + sm(.022, .0, Z) * .8 + sm(.60, .72, largo) * .55, 0, 1); rug = rug * dove
C = mix(C, lin(np.array([142, 80, 42.])), rug * .75); sporco = np.clip(sporco + rug * .5, 0, 1)
