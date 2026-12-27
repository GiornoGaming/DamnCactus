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
class USkeletalMeshComponent;
class UAnimMano;
class UAnimSequence;

enum class EEsito : uint8 { Nessuno, Presto, Giusto, Perfetto, Tardi };

/** Le clip della mano (05_animazioni/clip/mano, scritte da anima_raccolta.py) */
enum class EGesto : uint8 { Attesa, Prendi, Tira, Strappa, Getta, Puntura, Quanti };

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

	float Cura = 0.f;				// 1 = la mano e' alzata davanti agli occhi mentre esplori

	/** Il cursore sceglie le spine: al cactus, o sulla propria mano (anche camminando) */
	bool Gesti() const { return bLavora || bMano; }
	bool Inquadrata() const { return bLavora ? Miscela > 0.9f : Cura > 0.8f; }
	const FSpina* Scelta() const;
	bool PuntoSpina(const FSpina& S, FVector2D& Fuori) const;
	int32 Punture() const { return NellaMano.Num(); }
	ACactusProva* CactusVicino() const { return Vicino.Get(); }
	bool MercanteVicino() const { return Mercante.IsValid(); }
	ACactusProva* CactusAttivo() const { return Cactus.Get(); }
	int32 ZonaAttiva() const { return Zona; }
	float Ritmo() const;
	int32 Premio() const;						// x1, x2, x3...
	float ZonaOra(const FSpina& S) const;		// larghezza della zona buona, punture comprese
	bool Cursore(FVector2D& Parte) const;		// da 0 a 1 sulla finestra

private:
	UPROPERTY() TObjectPtr<UCameraComponent> Camera;
	UPROPERTY() TObjectPtr<USceneComponent> Mano;		// l'origine e' il punto in cui le dita pinzano
	UPROPERTY() TObjectPtr<USkeletalMeshComponent> Pelle;	// la mano vera, con manetta
	UPROPERTY() TObjectPtr<UAnimMano> Anima;
	UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Clip;		// nell'ordine di EGesto
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Maglie;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> FraLeDita;	// la spina appena strappata, finche' non viene gettata
	UPROPERTY() TObjectPtr<UAudioComponent> Tensione;
	UPROPERTY() TMap<FName, TObjectPtr<USoundBase>> Suoni;
	UPROPERTY() TArray<FSpina> NellaMano;
	UPROPERTY() TArray<FSpinaInVolo> InVolo;
	TArray<FTransform> PostiMano;	// rispetto all'osso hand_r
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> MatPelle;
	float Graffi[6] = {}, GraffiVisti[6] = {};	// uno per posto: 1 = appena fatto, poi guarisce piano
	FVector2D Scansata = FVector2D::ZeroVector;	// gradi: la mano gira attorno alla pinza solo per non entrare nel cactus o nella sabbia
	float Resta = 0.f, Scivola = 0.f;	// centimetri che girando non si tolgono, e quanto le dita scivolano sulla spina per toglierli
	float Compenetra = 0.f;			// centimetri: quanto la mano e' dentro qualcosa, adesso
	FRotator SguardoPrima = FRotator::ZeroRotator;
	FVector2D Trascina = FVector2D::ZeroVector;	// la mano resta un poco indietro quando giri la vista
	EGesto Gesto = EGesto::Attesa;
	float TempoGesto = 0.f;
	FVector DoveGesto = FVector::ZeroVector, VersoGesto = FVector::ForwardVector;	// dov'era la mano quando la spina e' uscita
	TWeakObjectPtr<ACactusProva> Teso;	// il cactus con la buccia ancora in movimento
	FVector TesoDove = FVector::ZeroVector, TesoVerso = FVector::UpVector;
	float Rimbalzo = 0.f;
	FVector Catena[4], CatenaPrima[4];	// i punti della catena, nel mondo
	FVector AttaccoCatena = FVector::ZeroVector;	// rispetto all'osso hand_r
	bool bCatena = false;
	FVector CorpoPrima = FVector::ZeroVector, VelPrima = FVector::ZeroVector;
	float PassoCatena = 0.f;
	TWeakObjectPtr<ACactusProva> Cactus, Vicino;
	TWeakObjectPtr<class AAnimale> Mercante;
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
	void Passi();
	void Puntatore(bool bLibero);
	void ScansaSpine(float Dt);
	void Guarisci(float Dt);
	float Terra() const;
	FVector2D Scansa(const FTransform& Occhio, const FVector& Dove, const FQuat& Giro);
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
	void MuoviCatena(float Dt);
	void Recita(float Dt);
	void Inizia(EGesto G, float Sfuma);
	void Getta();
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
	int32 AutoPunta = 0, AutoFila = 0, AutoAvanti = 0;
	float AutoAlzata = 0.f, AutoDentro = 0.f;
	float AutoBasso = 999.f;		// il punto piu' basso toccato da mano e catena mentre lavora
	float AutoFilaTempo = 0.f;
	FVector2D AutoCursore = FVector2D(0.5, 0.5);
	bool bAutoFoto = false, bAutoVisto = false;
	TArray<FString> AutoRighe;
	void Auto(float Dt);
	void Foto(const FString& Nome) const;
	void Verifica(bool bOk, const FString& Cosa);
	FString CartellaProve() const;
};
