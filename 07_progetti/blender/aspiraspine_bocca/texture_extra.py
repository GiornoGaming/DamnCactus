"""Bocca: gli stessi materiali dello zaino. Latta vecchia con ruggine, ferro consumato, soffietto scuro con creste chiare, nastro argentato, spine secche."""
ac, fe, tu, na, ne, ro, qu, sp_ = (cl == classe(k) for k in ("Acciaio", "Ferro", "Tubo", "Nastro", "Nero", "Rosso", "Quadrante", "Spine")); T_ = lambda m, c, t: mix(C, lin(np.array(c, float)), m * np.clip(t, 0, 1)); B_ = lambda m, c, k: np.where(m[:, None], lin(np.array([c], float)) * k[:, None], C); cor = lambda *n: np.isin(ob, [nomi.index(x) for x in n])
g1, g2, g3, g4 = fbm(pr, 14, 71, 4), fbm(pr, 48, 73, 4), fbm(pr, 210, 77, 3), fbm(pr, 700, 79, 2); imb = cor("imbuto")
spz = fbm(pr * [1, 1, .06], 900, 61, 3)      # spazzolatura
# acciaio
C = B_(ac, (186, 178, 172), .90 + .16 * spz + .22 * (g1 - .4)); C = T_(ac, (146, 134, 134), sm(.48, .70, g2) * .45); C = T_(ac, (120, 122, 140), sm(.54, .76, fbm(pr, 20, 87, 3)) * .28)
giu = np.where(imb, .16 * sm(.594, .612, Z) + .08 * sm(.545, .53, Z), .02)      # la bocca arrugginisce sul bordo e nel collo
ru = sm(.56, .74, g2 * .62 + g3 * .34 + giu + .10 * sm(.95, .6, ao)); C = T_(ac, (164, 98, 62), ru * .74); C = T_(ac, (112, 62, 42), sm(.66, .84, g2 * .5 + g3 * .45 + giu) * .7); C = T_(ac, (104, 66, 50), sm(.75, .35, ao) * .65)
C = T_(ac, (226, 218, 210), sm(.0011, .0002, dist) * (.25 + .5 * sm(.35, .6, medio)))
# ferro della cassetta e delle cinte
C = B_(fe, (154, 140, 130), .88 + .14 * spz + .22 * (g1 - .4)); C = T_(fe, (104, 92, 90), sm(.46, .68, g2) * .5); rf = sm(.60, .80, g2 * .55 + g3 * .40 + .10 * sm(.95, .6, ao) + .05 * sm(.004, .0, dist)); C = T_(fe, (160, 92, 58), rf * .70); C = T_(fe, (64, 46, 40), sm(.78, .30, ao) * .75)
C = T_(fe, (206, 194, 184), sm(.0012, .0002, dist) * (.30 + .6 * sm(.36, .58, medio)))
# soffietto: gola scura (ao), cresta consumata
C = B_(tu, (118, 104, 100), .86 + .28 * g2); C = T_(tu, (48, 38, 38), sm(.90, .45, ao) * .85); C = T_(tu, (168, 154, 146), sm(.86, .99, ao) * (.12 + .38 * sm(.42, .62, g3))); C = T_(tu, (150, 94, 66), sm(.54, .72, g2 * .8 + .2 * g3) * .55)
# nastro telato
tela = .5 + .5 * np.sin(Z * 2 * np.pi / .0011); grinze = np.maximum(sm(.60, .80, fbm(pr * [.35, .35, 2.4], 150, 51, 3)), sm(.62, .80, fbm((pos @ np.array([[.8, 0, .6], [0, 1, 0], [-.6, 0, .8]])) * [.25, .6, 2.2], 170, 53, 3)))
C = B_(na, (160, 156, 152), .86 + .28 * largo + .05 * fine + .03 * tela); C = T_(na, (118, 112, 110), grinze * .26); C = T_(na, (214, 210, 204), sm(.54, .74, fbm(pr, 65, 55, 3)) * .28); C = T_(na, (112, 86, 68), np.maximum(sm(.0013, .0002, dist) * .5, sm(.66, .82, g2) * .35))
# gomma nera, gomma rossa, cuoio
C = B_(ne, (58, 55, 52), .85 + .3 * g2); C = T_(ne, (140, 128, 114), sm(.0006, .0001, dist) * .45); C = T_(ne, (120, 100, 80), sm(.56, .78, g2) * .10)
C = B_(ro, (176, 48, 36), .84 + .30 * g2); C = T_(ro, (96, 34, 28), sm(.80, .4, ao) * .6 + sm(.58, .76, g3) * .3)
C = T_(ne, (150, 118, 88), sm(.92, .55, ao) * .30)      # polvere nelle gole dell'impugnatura
# spine: paglia secca
C = B_(sp_, (222, 194, 138), .80 + .34 * g3 + .10 * g4); C = T_(sp_, (170, 128, 78), sm(.44, .66, g2) * .6); C = T_(sp_, (244, 226, 178), sm(.52, .72, g3) * .35); C = T_(sp_, (92, 62, 36), sm(.85, .25, ao) * .72)
# quadrante: crema spenta, tacche nere, ultimo tratto rosso; 0 a sinistra in basso, il massimo a destra in basso
qx, qa = pos[:, 0], -pos[:, 1] - .059; qr = np.hypot(qx, qa) * 1000; qg = np.degrees(np.arctan2(qx, qa)); arco = sm(133, 131.5, np.abs(qg))
def tacche(p, w, r0, r1): d = np.abs((qg + 130 + p / 2) % p - p / 2) * np.pi / 180 * qr; return sm(w + .09, w - .09, d) * sm(r0 - .09, r0 + .09, qr) * sm(r1 + .09, r1 - .09, qr) * arco
C = B_(qu, (214, 208, 190), .92 + .12 * g2); C = T_(qu, (170, 140, 100), sm(23, 29.5, qr) * .55 + sm(.56, .76, g2) * .35)
C = T_(qu, (178, 40, 32), sm(77.5, 78.5, qg) * arco * sm(22.4, 22.6, qr) * sm(26.1, 25.9, qr))
C = T_(qu, (34, 30, 30), np.maximum(tacche(26, .55, 19.5, 26), tacche(5.2, .24, 23.2, 26))); C = T_(qu, (34, 30, 30), sm(.32, .14, np.abs(qr - 26.6)) * arco)
sporco = np.where(ac | fe | tu, np.clip(sporco * .5 + np.where(ac, ru, np.where(fe, rf, 0)) * .55, 0, 1), np.where(sp_, sporco * .15, sporco * .45))
