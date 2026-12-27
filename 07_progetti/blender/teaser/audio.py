"""Audio del teaser: vento CC0 (felix.blume), suoni del prototipo, il resto sintetizzato. Tempi uguali a scene.py."""
import numpy as np, wave, subprocess, os
QUI = os.path.dirname(os.path.abspath(__file__)); GIOCO = QUI + '/../../..'
DUR = 467 / 24; SR = 44100; TAU = 2 * np.pi; NS = round(DUR * SR); POP = 9.5; F0 = 12.25; rng = np.random.default_rng(7)
span = lambda d: np.arange(round(d * SR)) / SR
def leggi(f): b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, 'f4').astype(float)
def filt(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * (1 / (1 + (f / hi) ** 4)) * (1 - 1 / (1 + (f / max(lo, 1)) ** 4)), len(x))
mix = np.zeros((2, NS))
def put(x, t0, g=1, pan=.5):
    i = max(0, round(t0 * SR)); n = max(0, min(len(x), NS - i))
    if n: mix[0, i:i + n] += x[:n] * g * np.sqrt(1 - pan); mix[1, i:i + n] += x[:n] * g * np.sqrt(pan)
def corda(m, d, luce=.5):
    """Chitarra: Karplus-Strong, un periodo alla volta."""
    P = round(SR / (440 * 2 ** ((m - 69) / 12))); y = rng.uniform(-1, 1, P); y = luce * y + (1 - luce) * np.roll(y, 1); fuori = [y]
    for _ in range(int(d * SR / P)): y = .9965 * (.5 * y + .5 * np.roll(y, 1)); fuori.append(y)
    x = np.concatenate(fuori)[:round(d * SR)]; t = span(len(x) / SR)[:len(x)]; return filt(x, 60, 5200) * (1 + .18 * np.sin(TAU * 5.5 * t)) * np.minimum(1, (d - t) / .08)
def boing(d=1.1, f0=88):
    """Scacciapensieri: dente di sega con una risonanza che scende e oscilla."""
    t = span(d); f = f0 * (1 + .05 * np.sin(TAU * 9 * t) * np.exp(-3 * t)); ph = np.cumsum(f) / SR; x = np.zeros_like(t); c = 1500 * np.exp(-2.2 * t) + 420 + 380 * np.sin(TAU * 6.2 * t) * np.exp(-2 * t)
    for k in range(1, 30): x += np.sin(TAU * k * ph) / k ** .5 * np.exp(-((k * f0 - c) / 260) ** 2)
    return x * np.exp(-3.4 * t) * np.minimum(1, t / .003)
def botto(f=52, d=1.0): t = span(d); return np.sin(TAU * (f * t + 26 * (1 - np.exp(-22 * t)) / 22 * 4)) * np.exp(-5.5 * t) + .55 * filt(rng.normal(0, 1, len(t)), 60, 900) * np.exp(-16 * t)
def soffio(d, lo, hi, picco=.5): t = span(d) / d; return filt(rng.normal(0, 1, len(t)), lo, hi) * np.exp(-((t - picco) / .22) ** 2)
def ferro(): t = span(.35); return sum(np.sin(TAU * f * t + i) * np.exp(-(16 + 5 * i) * t) for i, f in enumerate((2130, 3370, 4710, 6240))) * np.minimum(1, t / .001) * .3
S = {n: leggi(f'{GIOCO}/06_audio/segnaposto/S_{n}.wav') for n in ('perfetta', 'giusta', 'strappo', 'serie')}

v = leggi(GIOCO + '/_inbox/scaricati/vento_spine/vento_spine_156414_hq.mp3')[SR * 5:]; v = np.resize(v, NS); v /= np.sqrt(np.mean(v ** 2)); t = span(DUR)[:NS]
put(v * np.interp(t, [0, .6, 6.5, 8, 9.48, 9.52, 10.3, F0, F0 + 2.7, DUR], [0, .9, .9, .5, .10, .9, 1, 1, 1.3, 1.1]), 0, .040)
def pennata(note, t0, g, d=3.2): [put(corda(m, d, .7), t0 + i * .016, g, .3 + .07 * i) for i, m in enumerate(note)]
def cassa(t0, g): put(botto(50, .35) * np.exp(-6 * span(.35)), t0, g)
def frusta(t0, g, d=.09): put(filt(rng.normal(0, 1, round(d * SR)), 2500, 9500) * np.exp(-span(d)[:round(d * SR)] * 55), t0, g, .6)
# inizio: battito a 120, uno stacco per colpo; si ferma quando le dita stringono la spina
pennata((45, 52, 57, 60, 64), 0, .32, 1.1); pennata((43, 50, 55, 59, 62), 1.0, .28, .95); pennata((41, 48, 53, 57, 60), 2.0, .30, 1.2); pennata((40, 47, 52, 56, 59), 5.0, .32, 1.3)
for k in range(26):
    b = k * .25; b < 6.4 and put(corda((45, 45, 57, 45, 43, 43, 55, 43, 41, 41, 53, 41, 41, 48, 53, 48, 45, 45, 57, 45, 40, 40, 52, 40, 40, 52)[k], .5), b, .24, .42)
    frusta(b, (.10, .04, .07, .04)[k % 4]); k % 2 == 0 and k < 25 and cassa(b, .34 if k % 4 == 0 else .16)
g_ = span(.13); put(np.sin(TAU * np.cumsum(500 + 1300 * (g_ / .13)) / SR) * np.exp(-26 * g_), 1.80, .34, .35)      # goccia
put(soffio(.7, 250, 3000, .6), 1.85, .22)
for t0, g in ((2.5, .62), (3.25, .85)): put(soffio(.3, 400, 4000, .85), t0 - .27, .30); put(botto(50, .7), t0, g); put(filt(rng.normal(0, 1, round(.4 * SR)), 1500, 7000) * np.exp(-9 * span(.4)), t0 + .04, .10)      # sabbia che ricade
put(boing(.7, 92), 3.29, .12)
put(soffio(.6, 200, 2400, .5), 4.92, .32, .7)
for t0, g in ((5.36, .22), (5.55, .13), (6.28, .12), (7.04, .14), (7.6, .18), (9.62, .24), (9.85, .15), (10.5, .22), (10.7, .13), (11.08, .16)): put(ferro(), t0, g, .66)
put(S['giusta'], 6.32, .26, .58)
# tre strattoni, ognuno piu' teso, poi solo lo scricchiolio
def scricchio(t0, d, g, f0, f1, curva=1.6): t = span(d); u = t / d; att = (np.sin(TAU * np.cumsum(f0 + (f1 - f0) * u ** 2) / SR) > .93) * 1.; put(filt(att * rng.uniform(.6, 1, len(t)), 500, 3400) * (.2 + u ** curva), t0, g, .56)
for t0, g, f in ((7.0, .8, 104), (7.55, 1.0, 124)): scricchio(t0 - .05, .2, g, 22, 60, .5); put(boing(.4, f), t0 + .30, .13, .5); cassa(t0, .5)
scricchio(8.0, 1.5, 1.0, 10, 46); t = span(1.5); u = t / 1.5; put(np.sin(TAU * np.cumsum(140 + 300 * u ** 2) / SR) * u ** 2.2 * (1 + .3 * np.sin(TAU * 13 * t)), 8.0, .15); cassa(8.0, .6)
for x in (8.5, 8.75, 9.0, 9.125, 9.25, 9.375): cassa(x, .22)
g_ = span(.16); put(np.sin(TAU * np.cumsum(900 * np.exp(-16 * g_) + 130) / SR) * np.exp(-24 * g_), POP, 1.0); put(S['strappo'], POP, .28, .6); put(boing(), POP + .03, .32, .45)
# una in meno
put(soffio(.4, 300, 3000, .5), 10.18, .26, .7); pennata((45, 52, 57), 10.25, .26, .7); put(soffio(.3, 400, 4000, .85), 10.73, .34); put(botto(48, .8), 11.0, .95); put(boing(.6, 84), 11.05, .16); put(S['perfetta'], 11.12, .55)
pennata((40, 47, 52, 56), 11.5, .20, .7)
# finale: identico alla v001
p = (60 / 132) / 2
for k in range(int(2.65 / p)):
    b = F0 + .25 + k * p; m = (45, 45, 52, 45, 48, 45, 52, 50)[k % 8]; put(corda(m, .7), b, .22 + .025 * k, .42); k % 2 and put(filt(rng.normal(0, 1, 2600), 2500, 9000) * np.exp(-span(2600 / SR) * 70), b, .05 + .006 * k, .6)
put(soffio(3.2, 120, 1500, .75), F0, .30); put(soffio(.5, 300, 3000, .85), F0 + 2.42, .4)
def pen(note, t0, g, d=3.2): [put(corda(m, d, .7), t0 + i * .022, g, .3 + .07 * i) for i, m in enumerate(note)]
pen((40, 47, 52, 56, 59), F0 + 2.9, .34, .95); pen((45, 52, 57, 60, 64, 69), F0 + 3.92, .42)
put(botto(46), F0 + 2.9, .95); put(filt(rng.normal(0, 1, round(.9 * SR)), 30, 160) * np.linspace(0, 1, round(.9 * SR)) ** 2, F0 + 3.05, 1.2); put(botto(38, 1.4), F0 + 3.92, 1.0); put(boing(1.4, 66), F0 + 3.96, .24)
mix *= np.interp(span(DUR)[:NS], [0, .15, DUR - .9, DUR], [0, 1, 1, 0]); mix = np.tanh(mix * 1.15); peak = np.abs(mix).max()
assert np.isfinite(peak) and peak > 1e-3 and mix.shape == (2, NS)
os.makedirs(QUI + '/build', exist_ok=True); w = wave.open(QUI + '/build/audio.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T / peak * .89 * 32767).astype('<i2').tobytes()); w.close()
print('audio', round(float(peak), 2), 'RMS dB', round(20 * np.log10(np.sqrt(np.mean((mix / peak * .89) ** 2))), 1))
