// Il saguaro montato dai suoi pezzi, con i ciuffi di spine disegnati a gruppi. Ogni ciuffo si puo' piegare e togliere.
// Posizioni da SaguaroPosti.inl, scritto da 07_progetti/unreal/script/saguaro_posti.py.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Saguaro.generated.h"

class UInstancedStaticMeshComponent;
class UStaticMeshComponent;

/** Un ciuffo da dodici spine. Base e Dir sono nel mondo */
struct FCiuffo
{
	FVector Base = FVector::ZeroVector;
	FVector Dir = FVector::UpVector;
	float Lunghezza = 13.f;		// la spina piu' lunga, in centimetri
	float Giro = 0.f;
	int32 Tipo = 0;
	int32 Indice = 0;			// nel gruppo di quel tipo
	int32 Costa = -1;			// una delle 14 del fusto, -1 altrove
	bool bTolto = false;
};

UCLASS()
class ASaguaro : public AActor
{
	GENERATED_BODY()

public:
	ASaguaro();
	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;

	/** 0, 1 o 2: le tre piante modellate */
	UPROPERTY(EditAnywhere, Category="Saguaro", meta=(ClampMin=0, ClampMax=2)) int32 Pianta = 0;

	static constexpr int32 Coste = 14;
	TArray<FCiuffo> Ciuffi;

	void Costruisci();
	/** Il punto della cresta di una costa a una quota del mondo */
	FVector Cresta(int32 Costa, float Z) const;
	/** Toglie (o rimette) un ciuffo */
	void Togli(int32 I, bool bVia = true);
	/** Lo inclina verso Verso, in gradi: si scansa da chi gli sta vicino. Zero = com'era */
	void Piega(int32 I, const FVector& Verso, float Gradi);
	FTransform Posto(const FCiuffo& C, const FVector& Dir) const;
	static const TCHAR* Modello(int32 Tipo);

private:
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Corpi;
	UPROPERTY(Transient) TArray<TObjectPtr<UInstancedStaticMeshComponent>> Gruppi;
};
