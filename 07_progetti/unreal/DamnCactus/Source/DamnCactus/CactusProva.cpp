#include "CactusProva.h"
#include "ParametriSpina.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"

struct FPosto { float X, Y, Z, DX, DY, DZ, Lunga, Giro; int32 Tipo, Taglia; };

namespace
{
	const FPosto PostiBotte[] = {
#include "SpineBotte.inl"
	};
#include "SpineTondo.inl"
	const int32 Lati = 6;
	const float Braccio = 38.f;		// gradi: i lati cominciano dal braccio, cosi' non copre mai il centro di un lato
	const float Mezzo = 44.f;		// centimetri: sopra e sotto
	const FVector Attacco(37.5f, 0.f, 42.f);	// dove il rametto esce dal tronco (ATTACCO in crea_tondo.py)
	// il tronco a uovo riempito di sfere: quota e raggio (PROF in crea_tondo.py)
	const FVector2f Uovo[] = { { 24.f, 37.7f }, { 35.f, 39.4f }, { 47.f, 40.f }, { 58.f, 39.6f }, { 70.f, 37.8f }, { 82.f, 34.3f } };
}

ACactusProva::ACactusProva()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Radice"));
}

void ACactusProva::OnConstruction(const FTransform& T)
{
	Super::OnConstruction(T);
	Costruisci();
}

void ACactusProva::BeginPlay()
{
	Super::BeginPlay();
	Costruisci();
}

UStaticMeshComponent* ACactusProva::Pezzo(AActor* Di, USceneComponent* Padre, const TCHAR* Percorso, const FTransform& Rel, bool bUrta)
{
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Di, NAME_None, RF_Transient);
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, Percorso, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) UE_LOG(LogTemp, Error, TEXT("DamnCactus: manca il modello %s"), Percorso);
	C->SetStaticMesh(M);
	C->SetupAttachment(Padre);
	C->SetRelativeTransform(Rel);
	C->SetCollisionProfileName(bUrta ? TEXT("BlockAll") : TEXT("NoCollision"));
	C->RegisterComponent();
	return C;
}

FVector ACactusProva::Scala(float Lunghezza)
{
	// le spine corte non diventano troppo sottili
	const float K = Lunghezza / 10.f, L = 0.80f + 0.45f * K;
	return FVector(L, L, K);
}

FVector ACactusProva::Punto(const UStaticMeshComponent* M, float Parte)
{
	return M->GetComponentTransform().TransformPosition(FVector(0, 0, 10.f * Parte));
}

void ACactusProva::Posa(const FSpina& S, float Estratta, const FVector& Tremito)
{
	if (!S.Mesh) return;
	const FVector D = (S.Dir + S.Piega + Tremito).GetSafeNormal();
	const FQuat Q = FQuat::FindBetweenNormals(FVector::UpVector, D) * FQuat(FVector::UpVector, S.Giro);
	S.Mesh->SetWorldTransform(FTransform(Q, S.Base + D * Estratta, S.Taglia < 0 ? FVector(0.42f, 0.42f, S.Lunghezza / 10.f) : Scala(S.Lunghezza)));
}

void ACactusProva::Tendi(const FVector& Dove, const FVector& Verso, float Cm)
{
	for (UMaterialInstanceDynamic* B : Bucce)
	{
		B->SetVectorParameterValue(TEXT("TiraDove"), FLinearColor(Dove));
		B->SetVectorParameterValue(TEXT("TiraVerso"), FLinearColor(Verso));
		B->SetScalarParameterValue(TEXT("TiraCm"), Cm);
	}
}

void ACactusProva::Costruisci()
{
	for (FSpina& S : Spine) if (S.Mesh && !S.bTolta) S.Mesh->DestroyComponent();
	for (UStaticMeshComponent* C : Corpi) if (C) C->DestroyComponent();
	Spine.Reset(); Zone.Reset(); Solidi.Reset(); Corpi.Reset(); Bucce.Reset();
	FRandomStream Caso(Seme);
	if (Tipo == ETipoCactus::Tondo) FaiTondo(Caso); else FaiBotte(Caso);
	Mappa();
}

/** Stende ogni zona su un foglio: il mouse ci si muove sopra, e la scelta non dipende da dove sta la camera */
void ACactusProva::Mappa()
{
	for (int32 Z = 0; Z < Zone.Num(); ++Z)
	{
		const FVector F = Zone[Z].Fuori.GetSafeNormal2D(), Destra = F ^ FVector::UpVector;	// la destra di chi guarda il cactus
		float Largo = 20.f, Basso = BIG_NUMBER, Alto = -BIG_NUMBER;
		auto Gradi = [&](const FSpina& S) { return FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(S.Dir | Destra, S.Dir | F)), -110.0, 110.0); };
		for (const FSpina& S : Spine) if (S.Zona == Z)
		{
			Largo = FMath::Max<float>(Largo, FMath::Abs(Gradi(S)));
			Basso = FMath::Min<float>(Basso, S.Base.Z); Alto = FMath::Max<float>(Alto, S.Base.Z);
		}
		Zone[Z].Largo = Largo;
		for (FSpina& S : Spine) if (S.Zona == Z) S.Sul = FVector2D(Gradi(S) / Largo, 2.0 * (S.Base.Z - Basso) / FMath::Max(1.f, Alto - Basso) - 1.0);
	}
}

void ACactusProva::NuovoCorpo(const TCHAR* Percorso, const FTransform& Rel)
{
	UStaticMeshComponent* C = Pezzo(this, RootComponent, Percorso, Rel, true);
	Corpi.Add(C);
	if (C->GetStaticMesh()) if (UMaterialInstanceDynamic* M = C->CreateAndSetMaterialInstanceDynamic(0)) Bucce.Add(M);
}

/** Dove = dallo spazio del pezzo al mondo, grandezza compresa */
void ACactusProva::NuovaSpina(const FPosto& X, const FTransform& Dove, int32 Zona, FRandomStream& Caso)
{
	static const TCHAR* Modelli[] = { TEXT("/Game/DamnCactus/Cactus/SM_Spina_A.SM_Spina_A"), TEXT("/Game/DamnCactus/Cactus/SM_Spina_B.SM_Spina_B"), TEXT("/Game/DamnCactus/Cactus/SM_Spina_C.SM_Spina_C"), TEXT("/Game/DamnCactus/Cactus/SM_Spina_G.SM_Spina_G") };
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	FSpina S;
	S.Zona = X.Taglia < 0 ? -1 : Zona;
	S.Taglia = X.Taglia;
	S.Base = Dove.TransformPosition(FVector(X.X, X.Y, X.Z));
	S.Dir = Dove.TransformVectorNoScale(FVector(X.DX, X.DY, X.DZ)).GetSafeNormal();
	// sui cactus grandi le spine da prendere crescono meno del cactus: devono restare a misura di dita
	S.Lunghezza = X.Lunga * (X.Tipo == 3 ? Grandezza : FMath::Min(Grandezza, 1.3f));
	S.Giro = X.Giro;
	S.Centro = Caso.FRandRange(P->CentroMinimo, FMath::Max(P->CentroMinimo, P->CentroMassimo));
	S.Mesh = Pezzo(this, RootComponent, Modelli[X.Tipo], FTransform::Identity, false);
	// chiara = si prende, scura = no: le finte hanno il colore di quelle del tronco
	if (X.Taglia < 0) if (UMaterialInterface* Scuro = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/DamnCactus/Cactus/M_SpinaDura.M_SpinaDura"))) S.Mesh->SetMaterial(0, Scuro);
	S.Mesh->SetUsingAbsoluteLocation(true);
	S.Mesh->SetUsingAbsoluteRotation(true);
	S.Mesh->SetUsingAbsoluteScale(true);
	Posa(S, 0.f);
	Spine.Add(S);
}

void ACactusProva::FaiTondo(FRandomStream& Caso)
{
	struct FRamo { const TCHAR* Modello; TConstArrayView<FPosto> Posti; TConstArrayView<FVector4f> Asse; };
	static const FRamo Tipi[] = {
		{ TEXT("/Game/DamnCactus/Cactus/SM_Rametto_A.SM_Rametto_A"), PostiRamettoA, AsseRamettoA },
		{ TEXT("/Game/DamnCactus/Cactus/SM_Rametto_B.SM_Rametto_B"), PostiRamettoB, AsseRamettoB },
		{ TEXT("/Game/DamnCactus/Cactus/SM_Rametto_C.SM_Rametto_C"), PostiRamettoC, AsseRamettoC } };
	const FTransform Qui(GetActorRotation(), GetActorLocation(), FVector(Grandezza));
	NuovoCorpo(TEXT("/Game/DamnCactus/Cactus/SM_CactusTondo.SM_CactusTondo"), FTransform(FQuat::Identity, FVector::ZeroVector, FVector(Grandezza)));
	TArray<FVector4f> Assi;		// punti e raggio di ogni rametto, nello spazio del cactus
	const int32 Primo = Caso.RandRange(0, 2);
	for (int32 I = 0; I < Rami; ++I)
	{
		const FRamo& R = Tipi[(Primo + I) % 3];
		const float Az = 360.f * I / Rami + Caso.FRandRange(-9.f, 9.f);
		const FQuat Q = FRotator(0.f, Az, 0.f).Quaternion();
		const FTransform Rel(Q, Q.RotateVector(Attacco) + FVector(0, 0, Caso.FRandRange(-1.f, 3.f)));
		NuovoCorpo(R.Modello, FTransform(Q, Rel.GetLocation() * Grandezza, FVector(Grandezza)));
		for (const FPosto& X : R.Posti) NuovaSpina(X, Rel * Qui, I, Caso);
		for (const FVector4f& A : R.Asse) { const FVector V = Rel.TransformPosition(FVector(A.X, A.Y, A.Z)); Assi.Add(FVector4f(V.X, V.Y, V.Z, A.W)); Solidi.Add(FVector4(Qui.TransformPosition(V), A.W * Grandezza)); }
		// la camera guarda la parte dritta del rametto, da fuori; la distanza si conta dalla buccia, non dal centro
		const FVector Fuori = Qui.TransformVectorNoScale(Q.GetForwardVector());
		Zone.Add({ (Rel * Qui).TransformPosition(FVector(22.f, 0.f, 23.f)) + Fuori * (10.5f * Grandezza - 9.f), Fuori });
	}
	for (const FVector2f& U : Uovo) Solidi.Add(FVector4(Qui.TransformPosition(FVector(0, 0, U.X)), U.Y * Grandezza));
	// Le spine del tronco: grosse, fuori portata a mani nude (zona -1). Dove passa un rametto non ci sono
	for (const FPosto& X : PostiTronco)
	{
		const FVector A(X.X, X.Y, X.Z), B = A + FVector(X.DX, X.DY, X.DZ) * X.Lunga;
		const bool bCoperta = Assi.ContainsByPredicate([&](const FVector4f& P) { return FMath::PointDistToSegment(FVector(P.X, P.Y, P.Z), A, B) < P.W + 2.f; });
		if (!bCoperta) NuovaSpina(X, Qui, -1, Caso);
	}
}

void ACactusProva::FaiBotte(FRandomStream& Caso)
{
	const FTransform Qui(GetActorRotation(), GetActorLocation(), FVector(Grandezza));
	NuovoCorpo(TEXT("/Game/DamnCactus/Cactus/SM_CactusBotte.SM_CactusBotte"), FTransform(FQuat::Identity, FVector::ZeroVector, FVector(Grandezza)));
	// Le zone: un lato dopo l'altro, a serpentina (sotto, sopra, sopra, sotto) cosi' la camera fa sempre passi corti
	auto Quale = [](int32 Lato, bool bSopra) { return Lato * 2 + ((Lato % 2 == 0) == bSopra ? 1 : 0); };
	Zone.SetNum(Lati * 2);
	for (int32 I = 0; I < Lati; ++I) for (int32 A = 0; A < 2; ++A)
	{
		const float Az = FMath::DegreesToRadians(Braccio + 360.f * (I + 0.5f) / Lati);
		const FVector F(FMath::Cos(Az), FMath::Sin(Az), 0.f);
		Zone[Quale(I, A == 1)] = { Qui.TransformPosition(F * 20.f + FVector(0, 0, A ? 65.f : 24.f)), Qui.TransformVectorNoScale((F + FVector(0, 0, A ? 0.32f : 0.f)).GetSafeNormal()) };
	}
	Spine.Reserve(UE_ARRAY_COUNT(PostiBotte));
	for (const FPosto& X : PostiBotte)
	{
		const float Az = FMath::Fmod(FMath::RadiansToDegrees(FMath::Atan2(X.Y, X.X)) - Braccio + 720.f, 360.f);
		NuovaSpina(X, Qui, Quale(FMath::Min(Lati - 1, FMath::FloorToInt(Az * Lati / 360.f)), X.Z > Mezzo), Caso);
	}
}

FVector ACactusProva::Normale(const FSpina& S) const
{
	FVector Centro = S.Base - S.Dir;
	double Meglio = BIG_NUMBER;
	for (const FVector4& K : Solidi)
	{
		const double D = FVector::Dist(S.Base, FVector(K)) - K.W;
		if (D < Meglio) { Meglio = D; Centro = FVector(K); }
	}
	return ((S.Base - Centro).GetSafeNormal() + S.Dir).GetSafeNormal();
}

void ACactusProva::Asciuga(int32 Zona, float Quanto)
{
	// il primo pezzo e' il tronco, poi un rametto per zona; la botte e' un pezzo solo e resta com'e'
	if (Tipo == ETipoCactus::Tondo && Bucce.IsValidIndex(Zona + 1)) Bucce[Zona + 1]->SetScalarParameterValue(TEXT("Secco"), Quanto);
}

int32 ACactusProva::Rimaste(int32 Zona) const
{
	int32 N = 0;
	for (const FSpina& S : Spine) N += (S.Zona == Zona && !S.bTolta) ? 1 : 0;
	return N;
}

int32 ACactusProva::RimasteTotali() const
{
	int32 N = 0;
	for (const FSpina& S : Spine) N += (S.Zona >= 0 && !S.bTolta) ? 1 : 0;
	return N;
}
