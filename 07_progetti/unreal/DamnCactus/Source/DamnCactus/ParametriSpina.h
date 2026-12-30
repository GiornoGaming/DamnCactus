// Tutti i numeri del gesto della spina, in un posto solo.
// Si cambiano mentre si gioca (pannello, tasto Tab), in Project Settings > Game, o in Config/DefaultGame.ini.
#pragma once

#include "CoreMinimal.h"
#include "Engine/DeveloperSettings.h"
#include "ParametriSpina.generated.h"

UCLASS(config=Game, defaultconfig, meta=(DisplayName="Damn Cactus: gesto della spina"))
class UParametriSpina : public UDeveloperSettings
{
	GENERATED_BODY()

public:
	virtual FName GetCategoryName() const override { return TEXT("Game"); }

	/** Secondi per riempire il cerchio intero */
	UPROPERTY(config, EditAnywhere, Category="Tempo") float TempoPiccola = 0.75f;
	UPROPERTY(config, EditAnywhere, Category="Tempo") float TempoMedia = 1.1f;
	UPROPERTY(config, EditAnywhere, Category="Tempo") float TempoGrande = 1.7f;

	/** Larghezza della zona buona, come parte del cerchio (0.2 = un quinto) */
	UPROPERTY(config, EditAnywhere, Category="Zona buona") float ZonaPiccola = 0.22f;
	UPROPERTY(config, EditAnywhere, Category="Zona buona") float ZonaMedia = 0.13f;
	UPROPERTY(config, EditAnywhere, Category="Zona buona") float ZonaGrande = 0.08f;
	/** Quanta parte della zona buona, al centro, vale "perfetto" */
	UPROPERTY(config, EditAnywhere, Category="Zona buona") float PartePerfetta = 0.4f;
	/** La zona buona cade in un punto a caso fra questi due */
	UPROPERTY(config, EditAnywhere, Category="Zona buona") float CentroMinimo = 0.62f;
	UPROPERTY(config, EditAnywhere, Category="Zona buona") float CentroMassimo = 0.86f;

	/** Ogni perfetto di fila accelera di tanto, fino al massimo */
	UPROPERTY(config, EditAnywhere, Category="Ritmo") float RitmoPerPerfetto = 0.08f;
	UPROPERTY(config, EditAnywhere, Category="Ritmo") float RitmoMassimo = 1.8f;

	/** Bonus: ogni tante perfette il premio sale di uno (x2, x3...), fino al massimo */
	UPROPERTY(config, EditAnywhere, Category="Bonus e malus") float PerfettePerPremio = 3.f;
	UPROPERTY(config, EditAnywhere, Category="Bonus e malus") float PremioMassimo = 5.f;
	/** Malus: spine perse a ogni puntura */
	UPROPERTY(config, EditAnywhere, Category="Bonus e malus") float PersePerPuntura = 10.f;
	/** Malus: ogni spina nella mano stringe la zona buona di tanto (0.12 = 12%) */
	UPROPERTY(config, EditAnywhere, Category="Bonus e malus") float StringePerPuntura = 0.12f;

	/** Quanto vale una spina, per grandezza */
	UPROPERTY(config, EditAnywhere, Category="Valore") float ValorePiccola = 1.f;
	UPROPERTY(config, EditAnywhere, Category="Valore") float ValoreMedia = 2.f;
	UPROPERTY(config, EditAnywhere, Category="Valore") float ValoreGrande = 5.f;

	/** Sete: quanti secondi dura una borraccia piena, e quanta ne ridà un sorso (0.3 = quasi un terzo) */
	UPROPERTY(config, EditAnywhere, Category="Sete") float DurataSete = 400.f;
	UPROPERTY(config, EditAnywhere, Category="Sete") float Sorso = 0.3f;
	/** Ogni puntura toglie un po' d'acqua: 0.04 = 16 secondi in meno, con l'acqua che ne dura 400 */
	UPROPERTY(config, EditAnywhere, Category="Sete") float AcquaPerPuntura = 0.04f;
	/** A secco: quanti secondi prima di svenire, e quanta acqua resta al risveglio (0.5 = mezza) */
	UPROPERTY(config, EditAnywhere, Category="Sete") float TempoSvenire = 60.f;
	UPROPERTY(config, EditAnywhere, Category="Sete") float AcquaRisveglio = 0.5f;
	/** A secco il cerchio non corre piu' regolare: 0 = come sempre, 1 = un giocatore medio sbaglia una o due volte su dieci in piu', 2 = il doppio */
	UPROPERTY(config, EditAnywhere, Category="Sete") float CerchioIrregolare = 1.f;
	/** La cannuccia: secondi per il giro intero e larghezza della zona buona */
	UPROPERTY(config, EditAnywhere, Category="Sete") float TempoCannuccia = 1.5f;
	UPROPERTY(config, EditAnywhere, Category="Sete") float ZonaCannuccia = 0.2f;

	/** La macchinetta: spine per la prima cannuccia, poi per la confezione; quante per confezione; quante bevute prima che si rompa */
	UPROPERTY(config, EditAnywhere, Category="Macchinetta") float PrezzoCannuccia = 5.f;
	UPROPERTY(config, EditAnywhere, Category="Macchinetta") float PrezzoConfezione = 10.f;
	UPROPERTY(config, EditAnywhere, Category="Macchinetta") float PerConfezione = 5.f;
	UPROPERTY(config, EditAnywhere, Category="Macchinetta") float UsiCannuccia = 1.f;

	/** Le pinzette: prezzo della prima volta e del ricambio, gesti che durano, quanto allargano la zona buona, spine per gesto */
	UPROPERTY(config, EditAnywhere, Category="Attrezzi") float PrezzoPinzette = 150.f;
	UPROPERTY(config, EditAnywhere, Category="Attrezzi") float RicambioPinzette = 20.f;
	UPROPERTY(config, EditAnywhere, Category="Attrezzi") float UsiPinzette = 250.f;
	UPROPERTY(config, EditAnywhere, Category="Attrezzi") float ZonaPinzette = 1.6f;
	UPROPERTY(config, EditAnywhere, Category="Attrezzi") float SpinePinzette = 2.f;

	/** Raccolta da terra: quante ne stanno nelle tasche, quante per manciata a mani nude, secondi per manciata */
	UPROPERTY(config, EditAnywhere, Category="Raccolta") float CapienzaTasche = 60.f;
	UPROPERTY(config, EditAnywhere, Category="Raccolta") float ManciataMani = 4.f;
	UPROPERTY(config, EditAnywhere, Category="Raccolta") float TempoRaccolta = 0.7f;

	/** Lunghezza delle spine in centimetri */
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float LunghezzaPiccola = 5.f;
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float LunghezzaMedia = 8.f;
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float LunghezzaGrande = 13.f;
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float RaggioCerchio = 60.f;
	/** 1 = cerchio luminoso, come nel disegno dell'utente del 2026-12-29; 0 = quello blu e bianco di prima */
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float CerchioLuminoso = 1.f;
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float DistanzaCamera = 70.f;
	/** Quanto si muove la camera da una spina all'altra: 0 = il meno possibile, 1 = si mette ogni volta nel punto migliore */
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float MovimentoCamera = 1.f;
	/** Gradi al secondo: il tetto quando la camera gira attorno al rametto */
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float VelocitaCamera = 240.f;
	/** Ampiezza dell'inquadratura in gradi, la stessa a spasso e al cactus */
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float CampoVisivo = 80.f;
	/** Quanto l'inquadratura si stringe al cactus, tirando e con le perfette: 0 = mai, 1 = come nel primo prototipo */
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float Zoomate = 0.f;
	/** 1 = a mouse fermo la mano passa da sola alla spina sotto, lungo la costa; 0 = si sceglie sempre con il mouse */
	UPROPERTY(config, EditAnywhere, Category="Aspetto") float SpinaAutomatica = 1.f;

	float Calmo() const { return 1.f - FMath::Clamp(MovimentoCamera, 0.f, 1.f); }
	float Tempo(int32 T) const { return FMath::Max(0.1f, T == 0 ? TempoPiccola : T == 1 ? TempoMedia : TempoGrande); }
	float Zona(int32 T) const { return FMath::Clamp(T == 0 ? ZonaPiccola : T == 1 ? ZonaMedia : ZonaGrande, 0.02f, 0.6f); }
	int32 Valore(int32 T) const { return FMath::RoundToInt(T == 0 ? ValorePiccola : T == 1 ? ValoreMedia : ValoreGrande); }
	float Lunghezza(int32 T) const { return T == 0 ? LunghezzaPiccola : T == 1 ? LunghezzaMedia : LunghezzaGrande; }

	int32 Prezzo(bool bComprato) const { return FMath::Max(1, FMath::RoundToInt(bComprato ? PrezzoConfezione : PrezzoCannuccia)); }
	int32 Usi() const { return FMath::Max(1, FMath::RoundToInt(UsiCannuccia)); }
	int32 Salto() const { return FMath::Max(1, FMath::RoundToInt(PerfettePerPremio)); }
	int32 Tetto() const { return FMath::Max(1, FMath::RoundToInt(PremioMassimo)); }

	/** Voci del pannello in gioco */
	struct FVoce { const TCHAR* Nome; float UParametriSpina::* Campo; float Passo, Min, Max; };
	static const TArray<FVoce>& Voci();
};
