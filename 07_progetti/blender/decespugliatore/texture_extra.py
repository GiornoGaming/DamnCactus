"""Motore giallo limone sbiadito e scheggiato come la motosega, latta zincata per il riparo, ferro arrugginito, legno secco, nastro argentato."""
sc_, ac, fe, go, na, le, pl, ro, sp_ = (cl == classe(k) for k in ("Scocca", "Acciaio", "Ferro", "Gomma", "Nastro", "Legno", "Plastica", "Rosso", "Spine")); T_ = lambda m, c, t: mix(C, lin(np.array(c, float)), m * np.clip(t, 0, 1)); B_ = lambda m, c, k: np.where(m[:, None], lin(np.array([c], float)) * k[:, None], C)
g1, g2, g3, g4 = fbm(pr, 9, 71, 4), fbm(pr, 42, 73, 4), fbm(pr, 210, 77, 3), fbm(pr, 700, 79, 2); lungo = fbm(pr * [1, 1, .035], 700, 61, 3); av = -pos[:, 1]
# scocca
C = B_(sc_, (200, 176, 66), .90 + .20 * g1 + .06 * (g3 - .5)); C = T_(sc_, (222, 206, 122), sm(.42, .72, g1 * .6 + g2 * .4) * .55); C = T_(sc_, (166, 142, 54), sm(.52, .72, fbm(pr, 26, 87, 3)) * .35)
C = T_(sc_, (232, 220, 156), sm(.0016, .0003, dist) * (.18 + .45 * sm(.38, .6, medio)))
sch = sm(.0002, -.0002, dist - .0042 * sm(.50, .70, g2) * sm(.42, .60, g3)); C = T_(sc_, (134, 130, 130), sch * .85)      # vernice saltata
gr = sm(.70, .73, fbm((pos @ np.array([[.9, 0, .43], [0, 1, 0], [-.43, 0, .9]])) * [1, 1, .05] + off[ob], 330, 81, 2)) * sm(.45, .6, g2); C = T_(sc_, (230, 218, 150), gr * .5)
C = T_(sc_, (150, 136, 112), sm(.52, .74, g2 * .7 + g3 * .3) * .20); C = T_(sc_, (70, 60, 44), sm(.80, .35, ao) * .65)
# acciaio; il riparo e' latta zincata a macchie grandi
rip = ob == nomi.index("riparo")
C = B_(ac, (182, 174, 168), .90 + .16 * lungo + .20 * (g1 - .4)); C = T_(ac, (140, 128, 126), sm(.48, .70, g2) * .4); ru = sm(.60, .78, g2 * .6 + g3 * .36 + .10 * sm(.95, .6, ao)); C = T_(ac, (160, 96, 60), ru * .6); C = T_(ac, (70, 52, 46), sm(.80, .35, ao) * .6); C = T_(ac, (224, 216, 208), sm(.0012, .0002, dist) * .5)
C = T_(ac & rip, (150, 154, 162), sm(.46, .54, fbm(pr, 60, 95, 1)) * .30); C = T_(ac & rip, (152, 94, 62), sm(.52, .70, g2 * .6 + g3 * .3 + .14 * sm(.004, .0, dist)) * .55)
# gomma, nastro
C = B_(go, (66, 61, 58), .82 + .36 * g2); C = T_(go, (150, 128, 104), sm(.52, .76, g2) * .22); C = T_(go, (128, 118, 108), sm(.0009, .0001, dist) * .4); C = T_(go, (30, 26, 25), sm(.75, .3, ao) * .5)
grinze = sm(.60, .80, fbm(pr * [.35, 2.4, .35], 150, 51, 3)); C = B_(na, (160, 156, 152), .86 + .28 * largo + .05 * fine); C = T_(na, (116, 110, 108), grinze * .3); C = T_(na, (214, 210, 204), sm(.54, .74, fbm(pr, 65, 55, 3)) * .3); C = T_(na, (112, 86, 68), np.maximum(sm(.0013, .0002, dist) * .5, sm(.62, .80, g2) * .35))
# ferro verniciato e arrugginito
C = B_(fe, (142, 130, 122), .88 + .22 * (g1 - .4) + .10 * g3); C = T_(fe, (100, 90, 88), sm(.46, .68, g2) * .5); rf = sm(.56, .76, g2 * .55 + g3 * .40 + .10 * sm(.95, .6, ao)); C = T_(fe, (156, 92, 60), rf * .65); C = T_(fe, (60, 46, 40), sm(.78, .30, ao) * .75); C = T_(fe, (206, 194, 184), sm(.0012, .0002, dist) * (.25 + .5 * sm(.36, .58, medio)))
mar = ob == nomi.index("marmitta"); C = T_(fe & mar, (54, 46, 46), sm(.040, .075, av) * sm(.45, .62, g2 * .6 + g3 * .4) * .35); C = T_(fe & mar, (166, 152, 142), .35)      # fuliggine vicino allo scarico
# stecca: manico di scopa, legno chiaro e secco con vene lunghe
ve = fbm(pr * [1, 1, .05], 520, 91, 3); C = B_(le, (186, 154, 114), .84 + .30 * g1); C = T_(le, (128, 98, 70), sm(.52, .70, ve) * .65); C = T_(le, (214, 190, 152), sm(.0012, .0002, dist) * .5); C = T_(le, (92, 70, 54), sm(.60, .78, g2) * .35 + sm(.8, .3, ao) * .5)
# serbatoio di plastica ingiallita: la benzina si vede in trasparenza fino a meta'
ser = ob == nomi.index("serbatoio"); C = B_(pl, (194, 192, 180), .92 + .14 * g1); C = T_(pl & ser, (150, 142, 104), sm(.0925, .0915, Z) * .55); C = T_(pl & ser, (120, 112, 80), sm(.0010, .0003, np.abs(Z - .092)) * .45); C = T_(pl, (140, 120, 98), sm(.52, .74, g2 * .7 + g3 * .3) * .35); C = T_(pl, (110, 92, 76), sm(.80, .35, ao) * .5)
# rosso: fili, grilletto, pulsante
C = B_(ro, (172, 44, 36), .86 + .26 * g2); C = T_(ro, (96, 34, 28), sm(.80, .4, ao) * .5); C = T_(ro, (212, 112, 100), sm(.0008, .0001, dist) * .35)
# spine: paglia secca
C = B_(sp_, (222, 194, 138), .80 + .34 * g3 + .10 * g4); C = T_(sp_, (170, 128, 78), sm(.44, .66, g2) * .6); C = T_(sp_, (244, 226, 178), sm(.52, .72, g3) * .35)
sporco = np.where(sc_, np.clip(sporco * .4 + sch * .3, 0, 1), np.where(ac | fe, np.clip(sporco * .5 + np.where(ac, ru, rf) * .4, 0, 1), sporco * .4))
