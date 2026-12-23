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
print("suoni in", FUORI)
