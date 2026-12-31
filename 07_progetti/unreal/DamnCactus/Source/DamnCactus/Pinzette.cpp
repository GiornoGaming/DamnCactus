// La barra in basso (cinque posti, tasti da 1 a 5) e le pinzette: due spine per gesto, anche quelle scure del tronco.
// Le pinzette stanno ferme fra le dita (presa_pinzette.py): qui si muovono le punte, e la mano le segue. Regole in 00_design/GDD.md, "Attrezzi che si consumano".
#include "Detenuto.h"
#include "Macchinetta.h"
#include "ParametriSpina.h"
#include "Scaffale.h"
#include "Raccolta.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"

namespace
{
	// da presa_pinzette.py, nello spazio della mano (X avanti, Y destra, Z su), in centimetri
	const FVector Asse(0.8632, -0.4737, 0.1749), Chiude(-0.1697, 0.0542, 0.984), Tallone(-7.5197, 6.3164, 1.0435);
	const float Morso = 16.4f;			// dal tallone a dove le punte stringono la spina
	const float Gradi = 2.f;			// quanto gira ogni braccio per chiudersi
	const FVector Cerniera(0.2, 0.0, 2.0);
	const FRotator Polso0(0.f, -50.f, 22.f);	// il polso girato: cosi' si vedono le due punte, e il braccio arriva dal basso a destra
	const float FinePresa = 0.22f, Pinza = 0.6f;	// come in Detenuto.cpp
	const FString Cose = TEXT("/Game/DamnCactus/Oggetti/pinzette/");
	const FString NomePinz = TEXT("pinzette"), NomePaglia = TEXT("cannuccia");
	float Morbido(float X) { return FMath::SmoothStep(0.f, 1.f, X); }
}

void ADetenuto::FaiPinzette()
{
	auto Pezzo = [this](const TCHAR* Nome, USceneComponent* Padre, const FTransform& T) { return ACactusProva::Pezzo(this, Padre, *(Cose + Nome + TEXT(".") + Nome), T, false); };
	Pinz = Pezzo(TEXT("SM_Pinzette"), Mano, FTransform(FRotationMatrix::MakeFromZX(Asse, Chiude).ToQuat(), Tallone));
	PinzBraccio[0] = Pezzo(TEXT("SM_Pinzette_BraccioDx"), Pinz, FTransform(Cerniera));
	PinzBraccio[1] = Pezzo(TEXT("SM_Pinzette_BraccioSx"), Pinz, FTransform(FVector(-Cerniera.X, 0, Cerniera.Z)));
	Pinz->SetVisibility(false, true);
	for (const FString& N : { NomePinz, NomePaglia, FString(TEXT("sacchetto")), FString(TEXT("setaccio")), FString(TEXT("rastrello")), FString(TEXT("borraccia")), FString(TEXT("secchio")), FString(TEXT("tanica")), FString(TEXT("cisterna")), FString(TEXT("tasche")), FString(TEXT("gilet")), FString(TEXT("marsupio")), FString(TEXT("zaino")), FString(TEXT("zaino_grande")) })
		if (UTexture2D* T = LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/DamnCactus/Interfaccia/T_Icona_%s.T_Icona_%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet)) Figurine.Add(N, T);
		else UE_LOG(LogTemp, Error, TEXT("DamnCactus: manca la figurina %s"), *N);
	Scaffale::Carica(Figurine);
}

// ---------------------------------------------------------------- la barra

int32 ADetenuto::Quanti(const FString& O) const { return O == NomePaglia ? Cannucce : O == NomePinz ? Pinzette : Raccolta::Quale(O) ? Scorta[Raccolta::Quale(O)] : 0; }

float ADetenuto::DurataDi(const FString& O) const
{
	if (Quanti(O) <= 0) return 0.f;
	if (O == NomePaglia) return Durata();
	if (const int32 L = Raccolta::Quale(O)) return FMath::Clamp(UsiArnese[L] / Raccolta::Arnese(L).Usi, 0.f, 1.f);
	return bPinzRotte ? 0.f : FMath::Clamp(UsiPinz / FMath::Max(1.f, GetDefault<UParametriSpina>()->UsiPinzette), 0.f, 1.f);
}

/** Un oggetto comprato prende il primo posto libero e lo tiene per sempre, anche quando finisce */
void ADetenuto::NellaBarra(const FString& O)
{
	if (Barra.Contains(O) || FuoriBarra.Contains(O)) return;
	if (const int32 I = Barra.Find(FString()); I >= 0) Barra[I] = O; else if (Barra.Num() < Posti) Barra.Add(O);
}

void ADetenuto::Tasti()
{
	static const FKey K[Posti] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five };
	for (int32 I = 0; I < Posti; ++I) if (AppenaPremuto(K[I])) ScegliPosto(I + 1);
	const bool bTronco = VuolePinz();
	for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It) It->bTronco = bTronco;
	// senza attrezzo il tronco non si lavora: si torna a un rametto
	if (bLavora && !bPreme && !bTronco && Cactus.IsValid() && Cactus->SulTronco(Zona))
	{
		if (AvvisoEta > 0.5f) Dice(TEXT("A mani nude il tronco non si tocca"));
		if (Cactus->DaFare()) Prossimo(1); else Esci();
	}
}

/** Lo stesso numero un'altra volta: si torna a mani nude */
void ADetenuto::ScegliPosto(int32 N)
{
	if (bPreme || bMenu || bBottega || bRaccoglie || Paglia == EPaglia::Beve || Paglia == EPaglia::Sfila) return;
	if (NelPosto(N - 1).IsEmpty()) { Suona(TEXT("presto"), 0.4f, 1.2f); return; }
	const FString& O = Barra[N - 1];
	if (O == NomePaglia) { Dice(Cannucce > 0 ? TEXT("La cannuccia esce da sola, quando un rametto è pulito") : TEXT("Cannucce finite: si comprano alla macchinetta")); return; }
	if (Raccolta::Quale(O)) { Dice(Quanti(O) > 0 ? TEXT("Esce da solo: guarda le spine a terra e tieni premuto") : TEXT("Finito: il ricambio si compra alla macchinetta")); return; }
	if (Quanti(O) == 0) { Dice(FString::Printf(TEXT("Pinzette finite: alla macchinetta il ricambio costa %d spine"), PrezzoDi(O))); Suona(TEXT("presto"), 0.6f, 0.8f); return; }
	InUso = InUso == N ? 0 : N;
	VistaPer = INDEX_NONE;
	Suona(TEXT("scegli"), 0.5f);
	Dice(InUso ? TEXT("Pinzette: due spine per volta, anche quelle scure del tronco") : TEXT("Mani nude"));
}

// ---------------------------------------------------------------- tenerle in mano

bool ADetenuto::VuolePinz() const { return Pinzette > 0 && Barra.IsValidIndex(InUso - 1) && Barra[InUso - 1] == NomePinz; }

/** Vero se si puo' cominciare un gesto: a mani nude sempre, con le pinzette quando sono arrivate */
bool ADetenuto::PinzPronta() const { return VuolePinz() ? bPinz && !bPinzRotte && InTasca < 0.05f && (!bLavora || DaGirare < 5.f) : !bPinz; }

/** Il punto che lavora, nello spazio della mano: le punte delle pinzette, o l'origine (dove si toccano le dita) */
FVector ADetenuto::Perno() const { return bPinz ? Tallone + Asse * Morso : FVector::ZeroVector; }
FQuat ADetenuto::GiroBase() const { return VuolePinz() ? Polso0.Quaternion() : FQuat::Identity; }

/** La mano scende sotto lo schermo a prenderle o a posarle. Vero = della mano ci si occupa qui */
bool ADetenuto::MuoviPinzette(float Dt, bool bPaglia)
{
	const float Passo = Dt / 0.26f;
	const bool bOccupata = bPreme || FraLeDita;
	if (bPinz && bPinzRotte && !bOccupata && Pinz->IsVisible()) CadonoPinz();
	const bool bVuole = VuolePinz() && !bRaccoglie && !bPaglia && !bMano && Paglia == EPaglia::Tasca && !bPinzRotte;
	if (!bPinz)
	{
		if (!bVuole) return false;
		if (bOccupata || Gesto == EGesto::Strappa || Gesto == EGesto::Getta || Gesto == EGesto::Puntura) { InTasca = FMath::Max(0.f, InTasca - Passo); return true; }
		if ((InTasca += Passo) < 1.f) return true;
		InTasca = 1.f;
		bPinz = true;
		DopoPinz = 99.f;
		Morsa = 0.f;
		Scansata = FVector2D::ZeroVector;
		Pinz->SetVisibility(true, true);
		Inizia(EGesto::PinzRegge, 0.f);
	}
	else if (bVuole) InTasca = FMath::Max(0.f, InTasca - Passo);
	else if (!bOccupata && (InTasca += Passo) >= 1.f)
	{
		InTasca = 1.f;
		bPinz = bPinzRotte = false;
		Scansata = FVector2D::ZeroVector;
		Pinz->SetVisibility(false, true);
		Inizia(EGesto::Attesa, 0.f);
	}
	return true;
}

/** Le dita e i due bracci si stringono insieme */
void ADetenuto::RecitaPinz(float Dt)
{
	DopoPinz += Dt * (bPinzPuntura ? 1.f : Ritmo() * 1.15f);
	Strada += GetVelocity().Size2D() * Dt;
	if (bPreme && !bMano)
	{
		Getta();
		if (Gesto != EGesto::PinzStringe) Inizia(EGesto::PinzStringe, 0.08f);
		TempoGesto = Riempito < FinePresa ? 0.5f * Riempito / FinePresa : 0.5f + 0.5f * (Riempito - FinePresa) / (1.f - FinePresa);
	}
	else if (FraLeDita && DopoPinz < 0.36f) TempoGesto = 0.75f;	// le fa vedere, poi apre e le lascia cadere
	else
	{
		Getta();
		if (Gesto != EGesto::PinzRegge) Inizia(EGesto::PinzRegge, 0.12f);
		TempoGesto = FMath::Fmod(TempoGesto + Dt, 2.f);
	}
	Morsa = FMath::FInterpTo(Morsa, Gesto == EGesto::PinzStringe ? FMath::Min(1.f, TempoGesto / 0.5f) : 0.f, Dt, 30.f);
	for (int32 I = 0; I < 2; ++I) PinzBraccio[I]->SetRelativeRotation(FRotator((I ? -Gradi : Gradi) * Morsa, 0.f, 0.f));
}

/** Dove vanno le punte, rispetto agli occhi */
void ADetenuto::ManoPinz(const FTransform& Occhio, FVector& Dove, FQuat& Giro, float& Veloce) const
{
	const FSpina* S = bMano ? nullptr : Scelta();
	const FVector Resto(0.f, Trascina.X, Trascina.Y);
	Giro = Polso0.Quaternion();
	if (!bLavora || Miscela < 0.5f)
	{
		// a spasso: un passo per ogni 75 centimetri, e da fermi un respiro
		const float P = PI * Strada / 75.f, Va = FMath::Clamp(GetVelocity().Size2D() / 200.f, 0.f, 1.f);
		Dove = FVector(54.f, 5.f, -9.f) + Resto + FVector(0.f, FMath::Sin(P) * 0.7f * Va, -FMath::Abs(FMath::Cos(P)) * 0.9f * Va + FMath::Sin(Tempo * 1.6f) * 0.18f);
	}
	else if (DopoPinz < 0.45f && !bPreme && !bPinzPuntura && FraLeDita)
	{
		// il colpo: le spine escono tutte e due
		Dove = Occhio.InverseTransformPosition(DoveGesto + VersoGesto * 6.f * (1.f - FMath::Exp(-26.f * DopoPinz) * FMath::Cos(15.f * DopoPinz)));
		Veloce = 60.f;
	}
	else if (bPinzPuntura && DopoPinz < 0.6f && !bPreme)
	{
		Dove = Occhio.InverseTransformPosition(DoveGesto) + FVector(-9.f, 10.f, 3.f) * (1.f - FMath::Exp(-20.f * DopoPinz)) + FVector(0.f, FMath::Sin(DopoPinz * 48.f), FMath::Sin(DopoPinz * 41.f)) * 0.8f * FMath::Exp(-6.f * DopoPinz);
		Veloce = 45.f;
	}
	else if (S && S->Mesh)
	{
		Dove = Occhio.InverseTransformPosition(ACactusProva::Punto(S->Mesh, Pinza));
		Dove += FVector(0.f, FMath::Sin(Tempo * 31.f), FMath::Sin(Tempo * 37.f + 1.f)) * 0.09f * NellaMano.Num();
		const float Preso = bPreme ? Morbido((Riempito / FinePresa - 0.1f) / 0.6f) : 0.f;
		Dove += FVector(-2.2f, 2.4f, 0.f) * (1.f - Preso);
		Veloce = bPreme ? 40.f : 18.f;
	}
	else Dove = FVector(64.f, 9.f, -3.f);
}

// ---------------------------------------------------------------- due spine per volta

/** La vicina che le punte possono raccogliere insieme a quella scelta: si piegano una verso l'altra, mai troppo */
int32 ADetenuto::Compagna(int32 Prima) const
{
	int32 Trovata = INDEX_NONE;
	if (!bPinz || bMano || !Cactus.IsValid() || !Cactus->Spine.IsValidIndex(Prima) || GetDefault<UParametriSpina>()->SpinePinzette < 1.5f) return Trovata;
	const FSpina& A = Cactus->Spine[Prima];
	const FVector P = A.Base + A.Dir * A.Lunghezza * Pinza;
	double Meglio = 1e9;		// gradi
	for (int32 I = 0; I < Cactus->Spine.Num(); ++I)
	{
		const FSpina& B = Cactus->Spine[I];
		if (I == Prima || !Bersaglio(B) || !B.Mesh) continue;
		const FVector M = (P + B.Base + B.Dir * B.Lunghezza * Pinza) * 0.5;
		auto Piega = [&M](const FSpina& S) { return FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp((M - S.Base).GetSafeNormal() | S.Dir, -1.0, 1.0))); };
		const double G = FMath::Max(Piega(A), Piega(B));
		if (G >= 52.0) continue;
		// prima quella sulla stessa costa: la mano scende senza lasciarsi dietro dei buchi di lato
		const double Conto = G + (B.Striscia == A.Striscia ? 0.0 : 100.0);
		if (Conto < Meglio) { Meglio = Conto; Trovata = I; }
	}
	return Trovata;
}

void ADetenuto::Abbina()
{
	Seconda = Compagna(Indice);
	if (Seconda != INDEX_NONE) Colora(Cactus->Spine[Seconda], true);
}

FVector ADetenuto::PresaPinz() const
{
	const FSpina& A = Cactus->Spine[Indice];
	const FVector P = A.Base + A.Dir * A.Lunghezza * Pinza;
	const int32 Altra = bPreme ? Seconda : Compagna(Indice);
	if (!Cactus->Spine.IsValidIndex(Altra)) return P;
	const FSpina& B = Cactus->Spine[Altra];
	return A.Base + ((P + B.Base + B.Dir * B.Lunghezza * Pinza) * 0.5 - A.Base).GetSafeNormal() * A.Lunghezza * Pinza;
}

/** La spina scelta e la sua vicina, mentre si tira */
void ADetenuto::PosaDue(FSpina& S, float Estratta, const FVector& Trema)
{
	if (!Cactus.IsValid() || !Cactus->Spine.IsValidIndex(Seconda)) { ACactusProva::Posa(S, Estratta, Trema); return; }
	FSpina& B = Cactus->Spine[Seconda];
	const FVector M = (S.Base + S.Dir * S.Lunghezza * Pinza + B.Base + B.Dir * B.Lunghezza * Pinza) * 0.5;
	const float K = Morbido(Riempito / FinePresa);
	S.Piega = B.Piega = FVector::ZeroVector;
	ACactusProva::Posa(S, Estratta, ((M - S.Base).GetSafeNormal() - S.Dir) * K + Trema);
	ACactusProva::Posa(B, Estratta, ((M - B.Base).GetSafeNormal() - B.Dir) * K - Trema);
}

/** Il gesto non e' riuscito: la seconda torna al suo posto */
void ADetenuto::LasciaSeconda()
{
	if (Cactus.IsValid() && Cactus->Spine.IsValidIndex(Seconda)) { Colora(Cactus->Spine[Seconda], false); ACactusProva::Posa(Cactus->Spine[Seconda], 0.f); }
	Seconda = INDEX_NONE;
}

/** Il gesto e' riuscito: anche la seconda viene via con le pinzette */
void ADetenuto::StaccaSeconda()
{
	if (!bPinz || !Cactus.IsValid() || !Cactus->Spine.IsValidIndex(Seconda)) { Seconda = INDEX_NONE; return; }
	Getta();
	ValoreDita[1] = ValePresa[1];
	FSpina& S = Cactus->Spine[Seconda];
	Colora(S, false);
	const FTransform W = S.Mesh->GetComponentTransform();
	S.Mesh->SetUsingAbsoluteLocation(false);
	S.Mesh->SetUsingAbsoluteRotation(false);
	S.Mesh->SetUsingAbsoluteScale(false);
	S.Mesh->AttachToComponent(Pelle, FAttachmentTransformRules::KeepWorldTransform, TEXT("hand_r"));
	S.Mesh->SetWorldTransform(W);
	FraLeDita2 = S.Mesh;
	S.Mesh = nullptr;
	S.bTolta = true;
	Seconda = INDEX_NONE;
}

// ---------------------------------------------------------------- si consumano

/** Ogni gesto ne consuma uno, una perfetta mezzo; sbagliare non costa di piu'. A zero cedono alla fine del gesto, mai a meta' */
void ADetenuto::ConsumaPinz(bool bPerfetta)
{
	UsiPinz -= bPerfetta ? 0.5f : 1.f;
	if (UsiPinz <= 0.f) bPinzRotte = true;
}

void ADetenuto::CadonoPinz()
{
	int32 I = 0;
	for (UStaticMeshComponent* C : { Pinz.Get(), PinzBraccio[0].Get(), PinzBraccio[1].Get() })
	{
		FSpinaInVolo V;
		V.Mesh = ACactusProva::Pezzo(this, Mano, *C->GetStaticMesh()->GetPathName(), FTransform::Identity, false);
		V.Mesh->SetUsingAbsoluteLocation(true); V.Mesh->SetUsingAbsoluteRotation(true); V.Mesh->SetUsingAbsoluteScale(true);
		V.Mesh->SetWorldTransform(C->GetComponentTransform());
		V.Vel = Camera->GetRightVector() * (I == 1 ? 50.f : I == 2 ? -50.f : 0.f) - Camera->GetForwardVector() * 25.f + FVector(0, 0, 90.f);
		V.Giro = FRotator(I == 1 ? 260.f : -260.f, 120.f, 0.f);
		InVolo.Add(V);
		++I;
	}
	Pinz->SetVisibility(false, true);
	--Pinzette;
	UsiPinz = GetDefault<UParametriSpina>()->UsiPinzette;
	Suona(TEXT("rotta"), 1.1f);
	if (Pinzette > 0) { Dice(Pinzette == 1 ? FString(TEXT("Pinzette rotte! Questo è l'ultimo paio")) : FString::Printf(TEXT("Pinzette rotte! Te ne restano %d paia"), Pinzette)); return; }
	InUso = 0;
	VistaPer = INDEX_NONE;
	Dice(FString::Printf(TEXT("Pinzette rotte! Il ricambio costa %d spine alla macchinetta"), PrezzoDi(NomePinz)));
}

// ---------------------------------------------------------------- prova automatica

/** -ProvaPinzette: si comprano, si prendono, si lavora un rametto e il tronco, si rompono, si cambiano, si alternano alla cannuccia */
void ADetenuto::AutoPinzette(float Dt)
{
	bAutoE = bAutoFuori = false;
	auto Avanti = [this]() { ++AutoPasso; AutoTempo = 0.f; bAutoFoto = bAutoVisto = bAutoGiu = false; AutoFila = 0; };
	auto Scatta = [this](const TCHAR* Nome) { if (!bAutoFoto) { bAutoFoto = true; Foto(Nome); } };
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	AMacchinetta* M = nullptr;
	for (TActorIterator<AMacchinetta> It(GetWorld()); It; ++It) M = *It;
	ACactusProva* C = nullptr;
	for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It) if (!C || (M && It->GetDistanceTo(M) < C->GetDistanceTo(M))) C = *It;
	if (AutoPasso < 90 && (!M || !C)) { if (AutoTempo > 5.f) { Verifica(false, TEXT("mancano la macchinetta o i cactus")); AutoPasso = 90; } return; }
	// un gesto con un certo scarto dal centro, in mezze zone: 0 perfetta, 0.8 giusta, -1.6 presto, 1.6 tardi. Vero quando ha appena lasciato
	auto Gesto1 = [&](float Scarto)
	{
		const FSpina* S = Scelta();
		if (!bPreme) { bAutoGiu = S && !S->bTolta && PinzPronta() && Attesa <= 0.f && AutoTempo > 0.6f; return false; }
		const float Voluto = FMath::Min(0.985f, S->Centro + Scarto * ZonaOra(*S) * 0.5f);
		if (Riempito + Dt * Ritmo() / P->Tempo(S->Taglia) * 1.5f < Voluto) return false;
		Riempito = Voluto;
		bAutoGiu = false;
		Rilascia();
		AutoTempo = 0.f;
		return true;
	};
	auto Tolte = [&]() { int32 N = 0; for (const FSpina& S : C->Spine) N += S.bTolta ? 1 : 0; return N; };
	if (bLavora && bPinz && InTasca <= 0.f && Miscela > 0.99f && bPreme && Riempito > FinePresa)
	{
		// nel cactus vero e proprio; a parte la sabbia, che tiene gia' due centimetri e mezzo di margine
		TArray<FVector4> Punti;
		PuntiMano(Punti);
		float& Q = AutoDaFare < 3.f ? AutoDentro : AutoPassaggio;
		const FQuat G = Mano->GetComponentQuat();
		const FVector Punte = Mano->GetComponentTransform().TransformPosition(Perno());
		const float Ora = Dentro(Punti, G, Punte, false);
		if (Ora > 1.f && Ora > Q + 0.1f && Scelta())
		{
			int32 Chi = 0;
			for (int32 I = 0; I < Punti.Num(); ++I) if (Dentro({ Punti[I] }, G, Punte, false) >= Ora - 0.01f) Chi = I;
			AutoRighe.Add(FString::Printf(TEXT("        dentro %.1f cm: passo %d, punto %d, spina (%.2f %.2f) zona %d, riempito %.2f, girata (%.0f %.0f), scivola %.1f, resta %.1f, camera manca %.1f, vista (%.0f %.0f)"), Ora, AutoPasso, Chi, Scelta()->Sul.X, Scelta()->Sul.Y, Zona, Riempito, Scansata.X, Scansata.Y, Scivola, Resta, AutoDaFare, Vista.X, Vista.Y));
			Foto(TEXT("dentro"));
		}
		Q = FMath::Max(Q, Ora);
		if (AutoDaFare < 3.f) AutoTocca = FMath::Max(AutoTocca, Compenetra);
	}

	switch (AutoPasso)
	{
	case 0:
		if (AutoTempo < 4.f) break;
		Verifica(Barra.Num() == 0 && !bPinz && C->Rametti > 0 && C->Zone.Num() == 2 * C->Rametti && C->Limite() == C->Rametti, FString::Printf(TEXT("si parte a mani nude: %d rametti, e il tronco non si tocca"), C->Rametti));
		{
			const FVector D = M->Davanti(135.f), V = M->GetActorLocation() - D;
			SetActorLocation(FVector(D.X, D.Y, GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
			GetController()->SetControlRotation(FRotator(-17.f, V.Rotation().Yaw, 0.f));
		}
		Avanti();
		break;
	case 1:	// si comprano: non bastano, bastano, i ricambi, tasca piena
	{
		const int32 I = M->Merci.IndexOfByPredicate([](const FMerce& X) { return X.Oggetto == NomePinz; });
		if (AutoFila == 0 && AutoTempo > 1.f) { AutoFila = 1; Monete = 149; bAutoE = true; break; }
		if (AutoFila == 1 && AutoTempo > 2.4f) { AutoFila = 2; ScegliMerce(I); bAutoE = true; break; }
		if (AutoFila == 2 && AutoTempo > 2.7f) { AutoFila = 3; FString Riga; Verifica(Pinzette == 0 && Monete == 149 && StatoVetrina(Riga) == EStatoMerce::Manca && Riga.Contains(TEXT("1")), FString::Printf(TEXT("con 149 spine non si comprano (%s)"), *Riga)); Monete = 231; bAutoE = true; break; }
		if (AutoFila == 3 && AutoTempo > 3.2f) { AutoFila = 4; Verifica(Pinzette == 1 && Monete == 81 && Barra.Num() == 1 && Barra[0] == NomePinz && PrezzoDi(NomePinz) == 20, FString::Printf(TEXT("comprate a 150: restano %lld spine, il ricambio costa %d"), Monete, PrezzoDi(NomePinz))); }
		if (AutoFila >= 4 && AutoFila < 8 && AutoTempo > 6.4f + 3.f * (AutoFila - 4)) { ++AutoFila; bAutoE = true; if (AutoFila == 5) Foto(TEXT("01_vetrina")); break; }
		if (AutoTempo < 16.6f) break;
		Verifica(Pinzette == MaxPinzette && Monete == 21, FString::Printf(TEXT("con tre ricambi la tasca e' piena: %d paia, %lld spine"), Pinzette, Monete));
		ChiudiMenu();
		Avanti();
		break;
	}
	case 2:	// si prendono, si posano, si riprendono
		if (AutoFila == 0 && AutoTempo > 1.2f) { AutoFila = 1; ScegliPosto(4); Verifica(InUso == 0, TEXT("un posto vuoto non fa niente")); ScegliPosto(1); GetController()->SetControlRotation(FRotator(-10.f, GetControlRotation().Yaw + 150.f, 0.f)); }
		AutoAvanti = AutoTempo > 1.4f && AutoTempo < 2.4f ? 1 : 0;
		if (AutoFila == 1 && AutoTempo > 2.2f) { AutoFila = 2; Verifica(bPinz && Pinz->IsVisible() && InTasca <= 0.f, TEXT("col tasto 1 le pinzette arrivano in mano")); Foto(TEXT("02_a_spasso")); ScegliPosto(1); }
		if (AutoFila == 2 && AutoTempo > 3.4f) { AutoFila = 3; Verifica(!bPinz && !Pinz->IsVisible() && InUso == 0, TEXT("di nuovo 1: mani nude")); ScegliPosto(1); }
		if (AutoTempo < 4.4f) break;
		Entra(C);
		C->bTronco = true;
		VaiAZona(0);
		Avanti();
		AutoDentro = AutoPassaggio = 0.f;
		break;
	case 3:	// un rametto: giusta, perfetta, presto, tardi
	{
		if (AutoTempo < 1.5f && AutoFila == 0) break;
		static const float Scarti[] = { 0.8f, 0.f, -1.6f, 1.6f };
		static const EEsito Attesi[] = { EEsito::Giusto, EEsito::Perfetto, EEsito::Presto, EEsito::Tardi };
		static const float Costo[] = { 1.f, 0.5f, 1.f, 1.f };
		if (AutoFila == 0) Foto(TEXT("03_rametto"));
		if (AutoFila % 2 == 0) { ++AutoFila; AutoTolte = Tolte(); AutoUsi = UsiPinz; }
		const int32 I = AutoFila / 2;
		if (I == 0 && bPreme && Riempito > 0.5f) Scatta(TEXT("04_due_spine"));
		if (bPreme) AutoGioco = Seconda != INDEX_NONE ? 2 : 1;
		if (!Gesto1(Scarti[I])) { if (AutoTempo > 9.f) { Verifica(false, TEXT("un gesto con le pinzette non parte")); AutoPasso = 90; } break; }
		const int32 N = Tolte() - AutoTolte, V = I < 2 ? AutoGioco : I == 3 ? 1 : 0;
		Verifica(UltimoEsito == Attesi[I] && N == V && FMath::IsNearlyEqual(AutoUsi - UsiPinz, Costo[I], 0.01f), FString::Printf(TEXT("gesto %d: esito %d, %d spine via, consumo %.1f"), I + 1, (int32)UltimoEsito, N, AutoUsi - UsiPinz));
		++AutoFila;
		if (AutoFila < 8) break;
		Avanti();
		break;
	}
	case 4:	// la spina presa in mano si toglie anche cosi': le pinzette si mettono via da sole
		if (AutoFila == 0 && AutoTempo > 1.f) { AutoFila = 1; CambiaMano(true); }
		if (AutoFila == 1 && AutoTempo > 2.4f) { AutoFila = 2; Verifica(bMano && !bPinz, TEXT("per togliere le spine dalla mano le pinzette vanno via")); Foto(TEXT("05_mano")); }
		if (AutoFila == 2 && !bPreme) { bAutoGiu = Scelta() && AutoTempo > 2.6f; break; }
		if (AutoFila == 2 && Riempito + Dt * 2.f >= Scelta()->Centro) { AutoFila = 3; Riempito = Scelta()->Centro; bAutoGiu = false; Rilascia(); AutoTempo = 0.f; break; }
		if (AutoFila < 3 || AutoTempo < 1.2f) break;
		Verifica(Punture() == 0 && bPinz && Pinz->IsVisible(), TEXT("mano libera: le pinzette tornano in mano"));
		VaiAZona(C->Rametti);
		Avanti();
		break;
	case 5:	// il tronco: le vedute, poi tre gesti a fotogrammi
		if (AutoTempo < 1.6f && AutoFila == 0) break;
		if (AutoFila == 0)
		{
			AutoFila = 1;
			Foto(TEXT("06_tronco"));
			const FVector2D MetaPrima = VistaMeta;
			int32 N = 0, Sole = 0, Dentro2 = 0;
			float Peggio = 0.f;
			TArray<FString> Righe = { TEXT("lato;attorno;altezza;camera attorno;camera in alto;dentro cm;con la vicina") };
			const int32 IndicePrima = Indice, ZonaPrima = Zona;
			for (int32 K = 0; K < C->Spine.Num(); ++K)
			{
				const FSpina& S = C->Spine[K];
				if (!C->SulTronco(S.Zona) || S.bTolta) continue;
				float T = 0.f;
				VistaMeta = FVector2D(C->Zone[S.Zona].Fuori.Rotation().Yaw, 10.f);
				const FVector2D V = Veduta(S, &T);
				// come fara' Scansa: se dritta non ci sta, la mano gira attorno alle punte
				if (T > 2.f) for (int32 Y = 0; Y <= 42; Y += 6) for (int32 R = -60; R <= 36; R += 6)
					T = FMath::Min(T, Dentro(ChiusaPinz, (-FRotator(V.Y, V.X, 0.f).Vector()).Rotation().Quaternion() * FRotator(0.f, Y, R).Quaternion() * GiroBase(), S.Base + S.Dir * S.Lunghezza * Pinza));
				Zona = S.Zona; Indice = K; Abbina();
				++N; Sole += Seconda == INDEX_NONE ? 1 : 0; Dentro2 += T > 2.f ? 1 : 0; Peggio = FMath::Max(Peggio, T);
				Righe.Add(FString::Printf(TEXT("%d;%.2f;%.2f;%.0f;%.0f;%.1f;%d"), S.Zona, S.Sul.X, S.Sul.Y, FMath::FindDeltaAngleDegrees(C->Zone[S.Zona].Fuori.Rotation().Yaw, V.X), V.Y, T, Seconda != INDEX_NONE ? 1 : 0));
				LasciaSeconda();
			}
			// la camera che scende lungo ogni costa: sul tronco deve muoversi come sui rametti
			TArray<FString> Discese = { TEXT("tronco;zona;costa;altezza;gira di lato;sale o scende;centro di lato cm;dentro cm") };
			float LatoMax[2] = { 0, 0 }, SuMax[2] = { 0, 0 }, ScartoMax[2] = { 0, 0 }, LatoTot[2] = { 0, 0 }, SuTot[2] = { 0, 0 };
			int32 Passi[2] = { 0, 0 }, Bassa = 0;
			const bool bVertPrima = bVerticale;
			for (int32 Z = 0; Z < C->Zone.Num(); ++Z)
			{
				TArray<const FSpina*> Fila;
				for (const FSpina& S : C->Spine) if (S.Zona == Z) { Fila.Add(&S); Bassa += C->SulTronco(Z) && S.Base.Z - C->GetActorLocation().Z < ACactusProva::QuotaMinima ? 1 : 0; }
				Fila.Sort([](const FSpina& A, const FSpina& B) { return A.Striscia != B.Striscia ? A.Striscia < B.Striscia : A.Sul.Y > B.Sul.Y; });
				const int32 T = C->SulTronco(Z) ? 1 : 0;
				VistaMeta = FVector2D(C->Zone[Z].Fuori.Rotation().Yaw, 10.f);
				for (int32 K = 0; K < Fila.Num(); ++K)
				{
					const FSpina& S = *Fila[K];
					bVerticale = K > 0 && Fila[K - 1]->Striscia == S.Striscia;
					float Dentro1 = 0.f;
					const FVector2D V = Veduta(S, &Dentro1);
					const float Lato = FMath::Abs(FMath::FindDeltaAngleDegrees(VistaMeta.X, V.X)), Su = FMath::Abs(V.Y - VistaMeta.Y);
					const FVector Traverso = FRotator(0.f, V.X + 90.f, 0.f).Vector();
					const float Scarto = K > 0 ? FMath::Abs((MiraDi(S) - MiraDi(*Fila[K - 1])) | Traverso) : 0.f;
					if (bVerticale) { ++Passi[T]; LatoTot[T] += Lato; SuTot[T] += Su; LatoMax[T] = FMath::Max(LatoMax[T], Lato); if (Fila[K - 1]->Base.Z - S.Base.Z < 20.f) SuMax[T] = FMath::Max(SuMax[T], Su); ScartoMax[T] = FMath::Max(ScartoMax[T], Scarto); }
					Discese.Add(FString::Printf(TEXT("%d;%d;%d;%.0f;%.0f;%.0f;%.1f;%.1f"), T, Z, S.Striscia, S.Base.Z - C->GetActorLocation().Z, bVerticale ? Lato : -1.f, V.Y - VistaMeta.Y, Scarto, Dentro1));
					VistaMeta = V;
				}
			}
			bVerticale = bVertPrima;
			FFileHelper::SaveStringArrayToFile(Discese, *(CartellaProve() / TEXT("discese.csv")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
			for (int32 T = 0; T < 2; ++T) AutoRighe.Add(FString::Printf(TEXT("        discesa, %s: %d passi; di lato gira in media di %.1f gradi (al massimo %.0f), in alto e in basso di %.1f (al massimo %.0f), il centro si sposta di lato al massimo di %.1f cm"), T ? TEXT("tronco") : TEXT("rametti"), Passi[T], LatoTot[T] / FMath::Max(1, Passi[T]), LatoMax[T], SuTot[T] / FMath::Max(1, Passi[T]), SuMax[T], ScartoMax[T]));
			Verifica(Bassa == 0, TEXT("nessuna spina da prendere vicino a terra"));
			Verifica(LatoTot[1] / FMath::Max(1, Passi[1]) <= FMath::Max(1.f, LatoTot[0] / FMath::Max(1, Passi[0])) && SuTot[1] / FMath::Max(1, Passi[1]) < 6.f && SuMax[1] <= 24.f && ScartoMax[1] < 3.f, TEXT("sul tronco la camera scende dritta come sui rametti"));
			Indice = IndicePrima; Zona = ZonaPrima; VistaMeta = MetaPrima;
			FFileHelper::SaveStringArrayToFile(Righe, *(CartellaProve() / TEXT("tronco.csv")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
			Verifica(N > 60 && Dentro2 * 20 <= N, FString::Printf(TEXT("tronco: %d spine scure; in %d la mano entrerebbe oltre 2 cm (la peggiore %.1f); %d senza una vicina da prendere insieme"), N, Dentro2, Peggio, Sole));
			AutoFilaTempo = 0.f;
			break;
		}
		if (AutoFila == 1 && bPreme) { AutoFila = 2; AutoTolte = Tolte(); }
		if (AutoFila >= 2 && AutoFila < 26 && (AutoFilaTempo += Dt) > 0.1f) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("tronco_%02d"), AutoFila++ - 2)); }
		if (AutoColpo < 3) { if (Gesto1(AutoColpo == 1 ? 0.f : 0.5f)) ++AutoColpo; break; }
		if (AutoTempo < 1.2f) break;
		Verifica(Tolte() - AutoTolte >= 4 && Zona >= C->Rametti, FString::Printf(TEXT("con le pinzette il tronco si pulisce: %d spine scure in tre gesti"), Tolte() - AutoTolte));
		UsiPinz = 1.f;
		Avanti();
		break;
	case 6:	// l'ultimo gesto: si rompono, e arriva il ricambio
		if (AutoFila == 0) { if (Gesto1(0.5f)) { AutoFila = 1; Verifica(bPinzRotte && Pinzette == MaxPinzette, TEXT("cedono solo a gesto finito")); AutoFilaTempo = 0.f; } break; }
		if (AutoFila < 7 && (AutoFilaTempo += Dt) > 0.13f) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("rotte_%d"), AutoFila++)); }
		if (AutoTempo < 1.8f) break;
		Verifica(bPinz && Pinz->IsVisible() && Pinzette == MaxPinzette - 1 && DurataDi(NomePinz) > 0.99f && bLavora, FString::Printf(TEXT("si rompono e se ne prende un altro paio sul posto: ne restano %d"), Pinzette));
		Pinzette = 1; UsiPinz = 0.5f;
		Avanti();
		break;
	case 7:	// senza ricambi: mani nude, e dal tronco si torna a un rametto
		if (AutoFila == 0) { if (Gesto1(0.f)) AutoFila = 1; break; }
		if (AutoTempo < 2.f) break;
		Verifica(!bPinz && Pinzette == 0 && InUso == 0 && bLavora && Zona < C->Rametti, TEXT("finite anche quelle: mani nude, e si torna a un rametto"));
		Foto(TEXT("07_finite"));
		ScegliPosto(1);
		Verifica(InUso == 0, TEXT("il posto vuoto non si prende"));
		Pinzette = 2; Cannucce = 2; UsiRimasti = P->Usi(); NellaBarra(NomePaglia);
		ScegliPosto(1);
		Avanti();
		break;
	case 8:	// un rametto pulito: esce la cannuccia, si beve, tornano le pinzette
	{
		if (AutoFila == 0 && AutoTempo > 1.4f) { AutoFila = 1; AcquaMeta = 0.5f; PulisciPerProva(); }
		if (AutoFila == 0) break;
		const FSpina* S = Scelta();
		if (AutoFila == 1 && PagliaPronta()) { AutoFila = 2; Verifica(!bPinz && !Pinz->IsVisible() && Cannuccia->IsVisible(), TEXT("rametto pulito: le pinzette lasciano il posto alla cannuccia")); }
		if (AutoFila >= 2 && Bevute == 0 && Paglia == EPaglia::Fuori) { if (!bPreme) bAutoGiu = PagliaPronta() && Attesa <= 0.f && AutoTempo > 3.f; else if (S && Riempito + Dt >= S->Centro) { Riempito = S->Centro; bAutoGiu = false; LasciaPaglia(); } }
		if (AutoFila == 2 && Bevute == 1 && Paglia == EPaglia::Tasca && bPinz && InTasca <= 0.f) { AutoFila = 3; Verifica(Cannucce == 1 && bLavora, TEXT("bevuto: le pinzette tornano in mano")); Foto(TEXT("08_barra")); UsiPinz = 40.f; VaiAZona(C->Rametti); AutoCursore = FVector2D(0.5, 0.5); AutoSole = 0; AutoTempo = 0.f; }
		if (AutoFila == 3 && AutoTempo > 1.f) { AutoTolte = Tolte(); AutoSole = AutoCambi = AutoStorte = 0; AutoLato = AutoLatoTot = 0.f; Avanti(); }
		if (AutoTempo > 14.f) { Verifica(false, TEXT("il cambio con la cannuccia non finisce")); AutoPasso = 90; }
		break;
	}
	case 9:	// venti secondi sul tronco, a mouse fermo e a ritmo vero
		if ((AutoFilaTempo += Dt) < 22.f && bLavora)
		{
			if (!bPreme && AutoTempo > 0.f) AutoTempo = FMath::Max(AutoTempo, 0.45f);
			Gesto1(AutoFila % 3 ? 0.6f : 0.f) ? ++AutoFila : 0;
			if (UsiPinz < 45.f && AutoFilaTempo > 5.f) Scatta(TEXT("09_quasi_finite"));
			break;
		}
		if (bPreme) { bAutoGiu = false; break; }
		Verifica(AutoFila > 10 && Tolte() - AutoTolte > 1.6f * AutoFila, FString::Printf(TEXT("ventidue secondi sul tronco: %d gesti, %d spine"), AutoFila, Tolte() - AutoTolte));
		Verifica(AutoSole > 10 && AutoStorte * 10 <= AutoSole, FString::Printf(TEXT("tronco a mouse fermo: %d spine prese da sole, %d cambi di costa; sulla stessa costa la camera gira di lato %d volte, al massimo di %.0f gradi"), AutoSole, AutoCambi, AutoStorte, AutoLato));
		Verifica(AutoDentro < 1.5f && AutoPassaggio < 3.f && AutoTocca < 3.f, FString::Printf(TEXT("mano e pinzette fuori dal cactus mentre tirano: al massimo %.1f cm (%.1f mentre la camera gira); dal margine sulla sabbia %.1f"), AutoDentro, AutoPassaggio, AutoTocca));
		AutoPasso = 90;
		break;
	case 90:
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
