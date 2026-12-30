// La macchinetta: si versano le spine nell'imbuto di lato, i rulli segnano la pena, e la vetrina e' il menu: si sceglie, si preme COMPRA, la spirale spinge fuori l'oggetto.
// I conti (spine, prezzi, cannucce) li tiene ADetenuto in Commercio.cpp: qui c'e' solo cio' che si vede.
// Cosa c'e' in vendita lo scrive 07_progetti/unreal/script/porta_macchinetta.py leggendo posti.json.
#pragma once

#include "CoreMinimal.h"
#include "Montato.h"
#include "Macchinetta.generated.h"

class UPointLightComponent;
class UTextRenderComponent;

/** Una spina che vola nell'imbuto */
USTRUCT()
struct FInViaggio
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh = nullptr;
	FVector Da = FVector::ZeroVector, A = FVector::ZeroVector;
	FRotator Giro = FRotator::ZeroRotator;
	float Eta = 0.f, Dura = 0.5f, Alto = 35.f;	// Eta negativa = deve ancora partire
};

/** Cio' che esce dal cassetto: arriva davanti agli occhi crescendo fino alla grandezza vera, si fa vedere, va in tasca */
USTRUCT()
struct FUscito
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<USceneComponent> Corpo = nullptr;
	float Eta = 0.f, Scala = 1.f, Ventaglio = 0.f, Lontano = 62.f;
	FVector Da = FVector::ZeroVector;	// rispetto alla macchinetta
};

/** Un posto della vetrina */
USTRUCT(BlueprintType)
struct FMerce
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Merce") FString Oggetto;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Merce") FString Nome;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Merce") int32 Prezzo = 0;
	/** Falso = c'e' il lucchetto */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Merce") bool bLibera = false;
	/** La durata sulla scheda, da 1 a 11 tacche */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Merce") int32 Tacche = 1;
	/** Centro del posto, piano del ripiano, larghezza del posto. Centimetri */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Merce") FVector Dove = FVector::ZeroVector;
	/** Dove sta l'oggetto, piccolo, rispetto alla macchinetta */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Merce") FTransform Posto;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Merce") TArray<FPezzoMontato> Pezzi;
};

UCLASS()
class AMacchinetta : public AMontato
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Macchinetta") TArray<FMerce> Merci;

	/** Chi sta in Da e guarda verso Verso ci arriva? */
	bool PuoUsare(const FVector& Da, const FVector& Verso) const;
	/** Dove mettersi per usarla, a tanti centimetri dal davanti */
	FVector Davanti(float Cm) const;
	void Versa(int32 Quante, int64 Mancano);

	/** Da dove si guarda la vetrina quando si sceglie */
	FTransform Veduta() const;
	static constexpr float CampoVeduta = 61.f;
	/** Che cosa c'e' sotto il puntatore: il posto, o -1; e se e' sul pulsante COMPRA */
	int32 Sotto(const FVector& Da, const FVector& Verso, bool& bPulsante) const;
	/** Per la prova: il punto da toccare, nel mondo (-1 = il pulsante) */
	FVector DaToccare(int32 I) const;
	/** Il posto accanto: Lato = destra o sinistra, Giu = ripiano sotto o sopra */
	int32 Accanto(int32 I, int32 Lato, int32 Giu) const;
	void Apri(bool bSi);
	void Scegli(int32 I);
	void Passa(int32 I) { Passato = I; }
	void Etichetta(int32 I, const FString& Nome, int32 Prezzo);
	void Soldi(int64 Quanti) { SoldiMeta = Quanti; }
	void Premi() { Premuto = 0.f; }
	void Vendi(int32 Cosa, int32 Quante);
	bool Occupata() const { return Vendita < 2.6f; }
	bool Ferma() const { return InViaggio.Num() == 0 && Usciti.Num() == 0 && !Occupata(); }
	/** Quanto e' grande l'ultimo oggetto uscito rispetto al vero, per la prova */
	float GrandezzaUscita = 0.f;

protected:
	virtual void Muovi() override;

private:
	static constexpr int32 Cifre = 7;
	UPROPERTY(Transient) TArray<FInViaggio> InViaggio;
	UPROPERTY(Transient) TArray<FUscito> Usciti;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> Esposti;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Spirali;
	/** Centimetri fra l'origine dell'oggetto e il suo davanti, per chi sta infilato per lungo */
	TArray<float> Sporge;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Tacche;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextRenderComponent>> Nomi;		// due per scritta: la seconda, spostata di un filo, la fa piu' grossa
	UPROPERTY(Transient) TArray<TObjectPtr<UTextRenderComponent>> Prezzi;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextRenderComponent>> SchedaNome;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextRenderComponent>> SchedaPrezzo;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextRenderComponent>> Cassa;
	int32 Rullo[Cifre], Manovella = -1, Cassetto = -1, Imbuto = -1, Pulsante = -1;
	float RulloOra[Cifre] = {}, RulloMeta[Cifre] = {};
	TArray<float> Rialzo;			// quanto ogni oggetto e' messo in mostra, da 0 a 1
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Veli;	// uno per oggetto: scurisce quelli non scelti
	TArray<float> Velo;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> TargaAccesa;	// sopra la targhetta di quello scelto
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Giallo;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> LuceScelto;	// illumina solo l'oggetto scelto (canale 1), non le targhette
	float Accesa = 0.f;
	int32 InMostra = -1;
	void MettiInMostra(int32 I);
	float Vendita = 99.f, Girata = 99.f, Premuto = 99.f, Orologio = 0.f, SoldiOra = 0.f;
	int64 SoldiMeta = 0, SoldiScritti = -1;
	int32 Venduto = -1, DaUscire = 0, Versate = 0, Scelto = 0, Passato = -1;
	bool bAperto = false;

	int32 Cerca(const TCHAR* Nome) const;
	void Gira(int32 I, float Gradi);
	void MettiRulli(int64 Mancano, bool bSubito);
	FVector DaChi() const;
	USceneComponent* Fai(const FMerce& M);
	void Scritta(TArray<TObjectPtr<UTextRenderComponent>>& Dove, const FString& T, FVector P, float Maiuscole, FColor C, float Allinea, float Largo);
	void Cambia(TArray<TObjectPtr<UTextRenderComponent>>& Dove, int32 I, const FString& T, float Largo);
	/** Quanto e' larga la targhetta: non segue il posto oltre questa misura (posti_vetrina.py, largo) */
	static float Targa(const FMerce& M) { return FMath::Min<float>(M.Dove.Z, 18.2f); }
	void MuoviMerce();
	void MuoviUsciti(float Dt);
};
