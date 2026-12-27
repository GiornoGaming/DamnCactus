"""Acciaio vecchio: spazzolatura per il lungo, aloni caldi, graffi sottili, ruggine nelle fessure, al fondo e a macchie; lama pulita."""
K_ = .15; q_, z_, d_ = pr / K_, Z / K_, dist / K_      # disegni nati a 1,80 m, riportati a 27 cm
ac, lm, sc_ = (cl == classe(k) for k in ("Acciaio", "Lama", "Scuro")); T_ = lambda m, c, t: mix(C, lin(np.array(c, float)), m * np.clip(t, 0, 1)); man = z_ < 1.50
sp1 = np.where(man, fbm(q_ * [1, 1, .05], 260, 61, 4), fbm(q_ * [.05, 1, 1], 260, 61, 4)); n1, n2, n3 = fbm(q_, 5, 71, 4), fbm(q_, 18, 73, 4), fbm(q_, 160, 75, 3)
C = np.where(ac[:, None], lin(np.array([[198, 190, 184.]])) * (.96 + .16 * sp1 + .26 * (n1 - .3))[:, None], C); C = T_(ac, (168, 144, 130), sm(.46, .70, n2) * .35); C = T_(ac, (150, 148, 154), sm(.54, .74, fbm(q_, 7, 77, 3)) * .30)
C = T_(ac, (218, 212, 204), sm(.004, .0006, d_) * (.30 + .45 * sm(.35, .6, medio)))
gr = sm(.735, .76, np.where(man, fbm(q_ * [1, 1, .03], 190, 81, 2), fbm(q_ * [.03, 1, 1], 190, 81, 2))); C = T_(ac, (96, 90, 90), gr * .16)
ru = sm(.72, .98, n2 + .42 * (n3 - .5) + .10 * (fbm(q_, 620, 79, 2) - .5) + .13 * sm(.20, .04, z_) + .02 * (z_ > 1.52)); C = T_(ac, (150, 86, 52), ru * .70); C = T_(ac, (96, 56, 38), sm(.72, .35, ao) * .70)
C = np.where(lm[:, None], lin(np.array([[208, 208, 210.]])) * (.88 + .20 * sp1)[:, None], C); C = T_(lm, (150, 96, 62), sm(.60, .74, n2) * .5)
sporco = np.where(ac, np.clip(sporco * .45 + ru * .75, 0, 1), sporco * .3)
