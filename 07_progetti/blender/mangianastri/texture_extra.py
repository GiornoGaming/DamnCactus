"""Plastica verde oliva sbiadita dal sole, con polvere ocra negli angoli; etichetta di carta scritta a mano illeggibile; adesivo a strisce rosse e crema del circo."""
T_ = lambda m, c, t: mix(C, lin(np.array(c, float)), m * np.clip(t, 0, 1)); k_ = lambda n: cl == classe(n); g1, g2, g3 = fbm(pr, 18, 71, 4), fbm(pr, 70, 73, 4), fbm(pr, 300, 77, 3); su = np.clip(nor[:, 2], 0, 1); px_, py_ = pos[:, 0], pos[:, 1]
C = C * (.88 + .24 * g1)[:, None]; C = T_(k_("Oliva"), (150, 142, 112), su * sm(.40, .72, g1) * .55); C = T_(k_("Tasti"), (110, 104, 92), su * sm(.40, .70, g2) * .45)
fi = k_("Adesivo"); u_ = (px_ - .070 - .07 * .2333 * (py_ * -1 - .002) / .30) / .034; C = np.where(fi[:, None], np.where((np.floor(u_ * 7) % 2 == 0)[:, None], lin(np.array([[176, 40, 30]], float)), lin(np.array([[236, 218, 180]], float))) * (.85 + .25 * g2)[:, None], C)
et = k_("Etichetta"); a_ = -py_; riga = np.zeros(len(px_))
for r_ in (.0035, .0238): riga = np.maximum(riga, sm(.0006, .0002, np.abs(a_ - r_ - .0008 * np.sin(px_ * 1500 + r_ * 700) * np.sin(px_ * 330) - .0007 * np.sin(px_ * 3100 + 4 * np.sin(px_ * 410)))) * (np.abs(px_) < .038) * (np.sin(px_ * 260 + r_ * 900) > -.75))
C = T_(et, (40, 44, 96), riga * .9); C = T_(et, (150, 116, 70), sm(.50, .72, g1) * .5)
polv = np.clip(sm(.92, .45, ao) * .8 + su * sm(.50, .72, g2 * .6 + g1 * .4) * .40, 0, 1) * ~k_("Bobine"); C = T_(polv > -1, (176, 134, 92), polv * .55); sporco = sporco * .35
