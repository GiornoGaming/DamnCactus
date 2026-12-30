"""Legno curvato color miele con la vena che gira col cerchio, manico piu' scuro e unto, rete di ferro grigio con ruggine agli incroci, cuoio bruno, polvere arancio in basso nel cerchio."""
le, fe, re_, na, cu = (cl == classe(k) for k in ("Legno", "Ferro", "Rete", "Nastro", "Cuoio"))
sf = lambda *n: np.isin(ob, [nomi.index(x) for x in n if x in nomi]); T_ = lambda m, c, t: mix(C, lin(np.array(c, float)), m * np.clip(t, 0, 1)); B_ = lambda m, c, k: np.where(m[:, None], lin(np.array([c], float)) * k[:, None], C)
g1, g2, g3 = fbm(pr, 14, 71, 4), fbm(pr, 60, 73, 4), fbm(pr, 260, 77, 3)
# coordinate srotolate per i tre cerchi: lungo il giro, profondita', raggio
tondo = sf("cerchio", "cerchietto", "battuta"); dx, dz = pos[:, 0], pos[:, 2] - .330; ang, rag = np.arctan2(dz, dx), np.hypot(dx, dz); giro = np.where(tondo[:, None], np.c_[pos[:, 1] + off[ob][:, 1], rag, np.zeros(len(ang))], pr)
# lungo il giro il rumore e' campionato su un cerchio stretto: nessuna giunta dietro
giro = np.where(tondo[:, None], giro * [1, 1, 0] + np.c_[np.cos(ang) * .012, np.zeros(len(ang)), np.sin(ang) * .012], giro * [1, 1, .05]); vena = fbm(giro, 520, 91, 3); fibra = fbm(giro, 1500, 95, 2)
C = B_(le & tondo, (200, 150, 98), .84 + .30 * g1); C = B_(le & ~tondo, (164, 112, 74), .84 + .30 * g1)
C = T_(le, (124, 82, 54), sm(.50, .70, vena) * .62); C = T_(le, (150, 104, 68), sm(.52, .72, fibra) * .35); C = T_(le, (228, 188, 136), sm(.0014, .0002, dist) * (.25 + .5 * sm(.38, .6, medio))); C = T_(le, (92, 62, 46), sm(.58, .78, g2) * .35 + sm(.82, .3, ao) * .6)
C = T_(sf("cerchietto", "battuta"), (150, 104, 70), .30)
C = T_(le, (112, 74, 52), sm(.50, .68, fbm(pr, 24, 101, 4)) * .42); C = T_(le & tondo, (150, 138, 122), sm(.48, .66, fbm(pr, 11, 103, 3)) * .40)      # macchie d'uso, legno ingrigito
man = sf("manico"); C = T_(man, (88, 56, 44), sm(.11, .05, pos[:, 2]) * (.25 + .35 * g2))      # dove lo si tiene, piu' scuro
C = T_(le & tondo, (196, 118, 66), sm(.30, .16, pos[:, 2]) * sm(.36, .62, g2 * .6 + g1 * .4) * .5)      # sabbia rimasta in basso
# ferro vecchio: bruno freddo, ruggine calda nelle zone ferme, spigoli lisci dove striscia
C = B_(fe, (142, 130, 122), .88 + .22 * (g1 - .4) + .10 * g3); C = T_(fe, (100, 90, 88), sm(.46, .68, g2) * .5); rf = sm(.54, .74, g2 * .55 + g3 * .40 + .10 * sm(.95, .6, ao)); C = T_(fe, (160, 94, 58), rf * .7); C = T_(fe, (60, 46, 40), sm(.78, .30, ao) * .75); C = T_(fe, (206, 194, 184), sm(.0012, .0002, dist) * (.25 + .5 * sm(.36, .58, medio)))
C = B_(re_, (176, 170, 164), .88 + .24 * (g1 - .3)); ru = sm(.50, .70, g1 * .5 + g2 * .5); C = T_(re_, (164, 98, 60), ru * .85); C = T_(re_, (84, 70, 62), sm(.85, .45, ao) * .55)
C = T_(re_, (168, 104, 66), sm(.150, .176, rag) * .5)      # ruggine verso il legno
grinze = sm(.60, .80, fbm(pr * [.35, .35, 2.4], 150, 51, 3)); C = B_(na, (164, 160, 156), .86 + .28 * largo + .05 * fine); C = T_(na, (116, 110, 108), grinze * .35); C = T_(na, (214, 210, 204), sm(.54, .74, fbm(pr, 65, 55, 3)) * .3); C = T_(na, (112, 86, 68), np.maximum(sm(.0013, .0002, dist) * .5, sm(.60, .80, g2) * .4))
C = B_(cu, (118, 70, 46), .82 + .36 * g2); C = T_(cu, (74, 42, 32), sm(.85, .4, ao) * .6); C = T_(cu, (164, 112, 78), sm(.0010, .0001, dist) * .4 + sm(.55, .75, g3) * .25)
sporco = np.where(fe | re_, np.clip(sporco * .5 + np.where(fe, rf, ru) * .4, 0, 1), sporco * .4)
