"""Guance di legno rosso bruno con vena e unto delle dita, legno chiaro fresco dove si e' scheggiato, ghiera e cartelle d'acciaio opaco, lama macchiata con il filo vivo e un velo di ruggine verso la punta."""
ac, la, le, ch = (cl == classe(k) for k in ("Acciaio", "Lama", "Legno", "Chiaro")); T_ = lambda m, c, t: mix(C, lin(np.array(c, float)), m * np.clip(t, 0, 1)); B_ = lambda m, c, k: np.where(m[:, None], lin(np.array([c], float)) * k[:, None], C)
g1, g2, g3 = fbm(pr, 30, 71, 4), fbm(pr, 110, 73, 4), fbm(pr, 420, 77, 3); lungo = fbm(pr * [1, 1, .05], 900, 61, 3); px_, pz_ = pos[:, 0], pos[:, 2]
vena = fbm(pr * [1, 1, .045], 760, 51, 4); fibra = sm(.42, .70, vena * .7 + .3 * fbm(pr * [1, 1, .02], 1800, 53, 2))
# legno scuro
C = B_(le, (128, 80, 66), .86 + .28 * g1); C = T_(le, (78, 42, 36), fibra * .75); C = T_(le, (92, 58, 62), sm(.45, .70, g1 * .6 + g2 * .4) * .45); C = T_(le, (168, 104, 74), sm(.0013, .0002, dist) * (.25 + .45 * sm(.4, .6, g2)))
C = T_(le, (44, 26, 24), sm(.71, .77, fbm(pr * [1, 1, .03], 420, 57, 3)) * .8); C = T_(le, (54, 32, 28), sm(.78, .35, ao) * .55)
rotto = le * (nor[:, 2] < -.35) * (pz_ < .046); C = T_(rotto > 0, (206, 152, 108), rotto * (.75 + .25 * g3))      # faccia della scheggiatura: legno fresco
orlo = np.where(pos[:, 1] < 0, .0392 - .61 * (px_ + .0122), .0176 + .57 * (px_ + .0122)); sch = le * sm(.0022, .0004, pz_ - orlo - .016 * sm(.50, .78, fbm(pr * [1, 1, .06], 420, 91, 2))); C = T_(le, (204, 148, 104), sch * (.70 + .3 * g3))
# legno chiaro
C = B_(ch, (190, 138, 100), .88 + .24 * g1); C = T_(ch, (146, 96, 66), fibra * .5); C = T_(ch, (112, 78, 60), sm(.50, .74, g2) * .30); C = T_(ch, (90, 58, 44), sm(.80, .30, ao) * .6)
# acciaio
C = B_(ac, (158, 152, 152), .88 + .24 * g1 + .06 * (lungo - .5)); C = T_(ac, (112, 104, 108), sm(.42, .64, g2) * .6); C = T_(ac, (168, 124, 94), sm(.44, .66, g1) * .35); C = T_(ac, (150, 96, 64), sm(.50, .68, g2 * .6 + g3 * .3 + .12 * sm(.95, .55, ao)) * .6); C = T_(ac, (62, 52, 50), sm(.78, .30, ao) * .6); C = T_(ac, (216, 210, 206), sm(.0008, .0001, dist) * .5)
# lama: graffi lungo il filo, macchie, ruggine leggera
punta = sm(.17, .245, pz_); C = B_(la, (176, 170, 170), .90 + .20 * lungo); C = T_(la, (124, 116, 118), sm(.42, .64, g1 * .5 + g2 * .5) * .6); ru = sm(.46, .64, g2 * .55 + g3 * .25 + .16 * punta + .10 * sm(.95, .6, ao)); C = T_(la, (164, 104, 66), ru * .6); C = T_(la, (156, 110, 78), punta * .28)
gx = sm(.60, .66, fbm((pos @ np.array([[.95, 0, .3], [0, 1, 0], [-.3, 0, .95]])) * [.06, 1, 1], 1100, 81, 2)); C = T_(la, (206, 200, 198), gx * .10)
filo = la * sm(.0016, .0004, dist) * (px_ > .0002) * (pz_ > .149); C = T_(la, (226, 222, 220), filo * .75); C = T_(la, (60, 50, 48), sm(.75, .3, ao) * .6)
sporco = np.where(la | ac, np.clip(sporco * .35 + ru * .5 + .25 * sm(.46, .68, g2), 0, 1), np.where(le, np.clip(sporco * .3 + .25 * g1, 0, 1), sporco * .4 + .3))
