#include "Saguaro.h"
#include "CactusProva.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

struct FPostoCiuffo { float X, Y, Z, DX, DY, DZ, Lunga, Giro; int32 Tipo, Costa; };
struct FPezzoSaguaro { int32 Tipo; float X, Y, Z, QX, QY, QZ, QW, Scala; TConstArrayView<int32> Coperti; };

namespace
{
#include "SaguaroPosti.inl"
	struct FTipoPezzo { const TCHAR* Modello; TConstArrayView<FPostoCiuffo> Ciuffi; };
	const FTipoPezzo TipiPezzo[] = {
		{ TEXT("/Game/DamnCactus/Saguaro/SM_Saguaro_Ceppo.SM_Saguaro_Ceppo"), CiuffiCeppo },
		{ TEXT("/Game/DamnCactus/Saguaro/SM_Saguaro_Fusto.SM_Saguaro_Fusto"), CiuffiFusto },
		{ TEXT("/Game/DamnCactus/Saguaro/SM_Saguaro_Medio.SM_Saguaro_Medio"), CiuffiMedio },
		{ TEXT("/Game/DamnCactus/Saguaro/SM_Saguaro_Grande.SM_Saguaro_Grande"), CiuffiGrande },
		{ TEXT("/Game/DamnCactus/Saguaro/SM_Saguaro_Piccolo.SM_Saguaro_Piccolo"), CiuffiPiccolo } };
}

ASaguaro::ASaguaro()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Radice"));
}

void ASaguaro::OnConstruction(const FTransform& T) { Super::OnConstruction(T); Costruisci(); }
void ASaguaro::BeginPlay() { Super::BeginPlay(); Costruisci(); }

const TCHAR* ASaguaro::Modello(int32 Tipo)
{
	static const TCHAR* M[] = { TEXT("/Game/DamnCactus/Saguaro/SM_Ciuffo12_A.SM_Ciuffo12_A"), TEXT("/Game/DamnCactus/Saguaro/SM_Ciuffo12_B.SM_Ciuffo12_B"), TEXT("/Game/DamnCactus/Saguaro/SM_Ciuffo12_C.SM_Ciuffo12_C") };
	return M[FMath::Clamp(Tipo, 0, 2)];
}

FTransform ASaguaro::Posto(const FCiuffo& C, const FVector& Dir) const
{
	return FTransform(FQuat::FindBetweenNormals(FVector::UpVector, Dir) * FQuat(FVector::UpVector, C.Giro), C.Base, FVector(C.bTolto ? 0.f : C.Lunghezza / 10.f));
}

void ASaguaro::Costruisci()
{
	for (UStaticMeshComponent* C : Corpi) if (C) C->DestroyComponent();
	for (UInstancedStaticMeshComponent* C : Gruppi) if (C) C->DestroyComponent();
	Corpi.Reset(); Gruppi.Reset(); Ciuffi.Reset();
	const TConstArrayView<FPezzoSaguaro> Piante[] = { PiantaA, PiantaB, PiantaC };
	const FTransform Qui = GetActorTransform();
	for (const FPezzoSaguaro& P : Piante[FMath::Clamp(Pianta, 0, 2)])
	{
		const FTransform Rel(FQuat(P.QX, P.QY, P.QZ, P.QW).GetNormalized(), FVector(P.X, P.Y, P.Z), FVector(P.Scala)), W = Rel * Qui;
		Corpi.Add(ACactusProva::Pezzo(this, RootComponent, TipiPezzo[P.Tipo].Modello, Rel, true));
		for (int32 I = 0; I < TipiPezzo[P.Tipo].Ciuffi.Num(); ++I)
		{
			if (P.Coperti.Contains(I)) continue;
			const FPostoCiuffo& X = TipiPezzo[P.Tipo].Ciuffi[I];
			FCiuffo C;
			C.Base = W.TransformPosition(FVector(X.X, X.Y, X.Z));
			C.Dir = W.TransformVectorNoScale(FVector(X.DX, X.DY, X.DZ)).GetSafeNormal();
			C.Lunghezza = X.Lunga * W.GetScale3D().X;
			C.Giro = X.Giro; C.Tipo = X.Tipo; C.Costa = X.Costa;
			Ciuffi.Add(C);
		}
	}
	for (int32 T = 0; T < 3; ++T)
	{
		UInstancedStaticMeshComponent* G = NewObject<UInstancedStaticMeshComponent>(this, NAME_None, RF_Transient);
		G->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, Modello(T)));
		G->SetupAttachment(RootComponent);
		G->SetCollisionProfileName(TEXT("NoCollision"));
		G->RegisterComponent();
		Gruppi.Add(G);
	}
	for (FCiuffo& C : Ciuffi) C.Indice = Gruppi[C.Tipo]->AddInstance(Posto(C, C.Dir), true);
}

FVector ASaguaro::Cresta(int32 Costa, float Z) const
{
	const FCiuffo* Giu = nullptr;
	const FCiuffo* Su = nullptr;
	for (const FCiuffo& C : Ciuffi)
	{
		if (C.Costa != Costa) continue;
		if (C.Base.Z <= Z && (!Giu || C.Base.Z > Giu->Base.Z)) Giu = &C;
		if (C.Base.Z > Z && (!Su || C.Base.Z < Su->Base.Z)) Su = &C;
	}
	if (!Giu || !Su) { const FCiuffo* U = Giu ? Giu : Su; return U ? FVector(U->Base.X, U->Base.Y, Z) : GetActorLocation(); }
	return FMath::Lerp(Giu->Base, Su->Base, (Z - Giu->Base.Z) / FMath::Max(0.01f, Su->Base.Z - Giu->Base.Z));
}

void ASaguaro::Togli(int32 I, bool bVia)
{
	FCiuffo& C = Ciuffi[I];
	C.bTolto = bVia;
	Gruppi[C.Tipo]->UpdateInstanceTransform(C.Indice, Posto(C, C.Dir), true, true, true);
}

void ASaguaro::Piega(int32 I, const FVector& Verso, float Gradi)
{
	const FCiuffo& C = Ciuffi[I];
	const FVector D = FVector::CrossProduct(C.Dir, Verso).GetSafeNormal();
	Gruppi[C.Tipo]->UpdateInstanceTransform(C.Indice, Posto(C, D.IsZero() ? C.Dir : C.Dir.RotateAngleAxis(Gradi, D)), true, true, true);
}
