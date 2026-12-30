// Un animale che ripete una sequenza di atti: fermo, cammina, un gesto. Serve a tutti gli animali di terra.
// La velocita' di ogni camminata viene dalla clip, quindi i piedi non pattinano. Porta con se' la prova automatica (-ProvaAnimale=<Nome>).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Animale.generated.h"

class UAnimMano;
class UAnimSequence;
class UInstancedStaticMeshComponent;
class UStaticMesh;
class UStaticMeshComponent;
class USkeletalMeshComponent;

/** Un pezzo della giornata: la clip, quante volte, a che velocita' avanza e quanto gira */
USTRUCT(BlueprintType)
struct FAtto
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, Category="Atto") FName Clip;
	UPROPERTY(EditAnywhere, Category="Atto") int32 Volte = 1;
	/** Centimetri al secondo; negativa se va all'indietro */
	UPROPERTY(EditAnywhere, Category="Atto") float Velocita = 0.f;
	/** Se c'e', la velocita' fotogramma per fotogramma della clip (60 al secondo): parte, si ferma, corre a scatti */
	UPROPERTY(EditAnywhere, Category="Atto") TArray<float> Passi;
	/** Gradi in tutto l'atto */
	UPROPERTY(EditAnywhere, Category="Atto") float Giro = 0.f;
};

UCLASS()
class AAnimale : public AActor
{
	GENERATED_BODY()

public:
	AAnimale();
	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	/** Come si chiamano cartella e file: /Game/DamnCactus/<Nome>/SK_<Nome>, A_<Nome>_<clip> */
	UPROPERTY(EditAnywhere, Category="Animale") FName Nome;
	UPROPERTY(EditAnywhere, Category="Animale") TArray<FAtto> Atti;
	/** Secondi di ritardo alla partenza, per non muoversi tutti insieme */
	UPROPERTY(EditAnywhere, Category="Animale") float Ritardo = 0.f;
	/** Quanto dura il passaggio tra due clip diverse */
	UPROPERTY(EditAnywhere, Category="Animale") float Sfuma = 0.15f;
	/** Osso su cui stanno le spine portate; vuoto = non ne porta. Le prende nell'atto "raccolta", le perde in "scarico" */
	UPROPERTY(EditAnywhere, Category="Animale") FName OssoCarico;
	/** Ossa che toccano terra, per le misure della prova */
	UPROPERTY(EditAnywhere, Category="Animale") TArray<FName> Piedi;

	/** Il gesto che fa quando chi gioca gli parla (il venditore che vende); vuoto = non risponde */
	UPROPERTY(EditAnywhere, Category="Incontro") FName ClipIncontro;
	/** Da quanti centimetri gli si puo' parlare */
	UPROPERTY(EditAnywhere, Category="Incontro") float Raggio = 320.f;
	/** Quanta parte dello sguardo verso chi gioca fa ogni osso */
	UPROPERTY(EditAnywhere, Category="Incontro") TMap<FName, float> Sguardo;
	bool bVende = false;		// ha una bottega, anche se i movimenti mancano
	bool PuoIncontrare(const FVector& Da) const;
	bool Incontra();

	/** Un oggetto in bocca (la pala del cinghiale, la spina della formica). Le posizioni sono negli assi dell'attore, a riposo */
	UPROPERTY(EditAnywhere, Category="Presa") TObjectPtr<UStaticMesh> Preso = nullptr;
	UPROPERTY(EditAnywhere, Category="Presa") FName OssoPresa;
	/** L'atto in cui lo afferra da terra; vuoto = lo porta sempre */
	UPROPERTY(EditAnywhere, Category="Presa") FName ClipPresa;
	UPROPERTY(EditAnywhere, Category="Presa") float ScalaPreso = 1.f;
	/** Dove stringono i denti rispetto all'osso */
	UPROPERTY(EditAnywhere, Category="Presa") FVector PuntoPresa = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, Category="Presa") FVector PostoPreso = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, Category="Presa") FRotator GiroPreso = FRotator::ZeroRotator;
	UPROPERTY(EditAnywhere, Category="Presa") FVector TerraPreso = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, Category="Presa") FRotator GiroTerra = FRotator::ZeroRotator;
	/** Secondi nella clip: quando lo afferra, ogni morso, quando l'ha finito */
	UPROPERTY(EditAnywhere, Category="Presa") float QuandoPrende = 0.f;
	UPROPERTY(EditAnywhere, Category="Presa") TArray<float> Morsi;
	UPROPERTY(EditAnywhere, Category="Presa") float QuandoFinisce = 0.f;
	/** L'oggetto fa luce (la lanterna): candele, 0 = niente; e dove, negli assi del suo modello */
	UPROPERTY(EditAnywhere, Category="Presa") float Luce = 0.f;
	UPROPERTY(EditAnywhere, Category="Presa") FVector PostoLuce = FVector::ZeroVector;

protected:
	UPROPERTY(VisibleAnywhere, Category="Animale") TObjectPtr<USkeletalMeshComponent> Corpo;
	UPROPERTY(VisibleAnywhere, Category="Animale") TObjectPtr<UInstancedStaticMeshComponent> Spine;
	UPROPERTY(Transient) TMap<FName, TObjectPtr<UAnimSequence>> Clip;

	int32 Atto = 0;
	float Tempo = 0.f;
	FTransform Casa;
	int32 Giri = 0;
	bool bCarico = false;
	TArray<TArray<float>> Strada;		// per ogni atto, i centimetri fatti a ogni sessantesimo di secondo
	void PreparaStrada();
	float Fatta(int32 I, float T) const;
	/** Angolo gia' girato e curvatura della strada in quel punto dell'atto: la curva entra ed esce dolce */
	void Piega(int32 I, float S, float& Gradi, float& Curva) const;
	void Vai(FTransform& Q, int32 I, float Da, float A) const;
	bool Guardati(float Dt);
	bool bIncontro = false;
	float TempoIncontro = 0.f, Occhiata = 0.f, OcchiataLenta = 0.f;

	UAnimMano* Anim() const;
	void Vesti();

	struct FSpinaPortata { FVector Terra, Su, Vel, Da; FQuat RTerra, RSu, RDa; float Parte = 0.f, Gira = 0.f; bool bPartita = false; };
	TArray<FSpinaPortata> Portate;
	FVector Terra0 = FVector::ZeroVector;		// dov'era l'animale quando ha cominciato a raccogliere
	void PreparaSpine();
	void MuoviSpine();

	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> InBocca;
	FTransform AttesoQui;		// dove sara' l'animale quando comincia a mangiare: la pala lo aspetta li'
	float DaQuandoCaduto = 0.f;
	UPROPERTY(Transient) TObjectPtr<class UPointLightComponent> Fiamma;
	FQuat MossoDi(FName Osso) const;
	FTransform ProssimaPresa() const;
	void MuoviPreso(float Dt);

	// prova automatica
	bool bProva = false;
	int32 Foto = 0;
	float TempoProva = 0.f;
	FString Misure;
	UPROPERTY(Transient) TObjectPtr<AActor> Occhio;
	void Prova(float Dt);
};
