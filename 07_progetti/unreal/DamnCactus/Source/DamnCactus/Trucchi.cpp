// Il menu dei trucchi (F6): serve solo a provare il gioco in fretta. Nella versione da distribuire (Shipping) non c'e'.
// Cambia solo cio' che si ha in questo momento: mai i numeri di Tab, mai un file. F1-F5 e F9 sono gia' presi da Unreal (viste di controllo e foto).
// In fondo la prova automatica (-ProvaTrucchi): apre il menu, usa tutte le voci coi tasti veri e compra davvero.
#include "Detenuto.h"

#if !UE_BUILD_SHIPPING

#include "Animale.h"
#include "CactusProva.h"
#include "Macchinetta.h"
#include "ParametriSpina.h"
#include "Raccolta.h"
#include "Scaffale.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/SecureHash.h"

namespace
{
	enum ETrucco { AcquaPiena, AcquaQuasi, AcquaZero, SeteFerma, Cento, Mille, RiempiTasche, RiempiRiserva, UnPaio, UltimoGesto, Tutto, DaCapo, Ultimo };
	const TCHAR* const NomiTrucchi[] = { TEXT("Acqua piena"), TEXT("Acqua quasi a zero"), TEXT("Acqua a zero"), TEXT("Sete ferma (non scende col tempo)"), TEXT("+100 spine da spendere"), TEXT("+1.000 spine da spendere"),
		TEXT("Riempi le tasche"), TEXT("Riempi la riserva (per il venditore)"), TEXT("Un paio di pinzette"), TEXT("Pinzette all'ultimo gesto"), TEXT("Tutti gli oggetti"), TEXT("Ricomincia da capo") };
	static_assert(UE_ARRAY_COUNT(NomiTrucchi) == Ultimo && Ultimo == ADetenuto::QuantiTrucchi);
	const FString LePinze = TEXT("pinzette"), LaPaglia = TEXT("cannuccia");
	const float QuasiZero = 0.05f;	// venti secondi, poi si e' a secco
	TWeakObjectPtr<UGameInstance> HaBarato;	// la partita aperta in cui si e' usato un trucco: resta anche ricominciando
}

FString ADetenuto::NomeTrucco(int32 I) const { return NomiTrucchi[I]; }
bool ADetenuto::TrucchiUsati() const { return HaBarato.IsValid() && HaBarato.Get() == GetGameInstance(); }

/** Com'e' adesso la cosa che la voce cambia */
FString ADetenuto::ValeTrucco(int32 I) const
{
	switch (I)
	{
	case AcquaPiena: return FString::Printf(TEXT("%d%%"), FMath::RoundToInt(100.f * AcquaMeta));
	case SeteFerma: return bSeteFerma ? TEXT("SÌ") : TEXT("NO");
	case Cento: return Scaffale::Migliaia(Monete);
	case RiempiTasche: return Scaffale::Migliaia(TascaPena) + TEXT(" / ") + Scaffale::Migliaia(Capienza());
	case RiempiRiserva: return Recipiente ? Litri(Riserva) + TEXT(" / ") + Litri(RiservaMassima()) + TEXT(" l") : FString(TEXT("niente"));
	case UnPaio: return FString::Printf(TEXT("%d / %d"), Pinzette, MaxPinzette);
	case UltimoGesto: return !Pinzette ? FString(TEXT("niente")) : UsiPinz <= 1.f ? FString(TEXT("1 gesto")) : FString::Printf(TEXT("%d gesti"), FMath::CeilToInt(UsiPinz));
	default: return FString();
	}
}

/** Dopo i comandi del fotogramma: se si e' aperta un'altra schermata questo si chiude, cosi' non stanno mai insieme */
void ADetenuto::Trucchi()
{
	const bool bTasto = AppenaPremuto(EKeys::F6);
	if (!Sveglio() || bPannello || bMenu || bBottega || bInventario || VistaMenu > 0.f)
	{
		bTrucchi = false;
		if (bTasto && Sveglio()) Dice(TEXT("Prima chiudi questa schermata, poi F6"));
		return;
	}
	if (bTasto) { bTrucchi = !bTrucchi; Suona(TEXT("scegli"), 0.5f); }
	if (!bTrucchi) return;
	if (AppenaPremuto(EKeys::Down)) VoceTrucchi = (VoceTrucchi + 1) % QuantiTrucchi;
	if (AppenaPremuto(EKeys::Up)) VoceTrucchi = (VoceTrucchi + QuantiTrucchi - 1) % QuantiTrucchi;
	// mai a meta' di un gesto
	if ((AppenaPremuto(EKeys::Enter) || AppenaPremuto(EKeys::Right)) && !bPreme) Bara(VoceTrucchi);
}

void ADetenuto::Bara(int32 I)
{
	HaBarato = GetGameInstance();
	Suona(TEXT("scegli"), 0.8f, 1.1f);
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	switch (I)
	{
	case AcquaPiena: AcquaMeta = 1.f; Dice(TEXT("Acqua piena")); break;
	case AcquaQuasi: AcquaMeta = QuasiZero; Dice(TEXT("Acqua quasi a zero")); break;
	case AcquaZero: AcquaMeta = TempoSecco = 0.f; Dice(TEXT("Acqua a zero")); break;	// il minuto prima di svenire riparte
	case SeteFerma: bSeteFerma = !bSeteFerma; Dice(bSeteFerma ? TEXT("La sete è ferma") : TEXT("La sete riparte")); break;
	// gia' versate: non contano per la pena e non devono stare nelle tasche
	case Cento: Monete += 100; Dice(TEXT("+100 spine da spendere")); break;
	case Mille: Monete += 1000; Dice(TEXT("+1.000 spine da spendere")); break;
	case RiempiTasche:
	{
		const int32 N = Spazio();
		Tasca += N; TascaPena += N;
		Dice(N ? FString::Printf(TEXT("+%s spine addosso"), *Scaffale::Migliaia(N)) : FString(TEXT("Non ci sta altro")));
		break;
	}
	case RiempiRiserva:
		if (Recipiente == 0) Recipiente = 1;	// senza niente in cui tenerla non si compra: prima la borraccia
		Riserva = RiservaMassima();
		Dice(FString::Printf(TEXT("Riserva piena: %s litri"), *Litri(Riserva)));
		break;
	case UnPaio:	// come comprandole
		if (Pinzette >= MaxPinzette) { Dice(TEXT("Ne hai già il massimo")); break; }
		if (Pinzette++ == 0) UsiPinz = P->UsiPinzette;
		bPinzComprate = true;
		NellaBarra(LePinze);
		Dice(FString::Printf(TEXT("Pinzette: %d"), Pinzette));
		break;
	case UltimoGesto:
		if (Pinzette == 0) { Dice(TEXT("Non hai pinzette")); break; }
		UsiPinz = 0.5f;	// una perfetta ne consuma mezzo: si rompono comunque
		Dice(TEXT("Al prossimo gesto si rompono"));
		break;
	case Tutto:
		if (Cannucce == 0) UsiRimasti = P->Usi();
		Cannucce = MaxCannucce;
		if (Pinzette == 0) UsiPinz = P->UsiPinzette;
		Pinzette = MaxPinzette;
		bComprato = bPinzComprate = true;
		for (int32 L = 1; L < Raccolta::Arnesi; ++L)
		{
			if (Scorta[L] == 0) UsiArnese[L] = Raccolta::Arnese(L).Usi;
			Scorta[L] = MaxArnesi;
			bArneseComprato[L] = true;
		}
		Contenitore = Raccolta::Contenitori - 1;
		Recipiente = Raccolta::Recipienti - 1;
		NellaBarra(LaPaglia);
		NellaBarra(LePinze);
		PostoRaccolta();
		Dice(TEXT("Hai tutto quello che si compra"));
		break;
	case DaCapo:	// si riapre il livello: torna com'era anche cio' che si aggiungera' al gioco piu' avanti
		if (UGameViewportClient* V = GetWorld()->GetGameViewport(); V && Interfaccia.IsValid()) V->RemoveViewportWidgetContent(Interfaccia.ToSharedRef());
		UGameplayStatics::OpenLevel(this, FName(*UWorld::RemovePIEPrefix(GetWorld()->GetOutermost()->GetName())));
		break;
	default: break;
	}
}

// ---------------------------------------------------------------- prova automatica

namespace
{
	// ricominciando da capo il personaggio e' un altro: cio' che la prova sa resta qui
	TArray<FKey> Coda;
	float Pausa = 0.f;
	bool bRipresa = false;
	TArray<FString> RigheFinora;
	int32 ErroriFinora = 0;
	FMD5Hash Numeri;
	FMD5Hash FileNumeri() { return FMD5Hash::HashFile(*(FPaths::ProjectConfigDir() / TEXT("DefaultGame.ini"))); }
}

void ADetenuto::AutoTrucchi(float Dt)
{
	bAutoE = bAutoFuori = false;
	AutoTasto = EKeys::Invalid;
	// i tasti in coda si premono uno alla volta; il tempo del passo conta da quando sono finiti
	if (Coda.Num())
	{
		AutoTempo = 0.f;
		if ((Pausa += Dt) < 0.09f) return;
		Pausa = 0.f;
		AutoTasto = Coda[0];
		Coda.RemoveAt(0);
		return;
	}
	auto Avanti = [this]() { ++AutoPasso; AutoTempo = 0.f; };
	auto Premi = [](const FKey& K) { Coda.Add(K); };
	// ci si arriva con le frecce, come chi gioca. Una sola voce per passo
	auto Voce = [this](int32 I) { for (int32 N = (I - VoceTrucchi + QuantiTrucchi) % QuantiTrucchi; N > 0; --N) Coda.Add(EKeys::Down); Coda.Add(EKeys::Enter); };
	auto Davanti = [this](const FVector& P, const FVector& Guarda)
	{
		SetActorLocation(FVector(P.X, P.Y, GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
		GetController()->SetControlRotation((Guarda - GetActorLocation() - FVector(0, 0, 60)).Rotation());
	};
	AMacchinetta* M = MacchinaPiuVicina();
	AAnimale* A = nullptr;
	for (TActorIterator<AAnimale> It(GetWorld()); It; ++It) if (It->bVende) A = *It;
	ACactusProva* C = nullptr;
	for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It) if (!C || It->GetDistanceTo(this) < C->GetDistanceTo(this)) C = *It;
	const UParametriSpina* P = GetDefault<UParametriSpina>();

	switch (AutoPasso)
	{
	case 0:
		if (bRipresa) { AutoRighe = RigheFinora; AutoErrori = ErroriFinora; AutoPasso = 50; AutoTempo = 0.f; break; }
		if (AutoTempo < 6.f) break;
		if (!M || !A || !C) { Verifica(false, TEXT("mancano macchinetta, venditore o cactus")); AutoPasso = 90; break; }
		Numeri = FileNumeri();
		Verifica(!bTrucchi && !TrucchiUsati() && Monete == 0 && Tasca == 0 && Pinzette == 0, TEXT("all'inizio niente trucchi e niente in tasca"));
		Foto(TEXT("01_senza_trucchi"));
		Premi(EKeys::F6);
		Avanti();
		break;
	case 1:
		if (AutoTempo < 0.5f) break;
		Verifica(bTrucchi && !TrucchiUsati(), TEXT("F6 apre il menu; finche' non si sceglie niente non conta"));
		Foto(TEXT("02_menu"));
		Avanti();
		break;
	case 2:
		if (AutoTempo < 0.4f) break;
		AcquaMeta = 0.4f;
		Voce(AcquaPiena);
		Avanti();
		break;
	case 3:
		if (AutoTempo < 0.5f) break;
		Verifica(AcquaMeta > 0.99f && TrucchiUsati(), FString::Printf(TEXT("acqua piena: da 0.40 a %.2f"), AcquaMeta));
		Voce(AcquaQuasi);
		Avanti();
		break;
	case 4:
		if (AutoTempo < 2.f) break;
		Verifica(AcquaMeta > 0.f && AcquaMeta <= QuasiZero && Affanno > 0.15f && Tremore < 0.01f, FString::Printf(TEXT("acqua quasi a zero: %.3f, affanno %.2f, la mano non trema"), AcquaMeta, Affanno));
		Foto(TEXT("03_acqua_quasi_a_zero"));
		Avanti();
		break;
	case 5:
		if (AutoTempo < 0.4f) break;
		Voce(AcquaZero);
		Avanti();
		break;
	case 6:
		if (AutoTempo < 2.5f) break;
		Verifica(AcquaMeta == 0.f && Tremore > 0.4f && Sveglio() && TempoSecco == 0.f, FString::Printf(TEXT("acqua a zero: la mano trema (%.2f); col menu aperto il minuto prima di svenire sta fermo"), Tremore));
		Foto(TEXT("04_acqua_a_zero"));
		Avanti();
		break;
	case 7:
		if (AutoTempo < 0.4f) break;
		Voce(SeteFerma);
		Avanti();
		break;
	case 8:
		if (AutoTempo < 0.4f) break;
		Verifica(bSeteFerma && bTrucchi, TEXT("sete ferma: si'"));
		Premi(EKeys::F6);
		Avanti();
		break;
	case 9:
		if (AutoTempo < 3.f) break;
		Verifica(!bTrucchi && AcquaMeta == 0.f && TempoSecco == 0.f, FString::Printf(TEXT("F6 chiude il menu; a secco con la sete ferma, dopo 3 secondi il conto e' a %.2f"), TempoSecco));
		AcquaMeta = 0.5f;
		Avanti();
		break;
	case 10:
		if (AutoTempo < 3.f) break;
		Verifica(AcquaMeta == 0.5f, FString::Printf(TEXT("sete ferma: dopo 3 secondi l'acqua e' ancora %.4f"), AcquaMeta));
		Premi(EKeys::F6);
		Voce(SeteFerma);
		Avanti();
		break;
	case 11:
		if (AutoTempo < 3.f) break;
		Verifica(!bSeteFerma && AcquaMeta < 0.5f && AcquaMeta > 0.48f, FString::Printf(TEXT("sete ferma: no, e l'acqua riprende a scendere: %.4f"), AcquaMeta));
		Voce(Cento);
		Avanti();
		break;
	case 12:
		if (AutoTempo < 0.4f) break;
		Verifica(Monete == 100, FString::Printf(TEXT("+100: da 0 a %lld da spendere"), Monete));
		Voce(Mille);
		Avanti();
		break;
	case 13:
		if (AutoTempo < 0.4f) break;
		Verifica(Monete == 1100 && Tasca == 0 && Contate == 0, FString::Printf(TEXT("+1.000: %lld da spendere; tasche vuote e pena intera"), Monete));
		Voce(RiempiTasche);
		Avanti();
		break;
	case 14:
		if (AutoTempo < 0.4f) break;
		Verifica(Tasca == Capienza() && TascaPena == Capienza() && Spazio() == 0, FString::Printf(TEXT("tasche piene: %lld su %d"), TascaPena, Capienza()));
		Foto(TEXT("05_spine"));
		Avanti();
		break;
	case 15:
		if (AutoTempo < 0.4f) break;
		Premi(EKeys::F6);
		Davanti(M->Davanti(135.f), M->GetActorLocation() + FVector(0, 0, 90));
		Avanti();
		break;
	case 16:	// un acquisto vero, con le spine ricevute
		if (AutoTempo < 1.2f) break;
		Verifica(!bTrucchi && Macchina.IsValid(), TEXT("davanti alla macchinetta"));
		bAutoE = true;
		Avanti();
		break;
	case 17:
		if (AutoTempo < 2.4f) break;
		Verifica(bMenu && Monete == 1100 + Capienza() && Contate == Capienza() && Tasca == 0, FString::Printf(TEXT("E versa le tasche: %lld da spendere, %lld tolte alla pena"), Monete, Contate));
		ScegliMerce(M->Merci.IndexOfByPredicate([](const FMerce& X) { return X.Oggetto == LePinze; }));
		Premi(EKeys::F6);
		Avanti();
		break;
	case 18:
		if (AutoTempo < 0.6f) break;
		{ FString T; const bool bOk = StatoVetrina(T) == EStatoMerce::Compra; Verifica(bOk && !bTrucchi && bMenu, TEXT("in vetrina F6 non apre il menu; pinzette: ") + T); }
		Foto(TEXT("06_in_vetrina"));
		AutoMonete = Monete - PrezzoDi(LePinze);
		bAutoE = true;
		Avanti();
		break;
	case 19:
		if (AutoTempo < 3.5f) break;
		Verifica(Pinzette == 1 && Monete == (int64)AutoMonete && PostoDi(LePinze) >= 0, FString::Printf(TEXT("comprate davvero: %d paio, costava %.0f, restano %lld spine"), Pinzette, 1100.f + Capienza() - AutoMonete, Monete));
		Foto(TEXT("07_comprate"));
		bAutoFuori = true;
		Avanti();
		break;
	case 20:
		if (AutoTempo < 1.4f) break;
		Verifica(!bMenu && VistaMenu <= 0.f, TEXT("fuori dalla vetrina"));
		Premi(EKeys::F6);
		Voce(UnPaio);
		Avanti();
		break;
	case 21:
		if (AutoTempo < 0.4f) break;
		Verifica(Pinzette == 2 && UsiPinz == P->UsiPinzette, FString::Printf(TEXT("un paio di pinzette: da 1 a %d, quelle in uso a %.0f gesti"), Pinzette, UsiPinz));
		Voce(UltimoGesto);
		Avanti();
		break;
	case 22:
		if (AutoTempo < 0.4f) break;
		Verifica(Pinzette == 2 && UsiPinz == 0.5f, TEXT("pinzette all'ultimo gesto: ancora due paia"));
		Foto(TEXT("08_ultimo_gesto"));
		Avanti();
		break;
	case 23:
		if (AutoTempo < 0.4f) break;
		Premi(EKeys::F6);
		Entra(C);
		ScegliPosto(PostoDi(LePinze) + 1);
		Avanti();
		break;
	case 24:	// un gesto solo, e si rompono
	{
		const FSpina* S = Scelta();
		if (AutoTempo > 15.f) { Verifica(false, TEXT("il gesto con le pinzette non parte")); AutoPasso = 90; break; }
		if (!bPreme) { bAutoGiu = S && !S->bTolta && PinzPronta() && Attesa <= 0.f && AutoTempo > 1.5f; break; }
		if (!S || Riempito + Dt * Ritmo() / P->Tempo(S->Taglia) * 1.5f < S->Centro) break;
		Riempito = S->Centro;
		bAutoGiu = false;
		Rilascia();
		Avanti();
		break;
	}
	case 25:
		if (AutoTempo < 1.6f) break;
		Verifica(Pinzette == 1 && UsiPinz == P->UsiPinzette, FString::Printf(TEXT("un gesto e si rompono: resta %d paio, nuovo (%.0f gesti)"), Pinzette, UsiPinz));
		Foto(TEXT("09_rotte"));
		Esci();
		Avanti();
		break;
	case 26:
		if (AutoTempo < 1.2f) break;
		Premi(EKeys::F6);
		Voce(RiempiRiserva);
		Avanti();
		break;
	case 27:
		if (AutoTempo < 0.4f) break;
		Verifica(Recipiente == 1 && Riserva == RiservaMassima() && Riserva == 2.f, FString::Printf(TEXT("riserva: da niente alla borraccia piena, %.0f litri"), Riserva));
		Premi(EKeys::F6);
		Davanti(A->GetActorLocation() + A->GetActorForwardVector() * 190.f, A->GetActorLocation() + FVector(0, 0, 130));
		Avanti();
		break;
	case 28:	// e un acquisto vero dal venditore
		if (AutoTempo < 1.f) break;
		bAutoE = true;
		Avanti();
		break;
	case 29:
		if (AutoTempo < 1.f) break;
		Verifica(bBottega, TEXT("E apre il venditore"));
		VoceBottega = 0;
		Premi(EKeys::F6);
		Avanti();
		break;
	case 30:
		if (AutoTempo < 0.4f) break;
		Verifica(!bTrucchi && bBottega, TEXT("dal venditore F6 non apre il menu"));
		bAutoE = true;
		Avanti();
		break;
	case 31:
		if (AutoTempo < 0.6f) break;
		Verifica(Contenitore == 1 && FMath::IsNearlyEqual(Riserva, 1.f, 0.001f), FString::Printf(TEXT("comprato davvero il gilet: %d posti, resta %.0f litro"), Capienza(), Riserva));
		Foto(TEXT("10_dal_venditore"));
		bAutoFuori = true;
		Avanti();
		break;
	case 32:	// mai due schermate insieme
		if (AutoTempo < 0.6f) break;
		Premi(EKeys::F6);
		Premi(EKeys::Tab);
		Avanti();
		break;
	case 33:
		if (AutoTempo < 0.3f) break;
		Verifica(bPannello && !bTrucchi, TEXT("Tab apre i numeri e chiude i trucchi"));
		Premi(EKeys::F6);
		Avanti();
		break;
	case 34:
		if (AutoTempo < 0.3f) break;
		Verifica(bPannello && !bTrucchi, TEXT("coi numeri aperti F6 non apre i trucchi"));
		bPannello = false;	// senza passare da Tab, che salverebbe
		Premi(EKeys::F6);
		Premi(EKeys::I);
		Avanti();
		break;
	case 35:
		if (AutoTempo < 0.3f) break;
		Verifica(bInventario && !bTrucchi, TEXT("I apre l'inventario e chiude i trucchi"));
		Premi(EKeys::I);
		Premi(EKeys::F6);
		Voce(Tutto);
		Avanti();
		break;
	case 36:
		if (AutoTempo < 0.5f) break;
		Verifica(!bInventario && Cannucce == MaxCannucce && Pinzette == MaxPinzette && Scorta[1] == MaxArnesi && Scorta[2] == MaxArnesi && Scorta[3] == MaxArnesi && Contenitore == 4 && Recipiente == 4 && LivelloRaccolta() == 3 && Barra.Num() == 3,
			FString::Printf(TEXT("tutti gli oggetti: %d cannucce, %d pinzette, %d+%d+%d per raccogliere, %d posti, %.0f litri"), Cannucce, Pinzette, Scorta[1], Scorta[2], Scorta[3], Capienza(), RiservaMassima()));
		Foto(TEXT("11_tutto"));
		Avanti();
		break;
	case 37:
		if (AutoTempo < 0.4f) break;
		Premi(EKeys::I);
		Avanti();
		break;
	case 38:
		if (AutoTempo < 0.6f) break;
		Foto(TEXT("12_inventario"));
		Avanti();
		break;
	case 39:
		if (AutoTempo < 0.4f) break;
		bSeteFerma = true;
		RigheFinora = AutoRighe;
		ErroriFinora = AutoErrori;
		bRipresa = true;
		Premi(EKeys::I);
		Premi(EKeys::F6);
		Voce(DaCapo);
		Avanti();
		break;
	case 40:
		if (AutoTempo > 20.f) { Verifica(false, TEXT("il livello non riparte")); AutoPasso = 90; }
		break;
	case 50:	// il livello e' ripartito: il personaggio e' nuovo
		if (AutoTempo < 5.f) break;
		{
			int32 Tolte = 0;
			if (C) for (const FSpina& S : C->Spine) Tolte += S.bTolta ? 1 : 0;
			Verifica(M && A && C && Monete == 0 && Contate == 0 && Tasca == 0 && Cannucce == 0 && Pinzette == 0 && !bPinzComprate && !bComprato && LivelloRaccolta() == 0 && Contenitore == 0 && Recipiente == 0 && Riserva == 0.f && Barra.Num() == 0 && !bSeteFerma && AcquaMeta > 0.95f && Tolte == 0 && ATerra(false) == 0,
				TEXT("ricomincia da capo: niente spine, niente oggetti, acqua piena, cactus interi"));
		}
		Verifica(TrucchiUsati() && !bTrucchi, TEXT("la scritta dei trucchi usati resta"));
		Foto(TEXT("13_da_capo"));
		Premi(EKeys::F6);
		Avanti();
		break;
	case 51:
		if (AutoTempo < 0.5f) break;
		Verifica(bTrucchi, TEXT("e il menu si riapre"));
		Verifica(Numeri.IsValid() && Numeri == FileNumeri(), TEXT("il file dei numeri di Tab non e' cambiato"));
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

#endif
