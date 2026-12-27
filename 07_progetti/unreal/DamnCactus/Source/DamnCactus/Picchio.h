// Il picchio, primo aiutante: arriva in volo, si aggrappa al saguaro, becca un ciuffo, lo strappa e se ne va. Poi torna per il prossimo.
// Si appoggia su due coste vicine e pulisce dal basso verso l'alto, cosi' il corpo sta dove le spine non ci sono piu'.
#pragma once

#include "CoreMinimal.h"
#include "AnimMano.h"
#include "GameFramework/Actor.h"
#include "Picchio.generated.h"

class ASaguaro;
class USkeletalMeshComponent;
class UStaticMeshComponent;

/** Le clip del picchio, piu' il collo che gira per portare il becco sul punto giusto */
struct FAnimPicchioProxy : public FAnimManoProxy
{
	explicit FAnimPicchioProxy(UAnimInstance* I) : FAnimManoProxy(I) {}
	float Giro = 0.f, Quanto = 0.f;
	FVector Spinta = FVector::ZeroVector;

protected:
	virtual void PreUpdate(UAnimInstance* I, float Dt) override;
	virtual bool Evaluate(FPoseContext& Fuori) override;
};

UCLASS(Transient)
class UAnimPicchio : public UAnimMano
{
	GENERATED_BODY()

public:
	/** Giro in radianti, Spinta in centimetri (spazio del modello), Quanto da 0 a 1 */
	float Giro = 0.f, Quanto = 0.f;
	FVector Spinta = FVector::ZeroVector;

protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FAnimPicchioProxy(this); }
};

enum class EPicchio : uint8 { Vola, SiPosa, Aspetta, Becca, Riparte };

UCLASS()
class APicchio : public AActor
{
	GENERATED_BODY()

public:
	APicchio();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	/** Il cactus su cui lavora */
	UPROPERTY(EditAnywhere, Category="Picchio") TObjectPtr<ASaguaro> Cactus;
	/** Da che lato si posa: gradi attorno al cactus */
	UPROPERTY(EditAnywhere, Category="Picchio") float Lato = 90.f;
	/** La striscia gia' pulita quando comincia, in centimetri da terra */
	UPROPERTY(EditAnywhere, Category="Picchio") float PulitoDa = 45.f;
	UPROPERTY(EditAnywhere, Category="Picchio") float PulitoA = 105.f;
	/** Verso quale parte gira quando vola via: 1 o -1 */
	UPROPERTY(EditAnywhere, Category="Picchio") float Curva = 1.f;

private:
	UPROPERTY(VisibleAnywhere, Category="Picchio") TObjectPtr<USkeletalMeshComponent> Corpo;
	UPROPERTY(Transient) TArray<TObjectPtr<UAnimSequence>> Clip;	// nell'ordine di EPicchio
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Preso;	// il ciuffo nel becco

	EPicchio Stato = EPicchio::Vola;
	float Tempo = 0.f;
	int32 CostaA = 0, CostaB = 1, Meta = INDEX_NONE;
	FTransform Posa = FTransform::Identity;		// dove sta appeso
	FVector Da = FVector::ZeroVector, VelDa = FVector::ZeroVector;	// da dove parte il giro in volo
	FVector VelCade = FVector::ZeroVector;
	bool bCade = false;
	TArray<int32> Piegati;

	UAnimPicchio* Anim() const;
	void Prepara();			// sceglie il prossimo ciuffo e calcola dove appendersi
	void Vai(EPicchio S, float Avanzo = 0.f);
	void Vola();
	void Scansa(float Quanto);
	void Afferra();
	FVector Via(float T, FVector& Vel) const;

	// prova automatica (-ProvaPicchio): camera fissa, un'immagine a fotogramma, misure in 08_test/report
	bool bProva = false;
	int32 Foto = 0, Visite = 0;
	float TempoProva = 0.f;
	FString Misure;
	UPROPERTY(Transient) TObjectPtr<AActor> Occhio;
	void Prova(float Dt);
};
