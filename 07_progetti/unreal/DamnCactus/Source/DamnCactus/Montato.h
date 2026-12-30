// Un oggetto fatto di pezzi: macchinetta, attrezzi, cactus. Ogni pezzo ha il suo perno e puo' muoversi; le spine stanno in gruppi; da lontano una pianta diventa un modello solo.
// I dati li scrive 07_progetti/unreal/script/importa_oggetti.py leggendo parti.json e posizioni_*.json.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Montato.generated.h"

class UHierarchicalInstancedStaticMeshComponent;
class UMaterialInterface;
class UStaticMesh;
class UStaticMeshComponent;

UENUM(BlueprintType)
enum class EMotoPezzo : uint8 { Fermo, VaEViene, Gira };

USTRUCT(BlueprintType)
struct FPezzoMontato
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pezzo") TObjectPtr<UStaticMesh> Mesh = nullptr;
	/** Numero del pezzo a cui e' attaccato, -1 = all'attore */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pezzo") int32 Padre = -1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pezzo") FTransform Posto;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pezzo") EMotoPezzo Moto = EMotoPezzo::Fermo;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pezzo") FVector Asse = FVector::UpVector;
	/** VaEViene: gradi a fondo corsa. Gira: gradi al secondo */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pezzo") float Gradi = 0.f;
	/** Centimetri a fondo corsa */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pezzo") FVector Corsa = FVector::ZeroVector;
	/** Solo per le forme provvisorie fatte di blocchi: il colore. Trasparente = il materiale del modello */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pezzo") FLinearColor Tinta = FLinearColor(0.f, 0.f, 0.f, 0.f);
	/** Parti del periodo: comincia ad aprirsi, e' aperto, comincia a chiudersi, e' chiuso */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Pezzo") FVector4 Tempi = FVector4(0.15, 0.40, 0.60, 0.85);
};

USTRUCT(BlueprintType)
struct FGruppoMontato
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Gruppo") TObjectPtr<UStaticMesh> Mesh = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Gruppo") TArray<FTransform> Posti;
};

UCLASS()
class AMontato : public AActor
{
	GENERATED_BODY()

public:
	AMontato();
	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Montato") TArray<FPezzoMontato> Pezzi;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Montato") TArray<FGruppoMontato> Gruppi;
	/** Secondi di un giro completo dei pezzi che vanno e vengono */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Montato") float Periodo = 5.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Montato") bool bUrta = true;

	/** La pianta intera in un modello solo, e da quanti centimetri si vede */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Lontano") TObjectPtr<UStaticMesh> Lontano = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Lontano") float DaLontano = 2500.f;

	/** Catena: maglie che si ripetono su un giro fatto di due tratti dritti e due mezzi cerchi */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Catena") TArray<TObjectPtr<UStaticMesh>> Maglie;
	/** Raggio, quota del cerchio basso, quota di quello alto, Y del piano. Centimetri */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Catena") FVector4 GiroCatena = FVector4(0, 0, 0, 0);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Catena") int32 QuanteMaglie = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Catena") float VelocitaCatena = 0.f;

	/** Solo nell'editor: da quanti metri si vede ogni versione leggera (camera a 90 gradi, 16:9) */
	UFUNCTION(BlueprintCallable, Category="Lontano") static void Distanze(UStaticMesh* M, const TArray<float>& Metri);

protected:
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Corpi;
	virtual void Muovi();

private:
	UPROPERTY(Transient) TArray<TObjectPtr<UHierarchicalInstancedStaticMeshComponent>> Spine;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Anelli;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Tutto;
	float Tempo = 0.f;
	bool bLontana = false;

	void Costruisci();
	FTransform SullaCatena(float S) const;
};
