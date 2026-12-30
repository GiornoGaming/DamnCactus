// Le spine cadono a terra e non contano finche' non le si raccoglie: si guardano, si tiene premuto, si prendono a manciate. In tasca ce ne sta un tanto.
#include "Raccolta.h"
#include "Animale.h"
#include "Detenuto.h"
#include "Macchinetta.h"
#include "ParametriSpina.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"

namespace
{
	const float Occhi = 38.f;		// come in Detenuto.cpp
	const float Tocca = 0.44f;		// a che punto della manciata si prendono le spine
	const float Mezzo = 14.f;		// gradi: quanto si puo' guardare storto
	const float Volo = 0.16f;		// secondi: dalla sabbia alla mano
	float Morbido(float X) { return FMath::SmoothStep(0.f, 1.f, X); }
	FString Migliaia(int64 N)
	{
		FString S = FString::Printf(TEXT("%lld"), N);
		for (int32 I = S.Len() - 3; I > 0; I -= 3) S.InsertAt(I, TEXT("."));
		return S;
	}
}

const FArnese& Raccolta::Arnese(int32 L)
{
	// prezzi: circa un terzo dell'attrezzo per spinare della stessa zona, come quelli da taglio; ricambio: circa venti secondi di lavoro
	static const FArnese A[Arnesi] = {
		{ TEXT("mani"),      TEXT("MANI"),        4,  20.f, 250.f, 1.00f, 58.f,    0,   0,   0.f },
		{ TEXT("sacchetto"), TEXT("SACCHETTO"),  12,  34.f, 250.f, 1.00f, 54.f,   50,  10, 200.f },
		{ TEXT("setaccio"),  TEXT("SETACCIO"),   50,  55.f, 260.f, 1.15f, 50.f,  600,  60, 200.f },
		{ TEXT("rastrello"), TEXT("RASTRELLO"), 250, 110.f, 280.f, 1.35f, 10.f, 3000, 250, 200.f } };
	return A[FMath::Clamp(L, 0, Arnesi - 1)];
}

const FContenitore& Raccolta::Contenitore(int32 I)
{
	// circa cinque minuti di lavoro nella zona in cui si compra
	static const FContenitore C[Contenitori] = {
		{ TEXT("tasche"),       TEXT("Tasche"),          60,  0.f },
		{ TEXT("gilet"),        TEXT("Gilet"),          250,  1.f },
		{ TEXT("marsupio"),     TEXT("Marsupio"),      1200,  4.f },
		{ TEXT("zaino"),        TEXT("Zaino"),         6000, 12.f },
		{ TEXT("zaino_grande"), TEXT("Zaino grande"), 50000, 25.f } };
	return C[FMath::Clamp(I, 0, Contenitori - 1)];
}

int32 Raccolta::Quale(const FString& Nome) { for (int32 L = 1; L < Arnesi; ++L) if (Nome == Arnese(L).Nome) return L; return 0; }

FBox2D Raccolta::Riga(int32 I, double Largo) { const FVector2D O(Largo - 690.0, 262.0 + 112.0 * I); return FBox2D(O, O + FVector2D(630.0, 102.0)); }

TArray<FPezzoMontato> Raccolta::Blocchi(int32 L)
{
	TArray<FPezzoMontato> V;
	auto Uno = [&V](const TCHAR* Forma, FVector Dove, FVector Cm, FLinearColor C, FRotator R = FRotator::ZeroRotator)
	{
		FPezzoMontato P;
		P.Mesh = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Forma, Forma));
		P.Posto = FTransform(R, Dove, Cm / 100.0);
		P.Tinta = C;
		V.Add(P);
	};
	const FLinearColor Juta(0.42f, 0.27f, 0.12f), Corda(0.13f, 0.07f, 0.03f), Legno(0.33f, 0.16f, 0.06f), Rete(0.34f, 0.34f, 0.32f), Buio(0.05f, 0.045f, 0.04f), Ferro(0.20f, 0.21f, 0.22f);
	if (L == 1)
	{
		// il centro nell'origine, la bocca in alto
		Uno(TEXT("Sphere"), FVector(0, 0, -3), FVector(23, 19, 24), Juta);
		Uno(TEXT("Cylinder"), FVector(0, 0, 9), FVector(11, 10, 8), Juta);
		Uno(TEXT("Cylinder"), FVector(0, 0, 9.5), FVector(12.4, 11.4, 1.8), Corda);
		Uno(TEXT("Cone"), FVector(0, 0, 14.5), FVector(17, 15, 8), Juta, FRotator(0, 0, 180));
	}
	else if (L == 2)
	{
		Uno(TEXT("Cylinder"), FVector::ZeroVector, FVector(38, 38, 7), Legno);
		Uno(TEXT("Cylinder"), FVector(0, 0, 0.3), FVector(34, 34, 7.2), Buio);
		for (int32 I = -3; I <= 3; ++I)
		{
			const double Q = 4.6 * I, Lunga = 2.0 * FMath::Sqrt(16.6 * 16.6 - Q * Q);
			Uno(TEXT("Cube"), FVector(Q, 0, 4.1), FVector(0.7, Lunga, 0.5), Rete);
			Uno(TEXT("Cube"), FVector(0, Q, 4.2), FVector(Lunga, 0.7, 0.5), Rete);
		}
		Uno(TEXT("Cube"), FVector(26, 0, 0), FVector(16, 3.4, 2.6), Legno);
	}
	else if (L == 3)
	{
		// l'origine sta fra i denti, il manico sale
		Uno(TEXT("Cylinder"), FVector(0, 0, 72), FVector(3, 3, 130), Legno);
		Uno(TEXT("Cube"), FVector(0, 0, 7), FVector(3, 44, 3), Ferro);
		for (int32 I = -4; I <= 4; ++I) Uno(TEXT("Cube"), FVector(-1.5, 5.0 * I, 2), FVector(1.2, 1.2, 9), Ferro, FRotator(-14, 0, 0));
	}
	return V;
}

// ---------------------------------------------------------------- quanto ci sta

int32 ADetenuto::Capienza() const { return Contenitore == 0 ? FMath::Max(1, FMath::RoundToInt(GetDefault<UParametriSpina>()->CapienzaTasche)) : Raccolta::Contenitore(Contenitore).Tiene; }

int64 ADetenuto::ATerra(bool bValore) const
{
	int64 N = 0;
	for (const FSpinaInVolo& V : InVolo) if (V.Mesh && !V.bPresa) N += bValore ? V.Valore : V.Conta;
	if (FraLeDita) N += bValore ? ValoreDita[0] : 1;
	if (FraLeDita2) N += bValore ? ValoreDita[1] : 1;
	return N;
}

/** Il migliore che c'e' in tasca; 0 = mani nude */
int32 ADetenuto::LivelloRaccolta() const { for (int32 L = Raccolta::Arnesi - 1; L > 0; --L) if (Scorta[L] > 0) return L; return 0; }

/** Nella barra gli attrezzi per raccogliere hanno un posto solo: ci sta il migliore */
void ADetenuto::PostoRaccolta()
{
	int32 L = LivelloRaccolta();
	for (int32 I = Raccolta::Arnesi - 1; I > 0 && L == 0; --I) if (bArneseComprato[I]) L = I;
	if (L == 0) return;
	if (FString* P = Barra.FindByPredicate([](const FString& N) { return Raccolta::Quale(N) > 0; })) *P = Raccolta::Arnese(L).Nome;
	else NellaBarra(Raccolta::Arnese(L).Nome);
}

// ---------------------------------------------------------------- si guarda, si tiene premuto

void ADetenuto::FaiArnesi()
{
	UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/DamnCactus/Materiali/M_Blocco.M_Blocco"));
	ArneseVisto.Reset();
	ArneseVisto.Add(nullptr);
	for (int32 L = 1; L < Raccolta::Arnesi; ++L)
	{
		USceneComponent* R = NewObject<USceneComponent>(this, NAME_None, RF_Transient);
		R->SetupAttachment(Camera);
		R->SetUsingAbsoluteLocation(true); R->SetUsingAbsoluteRotation(true); R->SetUsingAbsoluteScale(true);
		R->RegisterComponent();
		for (const FPezzoMontato& P : Raccolta::Blocchi(L))
		{
			UStaticMeshComponent* C = ACactusProva::Pezzo(this, R, *P.Mesh->GetPathName(), P.Posto, false);
			C->SetMaterial(0, M);
			if (UMaterialInstanceDynamic* D = C->CreateAndSetMaterialInstanceDynamic(0)) D->SetVectorParameterValue(TEXT("Color"), P.Tinta);
		}
		R->SetVisibility(false, true);
		ArneseVisto.Add(R);
	}
}

/** Che cosa si prenderebbe adesso: la spina piu' vicina a dove si guarda, e quelle che le stanno attorno */
void ADetenuto::MiraTerra()
{
	Mirate.Reset();
	bLontane = false;
	const FArnese& A = Raccolta::Arnese(LivelloRaccolta());
	// si mira da in piedi: chinarsi non deve spostare la scelta
	const FVector Da = GetActorLocation() + FVector(0, 0, Occhi), Verso = GetControlRotation().Vector();
	const float Limite = FMath::Cos(FMath::DegreesToRadians(Mezzo));
	struct FPosta { float Quanto; FVector Dove; };
	TArray<FPosta> Poste;
	for (const FSpinaInVolo& V : InVolo)
	{
		if (!V.Mesh || !V.bFerma || V.bPresa || V.Conta <= 0) continue;
		const FVector P = V.Mesh->GetComponentLocation();
		const float C = (P - Da).GetSafeNormal() | Verso;
		if (const double D2 = FVector::DistSquared2D(P, Da); D2 > FMath::Square(A.Arriva)) { bLontane |= C > 0.993f && D2 < FMath::Square(450.f); continue; }
		if (C > Limite) Poste.Add({ C, P });
	}
	Poste.Sort([](const FPosta& X, const FPosta& Y) { return X.Quanto > Y.Quanto; });
	FCollisionQueryParams Q(NAME_None, false, this);
	for (int32 I = 0; I < FMath::Min(Poste.Num(), 6); ++I)
	{
		// dietro un cactus non ci si arriva
		if (GetWorld()->LineTraceTestByChannel(Da, Poste[I].Dove + FVector(0, 0, 4), ECC_Visibility, Q)) continue;
		Bersaglio0 = Poste[I].Dove;
		TArray<TPair<float, UStaticMeshComponent*>> Attorno;
		for (const FSpinaInVolo& V : InVolo)
			if (V.Mesh && V.bFerma && !V.bPresa && V.Conta > 0)
				if (const float D = FVector::Dist2D(V.Mesh->GetComponentLocation(), Bersaglio0); D <= A.Raggio) Attorno.Add({ D, V.Mesh });
		Attorno.Sort([](const TPair<float, UStaticMeshComponent*>& X, const TPair<float, UStaticMeshComponent*>& Y) { return X.Key < Y.Key; });
		const int32 Presa = LivelloRaccolta() ? A.Presa : FMath::Max(1, FMath::RoundToInt(GetDefault<UParametriSpina>()->ManciataMani));
		for (int32 K = 0; K < FMath::Min(Attorno.Num(), Presa); ++K) Mirate.Add(Attorno[K].Value);
		return;
	}
}

/** Quelle che si stanno per prendere si accendono */
void ADetenuto::AccendiMirate()
{
	auto Luce = [](UStaticMeshComponent* M, float Q)
	{
		UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(M->GetMaterial(0));
		if (!D && Q > 0.f) D = M->CreateAndSetMaterialInstanceDynamic(0);
		if (!D) return;
		D->SetVectorParameterValue(TEXT("Color"), FLinearColor(1.f, 0.42f, 0.05f));
		D->SetScalarParameterValue(TEXT("Luce"), Q);
	};
	for (const TWeakObjectPtr<UStaticMeshComponent>& M : Accese) if (M.IsValid() && !Mirate.Contains(M)) Luce(M.Get(), 0.f);
	for (const TWeakObjectPtr<UStaticMeshComponent>& M : Mirate) if (M.IsValid() && !Accese.Contains(M)) Luce(M.Get(), 2.f);
	Accese = Mirate;
}

void ADetenuto::FineRaccolta()
{
	bRaccoglie = false;
	FaseRaccolta = 0.f;
	bAfferrato = false;
	Mirate.Reset();
	AccendiMirate();
	GetCharacterMovement()->MaxWalkSpeed = 320.f;
}

void ADetenuto::DicePieno()
{
	Dice(FString::Printf(TEXT("%s: ci stanno %s spine. Versale alla macchinetta"), Contenitore == 0 ? TEXT("Tasche piene") : Contenitore < 3 ? *FString::Printf(TEXT("%s pieno"), Raccolta::Contenitore(Contenitore).Detto) : TEXT("Zaino pieno"), *Migliaia(Capienza())));
	Suona(TEXT("pieno"), 0.8f);
	PienoEta = 0.f;
}

/** Mentre si cammina. Vero = il clic serve qui, e non a scegliere un cactus */
bool ADetenuto::Raccogli(float Dt)
{
	PienoEta += Dt;
	const int32 L = LivelloRaccolta();
	if (FaseRaccolta <= 0.f) MiraTerra();
	AccendiMirate();
	if (!bRaccoglie)
	{
		if (Mirate.Num() == 0) return bLontane;	// si guardano spine lontane: il clic non deve portare sul cactus
		if (!AppenaPremuto(EKeys::LeftMouseButton)) return true;
		if (Spazio() <= 0) { DicePieno(); return true; }
		bRaccoglie = true;
		FaseRaccolta = 0.f;
		bAfferrato = false;
		Getta();
		GetCharacterMovement()->MaxWalkSpeed = 170.f;	// chinati si va piano
		return true;
	}
	const bool bPremi = Premuto(EKeys::LeftMouseButton);
	if (FaseRaccolta <= 0.f)
	{
		if (!bPremi) { FineRaccolta(); return true; }
		// si aspetta di essere chinati e con la mano libera
		if (Chino < 0.7f || Mirate.Num() == 0 || (L == 0 && (bPinz || InTasca > 0.05f || HaMoneta() || Scesa > 0.05f))) return true;
	}
	FaseRaccolta += Dt / FMath::Max(0.15f, GetDefault<UParametriSpina>()->TempoRaccolta * Raccolta::Arnese(L).Dura);
	if (!bAfferrato && FaseRaccolta >= Tocca) Afferra();
	if (FaseRaccolta < 1.f) return true;
	FaseRaccolta = 0.f;
	bAfferrato = false;
	if (Spazio() <= 0) { DicePieno(); FineRaccolta(); }
	else if (!bPremi) FineRaccolta();
	return true;
}

/** Le spine lasciano la sabbia: solo adesso contano */
void ADetenuto::Afferra()
{
	bAfferrato = true;
	const int32 L = LivelloRaccolta(), Posto0 = Spazio();
	int32 N = 0;
	for (FSpinaInVolo& V : InVolo)
	{
		if (!V.Mesh || V.bPresa || N >= Posto0 || !Mirate.Contains(V.Mesh.Get())) continue;
		V.bPresa = true;
		V.Eta = 0.f;
		V.Da = V.Mesh->GetComponentLocation();
		InTascaSpine(V.Valore);
		++N;
	}
	Mirate.Reset();
	if (N == 0) return;
	++Manciate;
	Raccolte += N;
	Suona(TEXT("raccogli"), 0.8f, FMath::FRandRange(0.94f, 1.08f));
	FVector2D S;
	if (const APlayerController* PC = Cast<APlayerController>(GetController()); PC && PC->ProjectWorldLocationToScreen(Bersaglio0, S, true)) Scritte.Add({ FString::Printf(TEXT("+%d"), N), S, FLinearColor(0.45f, 1.f, 0.45f), 0.f, 26.f });
	if (L == 0) return;
	// ogni manciata consuma; a zero si rompe e si prende un ricambio
	if ((UsiArnese[L] -= 1.f) > 0.f) return;
	--Scorta[L];
	UsiArnese[L] = Raccolta::Arnese(L).Usi;
	Suona(TEXT("rotta"), 1.1f);
	const FString Nome = FString(Raccolta::Arnese(L).Etichetta).ToLower();
	const int32 Dopo = LivelloRaccolta();
	Dice(Scorta[L] > 0 ? FString::Printf(TEXT("Si è rotto il %s! %s"), *Nome, Scorta[L] > 1 ? *FString::Printf(TEXT("Te ne restano %d"), Scorta[L]) : TEXT("Questo è l'ultimo"))
		: FString::Printf(TEXT("Si è rotto il %s! Ora raccogli con %s. Il ricambio costa %d spine"), *Nome, Dopo ? *FString::Printf(TEXT("il %s"), *FString(Raccolta::Arnese(Dopo).Etichetta).ToLower()) : TEXT("le mani"), Raccolta::Arnese(L).Ricambio));
	PostoRaccolta();
}

/** Dove finiscono le spine appena prese */
FVector ADetenuto::DoveFinisce() const
{
	const int32 L = ArneseOra;
	return L > 0 && ArneseVisto.IsValidIndex(L) && ArneseSu > 0.2f ? ArneseVisto[L]->GetComponentTransform().TransformPosition(L == 1 ? FVector(0, 0, 12) : L == 3 ? FVector(0, 0, 4) : FVector(0, 0, 3)) : Mano->GetComponentLocation();
}

/** Vero = la spina presa e' arrivata, si toglie */
bool ADetenuto::VolaInMano(FSpinaInVolo& V, float Dt)
{
	V.Eta += Dt;
	const float K = FMath::Min(1.f, V.Eta / Volo);
	V.Mesh->SetWorldLocation(FMath::Lerp(V.Da, DoveFinisce(), Morbido(K)) + FVector(0, 0, 14.f * K * (1.f - K)));
	if (ArneseOra > 0) V.Mesh->SetWorldScale3D(V.Mesh->GetComponentScale() * FMath::Pow(0.02f, Dt / Volo));
	// a mani nude restano fra le dita finche' la mano non e' fuori dallo schermo
	return ArneseOra > 0 ? K >= 1.f : V.Eta > 0.34f;
}

/** La mano: scende sulla sabbia, chiude le dita, torna in tasca */
void ADetenuto::ManoRaccolta(const FTransform& Occhio, FVector& Dove, FQuat& Giro, float& Veloce) const
{
	const FVector Sopra(56.f, 15.f, -15.f), Tasca0(40.f, 17.f, -40.f);
	const float Giu = Morbido((FaseRaccolta - 0.04f) / (Tocca - 0.08f)), Via = Morbido((FaseRaccolta - Tocca - 0.06f) / 0.34f), Torna = Morbido((FaseRaccolta - 0.88f) / 0.12f);
	const FVector Sotto = Occhio.InverseTransformPosition(Bersaglio0 + FVector(0, 0, 3.0));
	Dove = FMath::Lerp(FMath::Lerp(FMath::Lerp(Sopra, Sotto, Giu), Tasca0, Via), Sopra, Torna);
	Giro = FQuat::Slerp(FRotator(-10.f, -6.f, 8.f).Quaternion(), FRotator(-22.f, -4.f, 0.f).Quaternion(), Giu);
	Veloce = 45.f;
}

/** Con un attrezzo la mano si leva e si vede solo lui: striscia sulla sabbia verso chi raccoglie, poi torna */
void ADetenuto::MuoviArnese(float Dt)
{
	const int32 L = LivelloRaccolta();
	if (bRaccoglie && ArneseSu <= 0.f) ArneseOra = L;
	const bool bSu = bRaccoglie && L > 0 && L == ArneseOra;
	ArneseSu = FMath::FInterpConstantTo(ArneseSu, bSu ? 1.f : 0.f, Dt, 4.5f);
	if (!bRaccoglie && ArneseSu <= 0.f && !InVolo.ContainsByPredicate([](const FSpinaInVolo& V) { return V.bPresa; })) ArneseOra = 0;
	for (int32 I = 1; I < ArneseVisto.Num(); ++I) if (const bool bVisto = I == ArneseOra && ArneseSu > 0.f; ArneseVisto[I]->IsVisible() != bVisto) ArneseVisto[I]->SetVisibility(bVisto, true);
	if (ArneseOra <= 0 || ArneseSu <= 0.f) return;
	const FVector Io = GetActorLocation(), Occhio = Camera->GetComponentLocation();
	if (Mirate.Num() > 0 || FaseRaccolta > 0.f) ArneseDove = FMath::VInterpTo(ArneseDove.IsZero() ? Bersaglio0 : ArneseDove, Bersaglio0, Dt, 16.f);
	else ArneseDove = FMath::VInterpTo(ArneseDove, PuntoGuardato(), Dt, 8.f);
	FVector Avanti = (ArneseDove - Io).GetSafeNormal2D();
	if (Avanti.IsNearlyZero()) Avanti = FRotator(0, GetControlRotation().Yaw, 0).Vector();
	const FVector Lato = FVector::CrossProduct(FVector::UpVector, Avanti);
	const float F = FaseRaccolta, Striscia = Morbido(F / 0.55f), Ritorno = Morbido((F - 0.6f) / 0.4f), Alto = FMath::Sin(PI * FMath::Clamp((F - 0.55f) / 0.45f, 0.f, 1.f));
	const float Ampio = ArneseOra == 1 ? 13.f : ArneseOra == 2 ? 20.f : 52.f;
	FVector P = ArneseDove + Avanti * Ampio * (1.f - 2.f * Striscia + 2.f * Ritorno) + FVector(0, 0, Alto * (ArneseOra == 3 ? 14.f : 9.f));
	FQuat R;
	if (ArneseOra == 1)
	{
		// coricato, con la bocca verso le spine
		P += FVector(0, 0, 10.f) - Avanti * 13.f;
		R = FRotationMatrix::MakeFromZX((Avanti + FVector(0, 0, 0.35 + 1.1 * Alto)).GetSafeNormal(), Lato).ToQuat();
	}
	else if (ArneseOra == 2)
	{
		// raschia inclinato, poi si scuote da una parte all'altra e la sabbia passa
		P += FVector(0, 0, 6.f) + Lato * 3.5f * FMath::Sin(Tempo * 34.f) * Alto;
		R = FRotationMatrix::MakeFromXZ((-Avanti + FVector(0, 0, 0.30 * (1.0 - Alto))).GetSafeNormal(), FVector::UpVector).ToQuat();
	}
	else
	{
		P += FVector(0, 0, 3.f);
		R = FRotationMatrix::MakeFromZY((Occhio - FVector(0, 0, 34.f) + Lato * 26.f - P).GetSafeNormal(), Lato).ToQuat();
	}
	const FVector Nascosto = Occhio + Camera->GetComponentRotation().RotateVector(FVector(50.f, 26.f, -75.f));
	ArneseVisto[ArneseOra]->SetWorldLocationAndRotation(FMath::Lerp(Nascosto, P, Morbido(ArneseSu)), R);
}

/** Il punto di sabbia che si sta guardando, da in piedi, fin dove si arriva */
FVector ADetenuto::PuntoGuardato() const
{
	const FVector Da = GetActorLocation() + FVector(0, 0, Occhi), Verso = GetControlRotation().Vector(), Piano = FRotator(0, GetControlRotation().Yaw, 0).Vector();
	const double Suolo = GetActorLocation().Z - 88.0, Lontano = Verso.Z < -0.05 ? FMath::Clamp((Suolo - Da.Z) / Verso.Z * Verso.Size2D(), 32.0, 230.0) : 230.0;
	return FVector(Da.X, Da.Y, Suolo) + Piano * Lontano;
}

/** Ci si china restando con lo sguardo sullo stesso punto: piano, e solo in basso, per chi ha il mal di mare */
void ADetenuto::Chinati(FVector& Dove, FQuat& Guarda, float Dt)
{
	Chino = FMath::FInterpConstantTo(Chino, bRaccoglie ? 1.f : 0.f, Dt, 3.2f);
	const int32 L = bRaccoglie ? LivelloRaccolta() : ArneseOra;
	const FVector Punto = PuntoGuardato();
	// ci si sporge verso le spine, se no la mano dovrebbe allungarsi troppo; col rastrello non serve
	Sporge = FMath::FInterpTo(Sporge, L == 3 ? 0.f : FMath::Clamp(FVector::Dist2D(Punto, GetActorLocation()) - 70.f, 0.f, 140.f), Dt, 6.f);
	if (Chino <= 0.f) return;
	const float K = Morbido(Chino);
	Dove += FRotator(0.f, GetControlRotation().Yaw, 0.f).Vector() * Sporge * K;
	Dove.Z -= Raccolta::Arnese(L).China * K;
	Guarda = FQuat::Slerp(Guarda, (Punto - Dove).Rotation().Quaternion(), K);
}

// ---------------------------------------------------------------- prova automatica

/** Solo per la prova: spine ferme sulla sabbia attorno a un punto */
void ADetenuto::Spargi(int32 N, const FVector& Dove, float Raggio)
{
	for (int32 I = 0; I < N; ++I)
	{
		const float A = 2.39996f * I, R = Raggio * FMath::Sqrt((I + 0.5f) / N);
		FSpinaInVolo V;
		V.Mesh = ACactusProva::Pezzo(this, Mano, TEXT("/Game/DamnCactus/Cactus/SM_Spina_B.SM_Spina_B"), FTransform::Identity, false);
		V.Mesh->SetUsingAbsoluteLocation(true); V.Mesh->SetUsingAbsoluteRotation(true); V.Mesh->SetUsingAbsoluteScale(true);
		V.Mesh->SetWorldTransform(FTransform(FRotator(88.f, 57.f * I, 0.f), FVector(Dove.X + R * FMath::Cos(A), Dove.Y + R * FMath::Sin(A), 0.5f), ACactusProva::Scala(7.f)));
		V.bFerma = true;
		V.Valore = V.Conta = 1;
		InVolo.Add(V);
	}
}

/** -ProvaRaccolta: a terra non contano, si raccolgono, le tasche si riempiono, gli attrezzi, la borraccia, il venditore, la macchinetta */
void ADetenuto::AutoRaccolta(float Dt)
{
	bAutoE = bAutoFuori = false;
	auto Avanti = [this]() { ++AutoPasso; AutoTempo = 0.f; bAutoFoto = bAutoVisto = false; AutoFila = 0; AutoFilaTempo = 0.f; };
	auto Guarda = [this](const FVector& P) { GetController()->SetControlRotation((P - GetActorLocation() - FVector(0, 0, Occhi)).Rotation()); };
	auto Svuota = [this]() { for (FSpinaInVolo& V : InVolo) if (V.Mesh) V.Mesh->DestroyComponent(); InVolo.Reset(); FineRaccolta(); };
	auto Vicina = [this]() { FVector Q = FVector::ZeroVector; float D = BIG_NUMBER; for (const FSpinaInVolo& V : InVolo) if (V.Mesh && V.bFerma && !V.bPresa) if (const float E = FVector::Dist2D(V.Mesh->GetComponentLocation(), GetActorLocation()); E < D) { D = E; Q = V.Mesh->GetComponentLocation(); } return Q; };
	auto Fila = [this, Dt](const TCHAR* Nome, int32 Quante, float Ogni) { if (AutoFila < Quante && (AutoFilaTempo += Dt) > Ogni) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("%s_%02d"), Nome, AutoFila++)); } };
	AMacchinetta* M = MacchinaPiuVicina();
	AAnimale* A = nullptr;
	for (TActorIterator<AAnimale> It(GetWorld()); It; ++It) if (It->bVende) A = *It;
	ACactusProva* C = nullptr;
	for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It) if (!C || It->GetDistanceTo(this) < C->GetDistanceTo(this)) C = *It;
	const FVector Aperto(-300, 0, 0);	// sabbia libera, lontano da tutto
	switch (AutoPasso)
	{
	case 0:
		if (AutoTempo < 5.f || !C || !M) { if (AutoTempo > 9.f) { Verifica(false, TEXT("mancano il cactus o la macchinetta")); AutoPasso = 90; } break; }
		AutoTolte = 0;
		Entra(C);
		Avanti();
		break;
	case 1:	// otto spine tolte: a terra, non in tasca
	{
		const FSpina* S = Scelta();
		if (AutoTolte < 8)
		{
			if (!bPreme && !bAutoGiu && S && Attesa <= 0.f) { bAutoGiu = true; break; }
			if (bPreme && S) { Riempito = S->Centro; bAutoGiu = false; Rilascia(); ++AutoTolte; AutoTempo = 0.f; }
			break;
		}
		if (AutoTempo < 1.6f) break;
		if (!bAutoFoto) { bAutoFoto = true; Foto(TEXT("01_a_terra")); break; }
		Verifica(Tasca == 0 && TascaPena == 0 && ATerra(false) == 8, FString::Printf(TEXT("tolte 8 spine: %lld a terra, %lld in tasca"), ATerra(false), TascaPena));
		Esci();
		Avanti();
		break;
	}
	case 2:	// si raccolgono a mani nude
		if (AutoTempo < 1.4f) break;
		if (!bAutoVisto) { bAutoVisto = true; Guarda(C->GetActorLocation() + FVector(0, 0, 60)); break; }
		if (AutoTempo < 1.7f) break;
		if (AutoGioco == 0) { AutoGioco = 1; Verifica(Mirate.Num() == 0 && Vicino.IsValid(), TEXT("guardando il cactus il clic resta del cactus")); Guarda(Vicina()); break; }
		if (AutoTempo < 2.f) break;
		if (AutoGioco == 1) { AutoGioco = 2; Verifica(Mirate.Num() > 0, FString::Printf(TEXT("guardando a terra se ne accendono %d"), Mirate.Num())); Foto(TEXT("02_si_guardano")); break; }
		bAutoGiu = AutoTempo > 2.2f && ATerra(false) > 0;
		AutoAvanti = bRaccoglie && Mirate.Num() == 0 && FaseRaccolta <= 0.f && AutoTempo > 3.f ? 1 : 0;	// le altre sono piu' in la': ci si va, chinati
		Fila(TEXT("mani"), 16, 0.09f);
		if (bRaccoglie && FaseRaccolta <= 0.f && ATerra(false) > 0) Guarda(Vicina());
		if (AutoTempo > 18.f || (ATerra(false) == 0 && !bRaccoglie && AutoTempo > 3.f && Chino <= 0.f))
		{
			bAutoGiu = false;
			AutoAvanti = 0;
			Verifica(TascaPena == 8 && Tasca >= 8 && !bLavora, FString::Printf(TEXT("raccolte tutte in %d manciate: %lld in tasca, valgono %lld, in %.1f secondi"), Manciate, TascaPena, Tasca, AutoTempo - 2.2f));
			SetActorLocation(FVector(Aperto.X, Aperto.Y, GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
			Svuota();
			Spargi(30, Aperto + FVector(110, 0, 0), 26.f);
			Tasca = TascaPena = 50;
			Avanti();
		}
		break;
	case 3:	// le tasche si riempiono
		if (AutoTempo < 0.4f) { Guarda(Aperto + FVector(110, 0, 0)); break; }
		bAutoGiu = AutoTempo < 5.f;
		if (AutoTempo < 5.6f) break;
		if (AutoFila == 0) { AutoFila = 1; Verifica(TascaPena == Capienza() && ATerra(false) == 20 && !bRaccoglie, FString::Printf(TEXT("tasche piene a %lld: ne restano %lld a terra, e la raccolta si ferma"), TascaPena, ATerra(false))); Foto(TEXT("03_tasche_piene")); bAutoGiu = true; break; }
		if (AutoTempo < 6.4f) { bAutoGiu = AutoTempo < 6.f; break; }
		Verifica(TascaPena == Capienza() && ATerra(false) == 20, TEXT("a tasche piene non se ne prende altra"));
		// pungersi: prima dalla tasca, poi da quelle a terra
		Tasca = TascaPena = 4;
		{ const int64 Perse = PerdiSpine(10); Verifica(Perse == 10 && Tasca == 0 && ATerra(true) == 14, FString::Printf(TEXT("pungendosi se ne perdono %lld: quattro dalla tasca, le altre da terra (ne restano %lld)"), Perse, ATerra(true))); }
		AutoColpo = 1;
		Contenitore = 4;
		Avanti();
		break;
	case 4:	// sacchetto, setaccio, rastrello
	{
		const FArnese& X = Raccolta::Arnese(AutoColpo);
		if (AutoFilaTempo == 0.f && !bAutoVisto)
		{
			bAutoVisto = true;
			Svuota();
			Spargi(X.Presa + 20, Aperto + FVector(130, 0, 0), X.Raggio * 0.8f);
			Tasca = TascaPena = 0;
			for (int32 I = 1; I < Raccolta::Arnesi; ++I) Scorta[I] = 0;
			Scorta[AutoColpo] = 2; bArneseComprato[AutoColpo] = true; UsiArnese[AutoColpo] = 1.f;
			PostoRaccolta();
			Manciate = 0;
			AutoTempo = 0.f;
		}
		Guarda(Aperto + FVector(130, 0, 0));
		bAutoGiu = AutoTempo > 0.5f && Manciate == 0;
		if (AutoTempo > 0.5f) Fila(X.Nome, 12, 0.11f);
		if (AutoTempo < 2.6f) break;
		Verifica(Manciate == 1 && TascaPena == X.Presa && ATerra(false) == 20, FString::Printf(TEXT("%s: %lld spine in una manciata"), X.Nome, TascaPena));
		Verifica(Scorta[AutoColpo] == 1 && UsiArnese[AutoColpo] == X.Usi && Barra.Contains(X.Nome), FString::Printf(TEXT("%s: si consuma, si rompe e passa al ricambio"), X.Nome));
		bAutoVisto = false; AutoFila = 0; AutoFilaTempo = 0.f; AutoTempo = 0.f;
		if (++AutoColpo < Raccolta::Arnesi) break;
		Verifica(Barra.FilterByPredicate([](const FString& N) { return Raccolta::Quale(N) > 0; }).Num() == 1, TEXT("nella barra occupano un posto solo"));
		for (int32 I = 1; I < Raccolta::Arnesi; ++I) { Scorta[I] = 0; bArneseComprato[I] = false; }
		Barra.Reset(); Svuota();
		Contenitore = 0; Tasca = TascaPena = 0;
		Avanti();
		break;
	}
	case 5:	// la borraccia
		AcquaMeta = 0.9f; Ingoia(0.3f);
		Verifica(Riserva <= 0.f, TEXT("senza borraccia l'acqua in piu' si perde"));
		bBorraccia = true; AcquaMeta = 0.9f; Ingoia(0.3f);
		Verifica(FMath::IsNearlyEqual(Riserva, 0.2f, 0.001f) && AcquaMeta == 1.f, FString::Printf(TEXT("con la borraccia finisce li': %.2f litri"), Riserva));
		for (int32 I = 0; I < 20; ++I) Ingoia(0.3f);
		Verifica(FMath::IsNearlyEqual(Riserva, RiservaMassima(), 0.001f), FString::Printf(TEXT("piena si ferma a %.1f litri"), Riserva));
		AcquaMeta = 0.5f; BeviRiserva();
		Verifica(AcquaMeta > 0.7f && FMath::IsNearlyEqual(Riserva + AcquaMeta, 2.5f, 0.001f), FString::Printf(TEXT("si beve dalla borraccia: acqua %.2f, restano %.2f litri"), AcquaMeta, Riserva));
		if (!A) { Verifica(false, TEXT("nel livello manca il venditore")); Avanti(); Avanti(); break; }
		{
			const FVector V = A->GetActorLocation() + A->GetActorForwardVector() * 190.f;
			SetActorLocation(FVector(V.X, V.Y, GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
			Guarda(A->GetActorLocation() + FVector(0, 0, 130));
		}
		Avanti();
		break;
	case 6:	// dal venditore, si paga in acqua
		if (AutoTempo < 1.f) break;
		if (AutoFila == 0) { AutoFila = 1; Verifica(Mercante.IsValid(), TEXT("davanti al venditore si puo' comprare")); Foto(TEXT("04_venditore")); Riserva = 0.5f; bAutoE = true; break; }
		if (AutoTempo < 1.6f) break;
		if (AutoFila == 1) { AutoFila = 2; Verifica(bBottega && VoceBottega == 1, TEXT("E apre la sua schermata, sul gilet")); bAutoE = true; break; }
		if (AutoTempo < 2.f) break;
		if (AutoFila == 2) { AutoFila = 3; Verifica(Contenitore == 0 && Riserva == 0.5f, TEXT("con mezzo litro il gilet non si compra")); Foto(TEXT("05_bottega")); Riserva = 2.f; VoceBottega = 3; bAutoE = true; break; }
		if (AutoTempo < 2.4f) break;
		if (AutoFila == 3)
		{
			AutoFila = 4;
			Verifica(Contenitore == 0 && Riserva == 2.f, TEXT("uno zaino prima del gilet non si compra"));
			// col mouse, sulla riga del gilet
			int32 L = 1, H = 1; Cast<APlayerController>(GetController())->GetViewportSize(L, H);
			const double Largo = 900.0 * L / H; const FVector2D Q = Raccolta::Riga(0, Largo).GetCenter();
			AutoCursore = FVector2D(Q.X / Largo, Q.Y / 900.0);
			break;
		}
		if (AutoFila == 4) { AutoFila = 5; bAutoGiu = true; break; }
		if (AutoFila == 5) { bAutoGiu = false; AutoFila = 6; AutoTempo = 3.f; break; }
		if (AutoTempo < 4.2f) break;
		if (AutoFila == 6) { AutoFila = 7; Verifica(Contenitore == 1 && FMath::IsNearlyEqual(Riserva, 1.f, 0.001f) && Capienza() == 250, FString::Printf(TEXT("comprato il gilet con un litro: ora ci stanno %d spine"), Capienza())); Foto(TEXT("06_gilet_comprato")); break; }
		if (AutoFila == 7) { AutoFila = 8; bAutoFuori = true; break; }
		if (AutoTempo < 4.8f) break;
		Verifica(!bBottega && !Cast<APlayerController>(GetController())->bShowMouseCursor, TEXT("col tasto destro si esce"));
		Avanti();
		break;
	case 7:	// alla macchinetta
		if (AutoFila == 0)
		{
			AutoFila = 1;
			const FVector P = M->Davanti(135.f), V = M->GetActorLocation() - P;
			SetActorLocation(FVector(P.X, P.Y, GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
			GetController()->SetControlRotation(FRotator(-17.f, V.Rotation().Yaw, 0.f));
			bBorraccia = false; Riserva = 0.f; Monete = 0; Contate = 0; Tasca = 130; TascaPena = 100;
			AutoTempo = 0.f;
		}
		if (AutoTempo < 1.f) break;
		if (AutoFila == 1) { AutoFila = 2; bAutoE = true; break; }
		if (AutoTempo < 2.6f) break;
		if (AutoFila == 2) { AutoFila = 3; Verifica(bMenu && Tasca == 0 && Monete == 130 && Contate == 100, FString::Printf(TEXT("versate: %lld da spendere, %lld tolte alla pena, tasche vuote"), Monete, Contate)); AutoColpo = 0; Foto(TEXT("07_vetrina")); Monete = 5000; AutoTempo = 10.f; }
		// quattro acquisti, uno ogni tre secondi
		if (AutoColpo < 5 && AutoTempo > 10.f + 3.f * AutoColpo)
		{
			static const TCHAR* Cose[] = { TEXT("borraccia"), TEXT("sacchetto"), TEXT("setaccio"), TEXT("rastrello"), TEXT("sacchetto") };
			ScegliMerce(M->Merci.IndexOfByPredicate([this](const FMerce& X) { return X.Oggetto == Cose[AutoColpo]; }));
			++AutoColpo;
			bAutoE = true;
			break;
		}
		if (AutoTempo > 15.7f && AutoFila == 3) { AutoFila = 4; Foto(TEXT("08_sacchetto")); }
		if (AutoTempo > 21.7f && AutoFila == 4) { AutoFila = 5; Foto(TEXT("09_rastrello")); }
		if (AutoTempo < 25.f) break;
		Verifica(bBorraccia && Scorta[1] == 2 && Scorta[2] == 1 && Scorta[3] == 1, FString::Printf(TEXT("comprati borraccia, sacchetto con un ricambio, setaccio e rastrello (%d, %d, %d)"), Scorta[1], Scorta[2], Scorta[3]));
		Verifica(Monete == 5000 - 60 - 50 - 600 - 3000 - 10, FString::Printf(TEXT("i prezzi tornano, ricambio compreso: restano %lld spine"), Monete));
		Verifica(LivelloRaccolta() == 3 && Barra.Num() == 1 && Barra[0] == TEXT("rastrello"), TEXT("si usa da solo il migliore"));
		bAutoFuori = true;
		Avanti();
		AutoPasso = 90;
		break;
	case 90:
		if (AutoTempo < 1.2f) break;
		if (!bAutoFoto) { bAutoFoto = true; Foto(TEXT("10_fine")); break; }
		Verifica(AutoErrori == 0, FString::Printf(TEXT("fine prova: %d errori"), AutoErrori));
		FFileHelper::SaveStringArrayToFile(AutoRighe, *(CartellaProve() / TEXT("esito.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		Avanti();
		break;
	case 91:
		if (AutoTempo > 1.5f) FPlatformMisc::RequestExit(false);
		break;
	default: break;
	}
}
