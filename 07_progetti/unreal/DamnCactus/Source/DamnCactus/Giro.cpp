#include "Giro.h"
#include "Animale.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Detenuto.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

AGiro::AGiro() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Radice")); }

void AGiro::BeginPlay()
{
	Super::BeginPlay();
	const bool bProva = FParse::Param(FCommandLine::Get(), TEXT("ProvaGiro")) || FCString::Strifind(FCommandLine::Get(), TEXT("-ProvaGiro="));
	bTempi = FParse::Param(FCommandLine::Get(), TEXT("Tempi"));
	Ultima = Tappe.Num() - 1;
	int32 Una = -1;
	if (FParse::Value(FCommandLine::Get(), TEXT("ProvaGiro="), Una) && Tappe.IsValidIndex(Una)) Ora = Ultima = Una;
	bPiedi = FParse::Param(FCommandLine::Get(), TEXT("ProvaPiedi"));
	bCompra = FParse::Param(FCommandLine::Get(), TEXT("ProvaCompra"));
	SetActorTickEnabled(bPiedi || bCompra || (bProva && Tappe.Num() > 0));
}

void AGiro::Compra(APlayerController* PC, float Dt)
{
	ADetenuto* Io = Cast<ADetenuto>(PC->GetPawn());
	AAnimale* Lui = nullptr;
	for (TActorIterator<AAnimale> It(GetWorld()); It; ++It) if (!It->ClipIncontro.IsNone()) Lui = *It;
	if (!Io || !Lui) return;
	const float Era = Tempo;
	Tempo += Dt;
	auto Scatta = [&](float Quando) { return Era < Quando && Tempo >= Quando; };
	auto Tasto = [&](EInputEvent Come) { PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E, Come, Come == IE_Pressed ? 1.f : 0.f)); };
	auto Scatto = [&](const TCHAR* N) { FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../08_test/screenshot/vetrina")) / N, true, false); };
	auto Riga = [&](const TCHAR* Cosa) { Misure += FString::Printf(TEXT("%s: distanza %.0f cm, invito a schermo %s, puo' vendere %s\n"), Cosa, FVector::Dist2D(Io->GetActorLocation(), Lui->GetActorLocation()), Io->MercanteVicino() ? TEXT("si") : TEXT("no"), Lui->PuoIncontrare(Io->GetActorLocation()) ? TEXT("si") : TEXT("no")); };
	if (Tempo < 1.f) Io->SetActorLocation(Lui->GetActorLocation() + Lui->GetActorForwardVector() * 600.f + FVector(0., 0., 100.));
	PC->SetControlRotation((Lui->GetActorLocation() - Io->GetActorLocation()).GetSafeNormal2D().Rotation() + FRotator(-4.f, 0.f, 0.f));
	if (Scatta(2.f)) { Riga(TEXT("da lontano, E premuto")); Tasto(IE_Pressed); }
	if (Scatta(2.1f)) Tasto(IE_Released);
	if (Scatta(2.6f)) Riga(TEXT("dopo E da lontano"));
	if (Tempo > 3.f && Tempo < 9.f && FVector::Dist2D(Io->GetActorLocation(), Lui->GetActorLocation()) > 210.f) Io->AddMovementInput(Io->GetActorForwardVector(), 1.f);
	if (Scatta(9.5f)) { Riga(TEXT("da vicino")); Scatto(TEXT("compra_1.png")); }
	if (Scatta(10.f)) Tasto(IE_Pressed);
	if (Scatta(10.1f)) Tasto(IE_Released);
	if (Scatta(10.5f)) Riga(TEXT("dopo E da vicino"));
	if (Scatta(12.f)) Tasto(IE_Pressed);		// a meta' vendita non succede niente
	if (Scatta(12.1f)) Tasto(IE_Released);
	if (Scatta(13.4f)) Scatto(TEXT("compra_2.png"));
	if (Scatta(18.f)) Riga(TEXT("un attimo prima della fine"));
	if (Scatta(19.2f)) { Riga(TEXT("finita la vendita")); Scatto(TEXT("compra_3.png")); }
	if (Tempo < 20.f) return;
	FFileHelper::SaveStringToFile(Misure, *FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../08_test/report/vetrina_compra.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	SetActorTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}

void AGiro::Tick(float Dt)
{
	Super::Tick(Dt);
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC) return;
	if (bCompra) { Compra(PC, Dt); return; }
	if (bPiedi)
	{
		APawn* Io = PC->GetPawn();
		if (!Io) return;
		Tempo += Dt;
		if (Tempo < 2.f) { Dove = Io->GetActorLocation(); return; }
		if (Tempo < 6.f) { Io->AddMovementInput(Io->GetActorForwardVector(), 1.f); return; }
		const FVector Qui = Io->GetActorLocation();
		if (Foto++ == 0) { FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../08_test/screenshot/vetrina/a_piedi.png")), true, false); return; }
		if (Tempo < 7.f) return;
		FFileHelper::SaveStringToFile(FString::Printf(TEXT("da %s a %s: %.0f cm\n"), *Dove.ToString(), *Qui.ToString(), FVector::Dist2D(Dove, Qui)), *FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../08_test/report/vetrina_piedi.txt")));
		SetActorTickEnabled(false);
		FPlatformMisc::RequestExit(false);
		return;
	}
	if (!Occhio)
	{
		Occhio = GetWorld()->SpawnActor<ACameraActor>();
		Occhio->GetCameraComponent()->SetConstraintAspectRatio(false);
		PC->ConsoleCommand(TEXT("r.SetNearClipPlane 2"));
		if (bTempi) { PC->ConsoleCommand(TEXT("t.MaxFPS 0")); PC->ConsoleCommand(TEXT("r.VSync 0")); }
	}
	PC->SetViewTarget(Occhio);
	if (PC->GetPawn()) PC->GetPawn()->SetActorHiddenInGame(true);
	const FTappa& T = Tappe[Ora];
	const float U = FMath::Clamp(Tempo / FMath::Max(0.1f, T.Secondi), 0.f, 1.f), K = FMath::Lerp(U, U * U * (3.f - 2.f * U), 0.6f);
	if (T.Segui)
	{
		const FVector Lui = T.Segui->GetActorLocation();
		Dove = DoveTappa == Ora ? FMath::VInterpTo(Dove, Lui, Dt, 5.f) : Lui;
	}
	else Dove = FVector::ZeroVector;
	DoveTappa = Ora;
	const FVector P = Dove + FMath::Lerp(T.Da, T.A, K);
	Occhio->GetCameraComponent()->SetFieldOfView(T.Campo);
	Occhio->SetActorLocationAndRotation(P, (Dove + FMath::Lerp(T.GuardaDa, T.GuardaA, K) - P).Rotation());
	const double Adesso = FPlatformTime::Seconds();
	if (Attesa > 0.f) { Attesa -= Dt; Prima = Adesso; return; }		// il tempo di caricare le texture e assestare la luce
	if (bTempi) { const double Ms = (Adesso - Prima) * 1000.; Somma += Ms; Massimo = FMath::Max(Massimo, Ms); ++Quanti; }
	else FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../08_test")) / FString::Printf(TEXT("screenshot/vetrina/film/f%04d.png"), Foto++), false, false);
	Prima = Adesso;
	Tempo += Dt;
	if (AAnimale* Lui = Cast<AAnimale>(T.Segui)) if (Tempo > 5.f && Tempo - Dt <= 5.f) Lui->Incontra();		// al quinto secondo si compra
	if (Tempo < T.Secondi) return;
	Misure += FString::Printf(TEXT("tappa %d %s: %d fotogrammi"), Ora, *T.Nome.ToString(), bTempi ? Quanti : Foto);
	if (bTempi) Misure += FString::Printf(TEXT(", in media %.1f ms, il peggiore %.1f ms"), Somma / FMath::Max(1, Quanti), Massimo);
	Misure += TEXT("\n");
	Tempo = 0.f; Somma = Massimo = 0.; Quanti = 0; Attesa = bTempi ? 1.5f : 0.4f;
	if (++Ora <= Ultima) return;
	Ora = Ultima;
	FFileHelper::SaveStringToFile(Misure, *(FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../08_test/report")) / (bTempi ? TEXT("vetrina_tempi.txt") : TEXT("vetrina_giro.txt"))), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	SetActorTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}
