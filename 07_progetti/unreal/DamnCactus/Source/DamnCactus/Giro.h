// Il giro della vetrina: la camera passa davanti ai modelli, una tappa alla volta. Solo con -ProvaGiro; senza, non fa niente e si cammina a piedi.
//   -ProvaGiro          un'immagine a fotogramma in 08_test/screenshot/vetrina/film (con -UseFixedTimeStep -FPS=30)
//   -ProvaGiro=3        solo la tappa 3
//   -ProvaPiedi         nessuna camera: chi gioca cammina avanti per quattro secondi, e in 08_test/report/vetrina_piedi.txt c'e' quanta strada ha fatto
//   -ProvaCompra        chi gioca va davanti a chi vende e preme E: tre immagini in 08_test/screenshot/vetrina e l'esito in 08_test/report/vetrina_compra.txt
//   -ProvaGiro -Tempi   niente immagini: quanti millisecondi a fotogramma costa ogni tappa, in 08_test/report/vetrina_tempi.txt
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Giro.generated.h"

USTRUCT(BlueprintType)
struct FTappa
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Giro") FName Nome;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Giro") FVector Da = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Giro") FVector A = FVector::ZeroVector;
	/** Dove guarda, all'inizio e alla fine */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Giro") FVector GuardaDa = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Giro") FVector GuardaA = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Giro") float Secondi = 5.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Giro") float Campo = 45.f;
	/** Se c'e', le quattro posizioni sono distanze da lui: la camera lo accompagna mentre si muove */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Giro") TObjectPtr<AActor> Segui;
};

UCLASS()
class AGiro : public AActor
{
	GENERATED_BODY()

public:
	AGiro();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Giro") TArray<FTappa> Tappe;

private:
	void Compra(class APlayerController* PC, float Dt);
	UPROPERTY(Transient) TObjectPtr<class ACameraActor> Occhio;
	int32 Ora = 0, Ultima = 0, Foto = 0, Quanti = 0;
	float Tempo = 0.f, Attesa = 2.f;
	double Prima = 0., Somma = 0., Massimo = 0.;
	bool bTempi = false, bPiedi = false, bCompra = false;
	FVector Dove = FVector::ZeroVector;
	int32 DoveTappa = -1;
	FString Misure;
};
