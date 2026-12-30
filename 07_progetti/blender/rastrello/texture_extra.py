"""Manico di legno grigio miele seccato dal sole, scuro dove si tiene; ferro bruno arrugginito, punte dei denti lucidate dalla terra e sporche di sabbia arancio; nastro argentato."""
le, fe, na = (cl == classe(k) for k in ("Legno", "Ferro", "Nastro"))
sf = lambda *n: np.isin(ob, [nomi.index(x) for x in n if x in nomi]); T_ = lambda m, c, t: mix(C, lin(np.array(c, float)), m * np.clip(t, 0, 1)); B_ = lambda m, c, k: np.where(m[:, None], lin(np.array([c], float)) * k[:, None], C)
g1, g2, g3 = fbm(pr, 14, 71, 4), fbm(pr, 60, 73, 4), fbm(pr, 260, 77, 3)
vz = pr * [1, 1, .05]; vena = fbm(vz, 420, 91, 3); fibra = fbm(vz, 1300, 95, 2); z_ = pos[:, 2]
C = B_(le, (188, 142, 96), .84 + .30 * g1); C = T_(le, (174, 156, 134), sm(.42, .66, fbm(pr * [1, 1, .3], 16, 97, 3)) * .45)      # ingrigito
C = T_(le, (118, 80, 56), sm(.50, .70, vena) * .62); C = T_(le, (146, 104, 72), sm(.52, .72, fibra) * .35); C = T_(le, (74, 50, 38), sm(.70, .76, fbm(pr * [1, 1, .03], 300, 57, 3)) * .75)      # crepe
C = T_(le, (100, 66, 48), np.maximum(np.exp(-((z_ - .32) / .11) ** 2), np.exp(-((z_ - .88) / .09) ** 2)) * (.20 + .30 * g2)); C = T_(le, (92, 62, 46), sm(.82, .3, ao) * .6)
rot = le * sm(.045, .025, np.abs(z_ - .645)) * (np.abs(nor[:, 2]) > .35); C = T_(rot > 0, (222, 180, 126), rot * .85)      # legno fresco nella rottura
C = T_(le, (190, 116, 68), sm(.09, .0, z_) * .5)
# ferro vecchio: bruno freddo, ruggine calda nelle zone ferme, spigoli lisci dove striscia
C = B_(fe, (142, 130, 122), .88 + .22 * (g1 - .4) + .10 * g3); C = T_(fe, (100, 90, 88), sm(.46, .68, g2) * .5); rf = sm(.54, .74, g2 * .55 + g3 * .40 + .10 * sm(.95, .6, ao)); C = T_(fe, (160, 94, 58), rf * .7); C = T_(fe, (60, 46, 40), sm(.78, .30, ao) * .75); C = T_(fe, (206, 194, 184), sm(.0012, .0002, dist) * (.25 + .5 * sm(.36, .58, medio)))
av = -pos[:, 1]; de = np.array([n.startswith("dente") for n in nomi])[ob]; pu = de * sm(.045, .10, av); C = T_(de, (204, 196, 188), pu * sm(.34, .6, g2) * .75); C = T_(de, (198, 122, 72), pu * sm(.50, .70, g1 * .5 + g3 * .5) * .55)
grinze = sm(.60, .80, fbm(pr * [.35, .35, 2.4], 150, 51, 3)); C = B_(na, (164, 160, 156), .86 + .28 * largo + .05 * fine); C = T_(na, (116, 110, 108), grinze * .35); C = T_(na, (214, 210, 204), sm(.54, .74, fbm(pr, 65, 55, 3)) * .3); C = T_(na, (112, 86, 68), np.maximum(sm(.0013, .0002, dist) * .5, sm(.60, .80, g2) * .4))
ch = sf("chiodone", "fildiferro"); C = B_(ch, (176, 172, 168), .86 + .28 * g1); C = T_(sf("chiodone"), (170, 92, 52), sm(.46, .62, g1 * .4 + g2 * .6) * .75); C = T_(ch, (66, 54, 48), sm(.80, .35, ao) * .6)      # la riparazione e' d'altro ferro: chiaro, con ruggine viva
C = T_(fe & ~ch, (166, 92, 54), sm(.50, .66, fbm(pr, 34, 99, 4)) * .6)
sporco = np.where(fe, np.clip(sporco * .5 + rf * .4 - pu * .2, 0, 1), sporco * .4)
