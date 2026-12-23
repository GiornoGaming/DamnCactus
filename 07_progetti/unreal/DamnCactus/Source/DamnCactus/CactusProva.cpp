#include "CactusProva.h"
#include "ParametriSpina.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	const FLinearColor VerdeCactus(0.10f, 0.26f, 0.19f);
	const FLinearColor Osso(0.80f, 0.72f, 0.52f);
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

UStaticMeshComponent* ACactusProva::Pezzo(AActor* Di, USceneComponent* Padre, const TCHAR* Forma, const FTransform& Rel, const FLinearColor& Colore, bool bUrta)
{
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Di, NAME_None, RF_Transient);
	C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Forma, Forma)));
	C->SetupAttachment(Padre);
	C->SetRelativeTransform(Rel);
	C->SetCollisionProfileName(bUrta ? TEXT("BlockAll") : TEXT("NoCollision"));
	UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/DamnCactus/Materiali/M_Blocco.M_Blocco"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(M, C);
	D->SetVectorParameterValue(TEXT("Color"), Colore);
	C->SetMaterial(0, D);
	C->RegisterComponent();
	return C;
}

void ACactusProva::Tubo(AActor* Di, USceneComponent* Padre, FVector A, FVector B, float Raggio, const FLinearColor& Colore, bool bUrta, TArray<TObjectPtr<UStaticMeshComponent>>* Elenco)
{
	const FVector V = B - A;
	const float S = Raggio / 50.f;
	TArray<UStaticMeshComponent*> N;
	N.Add(Pezzo(Di, Padre, TEXT("Cylinder"), FTransform(FRotationMatrix::MakeFromZ(V).ToQuat(), (A + B) * 0.5, FVector(S, S, V.Size() / 100.f)), Colore, bUrta));
	N.Add(Pezzo(Di, Padre, TEXT("Sphere"), FTransform(FQuat::Identity, A, FVector(S)), Colore, bUrta));
	N.Add(Pezzo(Di, Padre, TEXT("Sphere"), FTransform(FQuat::Identity, B, FVector(S)), Colore, bUrta));
	if (Elenco) for (UStaticMeshComponent* C : N) Elenco->Add(C);
}

void ACactusProva::Posa(const FSpina& S, float Estratta, const FVector& Tremito)
{
	if (!S.Mesh) return;
	const FVector D = (S.Dir + Tremito).GetSafeNormal();
	const float R = 0.0045f + 0.0009f * S.Lunghezza;
	// il cono di Unreal e' alto 100 e ha il perno al centro
	S.Mesh->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(D).ToQuat(), S.Base + D * (S.Lunghezza * 0.5f - 0.4f + Estratta), FVector(R, R, S.Lunghezza / 100.f)));
}

void ACactusProva::NuovaSpina(const FVector& Base, const FVector& Dir, int32 Taglia, int32 Zona, FRandomStream& Caso)
{
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	FSpina S;
	S.Taglia = Taglia;
	S.Zona = Zona;
	S.Base = Base;
	S.Dir = Dir.GetSafeNormal();
	S.Lunghezza = P->Lunghezza(Taglia) * Caso.FRandRange(0.88f, 1.12f);
	S.Centro = Caso.FRandRange(P->CentroMinimo, FMath::Max(P->CentroMinimo, P->CentroMassimo));
	S.Mesh = Pezzo(this, RootComponent, TEXT("Cone"), FTransform::Identity, Osso, false);
	S.Mesh->SetUsingAbsoluteLocation(true);
	S.Mesh->SetUsingAbsoluteRotation(true);
	S.Mesh->SetUsingAbsoluteScale(true);
	S.Mat = Cast<UMaterialInstanceDynamic>(S.Mesh->GetMaterial(0));
	Posa(S, 0.f);
	Spine.Add(S);
}

void ACactusProva::Costruisci()
{
	for (FSpina& S : Spine) if (S.Mesh) S.Mesh->DestroyComponent();
	for (UStaticMeshComponent* C : Pezzi) if (C) C->DestroyComponent();
	Spine.Reset(); Pezzi.Reset(); Zone.Reset();

	FRandomStream Caso(Seme);
	const FTransform Qui(GetActorRotation(), GetActorLocation());
	const float G = Grandezza;
	const float RT = 40.f * G, HT = 62.f * G, ZT = 48.f * G;	// tronco: raggio, mezza altezza, centro

	Pezzi.Add(Pezzo(this, RootComponent, TEXT("Sphere"), FTransform(FQuat::Identity, FVector(0, 0, ZT), FVector(RT / 50.f, RT / 50.f, HT / 50.f)), VerdeCactus, true));

	// Spine del tronco: grosse e fuori portata a mani nude (zona -1)
	const int32 Colonne = 11;
	for (int32 C = 0; C < Colonne; ++C) for (int32 R = 0; R < 5; ++R)
	{
		const float Az = 2.f * PI * (C + 0.5f * (R % 2)) / Colonne, El = FMath::DegreesToRadians(-28.f + 24.f * R);
		const FVector N(FMath::Cos(El) * FMath::Cos(Az), FMath::Cos(El) * FMath::Sin(Az), FMath::Sin(El));
		const FVector Su(N.X * RT, N.Y * RT, ZT + N.Z * HT);
		const FVector Norm = FVector(N.X / RT, N.Y / RT, N.Z / HT).GetSafeNormal();
		if (Su.Z > 6.f) NuovaSpina(Qui.TransformPosition(Su), Qui.TransformVector(Norm), 2, -1, Caso);
	}

	const float RR = 10.5f, HR = 15.f;	// ramo: raggio e mezza lunghezza
	for (int32 I = 0; I < Rami; ++I)
	{
		const float Az = 2.f * PI * I / Rami + Caso.FRandRange(-0.15f, 0.15f);
		const FVector F(FMath::Cos(Az), FMath::Sin(Az), 0.f), L(-F.Y, F.X, 0.f);
		const float Alto = ZT + G * Caso.FRandRange(4.f, 26.f);
		const FVector C = F * (RT + 21.f) + FVector(0, 0, Alto);
		const FVector Asse = (FVector::UpVector + L * Caso.FRandRange(-0.18f, 0.18f)).GetSafeNormal();
		Tubo(this, RootComponent, C - Asse * HR, C + Asse * HR, RR, VerdeCactus, true, &Pezzi);
		Tubo(this, RootComponent, F * RT * 0.7f + FVector(0, 0, Alto - HR - 5.f), C - Asse * HR, RR * 0.85f, VerdeCactus, true, &Pezzi);
		Zone.Add({ Qui.TransformPosition(C), Qui.TransformVector(F) });

		auto Taglia = [&Caso]() { const float X = Caso.FRand(); return X < 0.60f ? 0 : X < 0.88f ? 1 : 2; };
		for (int32 R = 0; R < 5; ++R)
		{
			const int32 Quante = 4 + (R % 2);
			for (int32 K = 0; K < Quante; ++K)
			{
				const float A = FMath::DegreesToRadians(FMath::Lerp(-78.f, 78.f, (K + 0.5f) / Quante) + Caso.FRandRange(-5.f, 5.f));
				const FVector N = F * FMath::Cos(A) + L * FMath::Sin(A);
				const FVector B = C + Asse * (HR * (-1.f + 0.5f * R) + Caso.FRandRange(-1.5f, 1.5f)) + N * RR;
				// un po' verso l'alto: viste di fronte le spine si leggono meglio
				NuovaSpina(Qui.TransformPosition(B), Qui.TransformVector(N + FVector(0, 0, 0.45f)), Taglia(), I, Caso);
			}
		}
		for (int32 K = 0; K < 3; ++K)	// la cima
		{
			const FVector N = (Asse * 1.2f + L * (K - 1) * 0.8f + F * 0.35f).GetSafeNormal();
			NuovaSpina(Qui.TransformPosition(C + Asse * HR + N * RR), Qui.TransformVector(N), Taglia(), I, Caso);
		}
	}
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
