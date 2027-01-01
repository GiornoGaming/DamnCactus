#include "Detenuto.h"
#include "Animale.h"
#include "AnimMano.h"
#include "Interfaccia.h"
#include "Macchinetta.h"
#include "ParametriSpina.h"
#include "Scaffale.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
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
#include "MonetaPosti.inl"

namespace
{
	const FLinearColor Acceso(1.f, 0.42f, 0.05f);
	const FLinearColor Verde(0.45f, 1.f, 0.45f), Oro(1.f, 0.85f, 0.25f), Rosso(1.f, 0.22f, 0.15f), Panna(1.f, 0.95f, 0.85f);
	const float Portata = 330.f;		// distanza a cui si puo' cominciare a lavorare
	const int32 ManoPiena = 6;
	const float TagliaMano = 1.2f;		// la mano rispetto al modello: come nell'anteprima di Blender
	const float Pinza = 0.6f;			// dove si pinza la spina: 0 = base, 1 = punta
	const float Uscita = 1.4f;			// centimetri che la spina esce mentre tiri
	const float Occhi = 38.f;			// gli occhi sopra il centro del corpo: 1,26 m da terra, un po' curvo sui cactus
	const float FinePresa = 0.22f;		// la parte di cerchio in cui le dita si chiudono; dopo, tirano
	const FVector DoveSpasso(55.f, 12.5f, -13.f);	// la mano mentre si passeggia: per_unreal() in riposo.py
	const FQuat GiroSpasso(0.14975, 0.15425, 0.27788, 0.93625);
	const FName Polso(TEXT("hand_r"));
	float Morbido(float X) { return FMath::SmoothStep(0.f, 1.f, X); }
}

ADetenuto::ADetenuto()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;	// la camera si muove dopo il corpo: niente tremolii
	GetCapsuleComponent()->InitCapsuleSize(34.f, 88.f);
	GetCharacterMovement()->MaxWalkSpeed = 320.f;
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
	FaiCannuccia();
	FaiPinzette();
	FaiArnesi();
	for (const TCHAR* N : { TEXT("tensione"), TEXT("giusta"), TEXT("perfetta"), TEXT("presto"), TEXT("strappo"), TEXT("pulito"), TEXT("serie"), TEXT("buca"), TEXT("sorso"), TEXT("vuoto"), TEXT("piega"), TEXT("versa"), TEXT("macchina"), TEXT("rotta"), TEXT("scegli"), TEXT("respiro"), TEXT("cuore"), TEXT("svieni"), TEXT("risveglio"), TEXT("raccogli"), TEXT("pieno") })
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
	bAutoOzio = FParse::Param(FCommandLine::Get(), TEXT("ProvaOzio"));
	bAutoMacchina = FParse::Param(FCommandLine::Get(), TEXT("ProvaMacchinetta"));
	bAutoPinz = FParse::Param(FCommandLine::Get(), TEXT("ProvaPinzette"));
	bAutoSete = FParse::Param(FCommandLine::Get(), TEXT("ProvaSete"));
	bAutoRaccolta = FParse::Param(FCommandLine::Get(), TEXT("ProvaRaccolta"));
	bAutoInterfaccia = FParse::Param(FCommandLine::Get(), TEXT("ProvaInterfaccia"));
#if !UE_BUILD_SHIPPING
	bAutoTrucchi = FParse::Param(FCommandLine::Get(), TEXT("ProvaTrucchi"));
#endif
	bAuto = bAutoTrucchi || bAutoOzio || bAutoMacchina || bAutoPinz || bAutoSete || bAutoRaccolta || bAutoInterfaccia || FParse::Param(FCommandLine::Get(), TEXT("ProvaAuto"));
	// -ProvaBassa: cactus nani, con le spine vicino a terra, per vedere se la mano si alza dalla sabbia
	if (bAuto && FParse::Param(FCommandLine::Get(), TEXT("ProvaBassa"))) for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It) { It->Grandezza = 0.55f; It->Costruisci(); }
	Dice(TEXT("Togli cinque spine e raccoglile da terra: alla macchinetta valgono una cannuccia"));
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
	if (bAuto) return (K == EKeys::LeftMouseButton && bAutoGiu && !bAutoGiuPrima) || (K == EKeys::E && bAutoE) || (K == EKeys::RightMouseButton && bAutoFuori) || (AutoTasto.IsValid() && K == AutoTasto);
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
	if (!Sveglio()) Rinviene(Dt);
	else
	{
		if (!bInventario) { Pannello(); Tasti(); }
		if (AppenaPremuto(EKeys::R) && !bPreme && !bMenu && !bBottega && !bInventario)
		{
			if (Gesti()) Esci();
			for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It) It->Costruisci();
			Dice(TEXT("Le spine sono ricresciute"));
		}
		if (AppenaPremuto(EKeys::F) && !bPreme && !bMenu && !bBottega && !bInventario) BeviRiserva();
		if (bInventario) MuoviInventario();
		else if (AppenaPremuto(EKeys::I) && !bPreme && !bMenu && !bBottega && !bPannello && !bRaccoglie && VistaMenu <= 0.f && Paglia != EPaglia::Beve && Paglia != EPaglia::Sfila) ApriInventario();
		if ((bMenu || bBottega || bInventario || Gesti()) && (bRaccoglie || Accese.Num() > 0)) FineRaccolta();
		if (bInventario) {} else if (bMenu) Menu(Dt); else if (bBottega) Bottega(Dt); else if (Gesti()) Lavora(Dt); else Cammina(Dt);
	}
#if !UE_BUILD_SHIPPING
	Trucchi();
#endif
	bAutoGiuPrima = bAutoGiu;
	MuoviSete(Dt);
	MuoviPaglia(Dt);
	MuoviCamera(Dt);
	MuoviMano(Dt);
	MuoviArnese(Dt);
	MuoviGocce(Dt);
	ScansaSpine(Dt);
	Guarisci(Dt);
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
	Passi();
	const FRotator Verso(0.f, GetControlRotation().Yaw, 0.f);

	// il cactus che si sta guardando da vicino
	Vicino = nullptr;
	float Meglio = Portata;
	for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It)
	{
		const FVector V = It->GetActorLocation() - GetActorLocation();
		const float D = V.Size2D() - 40.f * It->Grandezza;	// dalla buccia, non dal centro: ce ne sono di grandi
		if (D < Meglio && FVector::DotProduct(V.GetSafeNormal2D(), Verso.Vector()) > 0.6f && It->DaFare())
		{
			Meglio = D;
			Vicino = *It;
		}
	}
	// chi vende, se gli si e' davanti e lo si guarda
	Mercante = nullptr;
	for (TActorIterator<AAnimale> It(GetWorld()); It; ++It)
		if (It->PuoIncontrare(GetActorLocation()) && FVector::DotProduct((It->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(), Verso.Vector()) > 0.6f) Mercante = *It;
	Macchina = nullptr;
	for (TActorIterator<AMacchinetta> It(GetWorld()); It; ++It) if (It->PuoUsare(GetActorLocation(), Verso.Vector())) Macchina = *It;
	// se si guardano le spine a terra il clic le raccoglie; altrimenti sceglie il cactus
	const bool bTerra = Raccogli(Dt);
	if (bRaccoglie) return;
	if (Macchina.IsValid()) { if (AppenaPremuto(EKeys::E)) { ApriMenu(); return; } }
	else if (Mercante.IsValid() && AppenaPremuto(EKeys::E)) { ApriBottega(); return; }
	if (AppenaPremuto(EKeys::Q)) CambiaMano(true);
	else if (!bTerra && Vicino.IsValid() && AppenaPremuto(EKeys::LeftMouseButton)) Entra(Vicino.Get());
}

void ADetenuto::Passi()
{
	const FRotator Verso(0.f, GetControlRotation().Yaw, 0.f);
	const float Avanti = (Premuto(EKeys::W) ? 1.f : 0.f) - (Premuto(EKeys::S) ? 1.f : 0.f) + (bAuto ? AutoAvanti : 0);
	const float Lato = (Premuto(EKeys::D) ? 1.f : 0.f) - (Premuto(EKeys::A) ? 1.f : 0.f);
	AddMovementInput(Verso.Vector(), Avanti);
	AddMovementInput(FRotationMatrix(Verso).GetUnitAxis(EAxis::Y), Lato);
}

/** Libero = il mouse muove il puntino e sceglie le spine; altrimenti gira la vista */
void ADetenuto::Puntatore(bool bLibero)
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || PC->bShowMouseCursor == bLibero) return;
	PC->bShowMouseCursor = bLibero;
	if (!bLibero) { PC->SetInputMode(FInputModeGameOnly()); return; }
	PC->CurrentMouseCursor = EMouseCursor::None;	// il puntino lo disegna l'interfaccia
	FInputModeGameAndUI M;
	M.SetHideCursorDuringCapture(false);
	M.SetLockMouseToViewportBehavior(EMouseLockMode::LockAlways);
	PC->SetInputMode(M);
	CentraMouse();
}

void ADetenuto::CentraMouse()
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	int32 L = 0, A = 0;
	if (bAuto) { AutoCursore = FVector2D(0.5, 0.5); return; }
	if (!PC) return;
	PC->GetViewportSize(L, A);
	PC->SetMouseLocation(L / 2, A / 2);
}

void ADetenuto::Entra(ACactusProva* C)
{
	Cactus = C;
	Macchina = nullptr;
	bLavora = true;
	bMano = false;
	Indice = INDEX_NONE;
	Attesa = 0.f;
	GetCharacterMovement()->StopMovementImmediately();
	// la zona piu' vicina a chi guarda, fra quelle con ancora spine o acqua
	int32 Migliore = 0;
	float D = BIG_NUMBER;
	for (int32 I = 0; I < C->Zone.Num(); ++I)
	{
		const float Q = FVector::DistSquared(C->Zone[I].Centro + C->Zone[I].Fuori * 60.f, Camera->GetComponentLocation());
		if (C->DaFare(I) && Q < D) { D = Q; Migliore = I; }
	}
	Zona = Migliore;
	VistaPer = UltimaStriscia = INDEX_NONE;
	Occhiata = VistaVel = FVector2D::ZeroVector;
	MiraVel = FVector::ZeroVector;
	if (C->Zone.IsValidIndex(Zona))
	{
		// si comincia dalla parte da cui si arriva: meno strada per la camera
		const FRotator Da = (Camera->GetComponentLocation() - C->Zone[Zona].Centro).Rotation();
		const float Fronte = C->Zone[Zona].Fuori.Rotation().Yaw, Calmo = GetDefault<UParametriSpina>()->Calmo();
		Vista = VistaMeta = FVector2D(Fronte + Calmo * FMath::Clamp(FMath::FindDeltaAngleDegrees(Fronte, Da.Yaw), -70.f, 70.f), FMath::Lerp(10.f, FMath::Clamp(Da.Pitch, 0.f, 35.f), Calmo));
		Mira = MiraMeta = C->Zone[Zona].Centro;
	}
	Puntatore(true);
	Dice(TEXT("Tieni premuto e rilascia sulla zona accesa: il centro è perfetto"));
}

void ADetenuto::Esci()
{
	if (Tensione) Tensione->Stop();
	bPreme = false;
	bInCoda = false;
	bMano = false;
	bLavora = false;
	if (Cactus.IsValid()) for (FSpina& S : Cactus->Spine)
	{
		Colora(S, false);
		if (!S.bTolta && !S.Piega.IsZero()) { S.Piega = FVector::ZeroVector; ACactusProva::Posa(S, 0.f); }
	}
	for (const FSpina& S : NellaMano) Colora(S, false);
	Indice = INDEX_NONE;
	Puntatore(false);
	if (const int64 N = ATerra(false); N > 0 && Sveglio()) Dice(FString::Printf(TEXT("%lld %s a terra: guardale e tieni premuto per raccoglierle"), N, N == 1 ? TEXT("spina") : TEXT("spine")));
}

void ADetenuto::VaiAZona(int32 Z)
{
	if (!Cactus.IsValid() || Cactus->Zone.Num() == 0) return;
	const int32 N = FMath::Max(1, Cactus->Limite());
	Zona = (Z % N + N) % N;
	Indice = UltimaStriscia = INDEX_NONE;
	CentraMouse();
	Attesa = FMath::Max(Attesa, 0.35f);
}

void ADetenuto::CambiaMano(bool bApri)
{
	if (bApri && NellaMano.Num() == 0) { Dice(TEXT("Nessuna spina nella mano")); return; }
	if (const FSpina* S = Scelta()) Colora(*S, false);
	bMano = bApri;
	Puntatore(Gesti());
	Indice = INDEX_NONE;
	Attesa = FMath::Max(Attesa, bPinz ? 0.65f : 0.35f);	// il tempo di mettere via le pinzette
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
	// su un rametto pulito si sceglie dove infilare la cannuccia: dove prima c'era una spina
	return bMano ? !S.bTolta : S.Zona == Zona && S.bTolta == Cactus->DaBere(Zona);
}

bool ADetenuto::PuntoSpina(const FSpina& S, FVector2D& Fuori) const
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (PC && S.bTolta && Cactus.IsValid()) return PagliaPronta() && PC->ProjectWorldLocationToScreen(S.Base + Cactus->Normale(S) * 0.5f, Fuori, true);
	if (!PC || !S.Mesh) return false;
	// dove si pinza
	return PC->ProjectWorldLocationToScreen(ACactusProva::Punto(S.Mesh, 0.5f), Fuori, true);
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
	if (S.bTolta) return P->ZonaCannuccia;
	// quando ti togli le spine dalla mano la zona resta intera: devi poterne uscire. Con la gola secca la mano trema
	return P->Zona(S.Taglia) * (bPinz && !bMano ? P->ZonaPinzette : 1.f) * (bMano || AcquaMeta > 0.f ? 1.f : 0.7f) * (bMano ? 1.f : FMath::Max(0.4f, 1.f - NellaMano.Num() * P->StringePerPuntura));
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
	if (!S.Mesh) return;
	// il materiale suo la spina lo riceve solo quando serve: sono quasi quattrocento per cactus
	UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(S.Mesh->GetMaterial(0));
	if (!M && !bScelta) return;
	if (!M) M = S.Mesh->CreateAndSetMaterialInstanceDynamic(0);
	if (!M) return;
	M->SetVectorParameterValue(TEXT("Color"), Acceso);
	M->SetScalarParameterValue(TEXT("Luce"), bScelta ? 0.6f : 0.f);
}

/** La spina dopo: la prossima sulla stessa costa, poi la costa accanto cominciando dal capo piu' vicino */
int32 ADetenuto::Successiva(const TArray<FSpina>& E)
{
	int32 Meglio = INDEX_NONE;
	double D = BIG_NUMBER;
	auto Cerca = [&](TFunctionRef<double(const FSpina&)> Costo)	// il costo piu' basso; negativo = scartata
	{
		Meglio = INDEX_NONE; D = BIG_NUMBER;
		for (int32 I = 0; I < E.Num(); ++I) if (Bersaglio(E[I])) { const double C = Costo(E[I]); if (C >= 0.0 && C < D) { D = C; Meglio = I; } }
		return Meglio != INDEX_NONE;
	};
	if (UltimaStriscia == INDEX_NONE)
	{
		// si comincia dal lato da cui si arriva: poi si va in un verso solo, senza un giro lungo a meta'
		const FZonaCactus& Z = Cactus->Zone[Zona];
		const float Lato = FMath::FindDeltaAngleDegrees(Z.Fuori.Rotation().Yaw, (Camera->GetComponentLocation() - Z.Centro).Rotation().Yaw) > 0.f ? -1.f : 1.f;
		if (!Cerca([&](const FSpina& S) { return 2.0 - S.Sul.X * Lato; })) return INDEX_NONE;
		const int32 Costa = E[Meglio].Striscia;
		VersoX = -Lato; VersoY = -1.f;
		Cerca([&](const FSpina& S) { return S.Striscia == Costa ? 2.0 - S.Sul.Y : -1.0; });
		return Meglio;
	}
	for (int32 I = 0; I < 2; ++I, VersoY = -VersoY)
		if (Cerca([&](const FSpina& S) { return S.Striscia == UltimaStriscia ? (S.Sul.Y - UltimaSul.Y) * VersoY : -1.0; })) return Meglio;
	for (int32 I = 0; I < 2; ++I, VersoX = -VersoX)
		if (Cerca([&](const FSpina& S) { return (S.Sul.X - UltimaSul.X) * VersoX; }))
		{
			const int32 Costa = E[Meglio].Striscia;
			double Su = -2.0, Giu = 2.0;
			for (const FSpina& S : E) if (Bersaglio(S) && S.Striscia == Costa) { Su = FMath::Max(Su, S.Sul.Y); Giu = FMath::Min(Giu, S.Sul.Y); }
			VersoY = FMath::Abs(Su - UltimaSul.Y) <= FMath::Abs(UltimaSul.Y - Giu) ? -1.f : 1.f;
			Cerca([&](const FSpina& S) { return S.Striscia == Costa ? 2.0 + S.Sul.Y * VersoY : -1.0; });
			return Meglio;
		}
	return INDEX_NONE;
}

/** Vero se della scelta si occupa il gioco: tolta una spina si passa alla prossima, finche' il mouse resta fermo */
bool ADetenuto::VaDaSola(TArray<FSpina>& E, const FVector2D* Q, const FVector2D& Schermo)
{
	if (GetDefault<UParametriSpina>()->SpinaAutomatica < 0.5f || Cactus->DaBere(Zona)) { bDaSola = bVerticale = false; return false; }
	const bool bNuova = !E.IsValidIndex(Indice) || !Bersaglio(E[Indice]);
	if (bNuova) { bDaSola = true; if (Q) Fermo0 = Fermo1 = *Q; }
	else if (bDaSola && Q)
	{
		// la mano che clicca trema: conta come spostato solo oltre un cinquantesimo dello schermo
		auto Lontano = [&](const FVector2D& Da) { return ((*Q - Da) * Schermo).Size() > Schermo.Y * 0.02; };
		if (Lontano(Fermo0) && Lontano(Fermo1)) bDaSola = false;
	}
	if (!bDaSola) { bVerticale = false; VersoY = -1.f; return false; }
	if (!bNuova) return true;
	const int32 N = Successiva(E);
	if (N == INDEX_NONE) { bDaSola = false; return false; }
	Indice = N;
	const FSpina& S = E[N];
	bVerticale = S.Striscia == UltimaStriscia;
	++AutoSole; AutoCambi += bVerticale ? 0 : 1;
	UltimaStriscia = S.Striscia;
	UltimaSul = S.Sul;
	Colora(S, true);
	// il mouse, che sul cactus non si vede, si porta sulla spina: se lo muovi riparti da qui
	Fermo1 = FVector2D(0.5 + S.Sul.X / 2.3, 0.5 - S.Sul.Y / 2.3);
	Occhiata = (Fermo1 - FVector2D(0.5, 0.5)) * 2.0;
	if (bAuto) AutoCursore = Fermo1;
	else if (APlayerController* PC = Cast<APlayerController>(GetController())) PC->SetMouseLocation(FMath::RoundToInt(Fermo1.X * Schermo.X), FMath::RoundToInt(Fermo1.Y * Schermo.Y));
	return true;
}

void ADetenuto::SceglieSpina()
{
	TArray<FSpina>* E = Elenco();
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!E || !PC) return;
	FVector2D Q(0.5, 0.5);
	const bool bMouse = Cursore(Q);
	int32 L = 0, A = 0;
	PC->GetViewportSize(L, A);
	if (!bMano && Cactus.IsValid() && VaDaSola(*E, bMouse ? &Q : nullptr, FVector2D(L, A))) return;
	const float X = Q.X * L, Y = Q.Y * A;
	int32 Nuovo = INDEX_NONE;
	float Meglio = BIG_NUMBER;
	// sul cactus il mouse scorre sul rametto steso come un foglio: gira la camera e la scelta non cambia
	const FVector2D Foglio((Q.X - 0.5) * 2.3, (0.5 - Q.Y) * 2.3);
	if (!bMano) for (int32 I = 0; I < E->Num(); ++I)
	{
		if (!Bersaglio((*E)[I])) continue;
		const float D = FVector2D::Distance((*E)[I].Sul, Foglio) - (I == Indice ? 0.04f : 0.f);
		if (D < Meglio) { Meglio = D; Nuovo = I; }
	}
	else for (int32 I = 0; I < E->Num(); ++I)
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
	if (!bMano && E->IsValidIndex(Indice)) { UltimaStriscia = (*E)[Indice].Striscia; UltimaSul = (*E)[Indice].Sul; }
}

void ADetenuto::Lavora(float Dt)
{
	if (bLavora && !Cactus.IsValid()) { Esci(); return; }
	if (!bLavora) Passi();	// con la mano davanti agli occhi si puo' continuare a camminare
	SecondiLavoro += Dt;
	Attesa = FMath::Max(0.f, Attesa - Dt);
	if (Paglia == EPaglia::Beve || Paglia == EPaglia::Sfila) { Bevi(Dt); return; }

	if (!bPreme)
	{
		if (AppenaPremuto(EKeys::RightMouseButton) || (bLavora && AppenaPremuto(EKeys::S))) { Esci(); return; }
		if (!bMano && AppenaPremuto(EKeys::D)) Prossimo(1);
		if (!bMano && AppenaPremuto(EKeys::A)) Prossimo(-1);
		if (!bMano && AppenaPremuto(EKeys::T)) PulisciPerProva();
		if (AppenaPremuto(EKeys::Q)) CambiaMano(!bMano);
		if (!Gesti()) return;
		SceglieSpina();
	}

	TArray<FSpina>* E = Elenco();
	if (!E || !E->IsValidIndex(Indice)) { bPreme = false; bInCoda = false; return; }
	FSpina& S = (*E)[Indice];
	if (S.bTolta) { Infila(Dt); return; }
	// con la zona piu' larga delle pinzette deve restare posto per sbagliare in ritardo
	if (bPinz && !bMano && !bPreme) S.Centro = FMath::Min(S.Centro, 0.93f - ZonaOra(S) * 0.5f);

	// il clic risponde sempre, anche con le scritte a schermo. Solo mentre la camera si sposta resta in coda, e parte appena arriva
	const bool bPronta = Attesa <= 0.f && Inquadrata() && (bMano ? !bPinz : PinzPronta());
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
		Imbroglia(GetDefault<UParametriSpina>()->Tempo(S.Taglia) / Ritmo());
		Abbina();
		if (Tensione) { Tensione->SetPitchMultiplier(0.8f); Tensione->Play(); }
		return;
	}
	if (!bPreme) return;

	const UParametriSpina* P = GetDefault<UParametriSpina>();
	Riempito = FMath::Min(1.f, Riempito + Dt * Ritmo() * Inceppo(Dt) / P->Tempo(S.Taglia));
	if (Tensione) Tensione->SetPitchMultiplier((0.8f + Riempito * 0.9f) * (1.f + 0.06f * (Premio() - 1)));
	// la spina esce un poco e trema sempre di piu'
	const float Forza = FMath::Square(Riempito);
	const FVector Trema(FMath::Sin(Tempo * 71.f), FMath::Sin(Tempo * 83.f + 1.f), FMath::Sin(Tempo * 97.f + 2.f));
	if (!bMano)
	{
		const float Tira = FMath::Pow(Riempito, 1.3f);
		PosaDue(S, Tira * Uscita, Trema * 0.035f * Forza);
		Teso = Cactus; TesoDove = S.Base; TesoVerso = S.Dir; Rimbalzo = Tira;
		Cactus->Tendi(TesoDove, TesoVerso, Tira * Uscita * 0.85f);
	}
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
	const bool bAttrezzo = bPinz && !bMano;
	DopoPinz = 0.f; bPinzPuntura = Scarto > Meta;
	if (FMath::Abs(Scarto) > Meta) LasciaSeconda();

	if (Scarto < -Meta)
	{
		UltimoEsito = EEsito::Presto;
		++NumPresto;
		Perfetti = FMath::Max(0, Perfetti - P->Salto());	// un gradino in meno
		if (!bMano) { IndiceMolla = Indice; Molla = 1.f; if (!bAttrezzo) Inizia(EGesto::Attesa, 0.14f); }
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
		const int64 Perse = PerdiSpine(FMath::RoundToInt(P->PersePerPuntura));
		AcquaMeta = FMath::Max(0.f, AcquaMeta - P->AcquaPerPuntura);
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
		int32 V = bMano ? 1 : P->Valore(S.Taglia) * Premio();
		// non contano ancora: cadono a terra, e il valore resta alla spina finche' non la si raccoglie
		ValePresa[0] = V; ValePresa[1] = 0;
		if (Cactus.IsValid() && Cactus->Spine.IsValidIndex(Seconda)) { ValePresa[1] = P->Valore(Cactus->Spine[Seconda].Taglia) * Premio(); V += ValePresa[1]; }
		Suona(bP ? TEXT("perfetta") : TEXT("giusta"), bP ? 1.2f : 0.75f, bP ? 1.f + 0.05f * FMath::Min(Perfetti, 12) : FMath::FRandRange(0.95f, 1.05f));
		Scritte.Add({ FString::Printf(TEXT("%s%s"), bP ? TEXT("Perfetta!") : TEXT("Presa"), V > 1 ? *FString::Printf(TEXT("  vale %d"), V) : TEXT("")), Punto, bP ? Oro : Verde, 0.f, bP ? 30.f + 5.f * Premio() : 24.f });
		Scoppi.Add({ Punto, bP ? Oro : Verde, bP ? 0.9f + 0.15f * Premio() : 0.45f });
		if (bP) Botta = 0.6f + 0.1f * Premio();
		if (Premio() > PremioPrima)
		{
			Suona(TEXT("serie"), 1.2f, 1.f + 0.12f * (Premio() - 2));
			Dice(FString::Printf(TEXT("PREMIO x%d!"), Premio()));
		}
		StaccaSeconda();
		Riuscita(S, bP);
	}
	if (bAttrezzo) ConsumaPinz(UltimoEsito == EEsito::Perfetto);
}

void ADetenuto::Riuscita(FSpina& S, bool bPerfetta)
{
	Colora(S, false);
	if (bMano)
	{
		// dalla propria mano la spina schizza via subito
		ManoLibera = 1.f;
		FSpinaInVolo V;
		V.Mesh = S.Mesh;
		V.Mesh->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
		V.Vel = Camera->GetRightVector() * FMath::FRandRange(20.f, 90.f) - Camera->GetForwardVector() * 60.f + FVector(0, 0, 160.f);
		V.Giro = FRotator(FMath::FRandRange(-500.f, 500.f), FMath::FRandRange(-300.f, 300.f), 0.f);
		V.Valore = V.Conta = 1;
		InVolo.Add(V);
		NellaMano.RemoveAt(Indice);
		Indice = INDEX_NONE;
		if (NellaMano.Num() == 0) { bMano = false; Puntatore(Gesti()); Dice(TEXT("Mano libera")); }
		return;
	}
	// la spina resta fra le dita e segue il polso, finche' la mano non la getta
	{ UStaticMeshComponent* Altra = FraLeDita2; FraLeDita2 = nullptr; Getta(); FraLeDita2 = Altra; }
	DoveGesto = ACactusProva::Punto(S.Mesh, Pinza);
	VersoGesto = S.Dir;
	const FTransform W = S.Mesh->GetComponentTransform();
	S.Mesh->SetUsingAbsoluteLocation(false);
	S.Mesh->SetUsingAbsoluteRotation(false);
	S.Mesh->SetUsingAbsoluteScale(false);
	S.Mesh->AttachToComponent(Pelle, FAttachmentTransformRules::KeepWorldTransform, Polso);
	S.Mesh->SetWorldTransform(W);
	FraLeDita = S.Mesh;
	ValoreDita[0] = ValePresa[0];
	if (!bPinz) Inizia(EGesto::Strappa, 0.05f);
	S.bTolta = true;
	S.Mesh = nullptr;
	Indice = INDEX_NONE;
	if (Cactus->Rimaste(Zona) == 0) Pulito();
}

void ADetenuto::Strappata(FSpina& S)
{
	Colora(S, false);
	if (bMano) { ManoLibera = 1.f; return; }	// resta dov'e': si riprova
	DoveGesto = ACactusProva::Punto(S.Mesh, Pinza);
	VersoGesto = S.Dir;
	if (!bPinz) Inizia(EGesto::Puntura, 0.03f);
	S.bTolta = true;
	FSpina N = S;
	N.bTolta = false;	// nella mano torna una spina da togliere
	S.Mesh = nullptr;
	S.Mat = nullptr;
	// un posto libero della mano, meglio se ancora senza graffi
	int32 Dove = 0;
	float Meno = BIG_NUMBER;
	for (int32 I = 0; I < PostiMano.Num(); ++I)
	{
		const float V = Graffi[I] + FMath::FRand() * 0.2f + (NellaMano.ContainsByPredicate([I](const FSpina& X) { return X.Zona == I; }) ? 10.f : 0.f);
		if (V < Meno) { Meno = V; Dove = I; }
	}
	N.Zona = Dove;
	Graffi[Dove] = 1.f;
	const FTransform& T = PostiMano[Dove];
	N.Mesh->SetUsingAbsoluteLocation(false);
	N.Mesh->SetUsingAbsoluteRotation(false);
	N.Mesh->SetUsingAbsoluteScale(false);
	N.Mesh->AttachToComponent(Pelle, FAttachmentTransformRules::KeepRelativeTransform, Polso);
	// ti sei punto: dentro c'e' la punta, fuori resta la base
	const float L = FMath::Min(N.Lunghezza, 7.f) / TagliaMano;
	const FVector Su = T.GetRotation().GetUpVector();
	N.Mesh->SetRelativeTransform(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, -Su), T.GetLocation() + Su * (L - 0.7f), ACactusProva::Scala(L)));
	NellaMano.Add(N);
	Indice = INDEX_NONE;
	if (NellaMano.Num() == 1) Dice(TEXT("Ti sei punto: la spina resta nella mano. Q per toglierla"));
	if (Cactus->Rimaste(Zona) == 0) Pulito();
}

// ---------------------------------------------------------------- camera, mano, spine che volano

void ADetenuto::MuoviCamera(float Dt)
{
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	FVector Testa = GetActorLocation() + FVector(0, 0, Occhi);
	FQuat Sguardo = GetControlRotation().Quaternion();
	Chinati(Testa, Sguardo, Dt);
	const float Calmo = P->Calmo();	// 0 = la camera insegue ogni spina, 1 = si muove il meno possibile
	Miscela = FMath::FInterpConstantTo(Miscela, bLavora ? 1.f : 0.f, Dt, 1.8f);
	Cura = FMath::FInterpConstantTo(Cura, bMano && !bLavora ? 1.f : 0.f, Dt, 3.5f);
	if (bLavora && Cactus.IsValid() && Cactus->Zone.IsValidIndex(Zona))
	{
		FVector2D Q(0.5, 0.5);
		Cursore(Q);
		if (!bPreme) Occhiata = FMath::Vector2DInterpTo(Occhiata, (Q - FVector2D(0.5, 0.5)) * 2.0, Dt, 8.f);
		const FSpina* S = bMano ? nullptr : Scelta();
		if (S && Indice != VistaPer)
		{
			VistaPer = Indice;
			const float LatoPrima = VistaMeta.X;
			VistaMeta = S->bTolta ? VedutaPaglia(*S) : Veduta(*S);
			if (bDaSola && !S->bTolta) { const float G = FMath::Abs(FMath::FindDeltaAngleDegrees(LatoPrima, VistaMeta.X)); AutoLatoTot += G; if (bVerticale) { AutoLato = FMath::Max(AutoLato, G); AutoStorte += G > 1.f ? 1 : 0; } }
			MiraMeta = S->bTolta ? MiraDi(*S) : MiraCalma(*S, VistaMeta);
		}
		FVector2D Meta = VistaMeta;
		// fra una fila di spine e l'altra la camera segue il mouse, cosi' non va a scatti; premendo si assesta sulla vista giusta
		if (S && !bPreme) Meta += FVector2D(FMath::Clamp((S->Sul.X - Occhiata.X * 1.15) * Cactus->Zone[Zona].Largo * 0.55, -16.0, 16.0), FMath::Clamp((Occhiata.Y * -1.15 - S->Sul.Y) * 12.0, -6.0, 6.0)) * (1.f - Calmo);
		Meta.X = Vista.X + FMath::FindDeltaAngleDegrees(Vista.X, Meta.X);	// dalla parte piu' corta
		AutoDaFare = FVector2D::Distance(Vista, Meta);	// serve alla prova: quanto manca al punto dove la camera sta andando davvero
		// parte piano e arriva piano, senza rimbalzi
		// pronta: deve arrivare insieme alla scelta, non dopo. Il tetto serve solo ai giri lunghi: la molla corre quanto e' lontana, quindi basta accorciarle la strada che vede
		const float Calma = bPreme ? 0.1f : 0.13f, Tetto = P->VelocitaCamera;
		FMath::CriticallyDampedSmoothing(Vista, VistaVel, Vista + (Meta - Vista).GetClampedToMaxSize(Tetto * Calma), FVector2D::ZeroVector, Dt, Calma);
		FMath::CriticallyDampedSmoothing(Mira, MiraVel, Mira + (MiraMeta - Mira).GetClampedToMaxSize(Tetto * 0.9f * Calma), FVector::ZeroVector, Dt, Calma);
		FVector Dove = Mira + FRotator(Vista.Y, Vista.X, 0.f).Vector() * (P->DistanzaCamera - 8.f);
		Dove.Z = FMath::Max(Dove.Z, 14.0);
		FQuat Guarda = (Mira - Dove).Rotation().Quaternion();
		Chinata(Dove, Guarda);
		Posto = FTransform(Guarda, Dove);
	}
	const float M = FMath::SmoothStep(0.f, 1.f, Miscela);
	FQuat R = FQuat::Slerp(Sguardo, Posto.GetRotation(), M);
	if (Dolore > 0.f) R = R * FRotator(FMath::Sin(Tempo * 60.f) * Dolore * Dolore * 2.4f, FMath::Sin(Tempo * 47.f) * Dolore * Dolore * 2.4f, FMath::Sin(Tempo * 39.f) * Dolore * Dolore * 2.f).Quaternion();
	FVector Dove = FMath::Lerp(Testa, Posto.GetLocation(), M);
	// alla macchinetta la camera scivola davanti alla vetrina, che riempie lo schermo
	VistaMenu = FMath::FInterpConstantTo(VistaMenu, bMenu ? 1.f : 0.f, Dt, 1.7f);
	const float V = Macchina.IsValid() ? Morbido(VistaMenu) : 0.f;
	if (V > 0.f) { const FTransform T = Macchina->Veduta(); Dove = FMath::Lerp(Dove, T.GetLocation(), V); R = FQuat::Slerp(R, T.GetRotation(), V); }
	// svenendo ci si accascia di lato
	if (const float Giu = Caduta(); Giu > 0.f) { Dove.Z -= 82.f * Giu; R = R * FRotator(Affanno > 0.f ? -14.f * Giu : 12.f * Giu, 0.f, 26.f * Giu).Quaternion(); }
	Camera->SetWorldLocationAndRotation(Dove, R);
	// l'inquadratura resta larga uguale: stringersi e allargarsi a ogni spina dava fastidio. Con Zoomate nel pannello si riprova
	const float Stretta = FMath::Max(M, Morbido(Cura)) * P->Zoomate;
	Camera->SetFieldOfView(FMath::FInterpTo(Camera->FieldOfView, FMath::Lerp(P->CampoVisivo, AMacchinetta::CampoVeduta, V) - Stretta * (12.f + (bPreme ? 5.f * Riempito : 0.f) + Botta * 7.f), Dt, 14.f));
}

/** Davanti alla vetrina l'immagine scorre a destra senza girare la camera, come lo spostamento dell'ottica: a sinistra resta il posto per il cartellino */
void ADetenuto::CalcCamera(float Dt, FMinimalViewInfo& Quadro)
{
	Super::CalcCamera(Dt, Quadro);
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || VistaMenu <= 0.f) return;
	int32 L = 0, A = 0;
	PC->GetViewportSize(L, A);
	if (A > 0) Quadro.OffCenterProjectionOffset.X = -Scaffale::Scosta(float(L) / A) * Morbido(VistaMenu);
}

void ADetenuto::FaiMano()
{
	// Spazio della mano: X in avanti, Y a destra, Z in alto; nell'origine si toccano pollice e indice.
	// Il modello arriva da Blender con il moncone su X e chi guarda su Y: lo si gira di un quarto.
	USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/DamnCactus/Mano/SK_Mano.SK_Mano"));
	if (!M) { UE_LOG(LogTemp, Error, TEXT("DamnCactus: manca la mano, SK_Mano")); }
	Pelle = NewObject<USkeletalMeshComponent>(this, TEXT("Pelle"));
	Pelle->SetupAttachment(Mano);
	Pelle->SetSkeletalMesh(M);
	Pelle->SetRelativeTransform(FTransform(FRotator(0.f, 90.f, 0.f), FVector::ZeroVector, FVector(TagliaMano)));
	Pelle->SetCollisionProfileName(TEXT("NoCollision"));
	Pelle->SetAnimInstanceClass(UAnimMano::StaticClass());
	Pelle->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
	Pelle->bUseAttachParentBound = false;
	Pelle->SetBoundsScale(2.f);
	Pelle->PrimaryComponentTick.TickGroup = TG_PostPhysics;		// la posa si calcola dopo che la mano si e' spostata
	Pelle->RegisterComponent();
	Pelle->AddTickPrerequisiteActor(this);
	Anima = Cast<UAnimMano>(Pelle->GetAnimInstance());
	const int32 Slot = Pelle->GetMaterialIndex(TEXT("Pelle_slot"));
	if (Slot != INDEX_NONE) MatPelle = Pelle->CreateAndSetMaterialInstanceDynamic(Slot);
	for (const TCHAR* N : { TEXT("Attesa"), TEXT("Prendi"), TEXT("Tira"), TEXT("Strappa"), TEXT("Getta"), TEXT("Puntura"), TEXT("Regge"), TEXT("Infila"),
		TEXT("PinzetteRegge"), TEXT("PinzetteStringe"),
		TEXT("Riposo"), TEXT("Passo"), TEXT("Moneta"), TEXT("Tamburella") })
	{
		UAnimSequence* A = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/DamnCactus/Mano/A_Mano_%s.A_Mano_%s"), N, N));
		if (!A) UE_LOG(LogTemp, Error, TEXT("DamnCactus: manca l'animazione A_Mano_%s"), N);
		Clip.Add(A);
	}

	Moneta = ACactusProva::Pezzo(this, Pelle, TEXT("/Game/DamnCactus/Oggetti/moneta/SM_Moneta.SM_Moneta"), FTransform::Identity, false);
	Moneta->SetVisibility(false);

	// misure da 02_modelli/props/mano/mano.json, gia' negli assi di Unreal (y rovesciata)
	// l'osso del polso nella posa di riposo, sommando quelli sopra (Blender ne aggiunge uno, "Ossa")
	FTransform Osso = FTransform::Identity;
	if (M) for (int32 I = M->GetRefSkeleton().FindBoneIndex(Polso); I != INDEX_NONE; I = M->GetRefSkeleton().GetParentIndex(I)) Osso = Osso * M->GetRefSkeleton().GetRefBonePose()[I];
	AttaccoCatena = Osso.InverseTransformPosition(FVector(12.159f, 0.822f, -11.603f));
	for (int32 I = 1; I <= 3; ++I)
	{
		const FString P = FString::Printf(TEXT("/Game/DamnCactus/Mano/SM_Maglia_%d.SM_Maglia_%d"), I, I);
		UStaticMeshComponent* C = ACactusProva::Pezzo(this, Mano, *P, FTransform::Identity, false);
		C->SetUsingAbsoluteLocation(true);
		C->SetUsingAbsoluteRotation(true);
		C->SetUsingAbsoluteScale(true);
		Maglie.Add(C);
	}
	auto Pt = [this, &Osso](FVector D, FVector V) { PostiMano.Add(FTransform(FRotationMatrix::MakeFromZ(V).ToQuat(), D).GetRelativeTransform(Osso)); };
	Pt({ 9.84f, 4.80f, 0.17f }, { 0.35f, 0.91f, 0.25f });
	Pt({ 11.64f, 1.94f, 2.97f }, { 0.58f, 0.66f, 0.48f });
	Pt({ 11.04f, 5.21f, -2.63f }, { 0.04f, 0.97f, 0.23f });
	Pt({ 8.44f, 4.86f, 2.17f }, { 0.51f, 0.83f, 0.20f });
	Pt({ 13.24f, 2.79f, 0.17f }, { 0.52f, 0.62f, 0.59f });
	Pt({ 9.84f, 3.07f, 4.37f }, { 0.69f, 0.66f, 0.30f });
}

void ADetenuto::Inizia(EGesto G, float Sfuma)
{
	Gesto = G;
	TempoGesto = 0.f;
	if (Anima && Clip.IsValidIndex((int32)G)) Anima->Mostra(Clip[(int32)G], 0.f, Sfuma);
}

/** La spina strappata lascia le dita */
void ADetenuto::Getta()
{
	for (TObjectPtr<UStaticMeshComponent>* M : { &FraLeDita, &FraLeDita2 })
	{
		if (!*M) continue;
		FSpinaInVolo V;
		V.Valore = ValoreDita[M == &FraLeDita ? 0 : 1];
		V.Conta = 1;
		V.Mesh = *M;
		*M = nullptr;
		V.Mesh->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
		V.Vel = Camera->GetRightVector() * FMath::FRandRange(55.f, 110.f) - Camera->GetForwardVector() * 35.f + FVector(0, 0, FMath::FRandRange(80.f, 130.f));
		V.Giro = FRotator(FMath::FRandRange(-700.f, 700.f), FMath::FRandRange(-300.f, 300.f), 0.f);
		InVolo.Add(V);
	}
}

/** Comincia un giochetto. Per la moneta la mano scende prima a prenderla in tasca */
void ADetenuto::Gioca(EGesto G)
{
	UltimoGioco = G;
	Fermo = 0.f;
	Aspetta = FMath::FRandRange(7.f, 14.f);
	if (G == EGesto::Moneta) Cambio = G;
	else Inizia(G, 0.2f);
}

/** La mano a spasso: a riposo da fermi, a tempo con la strada fatta camminando, e se si sta fermi troppo si trova qualcosa da fare */
void ADetenuto::Zonzo(float Dt)
{
	const float Corre = GetVelocity().Size2D();
	const bool bVa = Corre > 25.f, bDisturbo = bVa || Trascina.Size() > 3.f;	// girarsi di scatto conta come muoversi, guardarsi attorno no
	const EGesto Base = bVa ? EGesto::Passo : EGesto::Riposo;
	Strada += Corre * Dt;
	Fermo = bDisturbo || Gesto >= EGesto::Moneta ? 0.f : Fermo + Dt;	// la pausa si conta da quando il gioco e' finito
	if (bDisturbo) Aspetta = FMath::FRandRange(5.f, 8.f);
	if (HaMoneta())
	{
		TempoGesto += Dt;
		if (Cambio == EGesto::Quanti && (bDisturbo || TempoGesto >= Clip[(int32)Gesto]->GetPlayLength())) Cambio = EGesto::Riposo;
		return;
	}
	if (bDisturbo) Cambio = EGesto::Quanti;
	if (Gesto == EGesto::Tamburella)
	{
		TempoGesto += Dt;
		if (bDisturbo || TempoGesto >= Clip[(int32)Gesto]->GetPlayLength()) { Fermo = 0.f; Inizia(Base, 0.3f); }
		return;
	}
	if (Gesto != Base) Inizia(Base, Gesto == EGesto::Riposo || Gesto == EGesto::Passo ? 0.3f : 0.4f);
	TempoGesto = bVa ? FMath::Fmod(Strada / 320.f, 4.8f) : FMath::Fmod(TempoGesto + Dt, 16.f);
	if (Fermo < Aspetta || Cambio != EGesto::Quanti) return;
	// uno alla volta: prima la moneta fra le dita, poi le dita che tamburellano. Con le spine nella mano niente moneta
	Gioca(UltimoGioco == EGesto::Moneta || NellaMano.Num() > 0 ? EGesto::Tamburella : EGesto::Moneta);
}

/** La moneta segue la clip, fotogramma per fotogramma (MonetaPosti.inl, 60 al secondo) */
void ADetenuto::MuoviMoneta()
{
	if (!Moneta) return;
	const bool bC = HaMoneta();
	if (Moneta->IsVisible() != bC) Moneta->SetVisibility(bC);
	if (!bC) return;
	const int32 N = UE_ARRAY_COUNT(PostiMoneta);
	const float F = FMath::Clamp(TempoGesto * 60.f, 0.f, N - 1.f);
	const int32 I = FMath::Min(FMath::FloorToInt(F), N - 2);
	const float *A = PostiMoneta[I], *B = PostiMoneta[I + 1], K = F - I;
	Moneta->SetRelativeLocationAndRotation(FMath::Lerp(FVector(A[0], A[1], A[2]), FVector(B[0], B[1], B[2]), K), FQuat::Slerp(FQuat(A[3], A[4], A[5], A[6]), FQuat(B[3], B[4], B[5], B[6]), K));
}

/** Che cosa stanno facendo le dita: mentre premi segue il cerchio, dopo va a tempo */
void ADetenuto::Recita(float Dt)
{
	if (!Anima || Clip.Num() < (int32)EGesto::Quanti) return;
	auto Vai = [this](EGesto G, float T, float Sfuma) { if (Gesto != G) Inizia(G, Sfuma); TempoGesto = T; };
	const float Passo = Dt * Ritmo() * 1.15f;
	const bool bSpasso = !bLavora && !bMano && Paglia == EPaglia::Tasca && !bPinz && !ManoRaccoglie();
	// la moneta si prende e si posa con la mano sotto lo schermo
	if (!bSpasso) Cambio = HaMoneta() ? EGesto::Attesa : EGesto::Quanti;
	if (Cambio == EGesto::Quanti) Scesa = FMath::Max(0.f, Scesa - Dt / 0.34f);
	else if ((Scesa += Dt / 0.24f) >= 1.f) { Scesa = 1.f; Inizia(Cambio, 0.f); Cambio = EGesto::Quanti; }
	if (HaMoneta() && !bSpasso) TempoGesto += Dt;
	else if (Paglia != EPaglia::Tasca)
	{
		if (bPreme) Vai(EGesto::Infila, Riempito, 0.08f);
		else { if (Gesto != EGesto::Regge) Inizia(EGesto::Regge, 0.16f); TempoGesto = FMath::Fmod(TempoGesto + Dt, 2.f); }
	}
	else if (bPinz) RecitaPinz(Dt);
	else if (ManoRaccoglie()) Vai(EGesto::Prendi, 0.4f * (FaseRaccolta < 0.44f ? Morbido(FaseRaccolta / 0.44f) : 1.f - Morbido((FaseRaccolta - 0.86f) / 0.14f)), 0.12f);	// le dita si chiudono sulla sabbia
	else if (bPreme && !bMano)
	{
		Getta();
		if (Riempito < FinePresa) Vai(EGesto::Prendi, 0.4f * Riempito / FinePresa, 0.08f);
		else Vai(EGesto::Tira, (Riempito - FinePresa) / (1.f - FinePresa), 0.03f);
	}
	else if (bSpasso && (Gesto == EGesto::Attesa || Gesto >= EGesto::Riposo)) Zonzo(Dt);
	else switch (Gesto)
	{
	case EGesto::Strappa: TempoGesto += Passo; if (TempoGesto >= 0.5f) Inizia(EGesto::Getta, 0.f); break;
	case EGesto::Getta: TempoGesto += Passo; if (TempoGesto >= 0.22f) Getta(); if (TempoGesto >= 0.6f) Inizia(EGesto::Attesa, 0.f); break;
	case EGesto::Puntura: TempoGesto += Dt; if (TempoGesto >= 0.9f) Inizia(EGesto::Attesa, 0.f); break;
	case EGesto::Attesa: TempoGesto = FMath::Fmod(TempoGesto + Dt, 2.f); break;
	default: Inizia(EGesto::Attesa, Gesto >= EGesto::Riposo ? 0.3f : 0.14f); break;
	}
	Anima->Avanza(Dt);
	Anima->Mostra(Clip[(int32)Gesto], TempoGesto, 0.f);
	MuoviMoneta();
}

void ADetenuto::MuoviMano(float Dt)
{
	Recita(Dt);
	ManoLibera = FMath::Max(0.f, ManoLibera - Dt * 4.5f);
	// a riposo, a destra e abbastanza in alto da vedere la catena; il passo e il respiro sono nelle clip, e se giri la vista resta un poco indietro
	const FRotator Ora = GetControlRotation(), Girata = (Ora - SguardoPrima).GetNormalized();
	SguardoPrima = Ora;
	const FVector2D Tiro(FMath::Clamp(-Girata.Yaw / FMath::Max(Dt, 0.001f) * 0.022f, -4.5f, 4.5f), FMath::Clamp(-Girata.Pitch / FMath::Max(Dt, 0.001f) * 0.018f, -3.f, 3.f));
	Trascina = FMath::Vector2DInterpTo(Trascina, bLavora ? FVector2D::ZeroVector : Tiro, Dt, 7.f);
	FVector Dove = (bLavora ? FVector(70.f, 20.f, -4.5f) : DoveSpasso) + FVector(0.f, Trascina.X, Trascina.Y);
	FQuat Giro = bLavora ? FRotator(4.f, -6.f, 0.f).Quaternion() : GiroSpasso;
	float Veloce = 9.f;
	const FSpina* S = Scelta();
	const FTransform Occhio = Camera->GetComponentTransform();
	const bool bPaglia = ManoPaglia(Occhio, Dove, Giro, Veloce);
	if (bPaglia) {}
	else if (ManoRaccoglie()) ManoRaccolta(Occhio, Dove, Giro, Veloce);
	else if (bPinz) ManoPinz(Occhio, Dove, Giro, Veloce);	// qui Dove e' il posto delle punte, non delle dita
	else if (bMano)
	{
		Dove = FVector(52.f, -13.f, 1.f) + FVector(1.f, 2.f, 1.f) * FMath::Square(ManoLibera);
		Giro = FRotator(0.f, 12.f, 0.f).Quaternion();
	}
	else if (bLavora && Miscela > 0.5f && (Gesto == EGesto::Strappa || (Gesto == EGesto::Getta && FraLeDita)))
	{
		// il colpo: la mano salta fuori con la spina e la fa vedere
		const float U = TempoGesto + (Gesto == EGesto::Getta ? 0.5f : 0.f);
		Dove = Occhio.InverseTransformPosition(DoveGesto + VersoGesto * 10.f * (1.f - FMath::Exp(-26.f * U) * FMath::Cos(15.f * U)));
		Dove += FVector(-1.5f, 1.f, -1.2f) * Morbido(U / 0.1f) + FVector(-0.5f, 3.f, -2.5f) * Morbido((U - 0.3f) / 0.6f);
		Giro = FQuat::Identity;
		Veloce = 60.f;
	}
	else if (bLavora && Gesto == EGesto::Puntura && TempoGesto < 0.6f)
	{
		Dove = Occhio.InverseTransformPosition(DoveGesto) + FVector(-9.f, 10.f, 3.f) * (1.f - FMath::Exp(-20.f * TempoGesto));
		Giro = FQuat::Identity;
		Veloce = 45.f;
	}
	else if (bLavora && S && S->Mesh && Miscela > 0.5f)
	{
		Dove = Occhio.InverseTransformPosition(ACactusProva::Punto(S->Mesh, Pinza));
		// piu' spine ha dentro, piu' trema
		Dove += FVector(0.f, FMath::Sin(Tempo * 31.f), FMath::Sin(Tempo * 37.f + 1.f)) * 0.09f * NellaMano.Num();
		// le dita aspettano appena staccate, e arrivano sulla spina mentre si chiudono
		const float Preso = bPreme ? Morbido((Riempito / FinePresa * 0.4f - 0.08f) / 0.24f) : 0.f;
		Dove += FVector(-2.6f, 3.f, 0.4f) * (1.f - Preso);
		Giro = FQuat::Identity;
		Veloce = bPreme ? 40.f : 18.f;
	}
	// La mano resta dritta. Gira attorno alla pinza solo se dita, polso o manetta finirebbero nel cactus o nella sabbia, e solo quanto basta
	// Si conta com'e' quando la camera e' arrivata: durante il giro il polso sta fermo e viaggia con lo sguardo
	// ma se si preme prima che sia arrivata, conta da dove si guarda adesso: con la camera calma il giro puo' durare quanto il gesto
	const FQuat Arrivo = bPreme ? Occhio.GetRotation() : (-FRotator(VistaMeta.Y, VistaMeta.X, 0.f).Vector()).Rotation().Quaternion();
	const FVector2D Serve = bLavora && !bMano && !bPaglia && Cactus.IsValid() ? Scansa(Arrivo, bPinz && S && S->Mesh && !S->bTolta ? PresaPinz() : Occhio.TransformPosition(Dove), Giro) : FVector2D::ZeroVector;
	DaGirare = FVector2D::Distance(Serve, Scansata);
	Scansata = FMath::Vector2DInterpTo(Scansata, Serve, Dt, bPinz ? 20.f : 9.f);	// con le pinzette la mano sta piu' lontana dalla spina: deve essersi girata prima di stringere
	// se girare non basta, le dita scivolano verso la punta della spina
	const bool bSopra = bLavora && !bMano && S && S->Mesh && (!bPinz || bPreme || DopoPinz > 0.6f) && Gesto != EGesto::Puntura && Gesto != EGesto::Strappa;
	Scivola = FMath::FInterpTo(Scivola, bSopra ? FMath::Min(Resta * 1.4f, S->Lunghezza * 0.32f) : 0.f, Dt, 12.f);
	if (bSopra) Dove += Occhio.InverseTransformVectorNoScale(S->Dir) * Scivola;
	if (!bPaglia) Giro = FRotator(0.f, Scansata.X, Scansata.Y).Quaternion() * Giro;
	if (!bPaglia) Dove -= Giro.RotateVector(Perno());
	// scende a prendere la cannuccia in tasca, e risale
	DaParte = FMath::FInterpConstantTo(DaParte, (Macchina.IsValid() && !bLavora) || (bRaccoglie && LivelloRaccolta() > 0) ? 1.f : 0.f, Dt, bRaccoglie ? 5.f : 3.f);
	if (Tremore > 0.f) Dove += FVector(0.f, FMath::Sin(Tempo * 29.f), FMath::Sin(Tempo * 35.f + 1.f)) * (bPaglia ? 0.12f : 0.32f) * Tremore;
	if (const float Sotto = FMath::Max(FMath::Max3(InTasca, Scesa, DaParte), Caduta()); Sotto > 0.f) { Dove += FVector(-6.f, 10.f, -42.f) * Morbido(Sotto); Veloce = FMath::Max(Veloce, 30.f); }
	const float K = 1.f - FMath::Exp(-Veloce * Dt);
	Mano->SetRelativeLocation(FMath::Lerp(Mano->GetRelativeLocation(), Dove, K));
	Mano->SetRelativeRotation(FQuat::Slerp(Mano->GetRelativeRotation().Quaternion(), Giro, K));
	MuoviCatena(Dt);

	// la buccia lasciata andare rimbalza
	if (Teso.IsValid() && !bPreme)
	{
		Rimbalzo = FMath::Max(0.f, Rimbalzo - Dt * 3.f);
		Teso->Tendi(TesoDove, TesoVerso, Uscita * 0.7f * Rimbalzo * Rimbalzo * FMath::Cos(Tempo * 44.f));
		if (Rimbalzo <= 0.f) Teso = nullptr;
	}

	// la spina lasciata presto torna indietro vibrando
	if (Molla > 0.f && Cactus.IsValid() && Cactus->Spine.IsValidIndex(IndiceMolla) && !(bPreme && Indice == IndiceMolla))
	{
		Molla = FMath::Max(0.f, Molla - Dt * 2.5f);
		const FSpina& V = Cactus->Spine[IndiceMolla];
		if (!V.bTolta) ACactusProva::Posa(V, 0.f, Camera->GetRightVector() * FMath::Sin(Tempo * 55.f) * 0.22f * Molla * Molla);
	}
}

/** I punti della mano, rispetto alla pinza: nocche e falangi com'e' piegata adesso, poi polso, manetta e moncone */
void ADetenuto::PuntiMano(TArray<FVector4>& Punti) const
{
	Punti.Reset();
	const FTransform W(Mano->GetComponentQuat(), Mano->GetComponentLocation());
	auto Osso = [this, &W](const FString& N) { return W.InverseTransformPosition(Pelle->GetSocketLocation(FName(*N))); };
	const FVector Palmo = Osso(TEXT("hand_r"));
	for (const TCHAR* D : { TEXT("thumb"), TEXT("index"), TEXT("middle"), TEXT("ring"), TEXT("pinky") })
	{
		const FString N(D);
		const FVector P1 = Osso(N + TEXT("_01_r")), P2 = Osso(N + TEXT("_02_r")), P3 = Osso(N + TEXT("_03_r"));
		Punti.Add(FVector4((Palmo + P1) * 0.5, 2.6)); Punti.Add(FVector4(P1, 1.9)); Punti.Add(FVector4((P1 + P2) * 0.5, 1.6)); Punti.Add(FVector4(P2, 1.5));
		// pollice e indice in punta toccano la spina: li' la buccia e' vicina per forza
		if (D[0] != TEXT('t') && D[0] != TEXT('i')) { Punti.Add(FVector4(P3, 1.4)); Punti.Add(FVector4(P3 + (P3 - P2) * 0.7, 1.2)); }
	}
	const FVector Q = Perno();
	if (bPinz) for (const double K : { 0.35, 0.7, 1.05 }) Punti.Insert(FVector4(Q * (1.0 - K), 0.9), 0);	// anche l'attrezzo resta fuori dal cactus
	Punti.Add(FVector4(-0.5, 14.1, -14.8, 1.0)); Punti.Add(FVector4(-3.6, -1.4, -3.4, 0.5));
	Punti.Add(FVector4(-10.5, 24.6, -18.4, 1.0)); Punti.Add(FVector4(-5.5, 26.5, -19.3, 1.0));
	for (FVector4& P : Punti) P = FVector4(FVector(P) - Q, P.W);	// si conta dal punto che tiene la spina: le dita, o le punte
}

/** Di quanti centimetri la mano, messa cosi', entra nel cactus o nella sabbia */
float ADetenuto::Dentro(const TArray<FVector4>& Punti, const FQuat& Q, const FVector& Pinzata, bool bSabbia) const
{
	const double Sabbia = Terra() + 2.5;
	double Peggio = 0.0;
	for (int32 I = 0; I < Punti.Num(); ++I)
	{
		const FVector P = Pinzata + Q.RotateVector(FVector(Punti[I]));
		// sotto la manetta la catena pende dritta: le si lascia posto
		if (bSabbia) Peggio = FMath::Max(Peggio, Sabbia + (I == Punti.Num() - 4 ? 7.0 : 0.0) - (P.Z - Punti[I].W));
		for (const FVector4& S : Cactus->Solidi)
		{
			const double R = S.W + Punti[I].W - Peggio;		// interessa solo chi fa peggio
			if (R > 0.0 && FVector::DistSquared(P, FVector(S)) < R * R) Peggio = S.W + Punti[I].W - FVector::Dist(P, FVector(S));
		}
	}
	return Peggio;
}

/** I gradi che servono per non entrare in niente: X = verso chi guarda, Y = attorno allo sguardo (negativo alza il polso) */
FVector2D ADetenuto::Scansa(const FQuat& Sguardo, const FVector& Pinzata, const FQuat& Giro)
{
	TArray<FVector4> Punti;
	PuntiMano(Punti);
	if (Gesto == EGesto::Tira) ManoChiusa = Punti;
	if (bPinz && InTasca <= 0.f && (Gesto == EGesto::PinzStringe || ChiusaPinz.IsEmpty())) { if (ChiusaPinz.IsEmpty()) VistaPer = INDEX_NONE; ChiusaPinz = Punti; }
	FVector2D Meglio = FVector2D::ZeroVector;
	double Costo = 1e9;
	for (int32 Y = 0; Y <= 42; Y += 6) for (int32 R = -60; R <= 36; R += 6)
	{
		const FVector2D C(Y, R);
		// sfiorare va bene, un centimetro dentro pesa quanto trenta gradi; a parita', vince la posa piu' vicina a quella di adesso
		const double Gradi = Y + FMath::Abs(R) + 0.25 * FVector2D::Distance(C, Scansata);
		if (Gradi >= Costo) continue;
		const double Totale = Gradi + 30.0 * FMath::Max(0.0, Dentro(Punti, Sguardo * FRotator(0.f, Y, R).Quaternion() * Giro, Pinzata) - 0.5);
		if (Totale < Costo) { Costo = Totale; Meglio = C; }
	}
	Resta = FMath::Max(0.0, Dentro(Punti, Sguardo * FRotator(0.f, Meglio.X, Meglio.Y).Quaternion() * Giro, Pinzata) - 0.3);
	Compenetra = Dentro(Punti, Mano->GetComponentQuat(), Mano->GetComponentTransform().TransformPosition(Perno()));
	return Meglio;
}

FVector ADetenuto::MiraDi(const FSpina& S) const
{
	FVector M = FMath::Lerp(Cactus->Zone[S.Zona].Centro, S.Base + S.Dir * S.Lunghezza * 0.5f, 0.8f);
	// sul tronco il centro dello schermo resta sulla linea della costa: scendendo non va a zig zag
	if (!S.Costa.IsZero()) { const FVector Lato = FVector::UpVector ^ S.Costa; M -= Lato * ((M - Cactus->GetActorLocation()) | Lato); }
	return M;
}

/** Il punto al centro dello schermo si sposta solo quando la spina esce dalla parte di mezzo, e solo di quanto ne esce */
FVector ADetenuto::MiraCalma(const FSpina& S, const FVector2D& Da) const
{
	const FQuat Q = (-FRotator(Da.Y, Da.X, 0.f).Vector()).Rotation().Quaternion();
	const FVector T = MiraDi(S), Largo = FVector(6., 10., 7.) * GetDefault<UParametriSpina>()->Calmo();	// centimetri: in profondita', di lato, in altezza
	return T + Q.RotateVector(ClampVector(Q.UnrotateVector(MiraMeta - T), -Largo, Largo));
}

/** Da dove guardare una spina: la vista da cui la mano ci arriva dritta, senza toccare niente, e la spina si vede bene */
FVector2D ADetenuto::Veduta(const FSpina& S, float* Tocca) const
{
	const FZonaCactus& Z = Cactus->Zone[S.Zona];
	const float Fronte = Z.Fuori.Rotation().Yaw, Lontano = GetDefault<UParametriSpina>()->DistanzaCamera - 8.f, Calmo = GetDefault<UParametriSpina>()->Calmo();
	const FVector Presa = S.Base + S.Dir * S.Lunghezza * Pinza;
	// con la camera calma pesa soprattutto la strada da fare: resta dov'e' finche' la spina si vede e la mano ci arriva, poi va alla vista buona piu' vicina
	const double Storta0 = FMath::Lerp(25.f, 55.f, Calmo), PesoStorta = FMath::Lerp(0.6f, 1.5f, Calmo), PesoStrada = FMath::Lerp(0.05f, 0.8f, Calmo), Centra = 1.f - Calmo;
	const TArray<FVector4>& Chiusa = VuolePinz() ? ChiusaPinz : ManoChiusa;
	const FQuat Base = GiroBase();
	FVector2D Meglio(Fronte, 10.f);
	double Costo = 1e9;
	// Sul tronco la camera sta su un binario: di fronte alla costa, e tanto piu' in alto quanto piu' in alto e' la spina, comunque sia storta
	const bool bTronco = !S.Costa.IsZero();
	const float Cima = 110.f * Cactus->Grandezza, Quota = S.Base.Z - Cactus->GetActorLocation().Z;
	const double Binario = bTronco ? 8.0 + 44.0 * FMath::Clamp((Quota / Cima - 0.5) / 0.5, 0.0, 1.0) : 10.0;
	const double Dritto = S.Costa.Rotation().Yaw;
	// dritta la mano non ci sta? sul tronco si prova a girare il polso, come fara' Scansa, prima di spostare la camera
	auto Tocco = [&](const FVector& V, const FVector& Punto)
	{
		const FQuat Q = (-V).Rotation().Quaternion();
		float T = Dentro(Chiusa, Q * Base, Punto);
		if (bTronco) for (int32 G = 0; G <= 40 && T > 0.5f; G += 20) for (int32 R = -60; R <= 30 && T > 0.5f; R += 30)
			T = FMath::Min(T, Dentro(Chiusa, Q * FRotator(0.f, G, R).Quaternion() * Base, Punto));
		return T;
	};
	for (int32 X = -96; X <= 96; X += 6) for (int32 Y = -8; Y <= 64; Y += 6)
	{
		const FVector V = FRotator(Y, Fronte + X, 0.f).Vector(), Occhio = MiraCalma(S, FVector2D(Fronte + X, Y)) + V * Lontano;
		const double Storta = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(V | S.Dir, -1.0, 1.0)));
		double C = bTronco ? 1.5 * FMath::Abs(FMath::FindDeltaAngleDegrees(Dritto, (double)(Fronte + X))) + 1.2 * FMath::Abs(Y - Binario) + (Storta > 80.0 ? 20.0 : 0.0)
			: Centra * (0.12 * FMath::Abs(X) + 0.2 * FMath::Abs(Y - 10)) + PesoStorta * FMath::Max(0.0, Storta - Storta0) + (Storta > 75.0 ? 100.0 : 0.0);
		// vicino a dov'e' gia': meno strada, meno mal di mare
		// lungo la costa, a mouse fermo, si va solo su e giu': di lato gira solo se la mano altrimenti entra nel cactus
		C += PesoStrada * (FMath::Abs(FMath::FindDeltaAngleDegrees(VistaMeta.X, Fronte + X)) * (bVerticale ? 40.0 : 1.0) + FMath::Abs(VistaMeta.Y - Y));
		C += 5.0 * FMath::Max(0.0, Terra() + 14.0 - Occhio.Z);
		if (C >= Costo) continue;
		for (const FVector4& K : Cactus->Solidi)
		{
			C += 3.0 * FMath::Max(0.0, 32.0 + K.W - FVector::Dist(Occhio, FVector(K)));		// la camera non sta addosso al cactus
			C += 10.0 * FMath::Max(0.0, K.W - FMath::PointDistToSegment(FVector(K), Presa + V * 2.0, Occhio));	// e niente copre la spina
		}
		if (C >= Costo) continue;
		C += 30.0 * FMath::Max(0.f, Tocco(V, Presa) - 0.5f);
		if (C < Costo) { Costo = C; Meglio = FVector2D(Fronte + X, Y); }
	}
	if (Tocca) *Tocca = Tocco(FRotator(Meglio.Y, Meglio.X, 0.f).Vector(), Presa);
	return Meglio;
}

float ADetenuto::Terra() const
{
	return bLavora && Cactus.IsValid() ? Cactus->GetActorLocation().Z : GetActorLocation().Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
}

/** Le spine attorno si piegano per far posto alle dita, invece di attraversarle */
void ADetenuto::ScansaSpine(float Dt)
{
	if (!bLavora || !Cactus.IsValid() || !Pelle) return;
	struct FDito { FVector A, B; float R; };
	TArray<FDito, TInlineAllocator<20>> Dita;
	auto Osso = [this](const TCHAR* N) { return Pelle->GetSocketLocation(FName(N)); };
	const FVector Palmo = Osso(TEXT("hand_r"));
	for (const TCHAR* D : { TEXT("thumb"), TEXT("index"), TEXT("middle"), TEXT("ring"), TEXT("pinky") })
	{
		const FVector P1 = Osso(*FString::Printf(TEXT("%s_01_r"), D)), P2 = Osso(*FString::Printf(TEXT("%s_02_r"), D)), P3 = Osso(*FString::Printf(TEXT("%s_03_r"), D));
		Dita.Add({ Palmo, P1, 3.0f });
		Dita.Add({ P1, P2, 1.65f });
		Dita.Add({ P2, P3, 1.5f });
		Dita.Add({ P3, P3 + (P3 - P2) * 0.85f, 1.35f });
	}
	if (Paglia != EPaglia::Tasca) Dita.Add({ Cannuccia->GetComponentLocation(), Cannuccia->GetComponentTransform().TransformPosition(FVector(0, 0, 19.5)), 0.7f });
	if (bPinz) Dita.Add({ Pinz->GetComponentLocation(), Pinz->GetComponentTransform().TransformPosition(FVector(0, 0, 14.f)), 0.9f });
	const FVector Centro = Mano->GetComponentLocation();
	const float K = 1.f - FMath::Exp(-16.f * Dt);
	for (int32 I = 0; I < Cactus->Spine.Num(); ++I)
	{
		FSpina& S = Cactus->Spine[I];
		if (S.bTolta || !S.Mesh) continue;
		const bool bSua = !bMano && (I == Indice || (bPreme && I == Seconda));
		FVector Spinta = FVector::ZeroVector;
		if (!bSua && !bMano && FVector::DistSquared(S.Base, Centro) < FMath::Square(40.f))
		{
			// quattro passate: a ognuna la spina, gia' piegata, si sposta di lato rispetto al dito che ancora tocca
			for (int32 G = 0; G < 4; ++G)
			{
				const FVector V = (S.Dir + Spinta).GetSafeNormal();
				FVector Ancora = FVector::ZeroVector;
				for (const FDito& D : Dita)
				{
					FVector P, Q;
					FMath::SegmentDistToSegmentSafe(S.Base + V * S.Lunghezza * 0.2f, S.Base + V * S.Lunghezza, D.A, D.B, P, Q);
					const float Manca = D.R + 0.3f - FVector::Dist(P, Q);
					if (Manca <= 0.f) continue;
					const FVector Lato = FVector::VectorPlaneProject(P - Q, S.Dir).GetSafeNormal();
					const float Leva = FMath::Max(S.Lunghezza * 0.35f, FVector::Dist(P, S.Base));
					Ancora += (Lato.IsZero() ? Mano->GetUpVector() : Lato) * Manca / Leva;
				}
				if (Ancora.IsZero()) break;
				Spinta = (Spinta + Ancora).GetClampedToMaxSize(1.7f);
			}
		}
		if (Spinta.IsZero() && S.Piega.IsZero()) continue;
		S.Piega = bSua ? FVector::ZeroVector : FMath::Lerp(S.Piega, Spinta, K);
		if (S.Piega.SizeSquared() < 0.0001f) S.Piega = FVector::ZeroVector;
		if (!(bSua && bPreme) && !(I == IndiceMolla && Molla > 0.f)) ACactusProva::Posa(S, 0.f);
	}
}

/** I graffi compaiono in fretta e guariscono piano: dopo due minuti restano segni leggeri, poi spariscono */
void ADetenuto::Guarisci(float Dt)
{
	if (!MatPelle) return;
	for (int32 I = 0; I < 6; ++I)
	{
		const bool bInfilata = NellaMano.ContainsByPredicate([I](const FSpina& X) { return X.Zona == I; });
		if (!bInfilata) Graffi[I] = FMath::Max(0.f, Graffi[I] - Dt * (Graffi[I] > 0.4f ? 0.005f : 0.0015f));
		GraffiVisti[I] = FMath::FInterpTo(GraffiVisti[I], Graffi[I], Dt, 9.f);
	}
	MatPelle->SetVectorParameterValue(TEXT("GraffiA"), FLinearColor(GraffiVisti[0], GraffiVisti[1], GraffiVisti[2], GraffiVisti[3]));
	MatPelle->SetVectorParameterValue(TEXT("GraffiB"), FLinearColor(GraffiVisti[4], GraffiVisti[5], 0.f, 0.f));
}

/** Tre maglie di ferro grosse appese alla manetta: oscillano lente e poco, e si fermano presto */
void ADetenuto::MuoviCatena(float Dt)
{
	if (!Pelle || Maglie.Num() < 3 || Pelle->GetBoneIndex(Polso) == INDEX_NONE) return;
	static const float Lunga[3] = { 1.80f * TagliaMano, 3.86f * TagliaMano, 4.00f * TagliaMano };
	const FTransform Osso = Pelle->GetBoneTransform(Pelle->GetBoneIndex(Polso), Pelle->GetComponentTransform());
	const FVector Attacco = Osso.TransformPosition(AttaccoCatena);
	if (!bCatena || FVector::DistSquared(Attacco, Catena[0]) > FMath::Square(80.f))
	{
		Catena[0] = Attacco;
		for (int32 I = 0; I < 3; ++I) Catena[I + 1] = Catena[I] - FVector(0, 0, Lunga[I]);
		for (int32 I = 0; I < 4; ++I) CatenaPrima[I] = Catena[I];
		bCatena = true;
		CorpoPrima = GetActorLocation(); VelPrima = GetVelocity();
	}
	// La catena viaggia con il corpo: camminando dritti pende e basta. A muoverla sono la mano, i giri e le partenze e le fermate
	const FVector Corpo = GetActorLocation(), Passo = Corpo - CorpoPrima, Vel = GetVelocity();
	const FVector Spinta = ((VelPrima - Vel) / FMath::Max(Dt, 0.004f) * 0.45f).GetClampedToMaxSize(420.f);
	CorpoPrima = Corpo; VelPrima = Vel;
	for (int32 I = 0; I < 4; ++I) { Catena[I] += Passo; CatenaPrima[I] += Passo; }
	// e' ferro pesante: quasi tutto il movimento del polso la porta con se', il resto diventa un'oscillazione lenta
	const FVector Meta = (Attacco - Catena[0]) * 0.72f;
	for (int32 I = 1; I < 4; ++I) { Catena[I] += Meta; CatenaPrima[I] += Meta; }
	const FVector Da = Catena[0];
	const int32 Giri = FMath::Clamp(FMath::CeilToInt(Dt * 240.f), 1, 24);
	const float H = Dt / Giri, Freno = FMath::Exp(-6.5f * H), Sabbia = Terra() + 0.8f;
	const float Ritmo1 = PassoCatena > 0.f ? H / PassoCatena : 1.f;	// i fotogrammi non durano tutti uguale
	PassoCatena = H;
	for (int32 G = 1; G <= Giri && H > 0.f; ++G)
	{
		Catena[0] = FMath::Lerp(Da, Attacco, (float)G / Giri);
		for (int32 I = 1; I < 4; ++I)
		{
			// lo spostamento per giro ha un tetto: la catena sbatte, non esplode
			const FVector V = ((Catena[I] - CatenaPrima[I]) * Freno * (G == 1 ? Ritmo1 : 1.f)).GetClampedToMaxSize(170.f * H);
			CatenaPrima[I] = Catena[I];
			Catena[I] += V + (Spinta + FVector(0, 0, -1150.f)) * H * H;
			Catena[I].Z = FMath::Max(Catena[I].Z, Sabbia);
		}
		for (int32 N = 0; N < 6; ++N) for (int32 I = 0; I < 3; ++I)
		{
			const FVector D = Catena[I + 1] - Catena[I];
			const FVector C = D * (1.f - Lunga[I] / FMath::Max(0.01f, D.Size()));
			if (I == 0) Catena[1] -= C;
			else { Catena[I] += C * 0.35f; Catena[I + 1] -= C * 0.65f; }
		}
		// tanto peso non si alza: ogni maglia si inclina al massimo di una ventina di gradi, e ripartendo da li' perde lo slancio
		for (int32 I = 0; I < 3; ++I)
		{
			const FVector D = Catena[I + 1] - Catena[I];
			const float Lato = D.Size2D(), Tetto = Lunga[I] * 0.36f;
			if (Lato <= Tetto || Catena[I + 1].Z <= Sabbia + 0.1f) continue;
			const FVector Giusto = Catena[I] + FVector(D.X * Tetto / Lato, D.Y * Tetto / Lato, -FMath::Sqrt(FMath::Square(Lunga[I]) - FMath::Square(Tetto)));
			const FVector Sposta = Giusto - Catena[I + 1];
			for (int32 J = I + 1; J < 4; ++J) { Catena[J] += Sposta; CatenaPrima[J] = FMath::Lerp(CatenaPrima[J] + Sposta, Catena[J], 0.5f); }
		}
	}
	const FVector Destra = Pelle->GetComponentTransform().GetUnitAxis(EAxis::X);
	for (int32 I = 0; I < 3; ++I)
	{
		Maglie[I]->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZX(Catena[I] - Catena[I + 1], Destra).ToQuat(), Catena[I], FVector(TagliaMano)));
	}
}

void ADetenuto::MuoviVolanti(float Dt)
{
	for (FSpinaInVolo& V : InVolo)
	{
		if (V.Mesh && V.bPresa) { if (VolaInMano(V, Dt)) { V.Mesh->DestroyComponent(); V.Mesh = nullptr; } continue; }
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
	InVolo.RemoveAll([](const FSpinaInVolo& V) { return !V.Mesh; });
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
	return FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../08_test/screenshot") / (bAutoTrucchi ? TEXT("trucchi") : bAutoInterfaccia ? TEXT("interfaccia") : bAutoRaccolta ? TEXT("raccolta") : bAutoSete ? TEXT("sete") : bAutoPinz ? TEXT("pinzette") : bAutoMacchina ? TEXT("macchinetta") : TEXT("prototipo_spina")));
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

/** Tutte le spine da prendere, una per una: da dove le guarda la camera e se la mano ci arriva dritta */
void ADetenuto::AutoVedute()
{
	const TWeakObjectPtr<ACactusProva> Prima = Cactus;
	const FVector2D MetaPrima = VistaMeta;
	bVerticale = false;
	int32 Quante = 0, Dritte = 0, Strette = 0;
	float Peggio = 0.f, Giro = 0.f, Alta = 0.f, Storta = 0.f;
	TArray<FString> Righe = { TEXT("cactus;rametto;attorno;altezza;camera attorno;camera in alto;spina storta;mano dentro cm") };
	int32 N = 0;
	for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It, ++N)
	{
		Cactus = *It;
		for (const FSpina& S : It->Spine)
		{
			if (S.Zona < 0 || S.Zona >= It->Limite()) continue;
			float T = 0.f;
			VistaMeta = FVector2D(It->Zone[S.Zona].Fuori.Rotation().Yaw, 10.f);
			const FVector2D V = Veduta(S, &T);
			const float X = FMath::FindDeltaAngleDegrees(It->Zone[S.Zona].Fuori.Rotation().Yaw, V.X), A = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FRotator(V.Y, V.X, 0.f).Vector() | S.Dir, -1.0, 1.0)));
			++Quante; Dritte += T <= 0.8f ? 1 : 0; Strette += T > 2.f ? 1 : 0;
			Peggio = FMath::Max(Peggio, T); Giro = FMath::Max(Giro, FMath::Abs(X)); Alta = FMath::Max<float>(Alta, V.Y); Storta = FMath::Max(Storta, A);
			Righe.Add(FString::Printf(TEXT("%d;%d;%.2f;%.2f;%.0f;%.0f;%.0f;%.1f"), N, S.Zona, S.Sul.X, S.Sul.Y, X, V.Y, A, T));
		}
	}
	Cactus = Prima; VistaMeta = MetaPrima;
	FFileHelper::SaveStringArrayToFile(Righe, *(CartellaProve() / TEXT("vedute.csv")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	Verifica(Quante > 0 && Dritte >= Quante * 9 / 10 && Strette == 0, FString::Printf(TEXT("mano dritta su %d spine di %d, %d entrano oltre 2 cm (la peggiore %.1f). La camera gira fino a %.0f gradi e sale a %.0f, la spina piu' storta sta a %.0f"), Dritte, Quante, Strette, Peggio, Giro, Alta, Storta));
}

void ADetenuto::Auto(float Dt)
{
	AutoTempo += Dt;
	if (bAutoMacchina) { AutoMacchina(Dt); return; }
	if (bAutoPinz) { AutoPinzette(Dt); return; }
	if (bAutoSete) { AutoSete(Dt); return; }
	if (bAutoRaccolta) { AutoRaccolta(Dt); return; }
	if (bAutoInterfaccia) { AutoInterfaccia(Dt); return; }
#if !UE_BUILD_SHIPPING
	if (bAutoTrucchi) { AutoTrucchi(Dt); return; }
#endif
	if (bLavora && !bMano && Miscela > 0.99f && InTasca <= 0.f)	// mentre va in tasca e' fuori dallo schermo
	{
		// quanto scendono, rispetto alla sabbia, il moncone, la manetta e l'ultima maglia
		const FTransform W = Mano->GetComponentTransform();
		for (const FVector& B : { FVector(-10.5f, 24.6f, -18.4f), FVector(-5.5f, 26.5f, -19.3f), FVector(-0.5f, 14.1f, -14.8f) }) AutoBasso = FMath::Min<float>(AutoBasso, W.TransformPosition(B).Z - Terra());
		AutoBasso = FMath::Min<float>(AutoBasso, Catena[3].Z - Terra());
		AutoAlzata = FMath::Max<float>(AutoAlzata, Scansata.GetAbsMax());
		const bool bFerma = FMath::Abs(FMath::FindDeltaAngleDegrees(Vista.X, VistaMeta.X)) < 10.f && VistaVel.Size() < 12.f;
		AutoCampoMin = FMath::Min(AutoCampoMin, Camera->FieldOfView); AutoCampoMax = FMath::Max(AutoCampoMax, Camera->FieldOfView);
		if (Paglia == EPaglia::Tasca && Dolore <= 0.f)
		{
			const float V = Camera->GetComponentQuat().AngularDistance(AutoSguardo) / FMath::Max(AutoDt, 0.004f);
			AutoCorsa = FMath::Max(AutoCorsa, FMath::RadiansToDegrees(V));
			// quanto corre lo sfondo sullo schermo, in larghezze di schermo al secondo: a pari giro, con il campo stretto corre di piu'
			if (AutoGiro > 1.3f && AutoGiro < 4.4f) { AutoScorre = FMath::Max(AutoScorre, V * 0.5f / FMath::Tan(FMath::DegreesToRadians(Camera->FieldOfView * 0.5f))); AutoResta = FMath::Max(AutoResta, AutoDaFare); }
		}
		if (Gesto == EGesto::Tira) { float& Q = bFerma ? AutoDentro : AutoPassaggio; Q = FMath::Max(Q, Compenetra); }
	}
	AutoSguardo = Camera->GetComponentQuat();
	AutoDt = Dt;	// il giro che si vede al prossimo fotogramma e' durato questo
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
		if (bAutoOzio) { if (AutoTempo > 5.f) { for (TActorIterator<ACactusProva> It(GetWorld()); It && !Cactus.IsValid(); ++It) Cactus = *It; AutoPasso = 7; Avanti(); } break; }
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
			Verifica(bLavora && Miscela > 0.99f && Scelta() != nullptr, TEXT("la camera arriva sul rametto e una spina e' scelta"));
			Foto(TEXT("02_ramo"));
			Avanti();
		}
		break;
	case 3:	// i colpi, uno per uno
	{
		if (AutoColpo >= UE_ARRAY_COUNT(Colpi))
		{
			// prima una passata lenta da sinistra a destra: la camera deve girare in un verso solo, senza strappi
			if (AutoGiro < 4.6f)
			{
				AutoGiro += Dt;
				AutoCursore = FVector2D(FMath::Clamp((AutoGiro - 1.2f) / 3.f, 0.f, 1.f), 0.5);
				if (AutoGiro > 1.3f && AutoGiro < 4.4f)
				{
					const float V = FMath::FindDeltaAngleDegrees(AutoVistaPrima, Vista.X);
					AutoIndietro += FMath::Max(0.f, V);
					AutoStrada += FMath::Abs(V);
					AutoSvelta = FMath::Max(AutoSvelta, FMath::Abs<float>(VistaVel.X));
					if ((AutoFilaTempo += Dt) > 0.2f && AutoQuadro < 16) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("giro_%02d"), AutoQuadro++)); }
				}
				if (AutoGiro > 2.5f && !bAutoVisto) { bAutoVisto = true; Verifica(!bDaSola, TEXT("muovendo il mouse la spina la sceglie chi gioca")); }
				AutoVistaPrima = Vista.X;
				AutoTempo = 0.f;
				if (AutoGiro >= 4.6f) { bAutoVisto = false; Verifica(AutoIndietro < 25.f && AutoSvelta < 250.f, FString::Printf(TEXT("passata da sinistra a destra: la camera gira in tutto di %.0f gradi, torna indietro di %.0f, al massimo va a %.0f gradi al secondo, resta indietro di %.0f gradi; sfondo a %.2f schermi al secondo"), AutoStrada, AutoIndietro, AutoSvelta, AutoResta, AutoScorre)); }
				break;
			}
			// il cursore va ai quattro bordi, su ogni ramo: il cerchio deve restare tutto nello schermo
			static const TCHAR* Lati[] = { TEXT("08_spina_in_alto"), TEXT("11_spina_a_sinistra"), TEXT("12_spina_a_destra"), TEXT("13_spina_in_basso") };
			static const FVector2D Bordi[] = { { 0.5, 0.03 }, { 0.03, 0.5 }, { 0.97, 0.5 }, { 0.5, 0.97 } };
			AutoCursore = Bordi[AutoPunta % 4];
			// si aspetta che la camera arrivi, e si segna quanto ci mette
			if (AutoTempo > 0.05f && AutoTempo < 4.f && (Attesa > 0.f || !Scelta() || AutoDaFare > 3.f || (Mira - MiraMeta).Size() > 2.f)) { AutoArrivo = FMath::Max(AutoArrivo, AutoTempo); break; }
			if (AutoTempo > 0.75f && !bAutoFoto && AutoPunta < 4) { bAutoFoto = true; Foto(Lati[AutoPunta]); }
			if (AutoTempo > 0.9f && (AutoPunta >= 4 || bAutoFoto))
			{
				const FSpina* S = Scelta();
				FVector2D C(0, 0);
				int32 L = 1, A = 1;
				if (APlayerController* PC = Cast<APlayerController>(GetController())) PC->GetViewportSize(L, A);
				const float R = P->RaggioCerchio * 1.3f * A / 900.f;
				const bool bDentro = S && PuntoSpina(*S, C) && C.X > R && C.Y > R && C.X < L - R && C.Y < A - R;
				Verifica(bDentro, FString::Printf(TEXT("rametto %d, bordo %d: cerchio intero (%.0f, %.0f)"), Zona + 1, AutoPunta % 4 + 1, C.X, C.Y));
				AutoTempo = 0.f;
				bAutoFoto = false;
				if (++AutoPunta % 4 == 0) VaiAZona(Zona + 1);
				if (AutoPunta >= 4 * Cactus->Rametti) { AutoCursore = FVector2D(0.5, 0.5); Verifica(AutoCorsa < P->VelocitaCamera * 1.15f && AutoArrivo < 1.2f && AutoCampoMax - AutoCampoMin < 0.5f, FString::Printf(TEXT("camera al cactus, rametti compresi: al massimo %.0f gradi al secondo, dal bordo piu' lontano arriva in %.2f secondi; campo visivo fra %.1f e %.1f gradi"), AutoCorsa, AutoArrivo, AutoCampoMin, AutoCampoMax)); Avanti(); }
			}
			break;
		}
		const FColpo& C = Colpi[AutoColpo];
		const FSpina* S = Scelta();
		// il secondo gesto a fotogrammi, per guardare il movimento
		if (AutoColpo >= 1 && AutoFila < 16 && (bPreme || AutoFila > 0) && (AutoFilaTempo += Dt) > 0.13f) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("gesto_%02d"), AutoFila++)); }
		if (AutoColpo == 1 && Gesto == EGesto::Strappa && TempoGesto > 0.25f && !bAutoFoto && !bPreme) { bAutoFoto = true; Foto(TEXT("09_spina_fra_le_dita")); Verifica(FraLeDita != nullptr, TEXT("la spina strappata resta fra le dita")); }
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
			if (AutoColpo == 3 && !bAutoFoto && Riempito > S->Centro + Meta * 1.1f) { bAutoFoto = true; Foto(TEXT("14_troppo_tardi")); }
			const float Passo = Dt * Ritmo() / P->Tempo(S->Taglia);
			if (Riempito + Passo * 1.5f >= Voluto)
			{
				const int64 Prima = Tasca + ATerra(true);	// tolte ma non ancora raccolte
				const int32 Pun = Punture(), Val = P->Valore(S->Taglia);
				Riempito = Voluto;
				bAutoGiu = false;
				Rilascia();
				const bool bPreso = C.Atteso == EEsito::Giusto || C.Atteso == EEsito::Perfetto;
				Verifica(UltimoEsito == C.Atteso && Tasca == 0 && ATerra(true) - Prima == (bPreso ? Val * Premio() : C.Atteso == EEsito::Tardi ? -FMath::Min<int64>(Prima, FMath::RoundToInt(P->PersePerPuntura)) : 0) && Punture() - Pun == (C.Atteso == EEsito::Tardi ? 1 : 0),
					FString::Printf(TEXT("colpo %d: esito %d (atteso %d), spine a terra %lld, punture %d"), AutoColpo + 1, (int32)UltimoEsito, (int32)C.Atteso, ATerra(true), Punture()));
				if (C.Atteso == EEsito::Tardi) Foto(TEXT("04_puntura"));
				if (AutoColpo == 2) { AutoVedute(); AutoCannuccia(); }
				if (AutoColpo == 6) { Foto(TEXT("05_perfetta")); Verifica(Premio() == 2, TEXT("tre perfette di fila: premio x2")); }
				++AutoColpo;
				bAutoVisto = false;
				bAutoFoto = false;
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
			Esci();
			Avanti();
		}
		break;
	case 5:
	{
		// lontano dal cactus, mentre si esplora
		if (!bMano && AutoTempo > 1.2f && Punture() > 0 && !bAutoVisto) { bAutoVisto = true; CambiaMano(true); Verifica(bMano && !bLavora, TEXT("la mano si guarda anche esplorando")); }
		const FSpina* S = Scelta();
		if (bAutoVisto && !bAutoFoto && AutoTempo > 2.2f) { bAutoFoto = true; Foto(TEXT("10_mano_esplorando")); }
		if (!bPreme && !bAutoGiu && S && Attesa <= 0.f && AutoTempo > 2.6f) { bAutoGiu = true; break; }
		if (bPreme && S && Riempito + 0.03f >= S->Centro)
		{
			Riempito = S->Centro;
			bAutoGiu = false;
			Rilascia();
			Verifica(Punture() == 0 && !Gesti() && !Cast<APlayerController>(GetController())->bShowMouseCursor, TEXT("la spina esce dalla mano e si torna a esplorare"));
			Entra(Cactus.Get());
			AcquaMeta = 0.26f;	// fra poco avra' sete
			AutoSole = AutoCambi = AutoStorte = 0; AutoLato = AutoLatoTot = 0.f;
			Cannucce = MaxCannucce;	// comprarle e' la prova della macchinetta
			AutoFila = 0;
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
			Verifica(Cactus.IsValid() && !Cactus->DaFare(), FString::Printf(TEXT("cactus pulito e bevuto (%d sorsi), la camera torna libera"), Bevute));
			Verifica(AutoSole > 50 && AutoCambi <= 9 * Cactus->Rametti && AutoStorte * 20 <= AutoSole && AutoLato <= 20.f, FString::Printf(TEXT("a mouse fermo: %d spine prese da sole, %d cambi di costa; sulla stessa costa la camera gira di lato %d volte (contro il tronco la mano non ci sta), al massimo di %.0f gradi; in tutto %.0f"), AutoSole, AutoCambi, AutoStorte, AutoLato, AutoLatoTot));
			Verifica(AutoTocca < 1.f, FString::Printf(TEXT("mano fuori dal cactus mentre infila e beve: al massimo si sfiorano per %.1f cm"), AutoTocca));
			Verifica(AutoLontana < 0.8f, FString::Printf(TEXT("la cannuccia entra nel punto scelto: scarto massimo %.2f cm, storta di %.1f gradi"), AutoLontana, AutoStorta));
			Avanti();
			break;
		}
		if (S && S->bTolta) { AutoBeve(Dt); break; }
		if (!bPreme && !bAutoGiu && S && Attesa <= 0.f) { bAutoGiu = true; break; }
		if (bPreme && S)
		{
			Riempito = S->Centro;
			bAutoGiu = false;
			Rilascia();
		}
		if (AutoTempo > 110.f) { Verifica(false, TEXT("il cactus non finisce")); AutoPasso = 90; }
		break;
	}
	case 7:
		if (AutoTempo > 1.5f)
		{
			Verifica(Miscela < 0.01f, TEXT("si torna a camminare"));
			Verifica(AutoBasso > 0.f, FString::Printf(TEXT("mano e catena fuori dalla sabbia: il punto piu' basso sta a %.1f cm, la mano ha ruotato fino a %.0f gradi"), AutoBasso, AutoAlzata));
			Verifica(AutoDentro < 1.5f, FString::Printf(TEXT("mano fuori dal cactus mentre tira: al massimo si sfiorano per %.1f cm"), AutoDentro));
			Verifica(AutoPassaggio < 3.f, FString::Printf(TEXT("mentre la camera sta ancora girando si sfiorano al massimo per %.1f cm"), AutoPassaggio));
			AutoFila = 0;
			bAutoVisto = false;
			Avanti();
		}
		break;
	case 8:	// cammina, gira e si ferma: la catena a fotogrammi
		AutoAvanti = AutoTempo < 1.3f ? 1 : 0;
		if (AutoTempo < 0.4f || (AutoTempo > 0.8f && AutoTempo < 1.3f)) AddControllerYawInput(Dt * (AutoTempo < 0.4f ? -60.f : 45.f));
		if ((AutoFilaTempo += Dt) > 0.2f && AutoFila < 12) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("cammino_%02d"), AutoFila++)); }
		if (AutoTempo > 2.6f && !bPannello) { bPannello = true; }
		if (AutoTempo > 1.f && AutoTempo < 1.1f && !bAutoVisto) { bAutoVisto = true; Verifica(Gesto == EGesto::Passo, TEXT("camminando la mano va a tempo con i passi")); }
		if (AutoTempo > 2.5f && bAutoVisto) { bAutoVisto = false; Verifica(Gesto == EGesto::Riposo, TEXT("da fermi la mano sta a riposo")); }
		if (AutoTempo > 3.1f) { Foto(TEXT("07_pannello")); bPannello = false; AutoFilaTempo = 0.f; UltimoGioco = EGesto::Quanti; Avanti(); if (!bAutoOzio) AutoPasso = 90; }
		break;
	case 9:	// fermi: il primo giochetto deve partire da solo, gli altri si chiamano uno per uno
	{
		static const EGesto Giochi[] = { EGesto::Moneta, EGesto::Tamburella };
		static const TCHAR* Nomi[] = { TEXT("moneta"), TEXT("tamburella") };
		if (AutoGioco >= 2) { AutoFila = 0; Avanti(); break; }
		const bool bSuo = Gesto == Giochi[AutoGioco];
		if (!bAutoVisto)
		{
			if (bSuo) { bAutoVisto = true; Verifica(AutoTempo < 10.f && Moneta->IsVisible() == HaMoneta(), FString::Printf(TEXT("gioco da fermo: %s, dopo %.1f secondi"), Nomi[AutoGioco], AutoTempo)); AutoFila = 0; AutoFilaTempo = 1.f; }
			else if (AutoGioco > 0 && AutoTempo > 0.8f && Cambio == EGesto::Quanti && Scesa <= 0.f) Gioca(Giochi[AutoGioco]);
			else if (AutoTempo > 14.f) { Verifica(false, FString::Printf(TEXT("il gioco non parte: %s"), Nomi[AutoGioco])); AutoPasso = 90; }
			break;
		}
		if (!bSuo) { Verifica(Gesto == EGesto::Riposo && !Moneta->IsVisible(), FString::Printf(TEXT("finito %s, la mano torna a riposo"), Nomi[AutoGioco])); ++AutoGioco; bAutoVisto = false; AutoTempo = 0.f; break; }
		if ((AutoFilaTempo += Dt) > (AutoGioco == 0 ? 0.3f : 0.16f) && AutoFila < 24) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("ozio_%s_%02d"), Nomi[AutoGioco], AutoFila++)); }
		break;
	}
	case 10:	// si parte a meta' della moneta: sparisce sotto lo schermo e la mano riprende il passo
		if (AutoFila == 0) { AutoFila = 1; Gioca(EGesto::Moneta); }
		AutoAvanti = AutoTempo > 2.f && AutoTempo < 3.2f ? -1 : 0;
		if (AutoFila == 1 && AutoTempo > 1.9f) { AutoFila = 2; Verifica(Moneta->IsVisible(), TEXT("la moneta e' in mano")); }
		if (AutoFila == 2 && AutoTempo > 2.7f) { AutoFila = 3; Verifica(!Moneta->IsVisible() && Gesto == EGesto::Passo, TEXT("partendo la moneta torna in tasca e la mano riprende il passo")); }
		if (AutoTempo > 3.8f) { AutoFila = 0; Avanti(); }
		break;
	case 11:	// dal gioco dritti a spinare
		if (AutoFila == 0) { AutoFila = 1; Gioca(EGesto::Moneta); }
		if (AutoFila == 1 && AutoTempo > 1.f && Cactus.IsValid()) { AutoFila = 2; Cactus->Costruisci(); Entra(Cactus.Get()); }
		if (AutoFila == 2 && AutoTempo > 2.6f) { AutoFila = 3; Verifica(bLavora && Scelta() && Gesto == EGesto::Attesa && !Moneta->IsVisible(), TEXT("cliccando il cactus a meta' gioco la mano torna quella che spina")); Foto(TEXT("20_dal_gioco_al_cactus")); }
		if (AutoTempo > 3.f) AutoPasso = 90;
		break;
	case 90:
	{
		Verifica(AutoErrori == 0, FString::Printf(TEXT("fine prova: %d errori, %lld spine a terra"), AutoErrori, ATerra(false)));
		FFileHelper::SaveStringArrayToFile(AutoRighe, *(CartellaProve() / (bAutoOzio ? TEXT("esito_ozio.txt") : TEXT("esito.txt"))), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		Avanti();
		break;
	}
	case 91:
		if (AutoTempo > 1.5f) FPlatformMisc::RequestExit(false);
		break;
	default: break;
	}
}
