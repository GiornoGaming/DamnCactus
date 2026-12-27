"""Ferro tutto arrugginito, piu' chiaro e grigio sugli orli dove si sfrega; guance di legno rosso scuro con vena, crepe e fori."""
fe, le = (cl == classe(k) for k in ("Ferro", "Legno")); grana = fbm(pr, 1300, 71, 2); m1 = fbm(pr, 30, 81, 4)
ru = mix(lin(np.array([[172, 98, 54.]])).repeat(N, 0), lin(np.array([112, 60, 38.])), sm(.40, .66, m1 + .18 * (grana - .5))); ru = mix(ru, lin(np.array([204, 134, 78.])), sm(.56, .72, fbm(pr, 60, 91, 4)) * .6); ru *= (.82 + .36 * fbm(pr, 420, 95, 3))[:, None]
C = np.where(fe[:, None], ru, C); taglio_ = fe * (np.abs(nor[:, 1]) > .75) * (Z < .235)      # costa della lama: ferro vivo a granelli
nudo_ = np.maximum(taglio_ * (.40 + .35 * sm(.40, .60, m1)) * (.45 + .55 * sm(.25, .65, fbm(pr, 520, 73, 3))), fe * sm(.0006, .0001, dist) * (.25 + .5 * sm(.4, .6, largo))); C = mix(C, lin(np.array([172, 152, 146.])), nudo_)
vena = fbm(pr * [1, 1, .05], 620, 51, 4); anelli = .5 + .5 * np.sin((pos[:, 1] * 420 + 5 * fbm(pr * [1, 1, .12], 40, 53, 3)) * 2 * np.pi)
wo = mix(lin(np.array([[156, 78, 46.]])).repeat(N, 0), lin(np.array([92, 40, 28.])), np.clip(.55 * sm(.35, .68, vena) + .35 * anelli * vena + .35 * sm(.5, .72, largo), 0, 1)); crepa = sm(.70, .76, fbm(pr * [1, 1, .035], 340, 57, 3)); wo = mix(wo, lin(np.array([44, 24, 20.])), crepa * .85)
C = np.where(le[:, None], wo, C); logoro = le * sm(.0012, .0002, dist) * (.2 + .4 * sm(.4, .6, medio)); C = mix(C, lin(np.array([196, 122, 78.])), logoro)
tarlo = le * sm(.79, .82, fbm(pr, 210, 59, 2)); C = mix(C, lin(np.array([36, 20, 17.])), tarlo * .9); C = mix(C, lin(np.array([58, 34, 26.])), sm(.75, .35, ao) * .5)
sporco = np.where(fe, np.clip(.62 - .5 * nudo_ + .2 * (m1 - .5), 0, 1), sporco * .4)
