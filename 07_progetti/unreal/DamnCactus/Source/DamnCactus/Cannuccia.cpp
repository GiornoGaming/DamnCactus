// La sete e la cannuccia: su un rametto pulito la mano la tira fuori, la infila dove prima c'era una spina e beve.
// La cannuccia sta ferma fra le dita (presa_cannuccia.py): per farla entrare dritta gira la camera, non il polso.
#include "Detenuto.h"
#include "ParametriSpina.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
	// da presa_cannuccia.py, nello spazio della mano (X avanti, Y destra, Z su), in centimetri
	const FVector Verso(0.8328, -0.5145, 0.2042), Presa(0.7644, 2.0808, 2.1263), Piega(-0.5082, -0.5644, 0.6505);
	// come la si vuole vedere: in avanti, verso sinistra, appena in giu'. La mano si inclina di conseguenza
	const FVector Vista0 = FVector(0.80, -0.58, -0.06).GetSafeNormal();
	const FQuat Inclina = FQuat::FindBetweenNormals(Verso.GetSafeNormal(), Vista0);
	const float Preso = 13.5f;					// dal capo che entra nel cactus alle dita
	const FVector Beccuccio(5.75, 0.0, 26.0);	// l'altro capo, nello spazio del modello (percorso() in cannuccia/crea.py)
	const float Tocca = 0.12f, Cede = 0.45f;	// il cerchio: qui il capo tocca la buccia, qui la buccia cede
	const float Sospesa = 2.5f, Fondo = 6.f;	// centimetri: quanto sta fuori prima, quanto entra al massimo
	const float InBocca = 0.45f, Sazio = 1.95f, Finito = 2.35f;	// secondi: testa giu', fine dei sorsi, testa su
	float Morbido(float X) { return FMath::SmoothStep(0.f, 1.f, X); }
	/** Quanto e' dentro il capo della cannuccia mentre il cerchio si riempie */
	float Profonda(float R)
	{
		if (R < Tocca) return FMath::Lerp(-Sospesa, 0.f, Morbido(R / Tocca));
		if (R < Cede) return 0.7f * (R - Tocca) / (Cede - Tocca);
		return 0.7f + (Fondo - 0.7f) * FMath::Pow((R - Cede) / (1.f - Cede), 0.7f);
	}
}

void ADetenuto::FaiCannuccia()
{
	Cannuccia = ACactusProva::Pezzo(this, Mano, TEXT("/Game/DamnCactus/Oggetti/cannuccia/SM_Cannuccia.SM_Cannuccia"), FTransform(FRotationMatrix::MakeFromZX(-Verso, Piega).ToQuat(), Presa + Verso * Preso), false);
	Cannuccia->SetVisibility(false);
}

/** La cannuccia e' fuori e la mano e' libera di infilarla */
bool ADetenuto::PagliaPronta() const { return Paglia == EPaglia::Fuori && !bRotta && InTasca < 0.05f && Cactus.IsValid() && Cactus->DaBere(Zona); }

/** Dove sta la mano, nel mondo, con il capo della cannuccia a tanti centimetri dentro il cactus */
FTransform ADetenuto::PosaPaglia(const FSpina& S, float Dentro, const FVector2D& Da) const
{
	const FVector N = Cactus->Normale(S);
	const FQuat R = (-FRotator(Da.Y, Da.X, 0.f).Vector()).Rotation().Quaternion();
	const FQuat Q = FQuat::FindBetweenNormals(R.RotateVector(Vista0), -N) * R * Inclina;
	return FTransform(Q, S.Base + N * (Preso - Dentro) - Q.RotateVector(Presa));
}

/** Da dove guardare il punto in cui si beve: la vista da cui la cannuccia, com'e' fra le dita, entra gia' dritta */
FVector2D ADetenuto::VedutaPaglia(const FSpina& S, float* Mano0, float* Storta) const
{
	const FZonaCactus& Z = Cactus->Zone[S.Zona];
	const float Fronte = Z.Fuori.Rotation().Yaw, Lontano = GetDefault<UParametriSpina>()->DistanzaCamera - 8.f;
	const FVector M = MiraDi(S), N = Cactus->Normale(S);
	TArray<FVector4> Punti;
	PuntiMano(Punti);
	FVector2D Meglio(Fronte, 10.f);
	double Costo = 1e9;
	auto Angolo = [&](const FVector2D& V) { return FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp((-FRotator(V.Y, V.X, 0.f).Vector()).Rotation().Quaternion().RotateVector(Vista0) | -N, -1.0, 1.0))); };
	auto Entra = [&](const FVector2D& V) { const FTransform T = PosaPaglia(S, Fondo * 0.6f, V); return this->Dentro(Punti, T.GetRotation(), T.GetLocation()); };
	for (int32 X = -132; X <= 132; X += 6) for (int32 Y = -8; Y <= 64; Y += 6)
	{
		const FVector2D Qui(Fronte + X, Y);
		const FVector V = FRotator(Y, Fronte + X, 0.f).Vector(), Occhio = M + V * Lontano;
		double C = 1.1 * Angolo(Qui) + 0.04 * FMath::Abs(X) + 0.15 * FMath::Abs(Y - 14) + 0.05 * (FMath::Abs(FMath::FindDeltaAngleDegrees(VistaMeta.X, Qui.X)) + FMath::Abs(VistaMeta.Y - Y));
		C += 5.0 * FMath::Max(0.0, Terra() + 14.0 - Occhio.Z) + ((V | N) < 0.2 ? 100.0 : 0.0);
		if (C >= Costo) continue;
		for (const FVector4& K : Cactus->Solidi)
		{
			C += 3.0 * FMath::Max(0.0, 32.0 + K.W - FVector::Dist(Occhio, FVector(K)));
			C += 10.0 * FMath::Max(0.0, K.W - FMath::PointDistToSegment(FVector(K), S.Base + N * 2.0 + V * 2.0, Occhio));
		}
		if (C >= Costo) continue;
		C += 30.0 * FMath::Max(0.f, Entra(Qui) - 0.4f);
		if (C < Costo) { Costo = C; Meglio = Qui; }
	}
	if (Mano0) *Mano0 = Entra(Meglio);
	if (Storta) *Storta = Angolo(Meglio);
	return Meglio;
}

/** Quanta parte del sorso e' gia' bevuta, da 0 a 1 */
float ADetenuto::Bevuto() const { return Paglia == EPaglia::Beve ? FMath::Clamp((TempoPaglia - InBocca) / (Sazio - InBocca), 0.f, 1.f) : 0.f; }

/** Il beccuccio, nel mondo */
FVector ADetenuto::Bocca() const { return Cannuccia ? Cannuccia->GetComponentTransform().TransformPosition(Beccuccio) : FVector::ZeroVector; }

/** Bevendo la testa si china sulla cannuccia e poi si rialza */
void ADetenuto::Chinata(FVector& Dove, FQuat& Guarda) const
{
	const FSpina* S = Scelta();
	if (Paglia != EPaglia::Beve || !S) return;
	const FTransform T = PosaPaglia(*S, DentroPaglia, VistaMeta);
	const FVector B = (Cannuccia->GetRelativeTransform() * T).TransformPosition(Beccuccio);
	// ci si avvicina restando un po' di lato: da dietro l'indice copriva il punto in cui la cannuccia entra
	const FVector Avanti = -FRotator(VistaMeta.Y, VistaMeta.X, 0.f).Vector(), Occhio = B - Avanti * 30.f + FVector(0, 0, 8.f);	// 13 era troppo vicino (utente)
	const float K = Morbido(TempoPaglia / InBocca) * (1.f - Morbido((TempoPaglia - Sazio) / (Finito - Sazio)));
	// a ogni sorso la testa scende di un niente
	const float Giu = K * 0.5f * FMath::Square(FMath::Sin(PI * FMath::Clamp((TempoPaglia - InBocca) / (Sazio - InBocca), 0.f, 1.f) * 3.f));
	Guarda = FQuat::Slerp(Guarda, (FMath::Lerp(S->Base, B, 0.3f) - Occhio).Rotation().Quaternion(), K);
	Dove = FMath::Lerp(Dove, Occhio, K) - FVector(0, 0, Giu);
}

/** Dove va la mano mentre tiene la cannuccia. Falso = la cannuccia non c'entra */
bool ADetenuto::ManoPaglia(const FTransform& Occhio, FVector& Dove, FQuat& Giro, float& Veloce) const
{
	const FSpina* S = Scelta();
	if (Paglia == EPaglia::Tasca || !bLavora || bMano || !S || !S->bTolta || Miscela < 0.5f) return false;
	const float Dentro = Paglia == EPaglia::Beve ? DentroPaglia : Paglia == EPaglia::Sfila ? FMath::Lerp(DentroPaglia, -7.f, Morbido(TempoPaglia / 0.3f)) : bPreme ? Profonda(Riempito) : -Sospesa;
	const FTransform T = PosaPaglia(*S, Dentro, VistaMeta);
	Dove = Occhio.InverseTransformPosition(T.GetLocation());
	Giro = Occhio.GetRotation().Inverse() * T.GetRotation();
	Veloce = Paglia == EPaglia::Beve ? 1000.f : Paglia == EPaglia::Sfila ? 60.f : bPreme ? 45.f : 16.f;
	return true;
}

/** Il cerchio della cannuccia: la buccia resiste, cede di colpo, poi si va in fondo in fretta */
void ADetenuto::Infila(float Dt)
{
	FSpina& S = Cactus->Spine[Indice];
	if (Cannucce == 0 && AppenaPremuto(EKeys::LeftMouseButton)) { Dice(TEXT("Per bere serve una cannuccia: comprala alla macchinetta")); Suona(TEXT("presto"), 0.6f, 0.8f); return; }
	if (AppenaPremuto(EKeys::LeftMouseButton)) bInCoda = true;
	else if (!Premuto(EKeys::LeftMouseButton)) bInCoda = false;
	if (!bPreme)
	{
		if (!bInCoda || !PagliaPronta() || Attesa > 0.f || !Inquadrata()) return;
		bInCoda = false; bPreme = true; bBucata = false; Riempito = 0.f;
		if (Tensione) { Tensione->SetPitchMultiplier(0.6f); Tensione->Play(); }
		return;
	}
	const FVector N = Cactus->Normale(S);
	Riempito = FMath::Min(1.f, Riempito + Dt / GetDefault<UParametriSpina>()->TempoCannuccia * (Riempito < Cede ? 0.8f : 1.25f));
	if (Tensione) Tensione->SetPitchMultiplier(Riempito < Cede ? 0.6f + 0.7f * Riempito : 0.75f + 0.5f * Riempito);
	if (Riempito < Cede) Cactus->Tendi(S.Base, -N, 0.9f * FMath::Clamp((Riempito - Tocca) / (Cede - Tocca), 0.f, 1.f));
	else
	{
		if (!bBucata) { bBucata = true; Suona(TEXT("buca"), 0.9f, FMath::FRandRange(0.95f, 1.05f)); Schizza(S.Base, N, 5); }
		const float T = Riempito - Cede;
		Cactus->Tendi(S.Base, N, 0.5f * FMath::Exp(-14.f * T) * FMath::Cos(60.f * T));
	}
	if (!Premuto(EKeys::LeftMouseButton) || Riempito >= 1.f) LasciaPaglia();
}

void ADetenuto::LasciaPaglia()
{
	bPreme = false;
	if (Tensione) Tensione->Stop();
	if (!Cactus.IsValid() || !Cactus->Spine.IsValidIndex(Indice)) return;
	const FSpina& S = Cactus->Spine[Indice];
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	const FVector N = Cactus->Normale(S);
	const float Meta = ZonaOra(S) * 0.5f, Scarto = Riempito - S.Centro;
	FVector2D Punto(0, 0);
	PuntoSpina(S, Punto);
	Lampo = 1.f;
	Cactus->Tendi(S.Base, N, 0.f);
	if (Scarto < -Meta)
	{
		// non si perde niente: si riprova
		UltimoEsito = EEsito::Presto;
		Suona(TEXT("presto"), 0.8f, FMath::FRandRange(0.94f, 1.06f));
		Scritte.Add({ bBucata ? TEXT("Troppo poco: spingi ancora") : TEXT("Non è entrata"), Punto, FLinearColor(1.f, 0.95f, 0.85f) });
		return;
	}
	const bool bTardi = Scarto > Meta, bP = !bTardi && Scarto >= -Meta * P->PartePerfetta && Scarto <= Meta * P->PartePerfetta;
	UltimoEsito = bTardi ? EEsito::Tardi : bP ? EEsito::Perfetto : EEsito::Giusto;
	Bevuta = P->Sorso * (bTardi ? 0.5f : bP ? 1.2f : 1.f);
	const FLinearColor Azzurro(0.45f, 0.75f, 1.f), Bianco(0.85f, 0.94f, 1.f);
	if (bTardi)
	{
		Suona(TEXT("piega"), 1.1f); Schizza(S.Base, N, 14);
		Scritte.Add({ TEXT("Troppo in fondo: metà acqua persa"), Punto, FLinearColor(1.f, 0.45f, 0.35f), 0.f, 28.f });
	}
	else
	{
		Suona(bP ? TEXT("perfetta") : TEXT("giusta"), 0.8f, 0.8f);
		Scritte.Add({ bP ? TEXT("Dritta! Sorso pieno") : TEXT("Buona"), Punto, bP ? Bianco : Azzurro, 0.f, bP ? 32.f : 25.f });
		Scoppi.Add({ Punto, bP ? Bianco : Azzurro, bP ? 0.9f : 0.45f });
	}
	DentroPaglia = Profonda(Riempito);
	Paglia = EPaglia::Beve;
	TempoPaglia = 0.f;
	Sorsi = 0;
}

/** Tre sorsi, poi la cannuccia esce e si passa a cio' che resta da fare */
void ADetenuto::Bevi(float Dt)
{
	TempoPaglia += Dt;
	bInCoda = false;
	if (!Cactus.IsValid() || !Cactus->Spine.IsValidIndex(Indice)) { Paglia = EPaglia::Fuori; return; }
	const FSpina& S = Cactus->Spine[Indice];
	if (Paglia == EPaglia::Beve)
	{
		const float Fra = (Sazio - InBocca) / 3.f;
		if (Sorsi < 3 && TempoPaglia >= InBocca + Fra * Sorsi)
		{
			++Sorsi;
			AcquaMeta = FMath::Min(1.f, AcquaMeta + Bevuta / 3.f);
			Suona(TEXT("sorso"), 1.f, 0.94f + 0.05f * Sorsi);
			if (Sorsi == 3) { ++Bevute; Schizza(S.Base, Cactus->Normale(S), 2); }
		}
		if (TempoPaglia > InBocca) Cactus->Asciuga(Zona, FMath::Clamp((TempoPaglia - InBocca) / (Sazio - InBocca), 0.f, 1.f));
		if (TempoPaglia >= Finito)
		{
			Suona(TEXT("vuoto"), 0.5f);
			Cactus->Zone[Zona].Acqua = 0.f;
			Paglia = EPaglia::Sfila;
			TempoPaglia = 0.f;
			bRotta = --UsiRimasti <= 0;
		}
		return;
	}
	if (TempoPaglia < 0.3f) return;
	const bool bOra = bRotta;	// tirandola fuori si spezza: lo si dice al posto del solito avviso
	if (bOra) Spezza();
	Paglia = EPaglia::Fuori;
	Indice = VistaPer = INDEX_NONE;
	if (Cactus->DaFare()) { if (!bOra) Dice(TEXT("Rametto asciutto. Avanti il prossimo")); Prossimo(1); return; }
	if (!bOra) Dice(TEXT("Cactus pulito e asciutto!"));
	Esci();
}

/** Il prossimo rametto con spine o acqua, da una parte o dall'altra */
void ADetenuto::Prossimo(int32 Passo)
{
	if (!Cactus.IsValid()) return;
	const int32 N = Cactus->Zone.Num();
	for (int32 I = 1; I < N; ++I)
	{
		const int32 Z = ((Zona + Passo * I) % N + N) % N;
		if (Cactus->DaFare(Z)) { VaiAZona(Z); return; }
	}
}

/** Tolta l'ultima spina: adesso il rametto da' da bere */
void ADetenuto::Pulito()
{
	Suona(TEXT("pulito"));
	Indice = VistaPer = INDEX_NONE;
	if (Cactus->SulTronco(Zona))	// il tronco non da' da bere: si passa subito a cio' che resta
	{
		if (Cactus->DaFare()) { Dice(TEXT("Questo lato del tronco è pulito. Avanti il prossimo")); Prossimo(1); }
		else { Dice(TEXT("Cactus pulito, tronco compreso!")); Esci(); }
		return;
	}
	Attesa = FMath::Max(Attesa, 0.35f);
	CentraMouse();
	Dice(Cannucce == 0 ? TEXT("Rametto pulito! Per bere serve una cannuccia: comprala alla macchinetta") : Bevute == 0 ? TEXT("Rametto pulito! Tieni premuto per infilare la cannuccia, rilascia sulla zona accesa e bevi") : TEXT("Rametto pulito! Adesso si beve"));
}

/** Tira fuori la cannuccia quando c'e' da bere, la rimette via quando si torna alle spine. E la sete, che scende piano */
void ADetenuto::MuoviPaglia(float Dt)
{
	const float Era = AcquaMeta;
	AcquaMeta = FMath::Max(0.f, AcquaMeta - Dt / FMath::Max(10.f, GetDefault<UParametriSpina>()->DurataSete));
	Acqua = FMath::FInterpTo(Acqua, AcquaMeta, Dt, 7.f);
	if (Era > 0.25f && AcquaMeta <= 0.25f && Paglia == EPaglia::Tasca) Dice(TEXT("Hai sete: pulisci un rametto e bevi"));
	if (Era > 0.f && AcquaMeta <= 0.f) Dice(TEXT("Gola secca: la mano trema"));

	if (Paglia == EPaglia::Beve || Paglia == EPaglia::Sfila) return;
	const bool bServe = Cannucce > 0 && !bRotta && bLavora && !bMano && Cactus.IsValid() && Cactus->DaBere(Zona) && Miscela > 0.5f;
	const float Passo = Dt / 0.26f;
	if (MuoviPinzette(Dt, bServe)) return;	// una cosa in mano alla volta: prima si mettono via le pinzette
	if (Paglia == EPaglia::Tasca)
	{
		if (!bServe || Gesto != EGesto::Attesa || FraLeDita) { InTasca = FMath::Max(0.f, InTasca - Passo); return; }
		if ((InTasca += Passo) < 1.f) return;
		InTasca = 1.f;
		Paglia = EPaglia::Fuori;
		Cannuccia->SetVisibility(true);
		Inizia(EGesto::Regge, 0.f);
	}
	else if (bServe) InTasca = FMath::Max(0.f, InTasca - Passo);
	else if ((InTasca += Passo) >= 1.f)
	{
		InTasca = 1.f;
		Paglia = EPaglia::Tasca;
		bRotta = false;
		Cannuccia->SetVisibility(false);
		Inizia(EGesto::Attesa, 0.f);
	}
}

void ADetenuto::Schizza(const FVector& Da, const FVector& N, int32 Quante)
{
	for (int32 I = 0; I < Quante; ++I)
	{
		FGoccia X;
		const float R = FMath::FRandRange(0.0045f, 0.011f);
		X.Mesh = ACactusProva::Pezzo(this, Mano, TEXT("/Engine/BasicShapes/Sphere.Sphere"), FTransform::Identity, false);
		X.Mesh->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/DamnCactus/Oggetti/cannuccia/M_Goccia.M_Goccia")));
		X.Mesh->SetUsingAbsoluteLocation(true); X.Mesh->SetUsingAbsoluteRotation(true); X.Mesh->SetUsingAbsoluteScale(true);
		X.Mesh->SetCastShadow(false);
		X.Grande = R;
		X.Mesh->SetWorldTransform(FTransform(FQuat::Identity, Da + N * 0.4f, FVector(R)));
		X.Vel = N * FMath::FRandRange(25.f, 80.f) + FMath::VRand() * 28.f + FVector(0, 0, FMath::FRandRange(10.f, 60.f));
		Gocce.Add(X);
	}
}

void ADetenuto::MuoviGocce(float Dt)
{
	for (FGoccia& X : Gocce)
	{
		if (!X.Mesh) continue;
		X.Vel.Z -= 700.f * Dt;
		X.Eta += Dt;
		const FVector P = X.Mesh->GetComponentLocation() + X.Vel * Dt;
		if (P.Z < Terra() + 0.2f || X.Eta > 3.f) { X.Mesh->DestroyComponent(); X.Mesh = nullptr; continue; }	// la sabbia le beve
		X.Mesh->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(X.Vel).ToQuat(), P, FVector(X.Grande, X.Grande, X.Grande * (1.f + FMath::Min(1.2f, X.Vel.Size() / 250.f)))));
	}
	Gocce.RemoveAll([](const FGoccia& X) { return !X.Mesh; });
}

/** Tasto T, solo per provare: il rametto diventa pulito senza contare le spine */
void ADetenuto::PulisciPerProva()
{
	if (!Cactus.IsValid() || Cactus->Rimaste(Zona) == 0) return;
	for (FSpina& S : Cactus->Spine) if (S.Zona == Zona && !S.bTolta)
	{
		if (S.Mesh) S.Mesh->DestroyComponent();
		S.Mesh = nullptr;
		S.bTolta = true;
	}
	Pulito();
}

/** Tutti i punti in cui si puo' bere: la cannuccia ci entra dritta, senza che la mano tocchi niente? */
void ADetenuto::AutoCannuccia()
{
	const TWeakObjectPtr<ACactusProva> Prima = Cactus;
	const FVector2D MetaPrima = VistaMeta;
	int32 Quanti = 0, Buoni = 0, Brutti = 0, N = 0;
	float Peggio = 0.f, Storta = 0.f;
	TArray<FString> Righe = { TEXT("cactus;rametto;attorno;altezza;camera attorno;camera in alto;polso gradi;mano dentro cm") };
	for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It, ++N)
	{
		Cactus = *It;
		for (const FSpina& S : It->Spine)
		{
			if (S.Zona < 0 || S.Zona >= It->Rametti) continue;
			float T = 0.f, A = 0.f;
			const float Fronte = It->Zone[S.Zona].Fuori.Rotation().Yaw;
			VistaMeta = FVector2D(Fronte, 10.f);
			const FVector2D V = VedutaPaglia(S, &T, &A);
			++Quanti; Buoni += T <= 0.8f && A <= 25.f ? 1 : 0; Brutti += T > 2.f || A > 45.f ? 1 : 0;
			Peggio = FMath::Max(Peggio, T); Storta = FMath::Max(Storta, A);
			Righe.Add(FString::Printf(TEXT("%d;%d;%.2f;%.2f;%.0f;%.0f;%.0f;%.1f"), N, S.Zona, S.Sul.X, S.Sul.Y, FMath::FindDeltaAngleDegrees(Fronte, V.X), V.Y, A, T));
		}
	}
	Cactus = Prima; VistaMeta = MetaPrima;
	FFileHelper::SaveStringArrayToFile(Righe, *(CartellaProve() / TEXT("vedute_cannuccia.csv")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	Verifica(Quanti > 0 && Buoni >= Quanti * 9 / 10 && Brutti == 0, FString::Printf(TEXT("la cannuccia entra bene in %d punti su %d, %d brutti (mano dentro al massimo %.1f cm, polso girato al massimo %.0f gradi)"), Buoni, Quanti, Brutti, Peggio, Storta));
}

/** Beve da tutti i rametti: prima sbaglia per difetto, poi centra, poi spinge troppo, poi solo "buona" */
void ADetenuto::AutoBeve(float Dt)
{
	static const float Scarti[] = { -9.f, 0.f, 1.5f, 0.75f };
	static const float Rende[] = { 0.f, 1.2f, 0.5f, 1.f };
	const FSpina* S = Scelta();
	if (!S || !Cactus.IsValid() || Paglia == EPaglia::Tasca) { AutoPronta = 0.f; return; }
	const int32 Q = FMath::Min(AutoSorso, 3);
	auto Scatta = [this](int32 Bit, const TCHAR* Nome) { if (!(AutoFoto & (1 << Bit))) { AutoFoto |= 1 << Bit; Foto(Nome); } };
	const FVector N = Cactus->Normale(*S), Capo = Cannuccia->GetComponentLocation(), Asse = -Cannuccia->GetUpVector();
	if (AutoSorso == 1 && AutoFila < 24 && (bPreme || AutoFila > 0) && (AutoFilaTempo += Dt) > 0.16f) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("sorso_%02d"), AutoFila++)); }
	if ((bPreme && Riempito > 0.25f) || Paglia == EPaglia::Beve)
	{
		TArray<FVector4> Punti;
		PuntiMano(Punti);
		AutoTocca = FMath::Max(AutoTocca, Dentro(Punti, Mano->GetComponentQuat(), Mano->GetComponentLocation()));
		AutoLontana = FMath::Max<float>(AutoLontana, FMath::PointDistToLine(S->Base, Asse, Capo));
		AutoStorta = FMath::Max<float>(AutoStorta, FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Asse | -N, -1.0, 1.0))));
	}
	if (Paglia == EPaglia::Beve)
	{
		bAutoGiu = false;
		if (TempoPaglia > 1.1f) Scatta(3, TEXT("18_si_beve"));
		if (TempoPaglia + Dt * 1.5f >= Finito && !(AutoFoto & 128))
		{
			AutoFoto |= 128;
			const float Atteso = FMath::Min(1.f, AutoAcqua + Rende[Q] * GetDefault<UParametriSpina>()->Sorso);
			Verifica(FMath::Abs(AcquaMeta - Atteso) < 0.03f, FString::Printf(TEXT("sorso %d: acqua da %.2f a %.2f (attesa %.2f)"), AutoSorso, AutoAcqua, AcquaMeta, Atteso));
			++AutoSorso;
			AutoPronta = 0.f;
		}
		return;
	}
	if (Paglia == EPaglia::Sfila) { Scatta(4, TEXT("19_rametto_asciutto")); return; }
	if (!bPreme)
	{
		AutoPronta = PagliaPronta() && Attesa <= 0.f ? AutoPronta + Dt : 0.f;
		if (AutoPronta > 0.9f && !bAutoGiu) { Scatta(0, TEXT("15_cannuccia_pronta")); AutoFoto &= 127; bAutoGiu = true; }
		return;
	}
	const float Voluto = FMath::Clamp(S->Centro + Scarti[Q] * ZonaOra(*S) * 0.5f, 0.3f, 0.985f);
	if (AutoSorso > 0 && Riempito > 0.4f) Scatta(1, TEXT("16_buccia_tesa"));
	if (AutoSorso > 0 && Riempito > 0.62f) Scatta(2, TEXT("17_cannuccia_dentro"));
	if (Riempito + Dt < Voluto) return;
	Riempito = Voluto;
	bAutoGiu = false;
	AutoAcqua = AcquaMeta;
	LasciaPaglia();
	if (Q > 0) { Verifica(Paglia == EPaglia::Beve, FString::Printf(TEXT("sorso %d: la cannuccia entra e si beve"), AutoSorso)); return; }
	Verifica(Paglia == EPaglia::Fuori && Cactus->DaBere(Zona) && UltimoEsito == EEsito::Presto, TEXT("lasciata troppo presto non entra, l'acqua resta e si riprova"));
	++AutoSorso;
	AutoPronta = 0.f;
}
