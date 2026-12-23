// Il giocatore: cammina, sceglie un cactus, toglie le spine con "tieni premuto e rilascia".
// Struttura del template in prima persona di Unreal, riscritta senza i suoi file (che non si possono ridistribuire).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "CactusProva.h"
#include "Detenuto.generated.h"

class UCameraComponent;
class UAudioComponent;
class USoundBase;

enum class EEsito : uint8 { Nessuno, Presto, Giusto, Perfetto, Tardi };

/** Scritta che sale e sparisce */
struct FScritta
{
	FString Testo;
	FVector2D Punto = FVector2D::ZeroVector;	// pixel della finestra
	FLinearColor Colore = FLinearColor::White;
	float Eta = 0.f;
	float Corpo = 25.f;
};

/** Lampo a raggi attorno al cerchio: oro = perfetta, verde = giusta, rosso = puntura */
struct FScoppio
{
	FVector2D Punto = FVector2D::ZeroVector;
	FLinearColor Colore = FLinearColor::White;
	float Forza = 1.f;
	float Eta = 0.f;
};

/** Spina tolta che vola via e cade nella sabbia */
USTRUCT()
struct FSpinaInVolo
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh = nullptr;
	FVector Vel = FVector::ZeroVector;
	FRotator Giro = FRotator::ZeroRotator;
	bool bFerma = false;
};

UCLASS()
class ADetenuto : public ACharacter
{
	GENERATED_BODY()

public:
	ADetenuto();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	// Letto dall'interfaccia
	bool bLavora = false;			// la camera e' (o sta andando) su una zona del cactus
	bool bMano = false;				// si tolgono le spine dalla propria mano
	bool bPreme = false;			// il cerchio si sta riempiendo
	bool bPannello = false;
	int32 VocePannello = 0;
	float Riempito = 0.f;
	float Miscela = 0.f;			// 0 = cammina, 1 = camera sulla zona
	float Dolore = 0.f;
	float Lampo = 0.f;
	EEsito UltimoEsito = EEsito::Nessuno;
	int32 Perfetti = 0;				// la serie: sale con le perfette, scende se sbagli
	int64 Contate = 0;				// spine della pena
	int32 NumPresto = 0, NumGiuste = 0, NumPerfette = 0, NumTardi = 0;
	float SecondiLavoro = 0.f;
	TArray<FScritta> Scritte;
	TArray<FScoppio> Scoppi;
	FString Avviso;
	float AvvisoEta = 99.f;

	const FSpina* Scelta() const;
	bool PuntoSpina(const FSpina& S, FVector2D& Fuori) const;
	int32 Punture() const { return NellaMano.Num(); }
	ACactusProva* CactusVicino() const { return Vicino.Get(); }
	ACactusProva* CactusAttivo() const { return Cactus.Get(); }
	int32 ZonaAttiva() const { return Zona; }
	float Ritmo() const;
	int32 Premio() const;						// x1, x2, x3...
	float ZonaOra(const FSpina& S) const;		// larghezza della zona buona, punture comprese
	bool Cursore(FVector2D& Parte) const;		// da 0 a 1 sulla finestra

private:
	UPROPERTY() TObjectPtr<UCameraComponent> Camera;
	UPROPERTY() TObjectPtr<USceneComponent> Mano;		// l'origine e' il punto in cui le dita pinzano
	UPROPERTY() TObjectPtr<UAudioComponent> Tensione;
	UPROPERTY() TMap<FName, TObjectPtr<USoundBase>> Suoni;
	UPROPERTY() TArray<FSpina> NellaMano;
	UPROPERTY() TArray<FSpinaInVolo> InVolo;
	TArray<FTransform> PostiMano;
	TWeakObjectPtr<ACactusProva> Cactus, Vicino;
	int32 Zona = 0;
	int32 Indice = INDEX_NONE;		// spina scelta (nel cactus, o nella mano se bMano)
	float Attesa = 0.f;				// solo mentre la camera cambia ramo o mano
	bool bInCoda = false;			// clic arrivato durante lo spostamento
	float ManoLibera = 0.f;			// 0 = sta sulla spina, 1 = tirata indietro
	float Molla = 0.f;				// la spina lasciata troppo presto che vibra
	int32 IndiceMolla = INDEX_NONE;
	float Tempo = 0.f;
	float Botta = 0.f;				// colpo di camera: + perfetta, - puntura
	FTransform Posto = FTransform::Identity;	// dove sta la camera sulla zona
	FVector2D Occhiata = FVector2D::ZeroVector;
	TSharedPtr<class SWidget> Interfaccia;

	void FaiMano();
	void Cammina(float Dt);
	void Lavora(float Dt);
	void Entra(ACactusProva* C);
	void Esci();
	void VaiAZona(int32 Z);
	void CambiaMano(bool bApri);
	void Rilascia();
	void Riuscita(FSpina& S, bool bPerfetta);
	void Strappata(FSpina& S);
	void MuoviCamera(float Dt);
	void MuoviMano(float Dt);
	void MuoviVolanti(float Dt);
	void Pannello();
	void SceglieSpina();
	void Colora(const FSpina& S, bool bScelta) const;
	void Suona(FName Nome, float Volume = 1.f, float Tono = 1.f);
	void Dice(const FString& T) { Avviso = T; AvvisoEta = 0.f; }
	TArray<FSpina>* Elenco();
	bool Bersaglio(const FSpina& S) const;
	bool Premuto(const FKey& K) const;
	bool AppenaPremuto(const FKey& K) const;

	// Prova automatica (-ProvaAuto): usa le stesse funzioni del giocatore, fa le foto e scrive l'esito
	bool bAuto = false, bAutoGiu = false, bAutoGiuPrima = false;
	int32 AutoPasso = 0, AutoColpo = 0, AutoErrori = 0;
	float AutoTempo = 0.f;
	int32 AutoPunta = 0;
	FVector2D AutoCursore = FVector2D(0.5, 0.5);
	bool bAutoFoto = false, bAutoVisto = false;
	TArray<FString> AutoRighe;
	void Auto(float Dt);
	void Foto(const FString& Nome) const;
	void Verifica(bool bOk, const FString& Cosa);
	FString CartellaProve() const;
};
