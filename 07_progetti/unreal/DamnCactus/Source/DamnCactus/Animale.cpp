#include "Animale.h"
#include "AnimMano.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

namespace
{
	const FName Raccolta(TEXT("raccolta")), Scarico(TEXT("scarico"));
	// dai tempi di 02_modelli/personaggi/armadillo/armadillo.json
	const float TPresa = 0.5f, TLancio = 0.6f, TArrivo = 0.95f;
	float Morbido(float X) { return FMath::SmoothStep(0.f, 1.f, X); }
}

AAnimale::AAnimale()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Radice"));
	Corpo = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Corpo"));
	Corpo->SetupAttachment(RootComponent);
	Corpo->SetRelativeRotation(FRotator(0.f, -90.f, 0.f));		// il modello guarda +Y, l'attore +X
	Corpo->SetCollisionProfileName(TEXT("NoCollision"));
	Corpo->BoundsScale = 1.6f;
	Corpo->bComponentUseFixedSkelBounds = true;	// l'ingombro e' quello allargato all'importazione
	Spine = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Spine"));
	Spine->SetupAttachment(RootComponent);
	Spine->SetUsingAbsoluteLocation(true); Spine->SetUsingAbsoluteRotation(true); Spine->SetUsingAbsoluteScale(true);
	Spine->SetCollisionProfileName(TEXT("NoCollision"));
}

UAnimMano* AAnimale::Anim() const { return Cast<UAnimMano>(Corpo->GetAnimInstance()); }

void AAnimale::Vesti()
{
	if (Nome.IsNone()) return;
	const FString N = Nome.ToString();
	if (USkeletalMesh* S = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/DamnCactus/%s/SK_%s.SK_%s"), *N, *N, *N))) if (Corpo->GetSkeletalMeshAsset() != S) Corpo->SetSkeletalMesh(S);
}

void AAnimale::OnConstruction(const FTransform& T) { Super::OnConstruction(T); Vesti(); }

void AAnimale::BeginPlay()
{
	Super::BeginPlay();
	Vesti();
	Corpo->SetAnimInstanceClass(UAnimMano::StaticClass());
	Corpo->AddTickPrerequisiteActor(this);
	const FString N = Nome.ToString();
	bool bTutte = Corpo->GetSkeletalMeshAsset() != nullptr && Atti.Num() > 0;
	for (const FAtto& A : Atti)
	{
		if (Clip.Contains(A.Clip)) continue;
		UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/DamnCactus/%s/A_%s_%s.A_%s_%s"), *N, *N, *A.Clip.ToString(), *N, *A.Clip.ToString()));
		if (!S) { UE_LOG(LogTemp, Error, TEXT("DamnCactus: a %s manca l'animazione %s"), *N, *A.Clip.ToString()); bTutte = false; }
		Clip.Add(A.Clip, S);
	}
	bVende = !ClipIncontro.IsNone();
	if (!bTutte) { ClipIncontro = NAME_None; SetActorTickEnabled(false); return; }	// senza movimenti (nel repository pubblico) resta in posa, ma vende lo stesso
	if (!ClipIncontro.IsNone())
	{
		UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/DamnCactus/%s/A_%s_%s.A_%s_%s"), *N, *N, *ClipIncontro.ToString(), *N, *ClipIncontro.ToString()));
		if (S) Clip.Add(ClipIncontro, S); else ClipIncontro = NAME_None;
	}
	PreparaStrada();
	if (UAnimMano* A = Anim()) { A->bInerzia = true; for (const TPair<FName, float>& T : Sguardo) A->Torsione.Add(T); }
	Casa = GetActorTransform();
	Tempo = -Ritardo;
	FString Chi;
	bProva = FParse::Value(FCommandLine::Get(), TEXT("ProvaAnimale="), Chi) && Chi == N && Ritardo == 0.f;	// di una fila si prova la prima, le altre sono gia' avanti
	if (bProva) Tempo = 0.f;
	PreparaSpine();
	if (Preso)
	{
		InBocca = NewObject<UStaticMeshComponent>(this, NAME_None, RF_Transient);
		InBocca->SetStaticMesh(Preso);
		InBocca->SetupAttachment(RootComponent);
		InBocca->SetUsingAbsoluteLocation(true); InBocca->SetUsingAbsoluteRotation(true); InBocca->SetUsingAbsoluteScale(true);
		InBocca->SetCollisionProfileName(TEXT("NoCollision"));
		InBocca->RegisterComponent();
		if (Luce > 0.f)
		{
			Fiamma = NewObject<UPointLightComponent>(this, NAME_None, RF_Transient);
			Fiamma->SetupAttachment(InBocca);
			Fiamma->SetRelativeLocation(PostoLuce);
			Fiamma->SetIntensityUnits(ELightUnits::Candelas);
			Fiamma->SetIntensity(Luce);
			Fiamma->SetLightColor(FLinearColor(1.f, 0.55f, 0.22f));
			Fiamma->SetAttenuationRadius(700.f);
			Fiamma->SetSourceRadius(2.f);
			Fiamma->RegisterComponent();
			InBocca->SetCastShadow(false);		// il vetro e la gabbia non spengono la fiamma
		}
		AttesoQui = ProssimaPresa();
		DaQuandoCaduto = 9.f;
	}
	// ritardo negativo: parte gia' avanti sul percorso (la fila delle formiche)
	if (Ritardo < 0.f && !bProva)
	{
		Tempo = 0.f;
		for (float S = -Ritardo; S > 0.f; S -= 1.f / 60.f) Tick(1.f / 60.f);
	}
}

// ---------------------------------------------------------------- la strada

void AAnimale::PreparaStrada()
{
	auto Vel = [this](const FAtto& A, float T) -> float
	{
		if (A.Passi.Num() < 2) return A.Velocita;
		const float U = FMath::Fmod(T, Clip[A.Clip]->GetPlayLength()) * 60.f; const int32 K = FMath::Clamp(FMath::FloorToInt(U), 0, A.Passi.Num() - 2);
		return FMath::Lerp(A.Passi[K], A.Passi[K + 1], FMath::Clamp(U - K, 0.f, 1.f));
	};
	Strada.Reset();
	for (int32 I = 0; I < Atti.Num(); ++I)
	{
		const FAtto& A = Atti[I]; const FAtto& P = Atti[(I + Atti.Num() - 1) % Atti.Num()];
		const float Fine = P.Passi.Num() > 1 ? P.Passi.Last() : P.Velocita, Lunga = Clip[A.Clip]->GetPlayLength() * A.Volte;
		auto V = [&](float T) { return FMath::Lerp(Fine, Vel(A, T), Morbido(T / FMath::Max(0.01f, Sfuma))); };
		TArray<float> S; S.Add(0.f);
		const int32 N = FMath::Max(1, FMath::RoundToInt(Lunga * 60.f));
		for (int32 K = 0; K < N; ++K) S.Add(S.Last() + 0.5f * (V(K / 60.f) + V((K + 1) / 60.f - 0.0001f)) / 60.f);
		Strada.Add(MoveTemp(S));
	}
}

float AAnimale::Fatta(int32 I, float T) const
{
	const TArray<float>& S = Strada[I];
	const float U = FMath::Clamp(T * 60.f, 0.f, float(S.Num() - 1)); const int32 K = FMath::Min(FMath::FloorToInt(U), S.Num() - 2);
	return FMath::Lerp(S[K], S[K + 1], U - K);
}

void AAnimale::Piega(int32 I, float S, float& Gradi, float& Curva) const
{
	const float Tutta = Strada[I].Last(), Giro = Atti[I].Giro, R = 0.2f;
	Gradi = Curva = 0.f;
	if (Tutta < 0.01f || Giro == 0.f) return;
	const float U = FMath::Clamp(S / Tutta, 0.f, 1.f);
	Gradi = Giro * (U < R ? U * U / (2.f * R) : U < 1.f - R ? U - R * 0.5f : 1.f - R - FMath::Square(1.f - U) / (2.f * R)) / (1.f - R);
	Curva = FMath::DegreesToRadians(Giro) / Tutta * FMath::Min(1.f, FMath::Min(U, 1.f - U) / R) / (1.f - R);
}

void AAnimale::Vai(FTransform& Q, int32 I, float Da, float A) const
{
	// a passetti corti, cosi' la strada e' la stessa a ogni velocita' di gioco
	const int32 N = FMath::Max(1, FMath::CeilToInt((A - Da) * 60.f));
	float S0 = Fatta(I, Da), G0, G1, C;
	Piega(I, S0, G0, C);
	for (int32 K = 1; K <= N; ++K)
	{
		const float S1 = Fatta(I, FMath::Lerp(Da, A, float(K) / N));
		Piega(I, S1, G1, C);
		const FQuat Meta(FVector::UpVector, FMath::DegreesToRadians(G1 - G0) * 0.5);
		Q.SetRotation(Q.GetRotation() * Meta);
		Q.AddToTranslation(Q.GetRotation().GetForwardVector() * (S1 - S0));
		Q.SetRotation((Q.GetRotation() * Meta).GetNormalized());
		S0 = S1; G0 = G1;
	}
}

// ---------------------------------------------------------------- l'incontro

bool AAnimale::PuoIncontrare(const FVector& Da) const
{
	return bVende && !bIncontro && FVector::Dist2D(Da, GetActorLocation()) < Raggio && FVector::DotProduct((Da - GetActorLocation()).GetSafeNormal2D(), GetActorForwardVector()) > 0.25f;
}

bool AAnimale::Incontra()
{
	if (ClipIncontro.IsNone() || bIncontro) return false;
	bIncontro = true; TempoIncontro = 0.f;
	return true;
}

/** Segue con lo sguardo chi si avvicina; vero = sta facendo il gesto dell'incontro */
bool AAnimale::Guardati(float Dt)
{
	UAnimMano* A = Anim();
	const APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	float Voluto = 0.f;
	if (PC && PC->PlayerCameraManager)
	{
		const FVector V = PC->PlayerCameraManager->GetCameraLocation() - GetActorLocation();
		const float G = FMath::FindDeltaAngleDegrees(GetActorRotation().Yaw, V.Rotation().Yaw);
		if (V.Size2D() < 620.f && FMath::Abs(G) < 115.f) Voluto = FMath::Clamp(G, -58.f, 58.f) * (bIncontro ? 1.f : 0.75f);
	}
	Occhiata = FMath::FInterpTo(Occhiata, Voluto, Dt, bIncontro ? 4.f : 2.2f);
	OcchiataLenta = FMath::FInterpTo(OcchiataLenta, Occhiata, Dt, 4.f);
	A->Guarda = OcchiataLenta;
	if (!bIncontro) return false;
	TempoIncontro += Dt;
	const float Lunga = Clip[ClipIncontro]->GetPlayLength();
	if (TempoIncontro >= Lunga) { bIncontro = false; Atto = 0; Tempo = 0.f; return false; }
	A->Mostra(Clip[ClipIncontro], TempoIncontro, 0.5f);
	A->Avanza(Dt);
	return true;
}

void AAnimale::Tick(float Dt)
{
	Super::Tick(Dt);
	UAnimMano* A = Anim();
	if (!A) return;
	Dt = FMath::Min(Dt, 0.05f);
	if (!ClipIncontro.IsNone() && Guardati(Dt)) { MuoviPreso(Dt); if (bProva) Prova(Dt); return; }
	const float Era = FMath::Max(0.f, Tempo);
	float Inizio = Era;
	Tempo += Dt;
	if (Tempo < 0.f) { A->Mostra(Clip[Atti[0].Clip], 0.f, 0.f); return; }
	float Lunga = Clip[Atti[Atto].Clip]->GetPlayLength() * Atti[Atto].Volte;
	while (Tempo >= Lunga)
	{
		Tempo -= Lunga;
		{ FTransform Q = GetActorTransform(); Vai(Q, Atto, Inizio, Lunga); SetActorTransform(Q); Inizio = 0.f; }
		if (Atti[Atto].Clip == Raccolta) bCarico = true;
		if (Atti[Atto].Clip == Scarico) bCarico = false;
		const bool bMangiato = InBocca && Atti[Atto].Clip == ClipPresa;
		Atto = (Atto + 1) % Atti.Num();
		if (Atto == 0) ++Giri;
		if (Atti[Atto].Clip == Raccolta) for (FSpinaPortata& S : Portate) S.bPartita = false;
		if (Atti[Atto].Clip == Scarico) for (FSpinaPortata& S : Portate) S.bPartita = false;
		Lunga = Clip[Atti[Atto].Clip]->GetPlayLength() * Atti[Atto].Volte;
		if (bMangiato) { AttesoQui = ProssimaPresa(); DaQuandoCaduto = -1.2f; }
	}
	const FAtto& T = Atti[Atto];
	const float Una = Clip[T.Clip]->GetPlayLength();
	{ FTransform Q = GetActorTransform(); Vai(Q, Atto, Inizio, Tempo); SetActorTransform(Q); }
	float Gradi = 0.f;
	Piega(Atto, Fatta(Atto, Tempo), Gradi, A->Curva);
	A->Mostra(Clip[T.Clip], FMath::Fmod(Tempo, Una), Sfuma);
	A->Avanza(Dt);
	MuoviSpine();
	MuoviPreso(Dt);
	if (bProva) Prova(Dt);
}

// ---------------------------------------------------------------- le spine sulla schiena

void AAnimale::PreparaSpine()
{
	if (OssoCarico.IsNone()) return;
	Spine->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/DamnCactus/Cactus/SM_Spina_A.SM_Spina_A")));
	if (!Spine->GetStaticMesh()) return;
	Spine->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/DamnCactus/Saguaro/M_SpinaCalda.M_SpinaCalda")));
	FRandomStream C(4);
	for (int32 I = 0; I < 34; ++I)
	{
		// misure del modello: 1 = altezza della corazza = 45 cm. Terra e Su nello spazio dell'attore e dell'osso
		FSpinaPortata S;
		S.Terra = FVector(45.f * (1.0f + C.FRandRange(-.08f, .10f)), 45.f * C.FRandRange(-.17f, .17f), 0.6f + 0.35f * (I % 4));
		const float X = 3.6f * (C.FRand() + C.FRand() - 1.f) * 1.6f, Y = 3.6f * (C.FRand() + C.FRand() - 1.f) * 1.6f;
		S.Su = FVector(X, Y, -0.3f - 0.0167f * (X * X + Y * Y) + 0.42f * (I % 8));
		S.RTerra = FRotationMatrix::MakeFromZ(FVector(C.FRandRange(-1.f, 1.f), C.FRandRange(-1.f, 1.f), 0.f)).ToQuat();
		S.RSu = FRotationMatrix::MakeFromZ(FVector(C.FRandRange(-1.f, 1.f), C.FRandRange(-1.f, 1.f), C.FRandRange(-.28f, .28f))).ToQuat();
		S.Vel = FVector(C.FRandRange(-40.f, 55.f), 0.f, C.FRandRange(115.f, 190.f));
		S.Vel.Y = (I % 2 ? 1.f : -1.f) * C.FRandRange(40.f, 125.f);
		S.Parte = C.FRandRange(20.f, 50.f) / 60.f;
		S.Gira = C.FRandRange(-9.f, 9.f);
		Portate.Add(S);
		Spine->AddInstance(FTransform(S.RTerra, GetActorTransform().TransformPosition(S.Terra)), true);
	}
	Terra0 = GetActorLocation();
}

void AAnimale::MuoviSpine()
{
	if (Portate.Num() == 0 || Spine->GetInstanceCount() == 0) return;
	const FName Ora = Atti[Atto].Clip;
	const FTransform Io = GetActorTransform(), Osso = Corpo->GetSocketTransform(OssoCarico);
	const FQuat Mosso = MossoDi(OssoCarico);
	const float G = 980.f;
	for (int32 I = 0; I < Portate.Num(); ++I)
	{
		FSpinaPortata& S = Portate[I];
		const FVector Sopra = Osso.GetLocation() + Mosso.RotateVector(S.Su);
		const FQuat RSopra = Mosso * S.RSu;
		FVector P = Sopra; FQuat R = RSopra; float Scala = 1.f;
		if (Ora == Raccolta)
		{
			const FVector Giu = Io.TransformPosition(S.Terra); const FQuat RGiu = Io.GetRotation() * S.RTerra;
			if (Tempo < TPresa - 0.066f) { P = Giu; R = RGiu; Scala = 1.f; }
			else if (Tempo < TLancio)
			{
				const float U = Morbido((Tempo - TPresa + 0.066f) / (TLancio - TPresa + 0.066f));
				P = FMath::Lerp(Giu, Corpo->GetSocketLocation(TEXT("head")) + Io.GetUnitAxis(EAxis::X) * 14.f + Io.TransformVectorNoScale(FVector(0.f, S.Su.Y * 0.6f, 3.f)), U); R = RGiu; S.Da = P;
			}
			else if (Tempo < TArrivo)
			{
				const float T = Tempo - TLancio, Tot = TArrivo - TLancio, Gv = 1080.f, Vz = (Sopra.Z - S.Da.Z) / Tot + 0.5f * Gv * Tot;
				P = FVector(FMath::Lerp(S.Da.X, Sopra.X, T / Tot), FMath::Lerp(S.Da.Y, Sopra.Y, T / Tot), S.Da.Z + Vz * T - 0.5f * Gv * T * T);
				R = FQuat::Slerp(RGiu, RSopra, T / Tot) * FQuat(FVector::ForwardVector, UE_TWO_PI * T / Tot);
			}
		}
		else if (Ora == Scarico || !bCarico)
		{
			if (Ora == Scarico && Tempo < S.Parte && !S.bPartita) { S.Da = Sopra; S.RDa = RSopra; }
			else if (Ora == Scarico || S.bPartita)
			{
				if (!S.bPartita) { S.bPartita = true; S.Vel = FVector(S.Vel.X, S.Vel.Y, S.Vel.Z); Terra0 = Io.GetLocation(); S.RTerra = S.RTerra; }
				const float Suolo = Terra0.Z + 0.6f, T0 = Ora == Scarico ? Tempo - S.Parte : 99.f;
				const FVector V = Io.TransformVectorNoScale(S.Vel);
				const float Cade = (V.Z + FMath::Sqrt(V.Z * V.Z + 2.f * G * FMath::Max(0.f, S.Da.Z - Suolo))) / G, T = FMath::Min(T0, Cade);
				if (Ora == Scarico) { P = S.Da + V * T; P.Z = FMath::Max(Suolo, S.Da.Z + V.Z * T - 0.5f * G * T * T); R = FQuat::Slerp(S.RDa * FQuat(FVector(0.6f, 0.8f, 0.f), S.Gira * T), S.RTerra, Morbido(T / Cade)); FTransform Q(R, P); Spine->UpdateInstanceTransform(I, Q, true, I == Portate.Num() - 1, true); }
				else if (I == Portate.Num() - 1) Spine->MarkRenderStateDirty();
				continue;		// restano dove sono cadute
			}
			else { P = Io.TransformPosition(S.Terra); Scala = 0.001f; }		// non ancora raccolte
		}
		Spine->UpdateInstanceTransform(I, FTransform(R, P, FVector(Scala)), true, I == Portate.Num() - 1, true);
	}
}

// ---------------------------------------------------------------- l'oggetto in bocca

/** Base ferma a riposo dell'osso: gli oggetti stanno nel verso dell'attore, l'osso ci mette solo il movimento */
FQuat AAnimale::MossoDi(FName Osso) const
{
	const FTransform Riposo(Corpo->GetSkeletalMeshAsset()->GetComposedRefPoseMatrix(Osso));
	return Corpo->GetSocketTransform(Osso).GetRotation() * Riposo.GetRotation().Inverse() * Corpo->GetRelativeRotation().Quaternion().Inverse();
}

/** Percorre in anticipo gli atti fino alla prossima presa, con gli stessi conti di Tick */
FTransform AAnimale::ProssimaPresa() const
{
	FTransform Q = GetActorTransform();
	if (ClipPresa.IsNone() || !Atti.ContainsByPredicate([this](const FAtto& A) { return A.Clip == ClipPresa; })) return Q;
	int32 I = Atto; float T = FMath::Max(0.f, Tempo);
	for (int32 N = 0; N < 200 && Atti[I].Clip != ClipPresa; ++N) { Vai(Q, I, T, Clip[Atti[I].Clip]->GetPlayLength() * Atti[I].Volte); T = 0.f; I = (I + 1) % Atti.Num(); }
	return Q;
}

void AAnimale::MuoviPreso(float Dt)
{
	if (!InBocca) return;
	if (Fiamma) { const float T = GetGameTimeSinceCreation(); Fiamma->SetIntensity(Luce * (0.92f + 0.05f * FMath::Sin(T * 11.f) + 0.03f * FMath::Sin(T * 27.f + 1.f))); }
	const FQuat Mosso = MossoDi(OssoPresa);
	// a ogni morso si accorcia, tenuto sempre nello stesso punto fra i denti
	float K = 1.f;
	if (!ClipPresa.IsNone())
	{
		for (int32 I = 0; I < Morsi.Num(); ++I) K -= 0.27f * Morbido((Tempo - Morsi[I]) / 0.09f);
		K *= 1.f - Morbido((Tempo - QuandoFinisce) / 0.12f);
	}
	const FVector Bocca = Corpo->GetSocketLocation(OssoPresa) + Mosso.RotateVector(PuntoPresa + PostoPreso * (Atti[Atto].Clip == ClipPresa ? K : 1.f));
	const FQuat RBocca = Mosso * FQuat(GiroPreso);
	const bool bQui = Atti[Atto].Clip == ClipPresa;
	DaQuandoCaduto += Dt;
	if (ClipPresa.IsNone()) { InBocca->SetWorldTransform(FTransform(RBocca, Bocca, FVector(ScalaPreso))); return; }
	if (!bQui || Tempo < QuandoPrende)
	{
		// aspetta a terra; dopo un pasto ne cade un'altra dal cactus, piu' avanti
		FTransform Casella = AttesoQui;
		if (bQui) Casella.Blend(AttesoQui, GetActorTransform(), Morbido(Tempo / FMath::Max(0.05f, QuandoPrende - 0.1f)));
		FVector P = Casella.TransformPosition(TerraPreso);
		FQuat R = Casella.GetRotation() * FQuat(GiroTerra);
		const float Alto = 140.f, Cade = FMath::Sqrt(2.f * Alto / 980.f);
		if (DaQuandoCaduto < Cade) { P.Z += Alto - 490.f * FMath::Square(FMath::Max(0.f, DaQuandoCaduto)); R = R * FQuat(FVector(0.3f, 1.f, 0.f).GetSafeNormal(), 3.f * (1.f - FMath::Max(0.f, DaQuandoCaduto) / Cade)); }
		InBocca->SetVisibility(DaQuandoCaduto >= 0.f);
		InBocca->SetWorldTransform(FTransform(R, P, FVector(ScalaPreso)));
		return;
	}
	const float U = Morbido((Tempo - QuandoPrende) / 0.12f), UGiro = Morbido((Tempo - QuandoPrende) / 0.4f);		// si gira mentre la testa si alza, cosi' non entra nel terreno
	const FTransform Giu(GetActorQuat() * FQuat(GiroTerra), GetActorTransform().TransformPosition(TerraPreso));
	InBocca->SetVisibility(K > 0.02f);
	InBocca->SetWorldTransform(FTransform(FQuat::Slerp(Giu.GetRotation(), RBocca, UGiro), FMath::Lerp(Giu.GetLocation(), Bocca, U), FVector(ScalaPreso * FMath::Max(0.02f, K))));
}

// ---------------------------------------------------------------- prova automatica

void AAnimale::Prova(float Dt)
{
	const FString Radice = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../08_test")), N = Nome.ToString().ToLower();
	TempoProva += Dt;
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC) return;
	const float Alto = Corpo->GetSkeletalMeshAsset()->GetImportedBounds().BoxExtent.Z * 2.f, Largo = Corpo->GetSkeletalMeshAsset()->GetImportedBounds().SphereRadius;
	if (!Occhio)
	{
		ACameraActor* C = GetWorld()->SpawnActor<ACameraActor>();
		C->GetCameraComponent()->SetConstraintAspectRatio(false);
		C->GetCameraComponent()->SetFieldOfView(38.f);
		Occhio = C;
		if (Largo < 12.f) PC->ConsoleCommand(TEXT("r.SetNearClipPlane 0.5"));		// animali piccoli: la camera e' a pochi centimetri
	}
	PC->SetViewTarget(Occhio);
	if (PC->GetPawn()) PC->GetPawn()->SetActorHiddenInGame(true);
	// a ogni atto un lato diverso, sempre vicino
	static FVector Guarda = FVector::ZeroVector;
	static float Ang = 40.f;
	const float Voluto[] = { 38.f, 75.f, 90.f, 60.f, 30.f, 120.f };
	const FVector Qui = GetActorLocation() + FVector(0, 0, Alto * 0.5f);
	Guarda = Guarda.IsZero() ? Qui : FMath::VInterpTo(Guarda, Qui, Dt, 9.f);
	Ang = FMath::FInterpTo(Ang, Voluto[Atto % 6], Dt, 1.6f);
	const FVector D = FRotator(-14.f, (Strada[Atto].Last() > 1.f ? Casa.Rotator().Yaw : GetActorRotation().Yaw) + Ang, 0.f).RotateVector(FVector(1, 0, 0));
	const FVector O = Guarda + FVector(D.X, D.Y, 0.24f) * Largo * 4.4f;
	Occhio->SetActorLocationAndRotation(O, (Guarda - O).Rotation());

	// la posa letta qui e' quella del fotogramma prima: si confronta con la posizione del fotogramma prima
	struct FVisto { FVector P; float Alto; };
	static TMap<FName, FVisto> Ieri;
	static TMap<FName, FVector2f> Peggio;		// scivolamento e profondita' peggiori
	static FTransform QuiPrima = GetActorTransform();
	static int32 AttoPrima = 0;
	static float Salto = 0.f, SaltoPrima = 0.f;
	static FVector Bacino = FVector::ZeroVector;
	const float Soglia = FMath::Min(0.12f, Alto * 0.006f);		// quanto puo' essere alto un piede in appoggio
	for (const FName& Os : Piedi)
	{
		const FVector P = QuiPrima.TransformPosition(Corpo->GetRelativeTransform().TransformPosition(Corpo->GetSocketTransform(Os, RTS_Component).GetLocation()));
		const float H = P.Z - Casa.GetLocation().Z, HRif = Corpo->GetSkeletalMeshAsset()->GetComposedRefPoseMatrix(Os).GetOrigin().Z;
		FVector2f& W = Peggio.FindOrAdd(Os, FVector2f(0.f, 9.f));
		if (FVisto* V = Ieri.Find(Os)) if (TempoProva > 1.5f && V->Alto < HRif + Soglia && H < HRif + Soglia && AttoPrima == Atto && Tempo > Sfuma + 0.05f) W.X = FMath::Max(W.X, FVector::Dist2D(P, V->P) / FMath::Max(Dt, 0.001f));
		W.Y = FMath::Min(W.Y, H - HRif);
		if (TempoProva > 2.f && TempoProva < 2.8f && Os == Piedi[0] && FParse::Param(FCommandLine::Get(), TEXT("Passi")))
		{
			const FVector L0 = Corpo->GetSocketTransform(Os, RTS_Component).GetLocation();
			Misure += FString::Printf(TEXT("  passo t %.4f  nel corpo %.3f  nel mondo %.3f %.3f  altezza %.4f (soglia %.4f)\n"), Tempo, L0.Y, P.X, P.Y, H - HRif, Soglia);
		}
		Ieri.Add(Os, { P, H });
	}
	const FName Pel = Corpo->GetBoneIndex(TEXT("pelvis")) != INDEX_NONE ? FName(TEXT("pelvis")) : Corpo->GetBoneName(1);
	const FVector B = QuiPrima.TransformPosition(Corpo->GetRelativeTransform().TransformPosition(Corpo->GetSocketTransform(Pel, RTS_Component).GetLocation()));
	const float Fatto = Bacino.IsZero() ? 0.f : FVector::Dist(B, Bacino);
	if (TempoProva > 0.2f) Salto = FMath::Max(Salto, FMath::Abs(Fatto - SaltoPrima));
	if (AttoPrima != Atto) Misure += FString::Printf(TEXT("  passaggio a %s: il corpo si sposta di %.2f cm in un fotogramma, prima %.2f\n"), *Atti[Atto].Clip.ToString(), Fatto, SaltoPrima);
	Bacino = B; SaltoPrima = Fatto; QuiPrima = GetActorTransform(); AttoPrima = Atto;

	if (!ClipIncontro.IsNone() && TempoProva > 6.f && TempoProva < 6.2f) Incontra();
	if (TempoProva > 1.5f) FScreenshotRequest::RequestScreenshot(Radice / FString::Printf(TEXT("screenshot/%s/film/f%04d.png"), *N, Foto++), false, false);
	float Fine = 0.f;
	FParse::Value(FCommandLine::Get(), TEXT("ProvaSecondi="), Fine);
	if ((Fine > 0.f && TempoProva > Fine) || Giri >= 1 && (Atto > 0 || Tempo > 1.f || Atti.Num() == 1))
	{
		Misure += FString::Printf(TEXT("strappo piu' grande nel moto del corpo: %.2f cm tra un fotogramma e il successivo\n"), Salto);
		for (const auto& W : Peggio) Misure += FString::Printf(TEXT("%s: scivola al massimo a %.1f cm/s in appoggio, scende al massimo %.2f cm rispetto a fermo\n"), *W.Key.ToString(), W.Value.X, W.Value.Y);
		FFileHelper::SaveStringToFile(Misure, *(Radice / FString::Printf(TEXT("report/%s_in_gioco.txt"), *N)), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		UE_LOG(LogTemp, Display, TEXT("PROVA %s\n%s"), *N, *Misure);
		FPlatformMisc::RequestExit(false);
	}
}
