#include "Montato.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"

AMontato::AMontato()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Radice"));
}

void AMontato::OnConstruction(const FTransform& T) { Super::OnConstruction(T); Costruisci(); }

void AMontato::BeginPlay()
{
	Super::BeginPlay();
	Costruisci();
	bool bVivo = Lontano != nullptr || VelocitaCatena != 0.f;
	for (const FPezzoMontato& P : Pezzi) bVivo |= P.Moto != EMotoPezzo::Fermo;
	SetActorTickEnabled(bVivo);
}

void AMontato::Costruisci()
{
	for (UStaticMeshComponent* C : Corpi) if (C) C->DestroyComponent();
	for (UStaticMeshComponent* C : Anelli) if (C) C->DestroyComponent();
	for (UHierarchicalInstancedStaticMeshComponent* C : Spine) if (C) C->DestroyComponent();
	if (Tutto) Tutto->DestroyComponent();
	Corpi.Reset(); Anelli.Reset(); Spine.Reset(); Tutto = nullptr; bLontana = false;
	const auto Nuovo = [this](UStaticMesh* M, USceneComponent* Padre, const FTransform& Dove, bool bTocca)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this, NAME_None, RF_Transient);
		C->SetStaticMesh(M);
		C->SetupAttachment(Padre);
		C->SetRelativeTransform(Dove);
		C->SetCollisionProfileName(bTocca ? TEXT("BlockAll") : TEXT("NoCollision"));
		C->RegisterComponent();
		return C;
	};
	for (const FPezzoMontato& P : Pezzi) Corpi.Add(Nuovo(P.Mesh, Corpi.IsValidIndex(P.Padre) ? Corpi[P.Padre].Get() : RootComponent.Get(), P.Posto, bUrta));
	for (const FGruppoMontato& G : Gruppi)
	{
		UHierarchicalInstancedStaticMeshComponent* H = NewObject<UHierarchicalInstancedStaticMeshComponent>(this, NAME_None, RF_Transient);
		H->SetStaticMesh(G.Mesh);
		H->SetupAttachment(RootComponent);
		H->SetCollisionProfileName(TEXT("NoCollision"));
		H->RegisterComponent();
		H->AddInstances(G.Posti, false);
		Spine.Add(H);
	}
	if (Lontano) { Tutto = Nuovo(Lontano, RootComponent, FTransform::Identity, false); Tutto->SetVisibility(false); }
	if (Maglie.Num()) for (int32 I = 0; I < QuanteMaglie; ++I) Anelli.Add(Nuovo(Maglie[I % Maglie.Num()], RootComponent, FTransform::Identity, false));
	Muovi();
}

FTransform AMontato::SullaCatena(float S) const
{
	const float R = GiroCatena.X, Giu = GiroCatena.Y, Su = GiroCatena.Z, Dritto = Su - Giu, L = 2.f * Dritto + UE_TWO_PI * R;
	S = FMath::Fmod(FMath::Fmod(S, L) + L, L);
	FVector P, T;
	if (S < Dritto) { P = FVector(R, 0, Giu + S); T = FVector(0, 0, 1); }
	else if (S < Dritto + UE_PI * R) { const float G = (S - Dritto) / R; P = FVector(R * FMath::Cos(G), 0, Su + R * FMath::Sin(G)); T = FVector(-FMath::Sin(G), 0, FMath::Cos(G)); }
	else if (S < 2.f * Dritto + UE_PI * R) { P = FVector(-R, 0, Su - (S - Dritto - UE_PI * R)); T = FVector(0, 0, -1); }
	else { const float G = (S - 2.f * Dritto - UE_PI * R) / R; P = FVector(-R * FMath::Cos(G), 0, Giu - R * FMath::Sin(G)); T = FVector(FMath::Sin(G), 0, -FMath::Cos(G)); }
	P.Y = GiroCatena.W;
	return FTransform(FRotationMatrix::MakeFromXZ(T, FVector(T.Z, 0, -T.X)).ToQuat(), P);		// X avanti lungo la catena, Z fuori dalla barra
}

void AMontato::Muovi()
{
	const float U = FMath::Fmod(Tempo / FMath::Max(0.1f, Periodo), 1.f);
	for (int32 I = 0; I < Corpi.Num(); ++I)
	{
		const FPezzoMontato& P = Pezzi[I];
		if (P.Moto == EMotoPezzo::Fermo || !Corpi[I]) continue;
		const auto Dolce = [](float A, float B, float X) { return FMath::SmoothStep(A, B, X); };
		const float K = P.Moto == EMotoPezzo::Gira ? Tempo : Dolce(P.Tempi.X, P.Tempi.Y, U) - Dolce(P.Tempi.Z, P.Tempi.W, U);
		FTransform T = P.Posto;
		T.SetRotation(P.Posto.GetRotation() * FQuat(P.Asse.GetSafeNormal(), FMath::DegreesToRadians(FMath::Fmod(P.Gradi * K, 360.f))));
		T.AddToTranslation(P.Corsa * (P.Moto == EMotoPezzo::Gira ? 0.f : K));
		Corpi[I]->SetRelativeTransform(T);
	}
	if (Anelli.Num())
	{
		const float L = 2.f * (GiroCatena.Z - GiroCatena.Y) + UE_TWO_PI * GiroCatena.X;
		for (int32 I = 0; I < Anelli.Num(); ++I) Anelli[I]->SetRelativeTransform(SullaCatena((I + 0.5f) * L / Anelli.Num() + VelocitaCatena * Tempo));
	}
}

void AMontato::Tick(float Dt)
{
	Super::Tick(Dt);
	Tempo += Dt;
	Muovi();
	if (!Tutto) return;
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Cam) return;
	const float D = FVector::Dist(Cam->GetCameraLocation(), GetActorLocation()) / FMath::Max(0.01f, GetActorScale3D().X);
	const bool bVia = D > DaLontano * (bLontana ? 0.96f : 1.f);		// un po' di margine, per non cambiare avanti e indietro
	if (bVia == bLontana) return;
	bLontana = bVia;
	Tutto->SetVisibility(bVia);
	for (UStaticMeshComponent* C : Corpi) C->SetVisibility(!bVia);
	for (UHierarchicalInstancedStaticMeshComponent* H : Spine) H->SetVisibility(!bVia);
}

void AMontato::Distanze(UStaticMesh* M, const TArray<float>& Metri)
{
#if WITH_EDITOR
	if (!M) return;
	M->Modify();
	M->SetAutoComputeLODScreenSize(false);
	const float R = M->GetBounds().SphereRadius;
	for (int32 I = 0; I < Metri.Num() && I < M->GetNumSourceModels(); ++I) M->GetSourceModel(I).ScreenSize = I == 0 ? 1.f : 1.778f * R / (Metri[I] * 100.f);
	M->PostEditChange();
	M->MarkPackageDirty();
#endif
}
