"""Acciaio brunito mangiato dalla ruggine a chiazze sgranate, orli lucidi, denti piu' scuri verso la radice."""
C = lin(np.array([[112, 114, 136.]])).repeat(N, 0); spazzola = fbm(pr * [1, 1, .08], 800, 61, 3); C = C * (1 + .26 * (spazzola - .5) + .24 * (largo - .5))[:, None]
grana = fbm(pr, 1900, 71, 2); macchia = fbm(pr, 40, 81, 4) + .16 * (fbm(pr, 210, 91, 3) - .5); rug = sm(.42, .64, macchia + .42 * (grana - .5) + .22 * (fbm(pr, 520, 73, 2) - .5)); velo = sm(.40, .60, macchia) * .40
ru = lin(np.array([188, 124, 86.]))[None] * (.80 + .42 * fbm(pr, 140, 95, 3))[:, None]
C = mix(C, ru, np.clip(np.maximum(rug * .82, velo), 0, 1)); denti = sm(.008, -.004, pos[:, 0]) * sm(.100, .104, Z); C = C * (1 - .22 * denti)[:, None]
lucido = sm(.0005, .0001, dist) * (.30 + .40 * sm(.35, .6, largo)) * (1 - rug * .6); C = mix(C, lin(np.array([222, 216, 208.])), lucido)
sporco = np.clip(sporco * .6 + rug * .55 - lucido * .5, 0, 1)
