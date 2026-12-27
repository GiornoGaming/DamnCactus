#include "Picchio.h"
#include "Saguaro.h"
#include "CactusProva.h"
#include "Animation/AnimSequence.h"
#include "BonePose.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

namespace
{
	// misure da 02_modelli/personaggi/picchio/picchio.json e dalla posa del colpo, in centimetri, spazio del modello (guarda +Y, +X e' la sua sinistra)
	const float Tronco = 11.228f;						// il piano del cactus davanti al picchio appeso
	const FVector Becco(0.f, 11.565f, 32.903f);			// la punta quando colpisce
	const FVector Collo(0.f, -5.009f, 24.649f), Testa(0.f, -6.196f, 28.406f);
	const float Piedi = 13.f;							// quota delle dita
	// la radice al primo fotogramma della posa e all'ultimo della partenza, rispetto a dove sta appeso (avanti, alto)
	const FVector Arrivo(-32.28f, 0.f, -14.04f), Partenza(-44.63f, 0.f, 6.18f);
	const float Colpi[] = { 22.f / 60.f, 36.f / 60.f, 50.f / 60.f };
	const float Presa = 55.f / 60.f;					// da qui il ciuffo sta nel becco
	const float Battito = 80.f / 60.f;					// un ciclo di volo
	const int32 Cicli = 4;
	const float VelVolo = 100.f;						// velocita' all'inizio e alla fine del giro, come nelle clip
	float Morbido(float X) { return FMath::SmoothStep(0.f, 1.f, X); }
}

// ---------------------------------------------------------------- posa

void FAnimPicchioProxy::PreUpdate(UAnimInstance* I, float Dt)
{
	FAnimManoProxy::PreUpdate(I, Dt);
	const UAnimPicchio* P = CastChecked<UAnimPicchio>(I);
	Giro = P->Giro; Quanto = P->Quanto; Spinta = P->Spinta;
}

bool FAnimPicchioProxy::Evaluate(FPoseContext& Fuori)
{
	FAnimManoProxy::Evaluate(Fuori);
	if (Quanto <= 0.f) return true;
	const FBoneContainer& Ossa = Fuori.Pose.GetBoneContainer();
	FCSPose<FCompactPose> Tutte;
	Tutte.InitPose(Fuori.Pose);
	const FQuat Q(FVector::UpVector, Giro * 0.5f * Quanto);		// meta' il collo, meta' la testa
	for (const TCHAR* N : { TEXT("neck_01"), TEXT("head") })
	{
		const int32 S = Ossa.GetReferenceSkeleton().FindBoneIndex(N);
		const FCompactPoseBoneIndex I = Ossa.MakeCompactPoseIndex(FMeshPoseBoneIndex(S));
		if (S == INDEX_NONE || I == INDEX_NONE) return true;
		FTransform T = Tutte.GetComponentSpaceTransform(I);
		T.SetRotation((Q * T.GetRotation()).GetNormalized());
		if (N[0] == TEXT('n')) T.AddToTranslation(Spinta * Quanto);
		Tutte.SetComponentSpaceTransform(I, T);
	}
	FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(MoveTemp(Tutte), Fuori.Pose);
	return true;
}

// ---------------------------------------------------------------- vita

APicchio::APicchio()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Radice"));
	Corpo = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Corpo"));
	Corpo->SetupAttachment(RootComponent);
	Corpo->SetRelativeRotation(FRotator(0.f, -90.f, 0.f));		// il modello guarda +Y, l'attore +X
	Corpo->SetCollisionProfileName(TEXT("NoCollision"));
	Corpo->BoundsScale = 2.5f;									// in arrivo e in partenza il corpo e' lontano dalla radice
}

UAnimPicchio* APicchio::Anim() const { return Cast<UAnimPicchio>(Corpo->GetAnimInstance()); }

void APicchio::BeginPlay()
{
	Super::BeginPlay();
	Corpo->SetSkeletalMesh(LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/DamnCactus/Picchio/SK_Picchio.SK_Picchio")));
	Corpo->SetAnimInstanceClass(UAnimPicchio::StaticClass());
	Corpo->AddTickPrerequisiteActor(this);						// prima si decide dove e quando, poi si calcola la posa: al contrario salta di 35 cm per un fotogramma
	for (const TCHAR* N : { TEXT("volo"), TEXT("posa"), TEXT("attesa"), TEXT("beccata"), TEXT("decollo") })
	{
		UAnimSequence* A = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/DamnCactus/Picchio/A_Picchio_%s.A_Picchio_%s"), N, N));
		if (!A) UE_LOG(LogTemp, Error, TEXT("DamnCactus: manca l'animazione %s"), N);
		Clip.Add(A);
	}
	if (!Cactus || !Corpo->GetSkeletalMeshAsset() || Clip.Contains(nullptr)) { SetActorTickEnabled(false); return; }
	Cactus->DispatchBeginPlay();	// il cactus deve avere gia' i ciuffi
	AddTickPrerequisiteActor(Cactus);

	// le due coste vicine che guardano piu' verso Lato
	const FVector Verso = FRotator(0.f, Lato, 0.f).Vector();
	float Meglio = -2.f;
	for (int32 I = 0; I < ASaguaro::Coste; ++I)
	{
		const int32 J = (I + 1) % ASaguaro::Coste;
		const float K = FVector::DotProduct(((Cactus->Cresta(I, PulitoA) + Cactus->Cresta(J, PulitoA)) * 0.5f - Cactus->GetActorLocation()).GetSafeNormal2D(), Verso);
		if (K > Meglio) { Meglio = K; CostaA = I; CostaB = J; }
	}
	for (int32 I = 0; I < Cactus->Ciuffi.Num(); ++I)
	{
		const FCiuffo& C = Cactus->Ciuffi[I];
		if ((C.Costa == CostaA || C.Costa == CostaB) && C.Base.Z > PulitoDa && C.Base.Z < PulitoA) Cactus->Togli(I);
	}
	bProva = FParse::Param(FCommandLine::Get(), TEXT("ProvaPicchio"));
	Prepara();
	const FVector N = -Posa.GetUnitAxis(EAxis::X);
	Da = Posa.GetLocation() + N * 620.f + FVector(0, 0, 150.f);		// la prima volta arriva da lontano
	VelDa = FVector::CrossProduct(N, FVector::UpVector) * 160.f * Curva;
	Vai(EPicchio::Vola);
}

void APicchio::Prepara()
{
	auto Cerca = [this]()
	{
		Meta = INDEX_NONE;
		for (int32 I = 0; I < Cactus->Ciuffi.Num(); ++I)
		{
			const FCiuffo& C = Cactus->Ciuffi[I];
			if ((C.Costa == CostaA || C.Costa == CostaB) && !C.bTolto && C.Base.Z > PulitoDa && C.Base.Z < 200.f && (Meta == INDEX_NONE || C.Base.Z < Cactus->Ciuffi[Meta].Base.Z)) Meta = I;
		}
	};
	Cerca();
	if (Meta == INDEX_NONE)		// striscia finita: le spine ricrescono e si ricomincia
	{
		for (int32 I = 0; I < Cactus->Ciuffi.Num(); ++I) { const FCiuffo& C = Cactus->Ciuffi[I]; if ((C.Costa == CostaA || C.Costa == CostaB) && C.Base.Z >= PulitoA) Cactus->Togli(I, false); }
		Cerca();
	}
	const FVector Punto = Cactus->Ciuffi[Meta].Base;
	// il piano che tocca le due creste, all'altezza del becco e dei piedi
	const float Z = Punto.Z;
	const FVector Alto = (Cactus->Cresta(CostaA, Z) + Cactus->Cresta(CostaB, Z)) * 0.5f, Basso = (Cactus->Cresta(CostaA, Z - Becco.Z + Piedi) + Cactus->Cresta(CostaB, Z - Becco.Z + Piedi)) * 0.5f;
	const FVector Su = (Alto - Basso).GetSafeNormal();
	FVector Fuori = FVector::CrossProduct(Cactus->Cresta(CostaB, Z) - Cactus->Cresta(CostaA, Z), Su).GetSafeNormal();
	if (FVector::DotProduct(Fuori, Alto - Cactus->GetActorLocation()) < 0.f) Fuori = -Fuori;
	Posa = FTransform(FRotationMatrix::MakeFromXZ(-Fuori, Su).ToQuat(), Alto + Fuori * Tronco - Su * Becco.Z);

	// quanto girare collo e testa perche' la punta cada sul ciuffo, che sta su una delle due creste
	const FVector P = (Corpo->GetRelativeTransform() * Posa).InverseTransformPosition(Punto) + FVector(0.f, 0.3f, 0.f);
	float G = 0.f;
	FVector Q = Becco;
	for (int32 K = 0; K < 8; ++K)
	{
		G += (Q.X - P.X) / 17.f;
		Q = Collo + FQuat(FVector::UpVector, G * 0.5f).RotateVector(Testa - Collo) + FQuat(FVector::UpVector, G).RotateVector(Becco - Testa);
	}
	if (UAnimPicchio* A = Anim()) { A->Giro = G; A->Spinta = P - Q; }
	if (bProva) Misure += FString::Printf(TEXT("visita %d: ciuffo a %.1f cm da terra, collo girato di %.1f gradi, spinta %.2f cm\n"), Visite + 1, Punto.Z - Cactus->GetActorLocation().Z, FMath::RadiansToDegrees(G), (P - Q).Size());
}

void APicchio::Vai(EPicchio S, float Avanzo)
{
	Stato = S;
	Tempo = Avanzo;
	if (S == EPicchio::SiPosa || S == EPicchio::Aspetta || S == EPicchio::Becca || S == EPicchio::Riparte) SetActorTransform(Posa);
	if (S == EPicchio::Becca) ++Visite;
}

FVector APicchio::Via(float T, FVector& Vel) const
{
	// un giro largo davanti al cactus, che finisce dove comincia la clip della posa, gia' nel verso giusto
	const FVector A = Posa.TransformPosition(Arrivo), F = Posa.GetUnitAxis(EAxis::X).GetSafeNormal2D(), L = FVector::CrossProduct(FVector::UpVector, F) * Curva;
	const float Tot = Battito * Cicli;
	FInterpCurveVector C;
	C.AddPoint(0.f, Da);
	C.AddPoint(Tot * 0.24f, A - F * 330.f + L * 90.f + FVector(0, 0, 95.f));
	C.AddPoint(Tot * 0.52f, A - F * 520.f + L * 390.f + FVector(0, 0, 120.f));
	C.AddPoint(Tot * 0.78f, A - F * 235.f + L * 170.f + FVector(0, 0, 45.f));
	C.AddPoint(Tot, A);
	for (FInterpCurvePoint<FVector>& P : C.Points) P.InterpMode = CIM_CurveUser;
	for (int32 I = 1; I < 4; ++I) C.Points[I].ArriveTangent = C.Points[I].LeaveTangent = (C.Points[I + 1].OutVal - C.Points[I - 1].OutVal) / (C.Points[I + 1].InVal - C.Points[I - 1].InVal);
	C.Points[0].LeaveTangent = VelDa;
	C.Points[4].ArriveTangent = F * VelVolo + FVector(0, 0, 25.f);
	Vel = C.EvalDerivative(T);
	return C.Eval(T);
}

void APicchio::Vola()
{
	const float Tot = Battito * Cicli, H = 0.05f;
	FVector V, V0, V1;
	const FVector P = Via(Tempo, V);
	Via(FMath::Max(0.f, Tempo - H), V0);
	Via(FMath::Min(Tot, Tempo + H), V1);
	const float Gira = FMath::FindDeltaAngleRadians(FMath::Atan2(V0.Y, V0.X), FMath::Atan2(V1.Y, V1.X)) / (2.f * H);
	const float Capi = Morbido(Tempo / 0.35f) * Morbido((Tot - Tempo) / 0.45f);		// alle due estremita' e' dritto, come nelle clip
	const float Piega = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan(V.Size2D() * Gira / 980.f)) * 1.3f, -38.f, 38.f) * Capi;
	const float Muso = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(V.Z, V.Size2D())), -30.f, 30.f) * 0.7f * Capi;
	const FQuat Q = FRotator(Muso, FMath::RadiansToDegrees(FMath::Atan2(V.Y, V.X)), Piega).Quaternion();
	SetActorLocationAndRotation(P, FQuat::Slerp(Q, Posa.GetRotation(), Morbido((Tempo - Tot + 0.45f) / 0.45f)));
}

void APicchio::Scansa(float Quanto)
{
	// come le spine con le dita: i ciuffi accanto alla testa si piegano di lato
	for (int32 I : Piegati) if (!Cactus->Ciuffi[I].bTolto) Cactus->Piega(I, FVector::UpVector, 0.f);
	Piegati.Reset();
	if (Quanto <= 0.f) return;
	const FVector L = Posa.GetUnitAxis(EAxis::Y), T = Posa.TransformPosition(FVector(0.f, 0.f, 32.f));
	for (int32 I = 0; I < Cactus->Ciuffi.Num(); ++I)
	{
		const FCiuffo& C = Cactus->Ciuffi[I];
		if (C.bTolto || (C.Costa != CostaA && C.Costa != CostaB)) continue;
		const float D = C.Base.Z - T.Z;
		if (D < -12.f || D > 20.f) continue;
		const float S = FVector::DotProduct(C.Base - T, L) > 0.f ? 1.f : -1.f;
		Cactus->Piega(I, L * S + FVector(0, 0, FMath::Clamp(D / 10.f, -0.3f, 1.5f)), 34.f * Quanto * (1.f - Morbido((D - 10.f) / 10.f)));
		Piegati.Add(I);
	}
}

void APicchio::Afferra()
{
	const FCiuffo C = Cactus->Ciuffi[Meta];
	const FVector L = Posa.GetUnitAxis(EAxis::Y);
	Cactus->Togli(Meta);
	if (Preso) Preso->DestroyComponent();
	Preso = ACactusProva::Pezzo(this, RootComponent, ASaguaro::Modello(C.Tipo), FTransform::Identity, false);
	const float S = FVector::DotProduct(C.Base - Posa.GetLocation(), L) > 0.f ? 1.f : -1.f;
	const FVector D = C.Dir.RotateAngleAxis(34.f, FVector::CrossProduct(C.Dir, L * S).GetSafeNormal());
	Preso->SetWorldTransform(Cactus->Posto(C, D));
	Preso->AttachToComponent(Corpo, FAttachmentTransformRules::KeepWorldTransform, TEXT("beak"));
	bCade = false;
}

void APicchio::Tick(float Dt)
{
	Super::Tick(Dt);
	UAnimPicchio* A = Anim();
	if (!A) return;
	Dt = FMath::Min(Dt, 0.05f);
	const float Prima = Tempo;
	Tempo += Dt;
	const float Lunga = Stato == EPicchio::Vola ? Battito * Cicli : Clip[static_cast<int32>(Stato)]->GetPlayLength();
	if (Tempo >= Lunga)
	{
		const float Resto = Tempo - Lunga;
		switch (Stato)
		{
		case EPicchio::Vola: Vai(EPicchio::SiPosa, Resto); break;
		case EPicchio::SiPosa: Vai(EPicchio::Aspetta, Resto); break;
		case EPicchio::Aspetta: Vai(EPicchio::Becca, Resto); break;
		case EPicchio::Becca: Vai(EPicchio::Riparte, Resto); break;
		case EPicchio::Riparte:
			Da = Posa.TransformPosition(Partenza);
			VelDa = -Posa.GetUnitAxis(EAxis::X).GetSafeNormal2D() * VelVolo + FVector(0, 0, 20.f);
			Scansa(0.f);
			Prepara();
			Vai(EPicchio::Vola, Resto);
			break;
		}
	}
	else if (Stato == EPicchio::Becca && Prima < Presa && Tempo >= Presa) Afferra();

	if (Stato == EPicchio::Vola)
	{
		Vola();
		if (Preso && !bCade && Tempo > Battito * 1.6f)	// lontano dal cactus lascia cadere il ciuffo
		{
			Preso->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
			Preso->SetUsingAbsoluteLocation(true); Preso->SetUsingAbsoluteRotation(true);
			FVector V; Via(Tempo, V);
			VelCade = V * 0.6f; bCade = true;
		}
	}
	if (Preso && bCade)
	{
		const FVector P = Preso->GetComponentLocation();
		const float Terra = Cactus->GetActorLocation().Z + 2.f;
		if (P.Z > Terra) { VelCade.Z -= 980.f * Dt; FVector N = P + VelCade * Dt; N.Z = FMath::Max(N.Z, Terra); Preso->SetWorldLocationAndRotation(N, FQuat(FVector(0.6f, 0.8f, 0.f), 5.f * Dt) * Preso->GetComponentQuat()); }
	}
	A->Mostra(Clip[static_cast<int32>(Stato)], Stato == EPicchio::Vola ? FMath::Fmod(Tempo, Battito) : Tempo, 0.f);
	A->Quanto = Stato == EPicchio::Becca ? Morbido(Tempo / 0.15f) * Morbido((Lunga - Tempo) / 0.3f) : 0.f;
	if (Stato == EPicchio::SiPosa) Scansa(Morbido((Tempo - 0.25f) / 0.3f));
	else if (Stato == EPicchio::Riparte) Scansa(1.f - Morbido((Tempo - 0.2f) / 0.3f));
	if (bProva) Prova(Dt);
}

// ---------------------------------------------------------------- prova automatica

void APicchio::Prova(float Dt)
{
	const FString Radice = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../08_test"));
	TempoProva += Dt;
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC) return;
	if (!Occhio)
	{
		ACameraActor* C = GetWorld()->SpawnActor<ACameraActor>();
		C->GetCameraComponent()->SetConstraintAspectRatio(false);
		Occhio = C;
	}
	PC->SetViewTarget(Occhio);
	if (PC->GetPawn()) PC->GetPawn()->SetActorHiddenInGame(true);
	// in volo la camera lo segue da lontano; sul cactus lo guarda da vicino, una visita per lato
	const FVector Uccello = Corpo->GetSocketLocation(TEXT("spine_02")), Li = Posa.TransformPosition(FVector(0.f, 0.f, 24.f));
	const float Lontano = FMath::Clamp((FVector::Dist(Uccello, Li) - 40.f) / 120.f, 0.f, 1.f), Largo = Morbido(Lontano);
	const FVector O = Posa.TransformPosition(FMath::Lerp(Visite <= 1 ? FVector(-66.f, 84.f, 40.f) : FVector(-88.f, 62.f, 26.f), FVector(-150.f, 330.f, 60.f), Largo));
	const FRotator Verso = (FMath::Lerp(Li, Uccello, 0.75f * Largo) - O).Rotation();
	Occhio->SetActorLocationAndRotation(O, Verso);
	Cast<ACameraActor>(Occhio)->GetCameraComponent()->SetFieldOfView(FMath::Lerp(48.f, 58.f, Largo));

	// la posa letta qui e' quella del fotogramma prima
	static float TempoVisto = -1.f;
	static EPicchio StatoVisto = EPicchio::Vola;
	const FVector B = Corpo->GetSocketLocation(TEXT("beak"));
	if (StatoVisto == EPicchio::Becca)
		for (float C : Colpi) if (TempoVisto >= C - 0.001f && TempoVisto < C + 0.0325f)	// il becco resta appoggiato due fotogrammi della clip
		{
			const FVector E = B - Cactus->Ciuffi[Meta].Base;
			Misure += FString::Printf(TEXT("  colpo a %.2f s: becco a %.2f cm dal ciuffo (di lato %.2f, dentro %.2f, in alto %.2f)\n"), TempoVisto, E.Size(), FVector::DotProduct(E, Posa.GetUnitAxis(EAxis::Y)), FVector::DotProduct(E, Posa.GetUnitAxis(EAxis::X)), E.Z);
		}
	if (StatoVisto == EPicchio::Aspetta && FMath::Abs(TempoVisto - 0.5f) < 0.009f)
	{
		for (const TCHAR* N : { TEXT("foot_l"), TEXT("foot_r") })
		{
			const FVector F = Corpo->GetSocketLocation(N), Ca = Cactus->Cresta(CostaA, F.Z), Cb = Cactus->Cresta(CostaB, F.Z), M = FVector::DistSquared(F, Ca) < FVector::DistSquared(F, Cb) ? Ca : Cb;
			Misure += FString::Printf(TEXT("  piede %s: %.2f cm davanti alla cresta, %.2f di lato\n"), N, FVector::DotProduct(M - F, Posa.GetUnitAxis(EAxis::X)), FMath::Abs(FVector::DotProduct(M - F, Posa.GetUnitAxis(EAxis::Y))));
		}
		// spine piu' lunghe che entrano nel corpo: segmenti contro sfere attorno alle ossa
		struct FPalla { const TCHAR* Osso; float R; };
		int32 Dentro = 0;
		for (const FCiuffo& C : Cactus->Ciuffi)
		{
			if (C.bTolto || FVector::Dist(C.Base, Posa.GetLocation()) > 80.f) continue;
			const FTransform T = Cactus->Posto(C, C.Dir);
			for (const FPalla& S : { FPalla{ TEXT("spine_01"), 7.f }, FPalla{ TEXT("spine_02"), 6.5f }, FPalla{ TEXT("pelvis"), 6.5f } }) if (FMath::PointDistToSegment(Corpo->GetSocketLocation(S.Osso), C.Base, C.Base + C.Dir * C.Lunghezza) < S.R) { ++Dentro; break; }
		}
		Misure += FString::Printf(TEXT("  ciuffi che entrano nel corpo: %d\n"), Dentro);
	}
	static FVector UltimaPelvi = FVector::ZeroVector;
	static FTransform QuiPrima = GetActorTransform();
	static float PassoPrima = 0.f, Peggio = 0.f;
	static EPicchio StatoAncora = EPicchio::Vola;
	const FVector Pe = Corpo->GetRelativeTransform().TransformPosition(Corpo->GetSocketTransform(TEXT("pelvis"), RTS_Component).GetLocation());
	// posa del fotogramma prima, con la posizione del fotogramma prima: e' quello che si e' visto
	const FVector Vista = QuiPrima.TransformPosition(Pe);
	const float Passo = UltimaPelvi.IsZero() ? 0.f : FVector::Dist(Vista, UltimaPelvi);
	Peggio = FMath::Max(Peggio, FMath::Abs(Passo - PassoPrima));
	if (StatoAncora != StatoVisto) Misure += FString::Printf(TEXT("  passaggio %d-%d: %.2f cm in un fotogramma, quello prima %.2f\n"), static_cast<int32>(StatoAncora), static_cast<int32>(StatoVisto), Passo, PassoPrima);
	UltimaPelvi = Vista; PassoPrima = Passo; QuiPrima = GetActorTransform(); StatoAncora = StatoVisto;
	TempoVisto = Tempo; StatoVisto = Stato;

	if (TempoProva > 2.2f) FScreenshotRequest::RequestScreenshot(Radice / FString::Printf(TEXT("screenshot/picchio/film/f%04d.png"), Foto++), false, false);
	if (Visite >= 2 && Stato == EPicchio::Vola && Tempo > 1.8f)
	{
		Misure += FString::Printf(TEXT("strappo piu' grande nel moto del corpo: %.2f cm tra un fotogramma e il successivo\n"), Peggio);
		FFileHelper::SaveStringToFile(Misure, *(Radice / TEXT("report/picchio_in_gioco.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		UE_LOG(LogTemp, Display, TEXT("PROVA PICCHIO\n%s"), *Misure);
		FPlatformMisc::RequestExit(false);
	}
}
