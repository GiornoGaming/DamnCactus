"""Suoni segnaposto del gesto della spina, sintetizzati da zero: nessun campione di terzi.
Uso: python suoni_segnaposto.py   (scrive in 06_audio/segnaposto; poi crea_prototipo.py li importa)"""
import math, random, struct, wave
from pathlib import Path

SR = 44100
FUORI = Path(__file__).resolve().parents[3] / "06_audio" / "segnaposto"

def scrivi(nome, dati, picco=0.8):
    m = max(abs(x) for x in dati) or 1.0
    FUORI.mkdir(parents=True, exist_ok=True)
    with wave.open(str(FUORI / f"S_{nome}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(32767 * picco * x / m)) for x in dati))

def durata(s): return range(int(SR * s))
def seno(f, t): return math.sin(2 * math.pi * f * t)

random.seed(4)
# tensione: un secondo esatto, si ripete senza scatti (solo frequenze intere)
scrivi("tensione", [0.6 * seno(110, i / SR) + 0.3 * seno(220, i / SR) + 0.18 * seno(331, i / SR) * (0.6 + 0.4 * seno(12, i / SR)) for i in durata(1.0)], 0.5)
# giusta: uno schiocco che sale, come un tappo
def pop(f0, f1, s, extra=()):
    fase, d = 0.0, []
    for i in durata(s):
        t = i / SR
        fase += 2 * math.pi * (f0 + (f1 - f0) * min(1, t / 0.05)) / SR
        x = math.sin(fase) * math.exp(-t * 26) + random.uniform(-1, 1) * 0.35 * math.exp(-t * 260)
        d.append(x + sum(a * seno(f, t) * math.exp(-t * 11) * min(1, t / 0.004) for f, a in extra))
    return d
scrivi("giusta", pop(320, 760, 0.22))
scrivi("perfetta", pop(360, 900, 0.5, ((1318.5, 0.35), (1976.0, 0.22))))
# presto: un tonfo sordo
scrivi("presto", [seno(150 - 200 * min(i / SR, 0.2), i / SR) * math.exp(-i / SR * 24) + random.uniform(-1, 1) * 0.12 * math.exp(-i / SR * 90) for i in durata(0.25)], 0.6)
# strappo: rumore secco, una nota che cade e un colpo basso
f, d = 0.0, []
for i in durata(0.6):
    t = i / SR
    f += 2 * math.pi * (620 - 420 * min(1, t / 0.25)) / SR
    d.append(random.uniform(-1, 1) * (math.exp(-t * 45) + 0.5 * math.exp(-abs(t - 0.05) * 120)) + 0.45 * math.copysign(1, math.sin(f)) * math.exp(-t * 12) + 1.3 * seno(62, t) * math.exp(-t * 9))
scrivi("strappo", d)
# serie: scala veloce che sale, quando il premio aumenta
d = [0.0] * int(SR * 0.8)
for k, n in enumerate((523.3, 659.3, 784.0, 1046.5, 1318.5)):
    for i in durata(0.4):
        j = i + int(SR * 0.055 * k)
        if j < len(d): d[j] += (seno(n, i / SR) + 0.4 * seno(2 * n, i / SR) + 0.2 * seno(3 * n, i / SR)) * math.exp(-i / SR * 9) * min(1, i / 120)
scrivi("serie", d, 0.75)
# pulito: tre note
d = [0.0] * int(SR * 1.0)
for k, n in enumerate((659.3, 830.6, 987.8)):
    for i in durata(0.7):
        j = i + int(SR * 0.11 * k)
        if j < len(d): d[j] += (seno(n, i / SR) + 0.3 * seno(2 * n, i / SR)) * math.exp(-i / SR * 6) * min(1, i / 200)
scrivi("pulito", d, 0.7)
# buca: la buccia tesa cede, uno schiocco bagnato
d = pop(210, 520, 0.28); z = 0.0
for i in range(len(d)):
    t = i / SR; z += (random.uniform(-1, 1) - z) * 0.12
    d[i] += 1.6 * z * math.exp(-abs(t - 0.03) * 38)
scrivi("buca", d)
# sorso: l'aria tirata nella cannuccia che gorgoglia, poi si manda giu'
d, z, y, f = [], 0.0, 0.0, 0.0
for i in durata(0.42):
    t = i / SR; z += (random.uniform(-1, 1) - z) * 0.35; y += (z - y) * 0.06
    gorgo = 0.55 + 0.45 * math.sin(2 * math.pi * (17 + 9 * t) * t) * math.sin(2 * math.pi * 7 * t + 1)
    f += 2 * math.pi * (190 - 110 * min(1, max(0, t - 0.27) / 0.12)) / SR
    d.append((z - y) * gorgo * min(1, t / 0.03) * max(0.0, 1 - t / 0.27) + 0.5 * math.sin(f) * math.exp(-((t - 0.32) / 0.035) ** 2))
scrivi("sorso", d, 0.7)
# vuoto: l'ultimo risucchio, solo aria e goccioline
d, z = [], 0.0
for i in durata(0.5):
    t = i / SR; z += (random.uniform(-1, 1) - z) * 0.55
    d.append(z * (1 if math.sin(2 * math.pi * 23 * t + 3 * math.sin(2 * math.pi * 5 * t)) > -0.2 else 0.15) * min(1, t / 0.02) * (1 - t / 0.5) ** 1.5)
scrivi("vuoto", d, 0.55)
# piega: la carta che si accartoccia
d = [0.0] * int(SR * 0.35)
for k in range(26):
    a = random.uniform(0, 0.26) ** 1.0; g = random.uniform(0.3, 1)
    for i in durata(0.018):
        j = i + int(SR * a)
        if j < len(d): d[j] += random.uniform(-1, 1) * g * math.exp(-i / SR * 330)
scrivi("piega", d, 0.7)
# versa: spine secche che cadono nell'imbuto di latta
d = [0.0] * int(SR * 1.1)
for k in range(34):
    a = 0.30 + 0.022 * k + random.uniform(0, 0.02); g = random.uniform(0.35, 1); n = random.uniform(1500, 3400)
    for i in durata(0.06):
        j = i + int(SR * a)
        if j < len(d): t = i / SR; d[j] += g * (0.6 * seno(n, t) * math.exp(-t * 90) + 0.5 * random.uniform(-1, 1) * math.exp(-t * 300) + 0.25 * seno(410, t) * math.exp(-t * 60))
scrivi("versa", d, 0.6)
# macchina: il tasto, la spirale che gira, il tonfo nel cassetto, lo sportellino (tempi in Macchinetta.cpp)
d = [0.0] * int(SR * 2.8)
def colpo(a, g, f, s, rumore):
    for i in durata(0.3):
        j = i + int(SR * a)
        if j < len(d): t = i / SR; d[j] += g * (seno(f, t) * math.exp(-t * s) + rumore * random.uniform(-1, 1) * math.exp(-t * 190))
colpo(0.0, 0.5, 700, 90, 0.8)
def motore(da, a, g):      # ronzio di un motorino con gli ingranaggi
    for i in range(int(SR * (a - da))):
        t = i / SR; e = min(1, t / 0.08) * min(1, (a - da - t) / 0.1); d[i + int(SR * da)] += g * e * (0.6 * seno(82, t) + 0.35 * seno(164, t) + 0.22 * seno(247, t) * (0.5 + 0.5 * seno(19, t)) + 0.10 * random.uniform(-1, 1))
motore(0.12, 1.05, 0.5); motore(1.85, 2.5, 0.28)
for k in range(9): colpo(0.16 + 0.1 * k, 0.12, 900 + 40 * (k % 2), 110, 0.8)
colpo(1.48, 1.0, 95, 16, 0.5); colpo(1.60, 0.45, 520, 40, 0.7); colpo(2.32, 0.25, 640, 50, 0.6)
scrivi("macchina", d, 0.75)
# scegli: un tocco leggero sul vetro
scrivi("scegli", [(seno(1250, i / SR) + 0.4 * seno(2100, i / SR)) * math.exp(-i / SR * 75) for i in durata(0.12)], 0.45)
# rotta: la cannuccia di carta che si spezza, due schiocchi e un fruscio
d = [0.0] * int(SR * 0.4)
for a, g, f in ((0.0, 1.0, 1150), (0.045, 0.7, 760)):
    for i in durata(0.12):
        j = i + int(SR * a); t = i / SR; d[j] += g * (random.uniform(-1, 1) * math.exp(-t * 150) + 0.5 * seno(f, t) * math.exp(-t * 70))
z = 0.0
for i in range(len(d)):
    t = i / SR; z += (random.uniform(-1, 1) - z) * 0.5; d[i] += 0.3 * z * math.exp(-abs(t - 0.12) * 16)
scrivi("rotta", d, 0.8)
print("suoni in", FUORI)
