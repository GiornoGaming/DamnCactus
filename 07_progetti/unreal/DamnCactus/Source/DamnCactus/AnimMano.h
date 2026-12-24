// Fa suonare le clip della mano: una alla volta, con un passaggio morbido dalla posa di prima.
// Il tempo lo decide il gioco (la clip "Tira" segue il cerchio), quindi non serve un Animation Blueprint.
#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "AnimMano.generated.h"

class UAnimSequence;

struct FAnimManoProxy : public FAnimInstanceProxy
{
	explicit FAnimManoProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	UAnimSequence* Clip = nullptr;
	UAnimSequence* Prima = nullptr;
	float Tempo = 0.f, TempoPrima = 0.f, Peso = 1.f;

protected:
	virtual void PreUpdate(UAnimInstance* I, float Dt) override;
	virtual bool Evaluate(FPoseContext& Fuori) override;
};

UCLASS(Transient)
class UAnimMano : public UAnimInstance
{
	GENERATED_BODY()

public:
	/** Mostra la clip al tempo dato. Se e' una clip nuova sfuma dalla posa attuale in Sfuma secondi */
	void Mostra(UAnimSequence* Nuova, float A, float Sfuma);
	void Avanza(float Dt) { Peso = FMath::Min(1.f, Peso + Dt / FMath::Max(0.001f, Durata)); }

	UPROPERTY(Transient) TObjectPtr<UAnimSequence> Clip = nullptr;
	UPROPERTY(Transient) TObjectPtr<UAnimSequence> Prima = nullptr;
	float Tempo = 0.f, TempoPrima = 0.f, Peso = 1.f, Durata = 0.1f;

protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FAnimManoProxy(this); }
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* P) override { delete P; }
};
