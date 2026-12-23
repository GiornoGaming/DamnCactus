// Cactus a blocchi grigi: un tronco e qualche ramo piccolo. Ogni ramo e' una "zona" su cui va la camera.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CactusProva.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;

/** Una spina: dov'e' piantata, dove punta, quanto e' grande (0 piccola, 1 media, 2 grande) */
USTRUCT()
struct FSpina
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh = nullptr;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Mat = nullptr;
	FVector Base = FVector::ZeroVector;
	FVector Dir = FVector::UpVector;
	float Lunghezza = 5.f;
	float Centro = 0.75f;	// dove cade la zona buona sul cerchio
	int32 Taglia = 0;
	int32 Zona = 0;
	bool bTolta = false;
};

struct FZonaCactus
{
	FVector Centro = FVector::ZeroVector;
	FVector Fuori = FVector::ForwardVector;
};

UCLASS()
class ACactusProva : public AActor
{
	GENERATED_BODY()

public:
	ACactusProva();
	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;

	/** Rifa' il cactus da capo, con tutte le spine */
	void Costruisci();
	int32 Rimaste(int32 Zona) const;
	int32 RimasteTotali() const;

	UPROPERTY(EditAnywhere, Category="Cactus", meta=(ClampMin=1, ClampMax=6)) int32 Rami = 3;
	UPROPERTY(EditAnywhere, Category="Cactus") float Grandezza = 1.f;
	UPROPERTY(EditAnywhere, Category="Cactus") int32 Seme = 1;

	UPROPERTY(Transient) TArray<FSpina> Spine;
	TArray<FZonaCactus> Zone;

	/** Pezzi semplici, usati anche dalla mano */
	static UStaticMeshComponent* Pezzo(AActor* Di, USceneComponent* Padre, const TCHAR* Forma, const FTransform& Rel, const FLinearColor& Colore, bool bUrta);
	/** Un tubo con le estremita' tonde fra due punti (coordinate del padre) */
	static void Tubo(AActor* Di, USceneComponent* Padre, FVector A, FVector B, float Raggio, const FLinearColor& Colore, bool bUrta, TArray<TObjectPtr<UStaticMeshComponent>>* Elenco = nullptr);
	/** Mette il cono della spina: Estratta = centimetri gia' usciti */
	static void Posa(const FSpina& S, float Estratta, const FVector& Tremito = FVector::ZeroVector);

private:
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Pezzi;
	void NuovaSpina(const FVector& Base, const FVector& Dir, int32 Taglia, int32 Zona, FRandomStream& Caso);
};
