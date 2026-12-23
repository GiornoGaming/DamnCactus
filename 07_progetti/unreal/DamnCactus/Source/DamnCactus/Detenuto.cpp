#include "Detenuto.h"
#include "Interfaccia.h"
#include "ParametriSpina.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Sound/SoundBase.h"
#include "UnrealClient.h"

namespace
{
	const FLinearColor Pelle(0.78f, 0.30f, 0.12f);
	const FLinearColor Ferro(0.20f, 0.20f, 0.22f);
	const FLinearColor Osso(0.80f, 0.72f, 0.52f);
	const FLinearColor Acceso(1.f, 0.42f, 0.05f);
	const FLinearColor Verde(0.45f, 1.f, 0.45f), Oro(1.f, 0.85f, 0.25f), Rosso(1.f, 0.22f, 0.15f), Panna(1.f, 0.95f, 0.85f);
	const float Portata = 330.f;		// distanza a cui si puo' cominciare a lavorare
	const int32 ManoPiena = 6;
}

ADetenuto::ADetenuto()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;	// la camera si muove dopo il corpo: niente tremolii
	GetCapsuleComponent()->InitCapsuleSize(34.f, 88.f);
	GetCharacterMovement()->MaxWalkSpeed = 360.f;
	bUseControllerRotationYaw = true;

	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(GetCapsuleComponent());
	Camera->SetUsingAbsoluteLocation(true);
	Camera->SetUsingAbsoluteRotation(true);
	Mano = CreateDefaultSubobject<USceneComponent>(TEXT("Mano"));
	Mano->SetupAttachment(Camera);
}

void ADetenuto::BeginPlay()
{
	Super::BeginPlay();
	FaiMano();
	for (const TCHAR* N : { TEXT("tensione"), TEXT("giusta"), TEXT("perfetta"), TEXT("presto"), TEXT("strappo"), TEXT("pulito"), TEXT("serie") })
	{
		const FString Percorso = FString::Printf(TEXT("/Game/DamnCactus/Audio/S_%s.S_%s"), N, N);
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, *Percorso, nullptr, LOAD_NoWarn | LOAD_Quiet)) Suoni.Add(N, S);
		else UE_LOG(LogTemp, Warning, TEXT("DamnCactus: manca il suono %s"), N);
	}
	if (const TObjectPtr<USoundBase>* S = Suoni.Find(TEXT("tensione")))
	{
		Tensione = UGameplayStatics::CreateSound2D(this, *S, 0.35f, 1.f, 0.f, nullptr, false, false);
	}
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		PC->SetInputMode(FInputModeGameOnly());
		if (UGameViewportClient* V = GetWorld()->GetGameViewport())
		{
			Interfaccia = SNew(SInterfaccia).Detenuto(this);
			V->AddViewportWidgetContent(Interfaccia.ToSharedRef(), 10);
		}
	}
	bAuto = FParse::Param(FCommandLine::Get(), TEXT("ProvaAuto"));
	Dice(TEXT("Avvicinati a un cactus e clicca"));
}

// ---------------------------------------------------------------- input

bool ADetenuto::Premuto(const FKey& K) const
{
	if (bAuto) return K == EKeys::LeftMouseButton && bAutoGiu;
	const APlayerController* PC = Cast<APlayerController>(GetController());
	return PC && PC->IsInputKeyDown(K);
}

bool ADetenuto::AppenaPremuto(const FKey& K) const
{
	if (bAuto) return K == EKeys::LeftMouseButton && bAutoGiu && !bAutoGiuPrima;
	const APlayerController* PC = Cast<APlayerController>(GetController());
	return PC && PC->WasInputKeyJustPressed(K);
}

void ADetenuto::Tick(float Dt)
{
	Super::Tick(Dt);
	Dt = FMath::Min(Dt, 0.1f);
	Tempo += Dt;
	AvvisoEta += Dt;
	Dolore = FMath::Max(0.f, Dolore - Dt * 1.1f);
	Botta = FMath::FInterpTo(Botta, 0.f, Dt, 7.f);
	for (FScoppio& S : Scoppi) S.Eta += Dt;
	Scoppi.RemoveAll([](const FScoppio& S) { return S.Eta > 0.55f; });
	Lampo = FMath::Max(0.f, Lampo - Dt * 3.f);
	for (FScritta& S : Scritte) S.Eta += Dt;
	Scritte.RemoveAll([](const FScritta& S) { return S.Eta > 1.1f; });

	if (bAuto) Auto(Dt);
	Pannello();
	if (AppenaPremuto(EKeys::R) && !bPreme)
	{
		if (bLavora) Esci();
		for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It) It->Costruisci();
		Dice(TEXT("Le spine sono ricresciute"));
	}
	if (bLavora) Lavora(Dt); else Cammina(Dt);
	bAutoGiuPrima = bAutoGiu;
	MuoviCamera(Dt);
	MuoviMano(Dt);
	MuoviVolanti(Dt);
}

void ADetenuto::Cammina(float Dt)
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC) return;
	if (!bAuto)
	{
		float X = 0.f, Y = 0.f;
		PC->GetInputMouseDelta(X, Y);
		AddControllerYawInput(X * 0.9f);
		AddControllerPitchInput(-Y * 0.9f);
	}
	const FRotator Verso(0.f, GetControlRotation().Yaw, 0.f);
	const float Avanti = (Premuto(EKeys::W) ? 1.f : 0.f) - (Premuto(EKeys::S) ? 1.f : 0.f);
	const float Lato = (Premuto(EKeys::D) ? 1.f : 0.f) - (Premuto(EKeys::A) ? 1.f : 0.f);
	AddMovementInput(Verso.Vector(), Avanti);
	AddMovementInput(FRotationMatrix(Verso).GetUnitAxis(EAxis::Y), Lato);

	// il cactus che si sta guardando da vicino
	Vicino = nullptr;
	float Meglio = Portata;
	for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It)
	{
		const FVector V = It->GetActorLocation() - GetActorLocation();
		const float D = V.Size2D();
		if (D < Meglio && FVector::DotProduct(V.GetSafeNormal2D(), Verso.Vector()) > 0.6f && It->RimasteTotali() > 0)
		{
			Meglio = D;
			Vicino = *It;
		}
	}
	if (Vicino.IsValid() && AppenaPremuto(EKeys::LeftMouseButton)) Entra(Vicino.Get());
}

void ADetenuto::Entra(ACactusProva* C)
{
	Cactus = C;
	bLavora = true;
	bMano = false;
	Indice = INDEX_NONE;
	Attesa = 0.f;
	GetCharacterMovement()->StopMovementImmediately();
	// la zona piu' vicina a chi guarda, fra quelle con ancora spine
	int32 Migliore = 0;
	float D = BIG_NUMBER;
	for (int32 I = 0; I < C->Zone.Num(); ++I)
	{
		const float Q = FVector::DistSquared(C->Zone[I].Centro + C->Zone[I].Fuori * 60.f, Camera->GetComponentLocation());
		if (C->Rimaste(I) > 0 && Q < D) { D = Q; Migliore = I; }
	}
	Zona = Migliore;
	Posto = Camera->GetComponentTransform();
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		PC->bShowMouseCursor = true;
		PC->CurrentMouseCursor = EMouseCursor::None;	// il puntino lo disegna l'interfaccia
		FInputModeGameAndUI M;
		M.SetHideCursorDuringCapture(false);
		M.SetLockMouseToViewportBehavior(EMouseLockMode::LockAlways);
		PC->SetInputMode(M);
		int32 L = 0, A = 0;
		PC->GetViewportSize(L, A);
		if (!bAuto) PC->SetMouseLocation(L / 2, A / 2);
	}
	Dice(TEXT("Tieni premuto e rilascia nella zona chiara"));
}

void ADetenuto::Esci()
{
	if (Tensione) Tensione->Stop();
	bPreme = false;
	bInCoda = false;
	bMano = false;
	bLavora = false;
	if (Cactus.IsValid()) for (const FSpina& S : Cactus->Spine) Colora(S, false);
	for (const FSpina& S : NellaMano) Colora(S, false);
	Indice = INDEX_NONE;
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		PC->bShowMouseCursor = false;
		PC->SetInputMode(FInputModeGameOnly());
	}
}

void ADetenuto::VaiAZona(int32 Z)
{
	if (!Cactus.IsValid() || Cactus->Zone.Num() == 0) return;
	const int32 N = Cactus->Zone.Num();
	Zona = (Z % N + N) % N;
	Indice = INDEX_NONE;
	Attesa = FMath::Max(Attesa, 0.35f);
}

void ADetenuto::CambiaMano(bool bApri)
{
	if (bApri && NellaMano.Num() == 0) { Dice(TEXT("Nessuna spina nella mano")); return; }
	if (const FSpina* S = Scelta()) Colora(*S, false);
	bMano = bApri;
	Indice = INDEX_NONE;
	Attesa = FMath::Max(Attesa, 0.35f);
	if (bApri) Dice(TEXT("Stesso gesto: togli le spine dalla mano"));
}

// ---------------------------------------------------------------- il gesto

TArray<FSpina>* ADetenuto::Elenco()
{
	return bMano ? &NellaMano : Cactus.IsValid() ? &Cactus->Spine : nullptr;
}

const FSpina* ADetenuto::Scelta() const
{
	const TArray<FSpina>* E = const_cast<ADetenuto*>(this)->Elenco();
	return E && E->IsValidIndex(Indice) ? &(*E)[Indice] : nullptr;
}

bool ADetenuto::Bersaglio(const FSpina& S) const
{
	return !S.bTolta && (bMano || S.Zona == Zona);
}

bool ADetenuto::PuntoSpina(const FSpina& S, FVector2D& Fuori) const
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || !S.Mesh) return false;
	// a meta' della spina, dove si pinza
	return PC->ProjectWorldLocationToScreen(S.Mesh->GetComponentLocation(), Fuori, true);
}

float ADetenuto::Ritmo() const
{
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	return FMath::Min(1.f + Perfetti * P->RitmoPerPerfetto, FMath::Max(1.f, P->RitmoMassimo));
}

int32 ADetenuto::Premio() const
{
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	return FMath::Min(1 + Perfetti / P->Salto(), P->Tetto());
}

float ADetenuto::ZonaOra(const FSpina& S) const
{
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	// quando ti togli le spine dalla mano la zona resta intera: devi poterne uscire
	return P->Zona(S.Taglia) * (bMano ? 1.f : FMath::Max(0.4f, 1.f - NellaMano.Num() * P->StringePerPuntura));
}

bool ADetenuto::Cursore(FVector2D& Parte) const
{
	if (bAuto) { Parte = AutoCursore; return true; }
	const APlayerController* PC = Cast<APlayerController>(GetController());
	float X, Y; int32 L = 0, A = 0;
	if (!PC || !PC->GetMousePosition(X, Y)) return false;
	PC->GetViewportSize(L, A);
	if (L < 1 || A < 1) return false;
	Parte = FVector2D(X / L, Y / A);
	return true;
}

void ADetenuto::Colora(const FSpina& S, bool bScelta) const
{
	if (!S.Mat) return;
	S.Mat->SetVectorParameterValue(TEXT("Color"), bScelta ? Acceso : Osso);
	S.Mat->SetScalarParameterValue(TEXT("Luce"), bScelta ? 0.6f : 0.f);
}

void ADetenuto::SceglieSpina()
{
	TArray<FSpina>* E = Elenco();
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!E || !PC) return;
	FVector2D Q(0.5, 0.5);
	Cursore(Q);
	int32 L = 0, A = 0;
	PC->GetViewportSize(L, A);
	const float X = Q.X * L, Y = Q.Y * A;
	int32 Nuovo = INDEX_NONE;
	float Meglio = BIG_NUMBER;
	for (int32 I = 0; I < E->Num(); ++I)
	{
		FVector2D P;
		if (!Bersaglio((*E)[I]) || !PuntoSpina((*E)[I], P)) continue;
		// un piccolo vantaggio a quella gia' scelta, cosi' non sfarfalla
		const float D = FVector2D::Distance(P, FVector2D(X, Y)) - (I == Indice ? 10.f : 0.f);
		if (D < Meglio) { Meglio = D; Nuovo = I; }
	}
	if (Nuovo != Indice)
	{
		if (E->IsValidIndex(Indice)) Colora((*E)[Indice], false);
		Indice = Nuovo;
		if (E->IsValidIndex(Indice)) Colora((*E)[Indice], true);
	}
}

void ADetenuto::Lavora(float Dt)
{
	if (!Cactus.IsValid()) { Esci(); return; }
	SecondiLavoro += Dt;
	Attesa = FMath::Max(0.f, Attesa - Dt);

	if (!bPreme)
	{
		if (AppenaPremuto(EKeys::RightMouseButton) || AppenaPremuto(EKeys::S)) { Esci(); return; }
		if (!bMano && AppenaPremuto(EKeys::D)) VaiAZona(Zona + 1);
		if (!bMano && AppenaPremuto(EKeys::A)) VaiAZona(Zona - 1);
		if (AppenaPremuto(EKeys::Q)) CambiaMano(!bMano);
		SceglieSpina();
	}

	TArray<FSpina>* E = Elenco();
	if (!E || !E->IsValidIndex(Indice)) { bPreme = false; bInCoda = false; return; }
	FSpina& S = (*E)[Indice];

	// il clic risponde sempre, anche con le scritte a schermo. Solo mentre la camera si sposta resta in coda, e parte appena arriva
	const bool bPronta = Attesa <= 0.f && Miscela > 0.9f;
	if (AppenaPremuto(EKeys::LeftMouseButton)) bInCoda = true;
	else if (!Premuto(EKeys::LeftMouseButton)) bInCoda = false;
	if (!bPreme && bInCoda && bPronta)
	{
		bInCoda = false;
		if (!bMano && NellaMano.Num() >= ManoPiena)
		{
			Dice(TEXT("La mano è piena di spine: premi Q e toglile"));
			Suona(TEXT("presto"), 0.6f, 0.8f);
			return;
		}
		bPreme = true;
		Riempito = 0.f;
		IndiceMolla = INDEX_NONE;
		if (Tensione) { Tensione->SetPitchMultiplier(0.8f); Tensione->Play(); }
		return;
	}
	if (!bPreme) return;

	const UParametriSpina* P = GetDefault<UParametriSpina>();
	Riempito = FMath::Min(1.f, Riempito + Dt * Ritmo() / P->Tempo(S.Taglia));
	if (Tensione) Tensione->SetPitchMultiplier((0.8f + Riempito * 0.9f) * (1.f + 0.06f * (Premio() - 1)));
	// la spina esce un poco e trema sempre di piu'
	const float Forza = FMath::Square(Riempito);
	const FVector Trema(FMath::Sin(Tempo * 71.f), FMath::Sin(Tempo * 83.f + 1.f), FMath::Sin(Tempo * 97.f + 2.f));
	if (!bMano) ACactusProva::Posa(S, Riempito * S.Lunghezza * 0.22f, Trema * 0.05f * Forza);
	if (!Premuto(EKeys::LeftMouseButton) || Riempito >= 1.f) Rilascia();
}

void ADetenuto::Rilascia()
{
	bPreme = false;
	if (Tensione) Tensione->Stop();
	TArray<FSpina>* E = Elenco();
	if (!E || !E->IsValidIndex(Indice)) return;
	FSpina& S = (*E)[Indice];
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	const float Meta = ZonaOra(S) * 0.5f;
	const int32 PremioPrima = Premio();
	const float Scarto = Riempito - S.Centro;
	FVector2D Punto(0, 0);
	PuntoSpina(S, Punto);
	Lampo = 1.f;

	if (Scarto < -Meta)
	{
		UltimoEsito = EEsito::Presto;
		++NumPresto;
		Perfetti = FMath::Max(0, Perfetti - P->Salto());	// un gradino in meno
		if (!bMano) { IndiceMolla = Indice; Molla = 1.f; }
		Suona(TEXT("presto"), 0.8f, FMath::FRandRange(0.94f, 1.06f));
		Scritte.Add({ PremioPrima > Premio() ? FString::Printf(TEXT("Troppo presto   x%d"), Premio()) : FString(TEXT("Troppo presto")), Punto, Panna });
	}
	else if (Scarto > Meta)
	{
		UltimoEsito = EEsito::Tardi;
		++NumTardi;
		Perfetti = 0;
		Dolore = 1.f;
		Botta = -1.f;
		const int64 Perse = FMath::Min<int64>(Contate, FMath::RoundToInt(P->PersePerPuntura));
		Contate -= Perse;
		Suona(TEXT("strappo"), 1.4f, FMath::FRandRange(0.94f, 1.06f));
		Scritte.Add({ Perse > 0 ? FString::Printf(TEXT("AHI!  -%lld"), Perse) : FString(TEXT("AHI!")), Punto, Rosso, 0.f, 44.f });
		Scoppi.Add({ Punto, Rosso, 1.6f });
		Strappata(S);
	}
	else
	{
		const bool bP = FMath::Abs(Scarto) <= Meta * P->PartePerfetta;
		UltimoEsito = bP ? EEsito::Perfetto : EEsito::Giusto;
		// la giusta tiene la serie, la perfetta la fa salire
		if (bP) { ++NumPerfette; Perfetti = FMath::Min(Perfetti + 1, P->Salto() * (P->Tetto() - 1)); } else ++NumGiuste;
		const int32 V = bMano ? 1 : P->Valore(S.Taglia) * Premio();
		Contate += V;
		Suona(bP ? TEXT("perfetta") : TEXT("giusta"), bP ? 1.2f : 0.75f, bP ? 1.f + 0.05f * FMath::Min(Perfetti, 12) : FMath::FRandRange(0.95f, 1.05f));
		Scritte.Add({ FString::Printf(TEXT("+%d%s"), V, bP ? TEXT("  Perfetta!") : TEXT("")), Punto, bP ? Oro : Verde, 0.f, bP ? 30.f + 5.f * Premio() : 24.f });
		Scoppi.Add({ Punto, bP ? Oro : Verde, bP ? 0.9f + 0.15f * Premio() : 0.45f });
		if (bP) Botta = 0.6f + 0.1f * Premio();
		if (Premio() > PremioPrima)
		{
			Suona(TEXT("serie"), 1.2f, 1.f + 0.12f * (Premio() - 2));
			Dice(FString::Printf(TEXT("PREMIO x%d!"), Premio()));
		}
		Riuscita(S, bP);
	}
}

void ADetenuto::Riuscita(FSpina& S, bool bPerfetta)
{
	ManoLibera = 1.f;
	Colora(S, false);
	FSpinaInVolo V;
	V.Mesh = S.Mesh;
	V.Mesh->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	V.Vel = S.Dir * 130.f - Camera->GetForwardVector() * 60.f + Camera->GetRightVector() * FMath::FRandRange(20.f, 90.f) + FVector(0, 0, 160.f);
	V.Giro = FRotator(FMath::FRandRange(-500.f, 500.f), FMath::FRandRange(-300.f, 300.f), 0.f);
	InVolo.Add(V);

	if (bMano)
	{
		NellaMano.RemoveAt(Indice);
		Indice = INDEX_NONE;
		if (NellaMano.Num() == 0) { bMano = false; Dice(TEXT("Mano libera")); }
		return;
	}
	S.bTolta = true;
	S.Mesh = nullptr;
	Indice = INDEX_NONE;
	if (Cactus->Rimaste(Zona) > 0) return;
	Suona(TEXT("pulito"));
	for (int32 I = 1; I < Cactus->Zone.Num(); ++I)
	{
		if (Cactus->Rimaste((Zona + I) % Cactus->Zone.Num()) > 0)
		{
			Dice(TEXT("Ramo pulito! Avanti il prossimo"));
			VaiAZona(Zona + I);
			return;
		}
	}
	Dice(TEXT("Cactus pulito!"));
	Esci();
}

void ADetenuto::Strappata(FSpina& S)
{
	ManoLibera = 1.f;
	Colora(S, false);
	if (bMano) return;	// resta dov'e': si riprova
	S.bTolta = true;
	FSpina N = S;
	N.bTolta = false;	// nella mano torna una spina da togliere
	S.Mesh = nullptr;
	S.Mat = nullptr;
	const FTransform& T = PostiMano[NellaMano.Num() % PostiMano.Num()];
	N.Mesh->SetUsingAbsoluteLocation(false);
	N.Mesh->SetUsingAbsoluteRotation(false);
	N.Mesh->SetUsingAbsoluteScale(false);
	N.Mesh->AttachToComponent(Mano, FAttachmentTransformRules::KeepRelativeTransform);
	const float L = FMath::Min(N.Lunghezza, 7.f);
	N.Mesh->SetRelativeTransform(FTransform(T.GetRotation(), T.GetLocation() + T.GetRotation().GetUpVector() * (L * 0.5f - 0.8f), FVector(0.011f, 0.011f, L / 100.f)));
	NellaMano.Add(N);
	Indice = INDEX_NONE;
	if (NellaMano.Num() == 1) Dice(TEXT("Ti sei punto: la spina resta nella mano. Q per toglierla"));
	if (Cactus->Rimaste(Zona) == 0) VaiAZona(Zona + 1);
	if (Cactus->RimasteTotali() == 0) { Dice(TEXT("Cactus pulito!")); Esci(); }
}

// ---------------------------------------------------------------- camera, mano, spine che volano

void ADetenuto::MuoviCamera(float Dt)
{
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	const FVector Testa = GetActorLocation() + FVector(0, 0, 66.f);
	const FQuat Sguardo = GetControlRotation().Quaternion();
	Miscela = FMath::FInterpConstantTo(Miscela, bLavora ? 1.f : 0.f, Dt, 1.8f);
	if (bLavora && Cactus.IsValid() && Cactus->Zone.IsValidIndex(Zona))
	{
		const FZonaCactus& Z = Cactus->Zone[Zona];
		FVector Dove = Z.Centro + Z.Fuori * P->DistanzaCamera + FVector(0, 0, 14.f);
		FVector2D Q(0.5, 0.5);
		Cursore(Q);
		Q = (Q - FVector2D(0.5, 0.5)) * 2.0;	// da -1 a 1
		if (!bPreme) Occhiata = FMath::Vector2DInterpTo(Occhiata, Q, Dt, 6.f);
		FRotator R = (Z.Centro + FVector(0, 0, 2.f) - Dove).Rotation();
		const FVector Destra = FRotationMatrix(R).GetUnitAxis(EAxis::Y), Su = FRotationMatrix(R).GetUnitAxis(EAxis::Z);
		if (!bMano)
		{
			// la camera scorre con la mano, fino alle ultime spine del ramo
			float Alto = 0.f, Basso = 0.f, Dx = 0.f, Sx = 0.f;
			for (const FSpina& S : Cactus->Spine)
			{
				if (S.Zona != Zona || S.bTolta) continue;
				const FVector V = S.Base + S.Dir * S.Lunghezza * 0.5f - Z.Centro;
				const float U = V | Su, D = V | Destra;
				Alto = FMath::Max(Alto, U); Basso = FMath::Min(Basso, U);
				Dx = FMath::Max(Dx, D); Sx = FMath::Min(Sx, D);
			}
			Dove += Su * 0.65f * (Occhiata.Y < 0 ? -Occhiata.Y * Alto : Occhiata.Y * Basso);
			Dove += Destra * 0.5f * (Occhiata.X > 0 ? Occhiata.X * Dx : -Occhiata.X * Sx);
			// e in ogni caso il cerchio della spina scelta deve starci tutto
			if (const FSpina* S = Scelta())
			{
				int32 L = 16, A = 9;
				if (const APlayerController* PC = Cast<APlayerController>(GetController())) PC->GetViewportSize(L, A);
				const FVector V = S->Base + S->Dir * S->Lunghezza * 0.5f - Dove;
				const float Fondo = FMath::Max(20.f, V | R.Vector());
				const float Largo = Fondo * FMath::Tan(FMath::DegreesToRadians(28.f)), Mezzo = Largo * A / FMath::Max(1, L);
				const float U = V | Su, D = V | Destra;
				Dove += Su * (U - FMath::Clamp(U, -0.6f * Mezzo, 0.5f * Mezzo));
				Dove += Destra * (D - FMath::Clamp(D, -0.7f * Largo, 0.7f * Largo));
			}
			Dove.Z = FMath::Max(Dove.Z, 14.0);
		}
		R.Yaw += Occhiata.X * 1.5f;
		R.Pitch -= Occhiata.Y * 1.f;
		const float K = 1.f - FMath::Exp(-7.f * Dt);
		Posto.SetLocation(FMath::Lerp(Posto.GetLocation(), Dove, K));
		Posto.SetRotation(FQuat::Slerp(Posto.GetRotation(), R.Quaternion(), K));
	}
	const float M = FMath::SmoothStep(0.f, 1.f, Miscela);
	FQuat R = FQuat::Slerp(Sguardo, Posto.GetRotation(), M);
	if (Dolore > 0.f) R = R * FRotator(FMath::Sin(Tempo * 60.f) * Dolore * Dolore * 2.4f, FMath::Sin(Tempo * 47.f) * Dolore * Dolore * 2.4f, FMath::Sin(Tempo * 39.f) * Dolore * Dolore * 2.f).Quaternion();
	Camera->SetWorldLocationAndRotation(FMath::Lerp(Testa, Posto.GetLocation(), M), R);
	// mentre tiri, l'inquadratura si stringe appena
	const float Voluto = FMath::Lerp(90.f, 62.f - (bPreme ? 5.f * Riempito : 0.f), M);
	Camera->SetFieldOfView(FMath::FInterpTo(Camera->FieldOfView, Voluto - Botta * 7.f * M, Dt, 14.f));
}

void ADetenuto::FaiMano()
{
	// Spazio della mano: X in avanti, Y a destra, Z in alto; nell'origine si toccano pollice e indice.
	auto T = [this](FVector A, FVector B, float R, const FLinearColor& C) { ACactusProva::Tubo(this, Mano, A, B, R, C, false); };
	T({ 0, 0.6f, 0.9f }, { -0.6f, 2.6f, 3.6f }, 1.05f, Pelle);			// indice
	T({ -0.6f, 2.6f, 3.6f }, { -2.0f, 6.4f, 3.4f }, 1.2f, Pelle);
	T({ 0, 0.6f, -0.9f }, { -1.2f, 3.4f, -2.4f }, 1.15f, Pelle);		// pollice
	T({ -1.2f, 3.4f, -2.4f }, { -3.0f, 7.2f, -2.6f }, 1.4f, Pelle);
	T({ -0.4f, 4.4f, 8.0f }, { -2.4f, 7.4f, 4.0f }, 1.1f, Pelle);		// le altre tre dita, aperte
	T({ -1.4f, 6.8f, 9.4f }, { -3.0f, 8.8f, 4.2f }, 1.1f, Pelle);
	T({ -2.8f, 9.2f, 9.4f }, { -3.8f, 10.2f, 4.0f }, 1.0f, Pelle);
	T({ -2.6f, 7.6f, 2.0f }, { -4.6f, 11.0f, -2.2f }, 3.1f, Pelle);	// palmo
	T({ -3.6f, 9.4f, 1.6f }, { -5.2f, 12.0f, -2.6f }, 2.9f, Pelle);
	const FVector Polso(-6.0f, 13.0f, -5.0f), Lungo = FVector(-0.32f, 0.62f, -0.72f).GetSafeNormal();
	T(Polso, Polso + Lungo * 4.4f, 2.5f, Pelle);						// moncone, corto
	ACactusProva::Pezzo(this, Mano, TEXT("Cylinder"), FTransform(FRotationMatrix::MakeFromZ(Lungo).ToQuat(), Polso + Lungo * 1.9f, FVector(0.066f, 0.066f, 0.026f)), Ferro, false);
	for (int32 I = 0; I < 3; ++I)										// tre anelli di catena
	{
		const FVector A = Polso + Lungo * 1.9f + FVector(0.6f, 0.4f, -3.4f - I * 1.7f);
		T(A, A + FVector(I % 2 ? 0.5f : 0.f, I % 2 ? 0.f : 0.5f, -1.3f), 0.42f, Ferro);
	}
	auto Pt = [this](FVector D, FVector V) { PostiMano.Add(FTransform(FRotationMatrix::MakeFromZ(V).ToQuat(), D)); };
	Pt({ -3.6f, 6.0f, 2.0f }, { -0.9f, -0.5f, 0.5f });
	Pt({ -6.4f, 9.0f, -1.0f }, { -0.9f, -0.5f, 0.1f });
	Pt({ -3.2f, 5.0f, 4.0f }, { -0.7f, -0.4f, 0.8f });
	Pt({ -4.2f, 6.2f, -2.8f }, { -0.8f, -0.5f, -0.4f });
	Pt({ -6.6f, 11.0f, 1.0f }, { -0.8f, 0.2f, 0.6f });
	Pt({ -3.4f, 8.4f, 6.4f }, { -0.9f, 0.1f, 0.5f });
}

void ADetenuto::MuoviMano(float Dt)
{
	ManoLibera = FMath::Max(0.f, ManoLibera - Dt * 4.5f);
	// a riposo, in basso a destra, con un passo leggero
	const float Passo = FMath::Min(1.f, GetVelocity().Size2D() / 300.f);
	FVector Dove(38.f, 13.f, -13.f + FMath::Sin(Tempo * 9.f) * 0.7f * Passo);
	FQuat Giro = FRotator(8.f, -10.f, 0.f).Quaternion();
	float Scala = 1.f, Veloce = 9.f;
	const FSpina* S = Scelta();
	if (bLavora && bMano)
	{
		Dove = FVector(40.f, -7.f, 0.f);
		Giro = FRotator(0.f, 12.f, 0.f).Quaternion();
	}
	else if (bLavora && S && S->Mesh && Miscela > 0.5f)
	{
		const FVector Presa = S->Mesh->GetComponentLocation() + S->Dir * S->Lunghezza * 0.12f;
		Dove = Camera->GetComponentTransform().InverseTransformPosition(Presa);
		Dove += FVector(-14.f, 9.f, -5.f) * FMath::Square(ManoLibera);
		Dove += FVector(-16.f, 10.f, -9.f) * FMath::Square(Dolore);	// la mano scappa via dal dolore
		// piu' spine ha dentro, piu' trema
		Dove += FVector(0.f, FMath::Sin(Tempo * 31.f), FMath::Sin(Tempo * 37.f + 1.f)) * 0.09f * NellaMano.Num();
		if (!bPreme) Dove += FVector(-2.f, 1.8f, -0.6f);		// le dita aspettano appena staccate
		Giro = FRotator(0.f, bPreme ? -5.f * Riempito : 0.f, bPreme ? 4.f * Riempito : 0.f).Quaternion();
		Scala = 0.85f;
		Veloce = 20.f;
	}
	const float K = 1.f - FMath::Exp(-Veloce * Dt);
	Mano->SetRelativeLocation(FMath::Lerp(Mano->GetRelativeLocation(), Dove, K));
	Mano->SetRelativeRotation(FQuat::Slerp(Mano->GetRelativeRotation().Quaternion(), Giro, K));
	Mano->SetRelativeScale3D(FVector(FMath::FInterpTo(Mano->GetRelativeScale3D().X, Scala, Dt, 9.f)));

	// la spina lasciata presto torna indietro vibrando
	if (Molla > 0.f && Cactus.IsValid() && Cactus->Spine.IsValidIndex(IndiceMolla) && !(bPreme && Indice == IndiceMolla))
	{
		Molla = FMath::Max(0.f, Molla - Dt * 2.5f);
		const FSpina& V = Cactus->Spine[IndiceMolla];
		if (!V.bTolta) ACactusProva::Posa(V, 0.f, Camera->GetRightVector() * FMath::Sin(Tempo * 55.f) * 0.22f * Molla * Molla);
	}
}

void ADetenuto::MuoviVolanti(float Dt)
{
	for (FSpinaInVolo& V : InVolo)
	{
		if (V.bFerma || !V.Mesh) continue;
		V.Vel.Z -= 700.f * Dt;
		const FVector P = V.Mesh->GetComponentLocation() + V.Vel * Dt;
		V.Mesh->SetWorldLocationAndRotation(P, V.Mesh->GetComponentRotation() + V.Giro * Dt);
		if (P.Z < 0.6f)
		{
			// resta distesa sulla sabbia: il mucchietto si vede crescere
			V.bFerma = true;
			V.Mesh->SetWorldLocationAndRotation(FVector(P.X, P.Y, 0.5f), FRotator(88.f, FMath::FRandRange(0.f, 360.f), 0.f));
		}
	}
}

void ADetenuto::Pannello()
{
	if (AppenaPremuto(EKeys::Tab))
	{
		bPannello = !bPannello;
		// chiudendo si salva in Config/DefaultGame.ini
		if (!bPannello) GetMutableDefault<UParametriSpina>()->TryUpdateDefaultConfigFile();
	}
	if (!bPannello) return;
	const TArray<UParametriSpina::FVoce>& V = UParametriSpina::Voci();
	if (AppenaPremuto(EKeys::Down)) VocePannello = (VocePannello + 1) % V.Num();
	if (AppenaPremuto(EKeys::Up)) VocePannello = (VocePannello + V.Num() - 1) % V.Num();
	const float Verso = (AppenaPremuto(EKeys::Right) ? 1.f : 0.f) - (AppenaPremuto(EKeys::Left) ? 1.f : 0.f);
	if (Verso != 0.f)
	{
		float& X = GetMutableDefault<UParametriSpina>()->*(V[VocePannello].Campo);
		X = FMath::Clamp(X + Verso * V[VocePannello].Passo, V[VocePannello].Min, V[VocePannello].Max);
	}
}

void ADetenuto::Suona(FName Nome, float Volume, float Tono)
{
	if (const TObjectPtr<USoundBase>* S = Suoni.Find(Nome)) UGameplayStatics::PlaySound2D(this, *S, Volume, Tono);
}

// ---------------------------------------------------------------- prova automatica

FString ADetenuto::CartellaProve() const
{
	return FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../08_test/screenshot/prototipo_spina"));
}

void ADetenuto::Foto(const FString& Nome) const
{
	FScreenshotRequest::RequestScreenshot(CartellaProve() / Nome + TEXT(".png"), true, false);
}

void ADetenuto::Verifica(bool bOk, const FString& Cosa)
{
	AutoErrori += bOk ? 0 : 1;
	AutoRighe.Add(FString::Printf(TEXT("%s  %s"), bOk ? TEXT("OK    ") : TEXT("ERRORE"), *Cosa));
	UE_LOG(LogTemp, Display, TEXT("PROVA %s"), *AutoRighe.Last());
}

void ADetenuto::Auto(float Dt)
{
	AutoTempo += Dt;
	auto Avanti = [this]() { ++AutoPasso; AutoTempo = 0.f; bAutoFoto = false; };
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	// colpi in programma: quanto lontano dal centro della zona rilasciare (in mezze zone) e che esito aspettarsi
	struct FColpo { float Scarto; EEsito Atteso; const TCHAR* Foto; };
	static const FColpo Colpi[] = {
		{ 0.f, EEsito::Perfetto, TEXT("03_tieni_premuto") }, { 0.75f, EEsito::Giusto, nullptr }, { -2.5f, EEsito::Presto, nullptr },
		{ 1.5f, EEsito::Tardi, nullptr }, { 0.f, EEsito::Perfetto, nullptr }, { 0.f, EEsito::Perfetto, nullptr }, { 0.f, EEsito::Perfetto, nullptr } };

	switch (AutoPasso)
	{
	case 0:	// davanti al primo cactus
		if (AutoTempo > 6.f)
		{
			Foto(TEXT("01_arrivo"));
			Avanti();
		}
		break;
	case 1:
		if (AutoTempo > 0.6f)
		{
			Verifica(Vicino.IsValid(), TEXT("il cactus davanti si puo' scegliere"));
			if (Vicino.IsValid()) { bAutoGiu = true; Avanti(); }
			else AutoPasso = 90;
		}
		break;
	case 2:
		bAutoGiu = false;
		if (AutoTempo > 1.6f)
		{
			Verifica(bLavora && Miscela > 0.99f && Scelta() != nullptr, TEXT("la camera arriva sul ramo e una spina e' scelta"));
			Foto(TEXT("02_ramo"));
			Avanti();
		}
		break;
	case 3:	// i colpi, uno per uno
	{
		if (AutoColpo >= UE_ARRAY_COUNT(Colpi))
		{
			// il cursore va ai quattro bordi, su ogni ramo: il cerchio deve restare tutto nello schermo
			static const FVector2D Bordi[] = { { 0.5, 0.03 }, { 0.03, 0.5 }, { 0.97, 0.5 }, { 0.5, 0.97 } };
			AutoCursore = Bordi[AutoPunta % 4];
			if (AutoTempo > 1.3f)
			{
				const FSpina* S = Scelta();
				FVector2D C(0, 0);
				int32 L = 1, A = 1;
				if (APlayerController* PC = Cast<APlayerController>(GetController())) PC->GetViewportSize(L, A);
				const float R = P->RaggioCerchio * 1.3f * A / 900.f;
				const bool bDentro = S && PuntoSpina(*S, C) && C.X > R && C.Y > R && C.X < L - R && C.Y < A - R;
				Verifica(bDentro, FString::Printf(TEXT("ramo %d, bordo %d: cerchio intero (%.0f, %.0f)"), Zona + 1, AutoPunta % 4 + 1, C.X, C.Y));
				if (AutoPunta == 0) Foto(TEXT("08_spina_in_alto"));
				AutoTempo = 0.f;
				if (++AutoPunta % 4 == 0) VaiAZona(Zona + 1);
				if (AutoPunta >= 4 * Cactus->Zone.Num()) { AutoCursore = FVector2D(0.5, 0.5); Avanti(); }
			}
			break;
		}
		const FColpo& C = Colpi[AutoColpo];
		const FSpina* S = Scelta();
		// dopo la puntura e dopo la prima perfetta che la segue si riclicca al fotogramma dopo, con la scritta ancora a schermo
		const bool bSubito = AutoColpo == 4 || AutoColpo == 5;
		if (bSubito && bAutoGiu && !bAutoVisto && AutoTempo > 0.f)
		{
			bAutoVisto = true;
			Verifica(bPreme && Scritte.Num() > 0, FString::Printf(TEXT("clic subito dopo il colpo %d, con la scritta a schermo"), AutoColpo));
		}
		if (!bAutoGiu && !bPreme && Attesa <= 0.f && S && (bSubito || AutoTempo > 0.5f)) { bAutoGiu = true; AutoTempo = 0.f; break; }
		if (bPreme && S)
		{
			const float Meta = ZonaOra(*S) * 0.5f;
			const float Voluto = FMath::Min(0.985f, S->Centro + C.Scarto * Meta);
			if (C.Foto && !bAutoFoto && Riempito > 0.45f) { bAutoFoto = true; Foto(C.Foto); }
			const float Passo = Dt * Ritmo() / P->Tempo(S->Taglia);
			if (Riempito + Passo * 1.5f >= Voluto)
			{
				const int64 Prima = Contate;
				const int32 Pun = Punture(), Val = P->Valore(S->Taglia);
				Riempito = Voluto;
				bAutoGiu = false;
				Rilascia();
				const bool bPreso = C.Atteso == EEsito::Giusto || C.Atteso == EEsito::Perfetto;
				Verifica(UltimoEsito == C.Atteso && Contate - Prima == (bPreso ? Val * Premio() : C.Atteso == EEsito::Tardi ? -FMath::Min<int64>(Prima, FMath::RoundToInt(P->PersePerPuntura)) : 0) && Punture() - Pun == (C.Atteso == EEsito::Tardi ? 1 : 0),
					FString::Printf(TEXT("colpo %d: esito %d (atteso %d), spine %lld, punture %d"), AutoColpo + 1, (int32)UltimoEsito, (int32)C.Atteso, Contate, Punture()));
				if (C.Atteso == EEsito::Tardi) Foto(TEXT("04_puntura"));
				if (AutoColpo == 6) { Foto(TEXT("05_perfetta")); Verifica(Premio() == 2, TEXT("tre perfette di fila: premio x2")); }
				++AutoColpo;
				bAutoVisto = false;
				AutoTempo = 0.f;
			}
		}
		if (AutoTempo > 8.f) { Verifica(false, TEXT("un colpo non e' partito")); AutoPasso = 90; }
		break;
	}
	case 4:	// la spina nella mano
		if (AutoTempo > 0.5f && !bMano) { CambiaMano(true); Verifica(bMano, TEXT("si passa alla propria mano")); }
		if (AutoTempo > 1.5f)
		{
			Foto(TEXT("06_mano"));
			Avanti();
		}
		break;
	case 5:
	{
		const FSpina* S = Scelta();
		if (!bPreme && !bAutoGiu && S && Attesa <= 0.f && AutoTempo > 0.4f) { bAutoGiu = true; break; }
		if (bPreme && S && Riempito + 0.03f >= S->Centro)
		{
			Riempito = S->Centro;
			bAutoGiu = false;
			Rilascia();
			Verifica(Punture() == 0 && !bMano && bLavora, TEXT("la spina esce dalla mano e si torna al cactus"));
			Avanti();
		}
		if (AutoTempo > 8.f) { Verifica(false, TEXT("la spina nella mano non si toglie")); AutoPasso = 90; }
		break;
	}
	case 6:	// il resto del cactus, con il ritmo vero ma senza guardare
	{
		const FSpina* S = Scelta();
		if (!bLavora)
		{
			Verifica(Cactus.IsValid() && Cactus->RimasteTotali() == 0, TEXT("ripulito tutto il cactus, la camera torna libera"));
			Avanti();
			break;
		}
		if (!bPreme && !bAutoGiu && S && Attesa <= 0.f) { bAutoGiu = true; break; }
		if (bPreme && S)
		{
			Riempito = S->Centro;
			bAutoGiu = false;
			Rilascia();
		}
		if (AutoTempo > 90.f) { Verifica(false, TEXT("il cactus non finisce")); AutoPasso = 90; }
		break;
	}
	case 7:
		if (AutoTempo > 1.5f)
		{
			bPannello = true;
			Verifica(Miscela < 0.01f, TEXT("si torna a camminare"));
			Avanti();
		}
		break;
	case 8:
		if (AutoTempo > 0.5f) { Foto(TEXT("07_pannello")); Avanti(); }
		break;
	case 9:
		if (AutoTempo > 1.f) AutoPasso = 90;
		break;
	case 90:
	{
		Verifica(AutoErrori == 0, FString::Printf(TEXT("fine prova: %d errori, %lld spine contate"), AutoErrori, Contate));
		FFileHelper::SaveStringArrayToFile(AutoRighe, *(CartellaProve() / TEXT("esito.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		Avanti();
		break;
	}
	case 91:
		if (AutoTempo > 1.5f) FPlatformMisc::RequestExit(false);
		break;
	default: break;
	}
}
