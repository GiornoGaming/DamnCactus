// La sete e i suoi malus: sotto un quarto l'affanno, a secco la mano che trema e la vista che va e viene, poi si sviene.
// Regole in 00_design/GDD.md, "Sete e svenimento". Svenendo si perdono le spine in tasca e ci si risveglia alla macchinetta piu' vicina.
// In fondo la prova automatica (-ProvaSete).
#include "Detenuto.h"
#include "Macchinetta.h"
#include "ParametriSpina.h"
#include "Camera/CameraComponent.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"

namespace
{
	const float Buio0 = 1.6f, Sposta = 2.6f, Apre = 4.8f, Fine = 6.6f;	// secondi: occhi chiusi, spostato alla macchinetta, si riaprono, in piedi
	/** Fra un punto e l'altro si va morbidi. I punti sono (secondo, valore) */
	float Curva(TConstArrayView<FVector2f> P, float T)
	{
		for (int32 I = 1; I < P.Num(); ++I) if (T < P[I].X) return FMath::Lerp(P[I - 1].Y, P[I].Y, FMath::SmoothStep(P[I - 1].X, P[I].X, T));
		return P.Last().Y;
	}
}

AMacchinetta* ADetenuto::MacchinaPiuVicina() const
{
	AMacchinetta* M = nullptr;
	for (TActorIterator<AMacchinetta> It(GetWorld()); It; ++It) if (!M || It->GetDistanceTo(this) < M->GetDistanceTo(this)) M = *It;
	return M;
}

/** Quanto sono chiusi gli occhi: prima cedono, si riaprono un attimo, poi buio. Al risveglio il contrario */
float ADetenuto::Palpebre() const
{
	if (Sveglio()) return 0.f;
	static const FVector2f P[] = { { 0.f, 0.f }, { 0.45f, 0.55f }, { 0.8f, 0.3f }, { Buio0, 1.f }, { Apre, 1.f }, { Apre + 0.45f, 0.55f }, { Apre + 0.75f, 0.85f }, { Fine, 0.f } };
	return Curva(P, Svenuto);
}

/** 1 = a terra */
float ADetenuto::Caduta() const
{
	if (Sveglio()) return 0.f;
	return Svenuto < Sposta ? FMath::Square(FMath::Clamp((Svenuto - 0.25f) / (Buio0 - 0.25f), 0.f, 1.f)) : 1.f - FMath::SmoothStep(Apre + 0.5f, Fine, Svenuto);
}

float ADetenuto::RestaDaSveglio() const
{
	return AcquaMeta > 0.f ? 1.f : FMath::Clamp(1.f - TempoSecco / FMath::Max(1.f, GetDefault<UParametriSpina>()->TempoSvenire), 0.f, 1.f);
}

/** L'acqua che scende, l'affanno che sale, e il momento in cui si sviene */
void ADetenuto::MuoviSete(float Dt)
{
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	const bool bBeve = Paglia == EPaglia::Beve || Paglia == EPaglia::Sfila;
	// senza macchinetta (vetrina, prove degli animali) non c'e' dove risvegliarsi: niente sete
	if (Sveglio() && MacchinaPiuVicina())
	{
		const float Era = AcquaPrima;	// anche una puntura puo' far passare la soglia
		AcquaMeta = AcquaPrima = FMath::Max(0.f, AcquaMeta - (bSeteFerma ? 0.f : Dt / FMath::Max(10.f, P->DurataSete)));
		if (Era > Assetato && AcquaMeta <= Assetato && Paglia == EPaglia::Tasca) Dice(TEXT("Hai sete: pulisci un rametto e bevi"));
		if (AcquaMeta > 0.f) TempoSecco = 0.f;
		else
		{
			if (Era > 0.f) Dice(TEXT("Gola secca: la mano trema. Bevi, o svieni"));
			// mentre si beve, si compra o si regolano i numeri il tempo sta fermo
			const float Prima = TempoSecco, Quasi = P->TempoSvenire * 0.67f;
			if (!bBeve && !bMenu && !bBottega && !bInventario && !bPannello && !bTrucchi && !bSeteFerma) TempoSecco += Dt;
			if (Prima < Quasi && TempoSecco >= Quasi) Dice(TEXT("Ti gira la testa: bevi subito!"));
			// mai a meta' di un gesto, ne' davanti alla vetrina
			if (TempoSecco >= P->TempoSvenire && !bPreme && !bBeve && !bMenu && !bBottega && !bInventario && !bPannello && !bTrucchi && !bSeteFerma && VistaMenu <= 0.f) Sviene();
		}
	}
	Acqua = FMath::FInterpTo(Acqua, AcquaMeta, Dt, 7.f);

	const bool bSecco = AcquaMeta <= 0.f;
	const float Tardi = bSecco ? 1.f - RestaDaSveglio() : 0.f;
	Affanno = FMath::FInterpTo(Affanno, bSecco ? 0.45f + 0.55f * Tardi : 0.35f * FMath::Clamp(1.f - AcquaMeta / Assetato, 0.f, 1.f), Dt, 1.6f);
	Tremore = FMath::FInterpTo(Tremore, bSecco && Sveglio() ? 0.6f + 0.4f * Tardi : 0.f, Dt, 2.5f);
	// un respiro per giro, sempre piu' corto: la vista si chiude e si riapre con lui
	Fiato += Dt / FMath::Lerp(4.4f, 2.4f, Affanno);
	if (Fiato >= 1.f)
	{
		Fiato -= 1.f;
		if (Affanno > 0.06f && Sveglio() && !bBeve) Suona(TEXT("respiro"), 0.35f + 0.65f * Affanno, FMath::Lerp(0.94f, 1.12f, Affanno));
	}
	Annebbia = FMath::FInterpTo(Annebbia, bSecco && Sveglio() ? FMath::Pow(0.5f - 0.5f * FMath::Cos(2.f * PI * Fiato), 1.5f) * FMath::Lerp(0.45f, 1.f, Tardi) : 0.f, Dt, 9.f);
	if (bSecco && Sveglio() && !bBeve && (Battito += Dt / FMath::Lerp(1.05f, 0.55f, Tardi)) >= 1.f) { Battito = 0.f; Suona(TEXT("cuore"), 0.4f + 0.6f * Tardi); }

	// colori spenti e bordi scuri: solo l'immagine, la camera non si muove (mal di mare)
	FPostProcessSettings& I = Camera->PostProcessSettings;
	I.bOverride_ColorSaturation = I.bOverride_VignetteIntensity = I.bOverride_SceneFringeIntensity = true;
	I.ColorSaturation = FVector4(0.15, 0.15, 0.15, 1.0);
	I.VignetteIntensity = 1.4f;
	I.SceneFringeIntensity = 3.5f;
	Camera->PostProcessBlendWeight = FMath::Clamp(0.65f * Affanno + 0.35f * Annebbia, 0.f, 1.f);
}

void ADetenuto::Imbroglia(float Dura)
{
	GiroTempo = 0.f;
	GiroOnda1 = FMath::FRand() * 2.f * PI; GiroOnda2 = FMath::FRand() * 2.f * PI;
	// il singhiozzo c'e' solo se dopo resta un terzo di secondo per riprendere il passo: sulle spine corte non ci sta
	GiroMezzo = FMath::Min(0.1f, 0.1f * Dura);
	const float Spazio = 0.62f * Dura - 0.33f - 2.f * GiroMezzo - 0.06f;
	GiroSinghiozzo = Spazio > 0.f ? 0.06f + FMath::FRand() * Spazio : 99.f;
}

/** A gola secca il cerchio rallenta e accelera; sulle spine lunghe, all'inizio, ha un singhiozzo: si pianta un attimo e poi recupera.
	Il singhiozzo finisce ben prima della zona buona: fa paura, ma a far sbagliare e' l'onda. Sulla propria mano mai: se ne deve poter uscire */
float ADetenuto::Inceppo(float Dt)
{
	GiroTempo += Dt;
	const float Quanto = GetDefault<UParametriSpina>()->CerchioIrregolare * (Paglia == EPaglia::Tasca ? 1.f : 0.5f);	// bere e' cio' che salva: meta'
	if (AcquaMeta > 0.f || bMano || Quanto <= 0.f) return 1.f;
	const float Onda = FMath::Lerp(0.2f, 0.28f, 1.f - RestaDaSveglio()) * Quanto;
	float V = 1.f + Onda * (0.6f * FMath::Sin(2.f * PI * 2.3f * GiroTempo + GiroOnda1) + 0.4f * FMath::Sin(2.f * PI * 4.1f * GiroTempo + GiroOnda2));
	const float Qui = GiroTempo - GiroSinghiozzo;
	if (Qui >= 0.f && Qui < 2.f * GiroMezzo) V += (Qui < GiroMezzo ? -0.85f : 0.85f) * FMath::Min(1.f, Quanto);
	return FMath::Max(0.05f, V);
}

/** Cade: cio' che si stava facendo si interrompe e le spine non versate restano nella sabbia */
void ADetenuto::Sviene()
{
	if (Gesti()) Esci();
	FineRaccolta();
	Svenuto = 0.f;
	PersoSvenendo = Tasca;
	Tasca = TascaPena = 0;
	Perfetti = 0;
	Vicino = nullptr;
	Mercante = nullptr;
	Macchina = nullptr;
	AvvisoEta = 99.f;
	Scritte.Reset();
	GetCharacterMovement()->StopMovementImmediately();
	Suona(TEXT("svieni"), 1.f);
	++Svenimenti;
}

/** Finche' e' a terra i comandi non rispondono: qui passa solo il tempo */
void ADetenuto::Rinviene(float Dt)
{
	const float Era = Svenuto;
	Svenuto += Dt;
	if (Era < Sposta && Svenuto >= Sposta)
	{
		if (const AMacchinetta* M = MacchinaPiuVicina())
		{
			const FVector P = M->Davanti(150.f);
			SetActorLocation(FVector(P.X, P.Y, GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
			if (AController* C = GetController()) C->SetControlRotation(FRotator(-8.f, (M->GetActorLocation() - P).Rotation().Yaw, 0.f));
		}
		AcquaMeta = Acqua = FMath::Clamp(GetDefault<UParametriSpina>()->AcquaRisveglio, 0.1f, 1.f);
		TempoSecco = Affanno = Tremore = Annebbia = 0.f;
	}
	if (Era < Apre && Svenuto >= Apre) Suona(TEXT("risveglio"), 0.9f);
	if (Svenuto < Fine) return;
	Svenuto = -1.f;
	Dice(TEXT("Un po' d'acqua ti è rimasta: pulisci un rametto e bevi"));
}

// ---------------------------------------------------------------- prova automatica

void ADetenuto::AutoSete(float Dt)
{
	bAutoE = bAutoFuori = false;
	auto Avanti = [this]() { ++AutoPasso; AutoTempo = 0.f; bAutoFoto = bAutoVisto = bAutoGiu = false; AutoFila = 0; AutoFilaTempo = 0.f; };
	auto Serie = [this, Dt](const TCHAR* Nome, float Ogni, int32 Quante) { if ((AutoFilaTempo += Dt) > Ogni && AutoFila < Quante) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("%s_%02d"), Nome, AutoFila++)); } };
	UParametriSpina* P = GetMutableDefault<UParametriSpina>();
	AMacchinetta* M = MacchinaPiuVicina();
	ACactusProva* C = Cactus.Get();
	if (!C) for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It) if (!C || It->GetDistanceTo(this) < C->GetDistanceTo(this)) C = *It;
	if (AutoPasso < 90 && (!M || !C)) { if (AutoTempo > 5.f) { Verifica(false, TEXT("mancano la macchinetta o i cactus")); AutoPasso = 90; } return; }
	auto Larga = [&]() { return ZonaOra(C->Spine[0]) / P->Zona(C->Spine[0].Taglia); };

	switch (AutoPasso)
	{
	case 0:
		if (AutoTempo < 6.f) break;
		AutoAcqua = P->TempoSvenire;	// si accorcia solo per la prova, e alla fine si rimette
		P->TempoSvenire = 16.f;
		AcquaMeta = 0.5f;
		Avanti();
		break;
	case 1:	// mezza piena: niente
		if (AutoTempo < 1.5f) break;
		if (!bAutoFoto)
		{
			bAutoFoto = true;
			Verifica(Affanno < 0.01f && Tremore < 0.01f && Camera->PostProcessBlendWeight < 0.01f && FMath::IsNearlyEqual(Larga(), 1.f, 0.01f), TEXT("con l'acqua a meta' nessun malus"));
			Foto(TEXT("01_acqua_a_meta"));
			break;
		}
		if (AutoTempo > 1.8f) bPannello = true;
		if (AutoTempo > 2.4f && AutoFila == 0) { AutoFila = 1; Foto(TEXT("08_pannello")); }
		if (AutoTempo < 2.8f) break;
		bPannello = false;	// senza passare da Tab: non si salva niente
		AcquaMeta = 0.08f;
		Avanti();
		break;
	case 2:	// sotto un quarto: solo l'avviso
		if (AutoTempo < 4.f) break;
		if (bAutoFoto) { if (AutoTempo < 4.3f) break; }
		else { bAutoFoto = true; Foto(TEXT("02_hai_sete"));
		Verifica(Affanno > 0.1f && Affanno < 0.36f && Tremore < 0.01f && TempoSecco <= 0.f && FMath::IsNearlyEqual(Larga(), 1.f, 0.01f), FString::Printf(TEXT("sotto un quarto solo affanno (%.2f): la mano e' ferma e la zona intera"), Affanno));
		Imbroglia(1.f);
		bool bUguale = true;
		for (int32 I = 0; I < 60; ++I) bUguale &= Inceppo(1.f / 60.f) == 1.f;
		Verifica(bUguale, TEXT("finche' c'e' acqua il cerchio corre regolare")); break; }
		AcquaMeta = 0.f;
		Tasca = 37; TascaPena = 30; Monete = 12; Contate = 100;
		Entra(C);
		AutoAlzata = -999.f; AutoBasso = 999.f;
		Avanti();
		break;
	case 3:	// a secco: trema, si stringe, ma il clic risponde
		Serie(TEXT("secco"), 0.35f, 14);
		if (AutoTempo > 2.f && AutoTempo < 3.4f) { const float Z = Mano->GetRelativeLocation().Z; AutoAlzata = FMath::Max(AutoAlzata, Z); AutoBasso = FMath::Min(AutoBasso, Z); }
		if (AutoTempo > 3.5f && !bAutoVisto)
		{
			if (!bAutoGiu) { bAutoGiu = true; break; }
			if (AutoTempo < 3.75f) break;
			bAutoVisto = true;
			Verifica(bPreme, TEXT("a gola secca il clic risponde subito"));
			Verifica(FMath::IsNearlyEqual(Larga(), 0.7f, 0.01f), FString::Printf(TEXT("la zona buona si stringe a %.0f%%"), 100.f * Larga()));
			Verifica(AutoAlzata - AutoBasso > 0.05f && AutoAlzata - AutoBasso < 1.5f, FString::Printf(TEXT("la mano trema di %.2f cm"), AutoAlzata - AutoBasso));
			bAutoGiu = false;
		}
		if (AutoTempo < 5.4f) break;
		{
			// mille giri finti della spina media: quanto dura e quanto cambia passo. Il ritmo medio deve restare quello di sempre
			const float Dura = P->Tempo(1), H = 1.f / 120.f;
			float Somma = 0.f, Corto = 99.f, Lungo = 0.f, Piano = 99.f, Forte = 0.f;
			for (int32 I = 0; I < 1000; ++I)
			{
				Imbroglia(Dura);
				float R = 0.f, T = 0.f;
				while (R < 0.75f && T < 5.f) { const float V = Inceppo(H); R += H * V / Dura; T += H; Piano = FMath::Min(Piano, V); Forte = FMath::Max(Forte, V); }
				T /= 0.75f * Dura;
				Somma += T; Corto = FMath::Min(Corto, T); Lungo = FMath::Max(Lungo, T);
			}
			Verifica(FMath::Abs(Somma / 1000.f - 1.f) < 0.04f && Corto > 0.75f && Lungo < 1.3f && Piano < 0.4f && Forte > 1.5f, FString::Printf(TEXT("a secco il cerchio va a strappi (da %.2f a %.2f volte), ma arriva alla zona in un tempo fra %.2f e %.2f del solito, in media %.2f"), Piano, Forte, Corto, Lungo, Somma / 1000.f));
		}
		Verifica(Sveglio() && TempoSecco > 4.f, FString::Printf(TEXT("a secco da %.1f secondi, ancora in piedi"), TempoSecco));
		Cannucce = 1; UsiRimasti = 1;
		PulisciPerProva();
		Avanti();
		break;
	case 4:	// si beve in tempo e passa tutto
	{
		const FSpina* S = Scelta();
		if (AutoFila == 0)
		{
			if (Paglia == EPaglia::Beve) { bAutoGiu = false; AutoFila = 1; }
			else if (!bPreme) bAutoGiu = PagliaPronta() && Attesa <= 0.f && AutoTempo > 1.2f;
			else if (S && Riempito + Dt >= S->Centro) { Riempito = S->Centro; bAutoGiu = false; LasciaPaglia(); }
		}
		if (AutoFila == 1 && Bevute == 1 && Paglia == EPaglia::Tasca) { AutoFila = 2; AutoTempo = 0.f; }
		if (AutoFila == 2 && AutoTempo > 2.5f)
		{
			Verifica(AcquaMeta > 0.25f && TempoSecco <= 0.f && Affanno < 0.12f && Tremore < 0.02f, FString::Printf(TEXT("un sorso e passa tutto: acqua %.2f, affanno %.2f"), AcquaMeta, Affanno));
			Foto(TEXT("04_dopo_il_sorso"));
			Avanti();
		}
		if (AutoTempo > 14.f) { Verifica(false, TEXT("il sorso non arriva")); AutoPasso = 90; }
		break;
	}
	case 5:	// il tempo scade a meta' di un gesto: prima si finisce la spina
	{
		const FSpina* S = Scelta();
		if (!bPreme) { bAutoGiu = S && !S->bTolta && Attesa <= 0.f && AutoTempo > 0.8f; if (AutoTempo > 8.f) { Verifica(false, TEXT("la spina non parte")); AutoPasso = 90; } break; }
		if (AutoFila == 0)
		{
			// prima una puntura: scende anche l'acqua
			const float Voluto = S ? FMath::Min(0.985f, S->Centro + 0.75f * ZonaOra(*S)) : 0.f;
			if (!S || Riempito + Dt < Voluto) break;
			const float Era = AcquaMeta;
			Riempito = Voluto;
			bAutoGiu = false;
			Rilascia();
			Verifica(UltimoEsito == EEsito::Tardi && FMath::IsNearlyEqual(Era - AcquaMeta, P->AcquaPerPuntura, 0.001f), FString::Printf(TEXT("una puntura toglie acqua: da %.2f a %.2f"), Era, AcquaMeta));
			AutoFila = 1; AutoTempo = 0.f; AutoFilaTempo = 0.f;
			break;
		}
		if (!bAutoVisto) { bAutoVisto = true; Foto(TEXT("05_dopo_la_puntura")); AcquaMeta = 0.f; TempoSecco = P->TempoSvenire - 0.05f; }
		if (!S || Riempito + Dt < S->Centro) break;
		Verifica(Sveglio() && TempoSecco >= P->TempoSvenire, TEXT("tempo scaduto a meta' di una spina: non si sviene finche' non la lasci"));
		Riempito = S->Centro;
		bAutoGiu = false;
		Rilascia();
		AutoMonete = Tasca;
		Avanti();
		break;
	}
	case 6:	// sviene al cactus con le tasche piene, e intanto si preme tutto
		Serie(TEXT("sviene"), 0.25f, 28);
		if (AutoTempo < 0.3f) break;
		if (!bAutoVisto) { bAutoVisto = true; Verifica(!Sveglio() && !Gesti() && PersoSvenendo == (int64)AutoMonete && PersoSvenendo > 20, FString::Printf(TEXT("sviene e perde le %lld spine in tasca"), PersoSvenendo)); }
		if (!Sveglio()) { bAutoE = AutoTempo > 1.f; bAutoGiu = FMath::Fmod(AutoTempo, 0.4f) > 0.2f; AutoAvanti = 1; if (AutoTempo > 10.f) { Verifica(false, TEXT("non rinviene")); AutoPasso = 90; } break; }
		AutoAvanti = 0;
		Verifica(Tasca == 0 && TascaPena == 0 && Monete == 12 && Contate == 100, FString::Printf(TEXT("quelle versate restano: %lld da spendere, %lld tolte alla pena"), Monete, Contate));
		Verifica(M->PuoUsare(GetActorLocation(), GetControlRotation().Vector()) && !bMenu && !Gesti(), FString::Printf(TEXT("si risveglia davanti alla macchinetta, a %.0f cm; premendo mentre e' a terra non succede niente"), FVector::Dist2D(GetActorLocation(), M->GetActorLocation())));
		Verifica(AcquaMeta > P->AcquaRisveglio - 0.03f && AcquaMeta <= P->AcquaRisveglio && Palpebre() <= 0.f && Caduta() <= 0.f, FString::Printf(TEXT("con un po' d'acqua: %.2f"), AcquaMeta));
		Avanti();
		break;
	case 7:	// davanti alla vetrina non si sviene; appena si esce si'. E con le tasche vuote
		if (AutoTempo > 0.8f && AutoFila == 0) { AutoFila = 1; bAutoE = true; break; }
		if (AutoTempo > 2.f && AutoFila == 1) { AutoFila = 2; Verifica(bMenu, TEXT("la macchinetta funziona subito")); AcquaMeta = 0.f; TempoSecco = P->TempoSvenire + 1.f; }
		if (AutoTempo > 4.f && AutoFila == 2) { AutoFila = 3; Verifica(bMenu && Sveglio(), TEXT("mentre si compra non si sviene")); bAutoFuori = true; }
		if (AutoTempo > 6.f && AutoFila == 3) { AutoFila = 4; Verifica(!Sveglio() && Svenimenti == 2 && PersoSvenendo == 0, TEXT("fuori dalla vetrina sviene, e senza spine non perde niente")); }
		if (AutoTempo > 7.f && AutoFila == 4) { AutoFila = 5; Foto(TEXT("07_tasche_vuote")); }
		if (AutoFila == 5 && Sveglio()) { AutoLato = 0.f; Mira = GetActorLocation(); Avanti(); }
		if (AutoTempo > 16.f) { Verifica(false, TEXT("la seconda volta non rinviene")); AutoPasso = 90; }
		break;
	case 8:	// e si cammina
		AutoAvanti = AutoTempo < 1.f ? -1 : 0;
		if (AutoTempo < 1.4f) break;
		Verifica(FVector::Dist2D(Mira, GetActorLocation()) > 100.f, FString::Printf(TEXT("dopo ci si muove: %.0f cm in un secondo"), FVector::Dist2D(Mira, GetActorLocation())));
		AutoPasso = 90;
		break;
	case 90:
		P->TempoSvenire = AutoAcqua > 0.f ? AutoAcqua : P->TempoSvenire;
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
