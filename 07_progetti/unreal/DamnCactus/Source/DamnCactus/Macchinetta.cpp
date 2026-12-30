#include "Macchinetta.h"
#include "CactusProva.h"
#include "Raccolta.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	// misure del modello (02_modelli/props/macchinetta/parti.json e crea.py), in centimetri: X a destra di chi guarda, Y verso chi guarda, Z in alto
	const float Fronte = 43.4f;						// il davanti
	const FVector Bocca(84.6f, 10.4f, 122.f);		// dentro l'imbuto, sul fianco
	const FVector Uscita(-15.f, 45.f, 30.f);		// lo sportellino del cassetto
	const FVector Tasto(41.2f, 47.f, 126.2f);		// COMPRA
	const float Bordo = 40.2f;						// fra il ripiano e il vetro: da qui si cade
	// secondi della vendita: la spirale parte, l'oggetto e' sul bordo, lo sportellino si apre, l'oggetto esce, ne arriva un altro da dietro
	const float Parte = 0.12f, Cade = 1.05f, Apre = 1.56f, Fuori = 1.70f, Arriva = 1.85f, Pronto = 2.55f;
	const float Viene = 0.75f, Mostra = 0.95f, Via = 0.35f;	// secondi: cresce venendo davanti, si fa guardare, va in tasca
	const FColor Inchiostro(62, 42, 32), Rossa(142, 52, 38), Gesso(255, 236, 200);
	float Morbido(float X) { return FMath::SmoothStep(0.f, 1.f, X); }
	/** Arriva un poco oltre e torna: da' peso alla crescita */
	float Elastico(float X) { X = FMath::Clamp(X, 0.f, 1.f) - 1.f; return 1.f + 2.2f * X * X * X + 1.2f * X * X; }
	FString Migliaia(int64 N)
	{
		FString S = FString::Printf(TEXT("%lld"), N);
		for (int32 I = S.Len() - 3; I > 0; I -= 3) S.InsertAt(I, TEXT("."));
		return S;
	}
}

int32 AMacchinetta::Cerca(const TCHAR* Nome) const { return Pezzi.IndexOfByPredicate([Nome](const FPezzoMontato& P) { return P.Mesh && P.Mesh->GetName() == Nome; }); }

// ---------------------------------------------------------------- si riempie la vetrina

/** L'oggetto con tutti i suoi pezzi, appeso a un punto solo */
USceneComponent* AMacchinetta::Fai(const FMerce& M)
{
	USceneComponent* R = NewObject<USceneComponent>(this, NAME_None, RF_Transient);
	R->SetupAttachment(RootComponent);
	R->RegisterComponent();
	TArray<UStaticMeshComponent*> Fatti;
	for (const FPezzoMontato& P : M.Pezzi)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this, NAME_None, RF_Transient);
		C->SetStaticMesh(P.Mesh);
		C->SetupAttachment(Fatti.IsValidIndex(P.Padre) ? (USceneComponent*)Fatti[P.Padre] : R);
		C->SetRelativeTransform(P.Posto);
		C->SetCollisionProfileName(TEXT("NoCollision"));
		C->RegisterComponent();
		if (P.Tinta.A > 0.f)
		{
			C->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/DamnCactus/Materiali/M_Blocco.M_Blocco")));
			if (UMaterialInstanceDynamic* D = C->CreateAndSetMaterialInstanceDynamic(0)) D->SetVectorParameterValue(TEXT("Color"), P.Tinta);
		}
		Fatti.Add(C);
	}
	return R;
}

void AMacchinetta::FaiRastrelliera()
{
	if (Merci.Num() == 0 || Merci.ContainsByPredicate([](const FMerce& M) { return Raccolta::Quale(M.Oggetto) > 0; })) return;
	const float X = -77.f, Largo = 26.f, Alti[] = { 149.f, 126.f, 103.f };
	FMerce Asse;
	auto Uno = [&Asse](const TCHAR* Forma, FVector Dove, FVector Cm, FLinearColor C)
	{
		FPezzoMontato P;
		P.Mesh = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Forma, Forma));
		P.Posto = FTransform(FQuat::Identity, Dove, Cm / 100.0);
		P.Tinta = C;
		Asse.Pezzi.Add(P);
	};
	const FLinearColor Legno(0.16f, 0.08f, 0.035f), Ferro(0.10f, 0.10f, 0.11f), Latta(0.62f, 0.55f, 0.40f);
	Uno(TEXT("Cube"), FVector(X, 30.f, 131.f), FVector(Largo + 2.f, 2.f, 72.f), Legno);
	Uno(TEXT("Cube"), FVector(-63.f, 28.f, 150.f), FVector(8.f, 1.f, 3.f), Ferro);	// le due staffe che la tengono al fianco
	Uno(TEXT("Cube"), FVector(-63.f, 28.f, 108.f), FVector(8.f, 1.f, 3.f), Ferro);
	// grandezza in vetrina e verso: si vedono di faccia
	const float Grandi[] = { 0.50f, 0.37f, 0.112f };
	const FRotator Giri[] = { FRotator::ZeroRotator, FRotator(0.f, 0.f, 90.f), FRotator(-24.f, 0.f, 0.f) };
	const FVector Centri[] = { FVector(0, 0, 2), FVector(9, 0, 0), FVector(0, 0, 68) };
	for (int32 L = 1; L < Raccolta::Arnesi; ++L)
	{
		const FArnese& A = Raccolta::Arnese(L);
		const float Z = Alti[L - 1];
		Uno(TEXT("Cube"), FVector(X, 37.6f, Z - 2.75f), FVector(Largo - 3.f, 0.8f, 5.6f), Latta);
		Uno(TEXT("Cube"), FVector(X, 34.f, Z - 2.75f), FVector(3.f, 7.f, 2.f), Ferro);
		Uno(TEXT("Cube"), FVector(X, 33.f, Z + 15.6f), FVector(1.2f, 7.f, 1.2f), Ferro);
		FMerce M;
		M.Oggetto = A.Nome;
		M.Nome = A.Etichetta;
		M.Prezzo = A.Prezzo;
		M.bLibera = true;
		M.Tacche = 10;
		M.Dove = FVector(X, Z, Largo);
		M.Pezzi = Raccolta::Blocchi(L);
		const float S = Grandi[L - 1];
		const FQuat R = L == 3 ? Giri[2].Quaternion() * FRotator(0.f, 90.f, 0.f).Quaternion() : Giri[L - 1].Quaternion();
		M.Posto = FTransform(R, FVector(X, 37.5f, Z + 8.2f) - R.RotateVector(Centri[L - 1] * S), FVector(S));
		Merci.Add(M);
	}
	Fai(Asse);
}

/** Allinea: 0.5 = al centro, 1 = finisce li'. Maiuscole = altezza delle lettere in centimetri */
void AMacchinetta::Scritta(TArray<TObjectPtr<UTextRenderComponent>>& Dove, const FString& T, FVector P, float Maiuscole, FColor C, float Allinea, float Largo)
{
	const int32 I = Dove.Num() / 2;
	for (int32 K = 0; K < 2; ++K)
	{
		UTextRenderComponent* S = NewObject<UTextRenderComponent>(this, NAME_None, RF_Transient);
		S->SetupAttachment(RootComponent);
		S->SetRelativeLocationAndRotation(P + FVector(Maiuscole * 0.045f * (K ? 1.f : -1.f), 0.01f * K, 0.f), FRotator(0.f, 90.f, 0.f));
		S->SetHorizontalAlignment(Allinea > 0.75f ? EHTA_Right : EHTA_Center);
		S->SetVerticalAlignment(EVRTA_TextCenter);
		S->SetWorldSize(Maiuscole / 0.62f);
		S->SetTextRenderColor(C);
		S->SetCastShadow(false);
		S->SetCollisionProfileName(TEXT("NoCollision"));
		S->RegisterComponent();
		Dove.Add(S);
	}
	Cambia(Dove, I, T, Largo);
}

void AMacchinetta::Cambia(TArray<TObjectPtr<UTextRenderComponent>>& Dove, int32 I, const FString& T, float Largo)
{
	for (int32 K = 2 * I; K < 2 * I + 2 && K < Dove.Num(); ++K)
	{
		Dove[K]->SetText(FText::FromString(T));
		Dove[K]->SetXScale(0.86f);
		const float L = Dove[K]->GetTextLocalSize().Y;
		if (Largo > 0.f && L > Largo) Dove[K]->SetXScale(0.86f * Largo / L);
	}
}

void AMacchinetta::BeginPlay()
{
	Super::BeginPlay();
	for (int32 I = 0; I < Cifre; ++I) Rullo[I] = Cerca(*FString::Printf(TEXT("SM_Macchinetta_Rullo%d"), I + 1));
	Manovella = Cerca(TEXT("SM_Macchinetta_Manovella"));
	Cassetto = Cerca(TEXT("SM_Macchinetta_Sportellino"));
	Imbuto = Cerca(TEXT("SM_Macchinetta_SpineImbuto"));
	Pulsante = Cerca(TEXT("SM_Macchinetta_Pulsante"));
	if (Corpi.IsValidIndex(Imbuto)) Corpi[Imbuto]->SetVisibility(false);	// vuoto finche' non si versa qualcosa

	// spirale, lucchetto e tacca nel modello ci sono una volta sola: qui si nascondono e si copiano al loro posto
	const auto Stampo = [this](const TCHAR* N) -> UStaticMesh* { const int32 I = Cerca(N); if (I < 0) return nullptr; Corpi[I]->SetVisibility(false); Corpi[I]->SetCollisionProfileName(TEXT("NoCollision")); return Pezzi[I].Mesh; };
	UStaticMesh* const Spira = Stampo(TEXT("SM_Macchinetta_Spirale")); UStaticMesh* const Chiuso = Stampo(TEXT("SM_Macchinetta_Lucchetto")); UStaticMesh* const Tacca = Stampo(TEXT("SM_Macchinetta_Tacca"));
	const auto Copia = [this](UStaticMesh* M, FVector P, float S)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this, NAME_None, RF_Transient);
		C->SetStaticMesh(M);
		C->SetupAttachment(RootComponent);
		C->SetRelativeTransform(FTransform(FQuat::Identity, P, FVector(S)));
		C->SetCollisionProfileName(TEXT("NoCollision"));
		C->RegisterComponent();
		return C;
	};
	FaiRastrelliera();
	for (const FMerce& M : Merci)
	{
		const float X = M.Dove.X, Z = M.Dove.Y, L = M.Dove.Z, K = L > 15.f ? 1.18f : 1.f;
		const bool bAppeso = X < -60.f;
		Spirali.Add(bAppeso ? nullptr : Copia(Spira, FVector(X, 35.f, Z + 5.5f * K), K));
		if (!M.bLibera) Copia(Chiuso, FVector(X + L * 0.5f - 1.1f, 39.4f, Z - 3.05f), 0.82f);
		Esposti.Add(Fai(M));
		Rialzo.Add(0.f);
		Scritta(Nomi, M.Nome, FVector(X, bAppeso ? 38.15f : 38.52f, Z - 1.9f), 1.35f, Inchiostro, 0.5f, L - 4.f);
		Scritta(Prezzi, Migliaia(M.Prezzo), FVector(X + (L > 15.f ? 2.f : 1.3f), 38.52f, Z - 3.85f), 1.4f, Rossa, 1.f, 0.f);
	}
	for (int32 I = 0; I < 11; ++I) Tacche.Add(Copia(Tacca, FVector(30.2f + 2.2f * I, 44.7f, 136.f), 1.f));
	Scritta(SchedaNome, TEXT(""), FVector(41.2f, 44.8f, 148.4f), 3.4f, Gesso, 0.5f, 23.f);
	Scritta(SchedaPrezzo, TEXT(""), FVector(45.f, 44.8f, 143.4f), 2.8f, Gesso, 1.f, 0.f);
	Scritta(Cassa, TEXT("0"), FVector(45.f, 44.6f, 157.6f), 2.8f, Inchiostro, 1.f, 0.f);

	const auto Luce = [this](FVector P, float Candele, float Raggio)
	{
		UPointLightComponent* C = NewObject<UPointLightComponent>(this, NAME_None, RF_Transient);
		C->SetupAttachment(RootComponent);
		C->SetRelativeLocation(P);
		C->SetMobility(EComponentMobility::Movable);
		C->IntensityUnits = ELightUnits::Candelas;
		C->SetIntensity(Candele);
		C->SetLightColor(FLinearColor(1.f, 0.70f, 0.36f));
		C->SetAttenuationRadius(Raggio);
		C->SetSourceRadius(2.f);
		C->SetCastShadows(false);
		C->RegisterComponent();
		return C;
	};
	Luce(FVector(-4.f, 25.f, 151.f), 0.55f, 110.f);	// la lampadina, piu' due aiuti perche' arrivi anche ai ripiani bassi
	Luce(FVector(-15.f, 36.f, 113.f), 0.16f, 60.f);
	Luce(FVector(-15.f, 36.f, 88.f), 0.12f, 50.f);
	Faretto = Luce(FVector::ZeroVector, 0.f, 26.f);

	MettiRulli(1000000, true);
	Scegli(0);
	SetActorTickEnabled(true);
	Muovi();
}

// ---------------------------------------------------------------- chi la usa

FVector AMacchinetta::Davanti(float Cm) const { return GetActorTransform().TransformPosition(FVector(0.f, Fronte + Cm, 0.f)); }

bool AMacchinetta::PuoUsare(const FVector& Da, const FVector& Verso) const
{
	const FVector L = GetActorTransform().InverseTransformPosition(Da), V = GetActorLocation() - Da;
	return L.Y > 40.f && L.Y < 330.f && FMath::Abs(L.X) < 170.f && (V.GetSafeNormal2D() | Verso.GetSafeNormal2D()) > 0.6f;
}

FTransform AMacchinetta::Veduta() const
{
	return FTransform(FRotator(0.f, -90.f, 0.f), FVector(0.f, Fronte + 152.f, 126.2f)) * FTransform(GetActorQuat(), GetActorLocation());
}

int32 AMacchinetta::Sotto(const FVector& Da, const FVector& Verso, bool& bPulsante) const
{
	bPulsante = false;
	const FVector P = GetActorTransform().InverseTransformPosition(Da), D = GetActorTransform().InverseTransformVectorNoScale(Verso);
	if (D.Y > -0.05f) return -1;
	const FVector B = P + D * ((Tasto.Y - P.Y) / D.Y), V = P + D * ((36.f - P.Y) / D.Y);
	if (FMath::Abs(B.X - Tasto.X) < 13.f && FMath::Abs(B.Z - Tasto.Z) < 5.2f) { bPulsante = true; return -1; }
	return Merci.IndexOfByPredicate([&V](const FMerce& M) { return FMath::Abs(V.X - M.Dove.X) < M.Dove.Z * 0.5f && V.Z > M.Dove.Y - 5.4f && V.Z < M.Dove.Y + 18.8f; });
}

FVector AMacchinetta::DaToccare(int32 I) const
{
	return GetActorTransform().TransformPosition(Merci.IsValidIndex(I) ? FVector(Merci[I].Dove.X, 36.f, Merci[I].Dove.Y + 7.f) : Tasto);
}

int32 AMacchinetta::Accanto(int32 I, int32 Lato, int32 Giu) const
{
	if (!Merci.IsValidIndex(I)) return 0;
	int32 Meglio = I;
	float D = BIG_NUMBER;
	if (Lato)
	{
		// sullo stesso ripiano, poi si va a capo
		for (int32 K = 0; K < Merci.Num(); ++K) if (const float X = (Merci[K].Dove.X - Merci[I].Dove.X) * Lato; X > 1.f && X < D && FMath::Abs(Merci[K].Dove.Y - Merci[I].Dove.Y) < 12.3f) { D = X; Meglio = K; }
		return Meglio != I ? Meglio : (I + Lato + Merci.Num()) % Merci.Num();
	}
	// il ripiano piu' vicino in quella direzione, poi il posto piu' vicino di lato
	for (int32 K = 0; K < Merci.Num(); ++K)
	{
		const float Z = (Merci[I].Dove.Y - Merci[K].Dove.Y) * Giu, Q = Z * 10.f + 4.f * FMath::Abs(Merci[K].Dove.X - Merci[I].Dove.X);
		if (Z > 12.3f && Q < D) { D = Q; Meglio = K; }
	}
	return Meglio;
}

void AMacchinetta::Apri(bool bSi) { bAperto = bSi; Passato = -1; }

void AMacchinetta::Scegli(int32 I)
{
	if (!Merci.IsValidIndex(I)) return;
	Scelto = I;
	Cambia(SchedaNome, 0, Merci[I].Nome, 23.f);
	Cambia(SchedaPrezzo, 0, Migliaia(Merci[I].Prezzo), 0.f);
	for (int32 K = 0; K < Tacche.Num(); ++K) Tacche[K]->SetVisibility(K < Merci[I].Tacche);
}

void AMacchinetta::Etichetta(int32 I, const FString& Nome, int32 Prezzo)
{
	if (!Merci.IsValidIndex(I) || (Merci[I].Nome == Nome && Merci[I].Prezzo == Prezzo)) return;
	Merci[I].Nome = Nome;
	Merci[I].Prezzo = Prezzo;
	Cambia(Nomi, I, Nome, Merci[I].Dove.Z - 4.f);
	Cambia(Prezzi, I, Migliaia(Prezzo), 0.f);
	if (I == Scelto) Scegli(I);
}

/** Il posto della tasca, in basso a destra rispetto agli occhi */
FVector AMacchinetta::DaChi() const
{
	const APlayerCameraManager* C = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!C) return Davanti(100.f);
	return C->GetCameraLocation() + C->GetCameraRotation().RotateVector(FVector(45.f, 16.f, -34.f));
}

void AMacchinetta::MettiRulli(int64 Mancano, bool bSubito)
{
	int64 N = FMath::Clamp<int64>(Mancano, 0, 9999999);
	for (int32 I = Cifre - 1; I >= 0; --I, N /= 10)
	{
		const float Gradi = 36.f * (N % 10), Ora = RulloMeta[I];
		if (bSubito) { RulloOra[I] = RulloMeta[I] = Gradi; continue; }
		// gira solo chi cambia, sempre in avanti; l'ultimo fa un giro in piu'
		RulloMeta[I] = Ora + FMath::Fmod(Gradi - FMath::Fmod(Ora, 360.f) + 360.f, 360.f) + (I == Cifre - 1 ? 360.f : 0.f);
	}
}

void AMacchinetta::Versa(int32 Quante, int64 Mancano)
{
	static const TCHAR* Modelli[] = { TEXT("/Game/DamnCactus/Cactus/SM_Spina_A.SM_Spina_A"), TEXT("/Game/DamnCactus/Cactus/SM_Spina_B.SM_Spina_B"), TEXT("/Game/DamnCactus/Cactus/SM_Spina_C.SM_Spina_C") };
	const FVector Da = DaChi();
	for (int32 I = 0; I < FMath::Min(Quante, 22); ++I)
	{
		FInViaggio V;
		V.Mesh = ACactusProva::Pezzo(this, RootComponent, Modelli[I % 3], FTransform::Identity, false);
		V.Mesh->SetUsingAbsoluteLocation(true); V.Mesh->SetUsingAbsoluteRotation(true); V.Mesh->SetUsingAbsoluteScale(true);
		V.Mesh->SetWorldScale3D(ACactusProva::Scala(FMath::FRandRange(6.f, 10.f)));
		V.Mesh->SetVisibility(false);
		V.Da = Da + FMath::VRand() * 5.f;
		V.A = GetActorTransform().TransformPosition(Bocca + FVector(FMath::FRandRange(-7.f, 7.f), FMath::FRandRange(-7.f, 7.f), 0.f));
		V.Giro = FRotator(FMath::FRandRange(-400.f, 400.f), FMath::FRandRange(-300.f, 300.f), 0.f);
		V.Alto = FMath::FRandRange(18.f, 36.f);
		V.Eta = -0.035f * I;
		InViaggio.Add(V);
	}
	Versate += Quante;
	Girata = 0.f;
	MettiRulli(Mancano, false);
}

void AMacchinetta::Vendi(int32 Cosa, int32 Quante)
{
	if (!Merci.IsValidIndex(Cosa) || Occupata()) return;
	Venduto = Cosa;
	DaUscire = Quante;
	Vendita = 0.f;
	GrandezzaUscita = 0.f;
}

// ---------------------------------------------------------------- si muove

void AMacchinetta::Gira(int32 I, float Gradi)
{
	if (!Corpi.IsValidIndex(I) || !Corpi[I]) return;
	const FPezzoMontato& P = Pezzi[I];
	Corpi[I]->SetRelativeRotation(P.Posto.GetRotation() * FQuat(P.Asse.GetSafeNormal(), FMath::DegreesToRadians(FMath::Fmod(Gradi, 360.f))));
}

/** Al posto dei movimenti continui della vetrina: qui i pezzi si muovono solo quando serve */
void AMacchinetta::Muovi()
{
	if (!HasActorBegunPlay() && Esposti.Num() == 0) return;
	for (int32 I = 0; I < Cifre; ++I) Gira(Rullo[I], RulloOra[I]);
	Gira(Manovella, 360.f * Morbido(Girata / 0.9f));
	Gira(Cassetto, Appeso(Venduto) ? 0.f : 55.f * (Morbido((Vendita - Apre) / 0.14f) - Morbido((Vendita - 2.05f) / 0.35f)));
	if (Corpi.IsValidIndex(Pulsante)) Corpi[Pulsante]->SetRelativeLocation(Pezzi[Pulsante].Posto.GetLocation() - FVector(0.f, 0.9f * (Morbido(Premuto / 0.07f) - Morbido((Premuto - 0.13f) / 0.16f)), 0.f));
	MuoviMerce();
}

void AMacchinetta::MuoviMerce()
{
	for (int32 I = 0; I < Esposti.Num(); ++I)
	{
		const FMerce& M = Merci[I];
		FTransform T = M.Posto;
		float Giri = 0.f;
		bool bVisto = true;
		if (I == Venduto && Vendita < Pronto)
		{
			const float Passo = Bordo - T.GetLocation().Y;
			if (Appeso(I) && Vendita < Fuori) T.AddToTranslation(FVector(0.f, 7.f, 3.f) * Morbido((Vendita - Apre) / (Fuori - Apre)));	// si stacca dal gancio
			else if (Vendita < Fuori)
			{
				const float K = Morbido((Vendita - Parte) / (Cade - Parte)), G = FMath::Max(0.f, Vendita - Cade), Giu = 490.f * G * G;
				Giri = K;
				T.AddToTranslation(FVector(0.f, Passo * K, -Giu));
				T.SetRotation(FQuat(FVector::XAxisVector, FMath::DegreesToRadians(-110.f * G)) * T.GetRotation());
				bVisto = T.GetLocation().Z > 40.f;
			}
			else
			{
				// ne arriva un altro da dietro, con un altro giro di spirale
				const float K = Morbido((Vendita - Arriva) / (Pronto - 0.05f - Arriva));
				Giri = 1.f + K;
				T.AddToTranslation(FVector(0.f, -9.f * (1.f - K), 0.f));
				T.SetScale3D(T.GetScale3D() * FMath::Max(0.01f, Morbido(K * 3.f)));
				bVisto = K > 0.f;
			}
		}
		// quello scelto si fa avanti di un dito e dondola piano
		const float R = Rialzo[I];
		if (R > 0.001f)
		{
			const FQuat Dondola(FVector::ZAxisVector, FMath::DegreesToRadians(9.f * R * FMath::Sin(Orologio * 2.2f)));
			const FVector Perno(M.Dove.X, T.GetLocation().Y, 0.f);
			T.SetRotation(Dondola * T.GetRotation());
			T.SetLocation(Perno + Dondola.RotateVector(T.GetLocation() - Perno) + FVector(0.f, 0.f, 0.9f * R));
		}
		Esposti[I]->SetRelativeTransform(T);
		Esposti[I]->SetVisibility(bVisto, true);
		if (Spirali[I]) Spirali[I]->SetRelativeRotation(FQuat(FVector::YAxisVector, -UE_TWO_PI * Giri));
	}
}

void AMacchinetta::Tick(float Dt)
{
	Dt = FMath::Min(Dt, 0.1f);
	const float Prima = Vendita;
	Vendita += Dt; Girata += Dt; Premuto += Dt; Orologio += Dt;
	for (int32 I = 0; I < Cifre; ++I) RulloOra[I] = FMath::FInterpTo(RulloOra[I], RulloMeta[I], Dt, 3.2f);
	for (int32 I = 0; I < Rialzo.Num(); ++I) Rialzo[I] = FMath::FInterpTo(Rialzo[I], bAperto && !(I == Venduto && Occupata()) ? (I == Scelto ? 1.f : I == Passato ? 0.4f : 0.f) : 0.f, Dt, 9.f);
	if (Faretto && Merci.IsValidIndex(Scelto))
	{
		const FVector D(Merci[Scelto].Dove.X, 40.f, Merci[Scelto].Dove.Y + 15.f);
		Faretto->SetRelativeLocation(FMath::VInterpTo(Faretto->GetRelativeLocation(), D, Dt, 14.f));
		Faretto->SetIntensity(FMath::FInterpTo(Faretto->Intensity, bAperto ? 0.15f + 0.02f * FMath::Sin(Orologio * 4.f) : 0.f, Dt, 9.f));
	}
	// i soldi salgono mentre le spine cadono nell'imbuto
	if (SoldiOra > SoldiMeta) SoldiOra = SoldiMeta;
	else if (InViaggio.Num() == 0 || InViaggio[0].Eta > 0.4f) SoldiOra = FMath::Min<float>(SoldiMeta, FMath::FInterpTo(SoldiOra, SoldiMeta, Dt, 6.f) + 4.f * Dt);
	if (const int64 S = FMath::RoundToInt64(SoldiOra); S != SoldiScritti) { SoldiScritti = S; Cambia(Cassa, 0, Migliaia(S), 0.f); }
	Super::Tick(Dt);	// chiama Muovi()

	if (Prima < Fuori && Vendita >= Fuori && Merci.IsValidIndex(Venduto))
	{
		const FMerce& M = Merci[Venduto];
		for (int32 I = 0; I < DaUscire; ++I)
		{
			FUscito U;
			U.Corpo = Fai(M);
			// il centro dell'oggetto sta sul punto a cui e' appeso: cosi' cresce e gira su se stesso
			FBox B(ForceInit);
			const FTransform R = U.Corpo->GetComponentTransform();
			TArray<USceneComponent*> F; U.Corpo->GetChildrenComponents(true, F);
			for (USceneComponent* C : F) if (const UStaticMeshComponent* S = Cast<UStaticMeshComponent>(C)) if (S->GetStaticMesh()) B += S->GetStaticMesh()->GetBoundingBox().TransformBy(S->GetComponentTransform().GetRelativeTransform(R));
			for (USceneComponent* C : F) if (C->GetAttachParent() == U.Corpo) C->AddRelativeLocation(-B.GetCenter());
			U.Corpo->SetUsingAbsoluteLocation(true); U.Corpo->SetUsingAbsoluteRotation(true); U.Corpo->SetUsingAbsoluteScale(true);
			U.Scala = M.Posto.GetScale3D().X;
			U.Ventaglio = I - (DaUscire - 1) * 0.5f;
			U.Lontano = FMath::Max(62.f, 2.1f * B.GetSize().GetMax());
			U.Eta = -0.04f * I;
			U.Da = Appeso(Venduto) ? FVector(M.Dove.X, 44.f, M.Dove.Y + 9.f) : Uscita;
			Usciti.Add(U);
		}
	}
	MuoviUsciti(Dt);

	for (FInViaggio& V : InViaggio)
	{
		V.Eta += Dt;
		if (V.Eta < 0.f || !V.Mesh) continue;
		const float K = FMath::Min(1.f, V.Eta / V.Dura);
		V.Mesh->SetWorldLocationAndRotation(FMath::Lerp(V.Da, V.A, K) + FVector(0, 0, 4.f * V.Alto * K * (1.f - K)), V.Giro * V.Eta);
		V.Mesh->SetVisibility(true);
		if (K < 1.f) continue;
		if (Corpi.IsValidIndex(Imbuto))
		{
			// l'imbuto si riempie mano a mano
			Corpi[Imbuto]->SetVisibility(true);
			Corpi[Imbuto]->SetRelativeScale3D(FVector(1.f, 1.f, FMath::Lerp(0.45f, 1.f, FMath::Min(1.f, Versate / 80.f))));
		}
		V.Mesh->DestroyComponent();
		V.Mesh = nullptr;
	}
	InViaggio.RemoveAll([](const FInViaggio& V) { return !V.Mesh; });
}

/** Piccolo dal cassetto, grande davanti agli occhi, poi in tasca */
void AMacchinetta::MuoviUsciti(float Dt)
{
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Cam) return;
	const FVector Occhio = Cam->GetCameraLocation();
	const FQuat Guarda = Cam->GetCameraRotation().Quaternion();
	for (FUscito& U : Usciti)
	{
		U.Eta += Dt;
		const float E = FMath::Max(0.f, U.Eta), K = Morbido(E / Viene), Q = Morbido((E - Viene - Mostra) / Via);
		const FVector Da = GetActorTransform().TransformPosition(U.Da), Mezzo = GetActorTransform().TransformPosition(U.Da + FVector(0.f, 45.f, 4.f));
		const FVector Mostrato = Occhio + Guarda.RotateVector(FVector(U.Lontano, 3.2f * U.Ventaglio, -1.f - 0.35f * U.Ventaglio * U.Ventaglio));
		const FVector P = FMath::Lerp(FMath::Lerp(Da, Mezzo, K), FMath::Lerp(Mezzo, Mostrato, K), K);
		// cresce mentre esce, un filo oltre il vero, e si assesta
		const float S = FMath::Lerp(U.Scala, 1.f, Elastico((E - 0.12f) / (Viene + 0.12f)));
		// davanti agli occhi gira piano su se stesso; il mazzo si apre a ventaglio
		const FQuat Dritto = Guarda * FRotator(0.f, 0.f, 12.f + 9.f * U.Ventaglio * K).Quaternion() * FRotator(0.f, 180.f - 200.f * (1.f - K) + 34.f * (E - Viene), 0.f).Quaternion();
		U.Corpo->SetWorldTransform(FTransform(Dritto, FMath::Lerp(P, DaChi(), Q), FVector(S)));
		GrandezzaUscita = S;
		if (Q >= 1.f)
		{
			TArray<USceneComponent*> F; U.Corpo->GetChildrenComponents(true, F);
			for (USceneComponent* C : F) C->DestroyComponent();
			U.Corpo->DestroyComponent();
			U.Corpo = nullptr;
		}
	}
	Usciti.RemoveAll([](const FUscito& U) { return !U.Corpo; });
}
