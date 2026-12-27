"""Carta gialla: tinta non uniforme, sbiadita dal sole, sabbia sul fondo e nelle pieghe, bordo del taglio piu' chiaro."""
C = lin(BASE)[cl]; dentro = ao < .35
C = mix(C, lin(np.array([243, 220, 140.])), sm(.46, .74, largo) * .55); C = mix(C, lin(np.array([214, 160, 58.])), sm(.50, .78, medio) * .45)
fibra = fbm(pr * [1, 1, .18], 520, 61, 2); C = C * (1 + .10 * (fibra - .5))[:, None]
C = mix(C, lin(np.array([150, 98, 48.])), np.clip(sm(.92, .45, ao) * (~dentro) * .55 + dentro * .45, 0, 1))
terra = sm(.035, .0, pos[:, 2]) * sm(.42, .66, fbm(pr, 150, 71, 4)); C = mix(C, lin(np.array([138, 88, 48.])), np.clip(terra * .55, 0, 1))
