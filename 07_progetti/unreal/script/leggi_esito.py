"""uv run --no-project python leggi_esito.py <esito.json> : errori per primi, poi il resto in breve."""
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8")); print("fine:", d.pop("fine", False), "| passi riusciti:", sum(k.startswith("ok ") for k in d))
for k, v in d.items():
    if k.startswith("ERRORE"): print(k, "\n", v[-900:])
for k, v in d.items():
    if not k.startswith(("ok ", "ERRORE")): print(k, json.dumps(v, ensure_ascii=False)[:1500])
