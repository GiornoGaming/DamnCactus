# Fine comune degli script lanciati nell'editor: esegue PASSI uno alla volta, scrive ESITO, e con CHIUDI chiude l'editor.
stato = {"i": 0, "t": 3.0}
def scrivi(): ESITO.write_text(json.dumps(esito, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
def giro(dt):
    stato["t"] -= dt
    if stato["t"] > 0: return
    if stato["i"] >= len(PASSI):
        unreal.unregister_slate_post_tick_callback(stato["c"]); esito["fine"] = True; scrivi()
        if os.environ.get("CHIUDI"): unreal.SystemLibrary.quit_editor()
        return
    t, f = PASSI[stato["i"]]; stato["i"] += 1; unreal.log(f"=== {t}")
    try: f(); esito[f"ok {t}"] = True
    except Exception: esito[f"ERRORE {t}"] = traceback.format_exc(); unreal.log_error(traceback.format_exc())
    scrivi(); stato["t"] = .5
scrivi(); stato["c"] = unreal.register_slate_post_tick_callback(giro)
