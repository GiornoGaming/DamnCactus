// I cactus del gioco, con le spine staccate messe dove le ha messe Blender.
// Tondo (primo livello, SpineTondo.inl): tronco con spine grosse, che a mani nude non si toccano, e rametti da spinare. Ogni rametto e' una "zona" su cui va la camera.
// Botte (zona 4, SpineBotte.inl): corpo solo con un braccio tagliato; il giro e' diviso in sei lati, sopra e sotto.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CactusProva.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;

UENUM()
enum class ETipoCactus : uint8 { Tondo, Botte };

/** Una spina: dov'e' piantata, dove punta, quanto e' grande (0 piccola, 1 media, 2 grande) */
USTRUCT()
struct FSpina
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh = nullptr;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Mat = nullptr;
	FVector Base = FVector::ZeroVector;	// nel mondo
	FVector Dir = FVector::UpVector;
	float Lunghezza = 5.f;
	float Centro = 0.75f;	// dove cade la zona buona sul cerchio
	FVector Piega = FVector::ZeroVector;	// si scansa dalle dita
	int32 Taglia = 0;		// -1 = finta: piccola e sottile, solo di contorno
	int32 Zona = 0;			// -1 = non si prende mai; da Rametti in poi = tronco, solo con un attrezzo
	float Giro = 0.f;		// attorno a se stessa, in radianti
	FVector2D Sul = FVector2D::ZeroVector;	// dov'e' sulla sua zona, da -1 a 1: X attorno (1 = tutto a destra), Y in altezza
	int32 Striscia = INDEX_NONE;	// la costa su cui sta, contando da sinistra: a mouse fermo la mano ne segue una alla volta
	FVector Costa = FVector::ZeroVector;	// solo sul tronco: da che parte guarda la sua costa, in piano. La camera ci scende sopra dritta
	bool bTolta = false;
};

struct FZonaCactus
{
	FVector Centro = FVector::ZeroVector;
	FVector Fuori = FVector::ForwardVector;
	float Largo = 90.f;		// gradi: fin dove girano le spine, a destra e a sinistra
	float Acqua = 1.f;		// il sorso che c'e' dentro: si beve con la cannuccia quando il rametto e' pulito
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
	/** Pulito e ancora pieno: si puo' infilare la cannuccia */
	bool DaBere(int32 Zona) const { return Zone.IsValidIndex(Zona) && Zone[Zona].Acqua > 0.f && Rimaste(Zona) == 0; }
	/** Ci sono ancora spine da togliere o acqua da bere */
	bool DaFare(int32 Zona) const { return Zone.IsValidIndex(Zona) && Zona < Limite() && (Zone[Zona].Acqua > 0.f || Rimaste(Zona) > 0); }
	bool DaFare() const { for (int32 I = 0; I < Zone.Num(); ++I) if (DaFare(I)) return true; return false; }
	/** Le prime zone sono i rametti, le altre i lati del tronco: le sue spine scure si prendono solo con le pinzette */
	int32 Rametti = 0;
	bool bTronco = false;		// chi gioca ha in mano un attrezzo da tronco
	int32 Limite() const { return bTronco ? Zone.Num() : Rametti; }
	bool SulTronco(int32 Zona) const { return Zona >= Rametti; }
	/** Sotto questa altezza da terra le spine del tronco non si prendono: la camera finirebbe nella sabbia */
	static constexpr float QuotaMinima = 34.f;
	/** Da che parte e' "fuori" dove stava piantata la spina: la cannuccia entra dritta li' */
	FVector Normale(const FSpina& S) const;
	/** La buccia del rametto si spegne mentre lo bevi: 0 = pieno, 1 = asciutto */
	void Asciuga(int32 Zona, float Quanto);

	UPROPERTY(EditAnywhere, Category="Cactus") ETipoCactus Tipo = ETipoCactus::Tondo;
	UPROPERTY(EditAnywhere, Category="Cactus", meta=(ClampMin=1, ClampMax=6)) int32 Rami = 3;
	UPROPERTY(EditAnywhere, Category="Cactus") float Grandezza = 1.f;
	UPROPERTY(EditAnywhere, Category="Cactus") int32 Seme = 1;

	UPROPERTY(Transient) TArray<FSpina> Spine;
	TArray<FZonaCactus> Zone;
	/** Sfere che riempiono tronco e rametti (centro nel mondo, raggio): la mano ci gira attorno invece di entrarci */
	TArray<FVector4> Solidi;

	/** Un pezzo del gioco, usato anche dalla catena della mano */
	static UStaticMeshComponent* Pezzo(AActor* Di, USceneComponent* Padre, const TCHAR* Percorso, const FTransform& Rel, bool bUrta);
	/** Mette la spina al suo posto: Estratta = centimetri gia' usciti */
	static void Posa(const FSpina& S, float Estratta, const FVector& Tremito = FVector::ZeroVector);
	/** Il modello della spina e' lungo 10 cm, con la base nell'origine e la punta su Z. Parte: 0 = base, 1 = punta */
	static FVector Punto(const UStaticMeshComponent* M, float Parte);
	static FVector Scala(float Lunghezza);
	/** La buccia che si tende attorno alla spina tirata, in centimetri (materiale M_CactusBotte) */
	void Tendi(const FVector& Dove, const FVector& Verso, float Cm);

private:
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Corpi;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Bucce;
	void NuovoCorpo(const TCHAR* Percorso, const FTransform& Rel);
	void NuovaSpina(const struct FPosto& X, const FTransform& Dove, int32 Zona, FRandomStream& Caso);
	void Mappa();
	void FaiTondo(FRandomStream& Caso);
	void FaiBotte(FRandomStream& Caso);
};
