"""Scocca rossa scolorita dal sole e scheggiata sugli spigoli, piastra e viti d'acciaio, barra scura graffiata per il lungo, catena unta con ruggine, nastro argentato."""
sc_, ac, la, ca, go, na, ra = (cl == classe(k) for k in ("Scocca", "Acciaio", "Lama", "Catena", "Gomma", "Nastro", "Rame")); T_ = lambda m, c, t: mix(C, lin(np.array(c, float)), m * np.clip(t, 0, 1)); B_ = lambda m, c, k: np.where(m[:, None], lin(np.array([c], float)) * k[:, None], C)
g1, g2, g3, g4 = fbm(pr, 9, 71, 4), fbm(pr, 42, 73, 4), fbm(pr, 210, 77, 3), fbm(pr, 700, 79, 2); lungo = fbm(pr * [1, 1, .035], 700, 61, 3); av = -pos[:, 1]
# scocca
C = B_(sc_, (150, 32, 32), .90 + .20 * g1 + .06 * (g3 - .5)); C = T_(sc_, (182, 78, 72), sm(.42, .72, g1 * .6 + g2 * .4 + .10 * sm(.0, .06, pos[:, 0])) * .55); C = T_(sc_, (104, 22, 26), sm(.52, .72, fbm(pr, 26, 87, 3)) * .35)
scoc = ob == nomi.index("scocca"); C = T_(sc_ & scoc, (58, 14, 16), sm(.0006, .0002, np.abs(av)) * .8)      # giunta dei due gusci
C = T_(sc_, (202, 108, 100), sm(.0016, .0003, dist) * (.18 + .45 * sm(.38, .6, medio)))
sch = sm(.0002, -.0002, dist - .0042 * sm(.50, .70, g2) * sm(.42, .60, g3)); C = T_(sc_, (134, 130, 130), sch * .85)      # vernice saltata
gr = sm(.70, .73, fbm((pos @ np.array([[.9, 0, .43], [0, 1, 0], [-.43, 0, .9]])) * [1, 1, .05] + off[ob], 330, 81, 2)) * sm(.45, .6, g2); C = T_(sc_, (196, 104, 96), gr * .5)
C = T_(sc_, (168, 140, 124), sm(.52, .74, g2 * .7 + g3 * .3) * .14); C = T_(sc_, (62, 50, 44), sm(.80, .35, ao) * .65)
# acciaio
C = B_(ac, (182, 174, 168), .90 + .16 * lungo + .20 * (g1 - .4)); C = T_(ac, (140, 128, 126), sm(.48, .70, g2) * .4); ru = sm(.60, .78, g2 * .6 + g3 * .36 + .10 * sm(.95, .6, ao)); C = T_(ac, (160, 96, 60), ru * .6); C = T_(ac, (70, 52, 46), sm(.80, .35, ao) * .6); C = T_(ac, (224, 216, 208), sm(.0012, .0002, dist) * .5)
# barra: vernice scura consumata dove corre la catena
bo = np.abs(pos[:, 0]); C = B_(la, (92, 88, 90), .84 + .30 * lungo); C = T_(la, (170, 162, 156), np.maximum(sm(.0255, .0345, bo + .010 * (g2 - .5)) * .75, sm(.60, .66, lungo) * .55)); C = T_(la, (150, 92, 60), sm(.58, .74, g2 * .7 + g3 * .3) * .55); C = T_(la, (54, 46, 44), sm(.80, .4, ao) * .6)
# catena
C = B_(ca, (164, 154, 146), .84 + .32 * g3); C = T_(ca, (52, 42, 38), sm(.92, .45, ao) * .8); C = T_(ca, (146, 88, 56), sm(.54, .72, g2 * .6 + g3 * .4) * .5); C = T_(ca, (226, 220, 212), sm(.0008, .0001, dist) * .55)
# gomma, nastro, rame
C = B_(go, (66, 61, 58), .82 + .36 * g2); C = T_(go, (150, 128, 104), sm(.52, .76, g2) * .22); C = T_(go, (128, 118, 108), sm(.0009, .0001, dist) * .4); C = T_(go, (30, 26, 25), sm(.75, .3, ao) * .5)
grinze = sm(.60, .80, fbm(pr * [.35, 2.4, .35], 150, 51, 3)); C = B_(na, (160, 156, 152), .86 + .28 * largo + .05 * fine); C = T_(na, (116, 110, 108), grinze * .3); C = T_(na, (214, 210, 204), sm(.54, .74, fbm(pr, 65, 55, 3)) * .3); C = T_(na, (112, 86, 68), np.maximum(sm(.0013, .0002, dist) * .5, sm(.62, .80, g2) * .35))
C = B_(ra, (200, 122, 78), .85 + .3 * g3); C = T_(ra, (110, 66, 46), sm(.55, .75, g2) * .4)
sporco = np.where(sc_, np.clip(sporco * .4 + sch * .3, 0, 1), np.where(ac | la | ca, np.clip(sporco * .5 + ru * .4, 0, 1), sporco * .4))
