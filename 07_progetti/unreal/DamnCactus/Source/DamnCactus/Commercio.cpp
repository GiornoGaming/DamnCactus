// Le spine come moneta: la tasca, il deposito alla macchinetta, la prima cannuccia. E la prova automatica di tutto il giro (-ProvaMacchinetta).
// Regole in 00_design/GDD.md, "Attrezzi che si consumano": per la pena una spina vale uno, il premio delle perfette vale solo per comprare.
#include "Detenuto.h"
#include "Macchinetta.h"
#include "ParametriSpina.h"
#include "Raccolta.h"
#include "Scaffale.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"

namespace { FString Quante(int32 N, const TCHAR* Una, const TCHAR* Molte) { return FString::Printf(TEXT("%d %s"), N, N == 1 ? Una : Molte); } }

/** In tasca finisce quanto vale; per la pena conta uno */
void ADetenuto::InTascaSpine(int32 Valore)
{
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	const int64 Era = Tasca;
	Tasca += Valore;
	++TascaPena;
	if (!bComprato && Monete + Era < P->Prezzo(false) && Monete + Tasca >= P->Prezzo(false)) Dice(TEXT("Bastano per una cannuccia: portale alla macchinetta"));
}

/** Pungendosi si perdono: prima quelle che si hanno addosso, poi quelle a terra, che spariscono nella sabbia */
int64 ADetenuto::PerdiSpine(int32 Quanto)
{
	const int64 Perse = FMath::Min<int64>(Tasca, Quanto);
	Tasca -= Perse;
	TascaPena = FMath::Min(TascaPena, Tasca);
	int64 Resto = Quanto - Perse;
	for (int32 I = InVolo.Num() - 1; I >= 0 && Resto > 0; --I)
	{
		FSpinaInVolo& V = InVolo[I];
		if (!V.Mesh || V.Conta <= 0 || V.bPresa) continue;
		const int32 Via = FMath::Min<int64>(V.Valore, Resto);
		Resto -= Via;
		if ((V.Valore -= Via) > 0) continue;
		V.Mesh->DestroyComponent();
		InVolo.RemoveAt(I);
	}
	return Quanto - Resto;
}

int32 ADetenuto::Prezzo() const { return GetDefault<UParametriSpina>()->Prezzo(bComprato); }
int32 ADetenuto::Confezione() const { return bComprato ? FMath::Max(1, FMath::RoundToInt(GetDefault<UParametriSpina>()->PerConfezione)) : 1; }
bool ADetenuto::TascaPiena() const { return Cannucce + Confezione() > MaxCannucce; }

/** E davanti alla macchinetta: le spine che hai in tasca finiscono nell'imbuto e la vetrina diventa il menu */
void ADetenuto::ApriMenu()
{
	if (!Macchina.IsValid()) return;
	if (Tasca > 0)
	{
		Contate += TascaPena;
		Monete += Tasca;
		Macchina->Versa(TascaPena, FMath::Max<int64>(0, 1000000 - Contate));
		Suona(TEXT("versa"), 0.9f, FMath::FRandRange(0.95f, 1.05f));
		Dice(FString::Printf(TEXT("%s in meno alla libertà"), *Quante(TascaPena, TEXT("spina"), TEXT("spine"))));
		Tasca = TascaPena = 0;
	}
	bMenu = true;
	Vicino = nullptr;
	Mercante = nullptr;
	GetCharacterMovement()->StopMovementImmediately();
	Macchina->Apri(true);
	ScegliMerce(0);
	Puntatore(true);
}

void ADetenuto::ChiudiMenu()
{
	bMenu = false;
	if (Macchina.IsValid()) Macchina->Apri(false);
	Puntatore(false);
}

void ADetenuto::ScegliMerce(int32 I)
{
	if (!Macchina.IsValid() || !Macchina->Merci.IsValidIndex(I)) return;
	Merce = I;
	Macchina->Scegli(I);
}

/** Per ora nel gioco funzionano cannucce, pinzette, borraccia e gli attrezzi per raccogliere */
bool ADetenuto::InVendita(int32 I) const
{
	if (!Macchina.IsValid() || !Macchina->Merci.IsValidIndex(I)) return false;
	const FString& O = Macchina->Merci[I].Oggetto;
	return O == TEXT("cannuccia") || O == TEXT("pinzette") || O == TEXT("borraccia") || Raccolta::Quale(O) > 0;
}

FString ADetenuto::InVetrina() const { return Macchina.IsValid() && Macchina->Merci.IsValidIndex(Merce) ? Macchina->Merci[Merce].Oggetto : FString(); }

int32 ADetenuto::PrezzoDi(const FString& O) const
{
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	if (O == TEXT("borraccia")) return 60;
	if (const int32 L = Raccolta::Quale(O)) return bArneseComprato[L] ? Raccolta::Arnese(L).Ricambio : Raccolta::Arnese(L).Prezzo;
	return O == TEXT("pinzette") ? FMath::Max(1, FMath::RoundToInt(bPinzComprate ? P->RicambioPinzette : P->PrezzoPinzette)) : Prezzo();
}

bool ADetenuto::PienoDi(const FString& O) const { if (const int32 L = Raccolta::Quale(O)) return Scorta[L] >= MaxArnesi; return O == TEXT("borraccia") ? Recipiente > 0 : O == TEXT("pinzette") ? Pinzette >= MaxPinzette : TascaPiena(); }

/** Che cosa succede premendo COMPRA: l'ultima riga del cartellino. Che cosa fa l'oggetto lo dicono i testi di 00_design/testi_oggetti.json */
EStatoMerce ADetenuto::StatoVetrina(FString& Riga) const
{
	const FString O = InVetrina();
	const int32 L = Raccolta::Quale(O);
	if (!InVendita(Merce) || !Macchina->Merci[Merce].bLibera) { Riga = Macchina.IsValid() && Macchina->Merci.IsValidIndex(Merce) && Macchina->Merci[Merce].bLibera ? TEXT("Non è ancora in vendita") : TEXT("Col lucchetto: si sblocca più avanti"); return EStatoMerce::Chiuso; }
	if (PienoDi(O)) { Riga = O == TEXT("borraccia") ? TEXT("Ce l'hai già: dura per sempre") : O == TEXT("cannuccia") ? TEXT("Hai già la tasca piena di cannucce") : TEXT("Hai già tre ricambi in tasca"); return EStatoMerce::Pieno; }
	if (Monete < PrezzoDi(O)) { const int64 N = PrezzoDi(O) - Monete; Riga = N == 1 ? FString(TEXT("Te ne manca 1")) : FString::Printf(TEXT("Te ne mancano %s"), *Scaffale::Migliaia(N)); return EStatoMerce::Manca; }
	Riga = O == TEXT("cannuccia") && Confezione() > 1 ? FString::Printf(TEXT("compra %d cannucce"), Confezione()) : (O == TEXT("pinzette") && bPinzComprate) || (L && bArneseComprato[L]) ? TEXT("compra un ricambio") : TEXT("compra");
	return EStatoMerce::Compra;
}

void ADetenuto::Menu(float Dt)
{
	AMacchinetta* M = Macchina.Get();
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!M || !PC) { ChiudiMenu(); return; }
	M->Soldi(Monete);
	if (const int32 I = M->Merci.IndexOfByPredicate([](const FMerce& X) { return X.Oggetto == TEXT("cannuccia"); }); I >= 0) M->Etichetta(I, bComprato ? TEXT("CANNUCCE") : TEXT("CANNUCCIA"), Prezzo());
	if (const int32 I = M->Merci.IndexOfByPredicate([](const FMerce& X) { return X.Oggetto == TEXT("pinzette"); }); I >= 0) M->Etichetta(I, TEXT("PINZETTE"), PrezzoDi(TEXT("pinzette")));
	for (int32 I = 0; I < M->Merci.Num(); ++I) if (const int32 L = Raccolta::Quale(M->Merci[I].Oggetto)) M->Etichetta(I, Raccolta::Arnese(L).Etichetta, PrezzoDi(M->Merci[I].Oggetto));
	if (AppenaPremuto(EKeys::RightMouseButton) || AppenaPremuto(EKeys::Q) || AppenaPremuto(EKeys::Escape)) { ChiudiMenu(); return; }
	if (VistaMenu < 0.85f) return;	// la camera sta ancora arrivando

	const int32 Lato = (AppenaPremuto(EKeys::D) ? 1 : 0) - (AppenaPremuto(EKeys::A) ? 1 : 0), Giu = (AppenaPremuto(EKeys::S) ? 1 : 0) - (AppenaPremuto(EKeys::W) ? 1 : 0);
	if (Lato || Giu) { ScegliMerce(M->Accanto(Merce, Lato, Giu)); Suona(TEXT("scegli"), 0.5f); }
	bool bPulsante = false;
	int32 Qui = -1;
	FVector2D Q;
	if (Cursore(Q))
	{
		int32 L = 0, A = 0;
		FVector Da, Verso;
		PC->GetViewportSize(L, A);
		if (PC->DeprojectScreenPositionToWorld(Q.X * L, Q.Y * A, Da, Verso)) Qui = M->Sotto(Da, Verso, bPulsante);
	}
	M->Passa(Qui);
	const bool bClic = AppenaPremuto(EKeys::LeftMouseButton);
	if (bClic && Qui >= 0 && Qui != Merce) { ScegliMerce(Qui); Suona(TEXT("scegli"), 0.5f); }
	if ((bClic && bPulsante) || AppenaPremuto(EKeys::E)) Compra();
}

void ADetenuto::Compra()
{
	AMacchinetta* M = Macchina.Get();
	if (!M || M->Occupata()) return;
	M->Premi();
	const FString O = InVetrina();
	if (!InVendita(Merce) || PienoDi(O) || Monete < PrezzoDi(O))
	{
		// il perche' e' gia' scritto sul cartellino
		Suona(TEXT("presto"), 0.6f, 0.8f);
		return;
	}
	if (const int32 L = Raccolta::Quale(O); L || O == TEXT("borraccia"))
	{
		Monete -= PrezzoDi(O);
		M->Soldi(Monete);
		M->Vendi(Merce, 1);
		Suona(TEXT("macchina"), 1.f);
		if (!L) { Recipiente = 1; Dice(TEXT("Borraccia! Quando bevi oltre la sete si riempie. F per berne un sorso")); return; }
		if (Scorta[L]++ == 0) UsiArnese[L] = Raccolta::Arnese(L).Usi;
		Dice(bArneseComprato[L] ? FString::Printf(TEXT("Un ricambio in tasca: %d in tutto"), Scorta[L]) : FString::Printf(TEXT("%s! Esce da solo: guarda le spine a terra e tieni premuto"), Raccolta::Arnese(L).Etichetta));
		bArneseComprato[L] = true;
		PostoRaccolta();
		return;
	}
	if (O == TEXT("pinzette"))
	{
		Monete -= PrezzoDi(O);
		if (Pinzette++ == 0) UsiPinz = GetDefault<UParametriSpina>()->UsiPinzette;
		NellaBarra(O);
		M->Soldi(Monete);
		M->Vendi(Merce, 1);
		Suona(TEXT("macchina"), 1.f);
		Dice(bPinzComprate ? FString::Printf(TEXT("Un ricambio in tasca: %d paia"), Pinzette) : FString::Printf(TEXT("Pinzette! Premi %d per prenderle in mano"), Barra.Find(O) + 1));
		bPinzComprate = true;
		return;
	}
	const int32 N = Confezione();
	NellaBarra(O);
	Monete -= Prezzo();
	if (Cannucce == 0) UsiRimasti = GetDefault<UParametriSpina>()->Usi();
	Cannucce += N;
	M->Soldi(Monete);
	M->Vendi(Merce, N);
	Suona(TEXT("macchina"), 1.f);
	Dice(bComprato ? FString::Printf(TEXT("%d cannucce in tasca"), Cannucce) : FString(TEXT("La tua prima cannuccia: pulisci un rametto e bevi")));
	bComprato = true;
}

/** Quanto resta alla cannuccia in mano, da 0 a 1: cala mentre si beve */
float ADetenuto::Durata() const
{
	if (bRotta) return 0.f;
	return FMath::Clamp((UsiRimasti - Bevuto()) / FMath::Max(1, GetDefault<UParametriSpina>()->Usi()), 0.f, 1.f);
}

bool ADetenuto::PuntoOggetto(FVector2D& Fuori) const
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	return PC && Cannuccia && Cannuccia->IsVisible() && Paglia != EPaglia::Tasca && InTasca < 0.35f && PC->ProjectWorldLocationToScreen(Bocca(), Fuori, true);
}

/** Si spezza in due pezzi, che cadono nella sabbia */
void ADetenuto::Spezza()
{
	const FTransform T = Cannuccia->GetComponentTransform();
	for (int32 I = 0; I < 2; ++I)
	{
		FSpinaInVolo V;
		V.Mesh = ACactusProva::Pezzo(this, Mano, TEXT("/Game/DamnCactus/Oggetti/cannuccia/SM_Cannuccia.SM_Cannuccia"), FTransform::Identity, false);
		V.Mesh->SetUsingAbsoluteLocation(true); V.Mesh->SetUsingAbsoluteRotation(true); V.Mesh->SetUsingAbsoluteScale(true);
		V.Mesh->SetWorldTransform(FTransform(T.GetRotation(), T.TransformPosition(FVector(0, 0, 13.f * I)), FVector(1.f, 1.f, 0.48f)));
		V.Vel = Camera->GetRightVector() * (I ? 45.f : -45.f) - Camera->GetForwardVector() * 25.f + FVector(0, 0, 90.f);
		V.Giro = FRotator(I ? 260.f : -260.f, 120.f, 0.f);
		InVolo.Add(V);
	}
	Cannuccia->SetVisibility(false);
	--Cannucce;
	UsiRimasti = GetDefault<UParametriSpina>()->Usi();
	Suona(TEXT("rotta"), 1.1f);
	Dice(Cannucce > 0 ? FString::Printf(TEXT("Cannuccia rotta! Te ne restano %d"), Cannucce) : FString::Printf(TEXT("Cannuccia rotta! Alla macchinetta ce ne sono %d per %d spine"), Confezione(), Prezzo()));
}

// ---------------------------------------------------------------- prova automatica

void ADetenuto::AutoMacchina(float Dt)
{
	bAutoE = bAutoFuori = false;
	auto Avanti = [this]() { ++AutoPasso; AutoTempo = 0.f; bAutoFoto = bAutoVisto = false; AutoFila = 0; };
	auto Vai = [this](AMacchinetta* M)
	{
		const FVector P = M->Davanti(135.f), V = M->GetActorLocation() - P;
		SetActorLocation(FVector(P.X, P.Y, GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
		GetController()->SetControlRotation(FRotator(-17.f, V.Rotation().Yaw, 0.f));
	};
	auto Scatta = [this](const TCHAR* Nome) { if (!bAutoFoto) { bAutoFoto = true; Foto(Nome); } };
	// il puntatore va su un posto della vetrina, o sul pulsante
	auto Tocca = [this](int32 I)
	{
		const APlayerController* PC = Cast<APlayerController>(GetController());
		FVector2D S; int32 L = 0, A = 0;
		PC->GetViewportSize(L, A);
		if (Macchina.IsValid() && PC->ProjectWorldLocationToScreen(Macchina->DaToccare(I), S, true)) AutoCursore = FVector2D(S.X / L, S.Y / A);
	};
	// beve dal rametto pulito, centrando la zona
	auto Beve = [this, Dt]()
	{
		const FSpina* S = Scelta();
		if (Paglia == EPaglia::Beve || Paglia == EPaglia::Sfila) { bAutoGiu = false; return; }
		if (!bPreme) { bAutoGiu = PagliaPronta() && Attesa <= 0.f && AutoTempo > 1.6f; return; }
		if (S && Riempito + Dt >= S->Centro) { Riempito = S->Centro; bAutoGiu = false; LasciaPaglia(); }
	};
	AMacchinetta* M = nullptr;
	for (TActorIterator<AMacchinetta> It(GetWorld()); It; ++It) M = *It;
	ACactusProva* C = nullptr;
	for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It) if (!C || It->GetDistanceTo(M ? (AActor*)M : this) < C->GetDistanceTo(M ? (AActor*)M : this)) C = *It;
	if (AutoPasso < 90 && (!M || !C)) { if (AutoTempo > 5.f) { Verifica(false, TEXT("nel livello mancano la macchinetta o i cactus")); AutoPasso = 90; } return; }

	switch (AutoPasso)
	{
	case 0:	// alla partenza: la si vede, ma e' lontana
		if (AutoTempo < 6.f) break;
		if (!bAutoFoto) { Scatta(TEXT("01_partenza")); break; }
		if (AutoTempo < 6.6f) break;
		{
			Tasca = TascaPena = 4;
			bAutoE = true;
			if (AutoTempo < 6.9f) break;
			bAutoE = false;
			Verifica(!Macchina.IsValid() && Tasca == 4 && Monete == 0 && Cannucce == 0, TEXT("da lontano E non fa niente"));
			Tasca = TascaPena = 0;
			Vai(M);
			Avanti();
		}
		break;
	case 1:	// davanti, senza spine: E apre la vetrina, si tocca ogni posto col mouse, e non si compra niente
		if (AutoTempo < 1.f) break;
		if (!bAutoVisto) { bAutoVisto = true; Verifica(Macchina.IsValid(), TEXT("davanti la macchinetta si puo' usare")); Foto(TEXT("02_davanti")); bAutoE = true; AutoFila = AutoColpo = 0; break; }
		if (AutoTempo < 2.4f) break;
		if (AutoFila == 0) { AutoFila = 1; Verifica(bMenu && VistaMenu > 0.99f && M->Merci.Num() == 17, FString::Printf(TEXT("E apre la vetrina: %d oggetti in vendita"), M->Merci.Num())); Foto(TEXT("03_vetrina")); AutoFilaTempo = 0.f; break; }
		if ((AutoFilaTempo += Dt) < 0.14f) break;
		if (AutoFila <= 51)
		{
			// tre tempi per ogni posto: ci si va sopra, si preme, si controlla
			const int32 I = 16 - (AutoFila - 1) / 3, F = (AutoFila - 1) % 3;
			if (F == 0) Tocca(I); else if (F == 1) bAutoGiu = true; else { bAutoGiu = false; AutoColpo += Merce == I ? 1 : 0; if (I == 15) Foto(TEXT("04_scelta_sega")); if (I == 4) Foto(TEXT("04_scelta_rastrello")); if (I == 16) Foto(TEXT("04_scelta_motosega")); }
			++AutoFila; AutoFilaTempo = F == 2 && (I == 4 || I >= 15) ? -0.8f : 0.f;
			break;
		}
		if (AutoFila == 52) { ++AutoFila; Verifica(AutoColpo == 17, FString::Printf(TEXT("col mouse si scelgono tutti: %d su 17"), AutoColpo)); ScegliMerce(15); bAutoE = true; break; }
		if (AutoFila == 53) { ++AutoFila; Verifica(Cannucce == 0 && Monete == 0 && !M->Occupata(), TEXT("col lucchetto non si compra")); ScegliMerce(0); AutoFilaTempo = 0.f; bAutoE = true; break; }
		if (AutoFila == 54) { ++AutoFila; Verifica(Monete == 0 && Cannucce == 0 && Contate == 0, TEXT("senza spine non si compra")); Verifica(M->Accanto(0, 1, 0) == 1 && M->Accanto(2, 0, 1) == 6 && M->Accanto(6, 0, 1) == 9 && M->Accanto(16, 0, -1) == 13 && M->Accanto(0, 0, -1) == 0 && M->Accanto(0, -1, 0) == 16 && M->Accanto(16, 1, 0) == 0 && M->Accanto(10, 1, 0) == 11 && M->Accanto(14, 0, 1) == 14, TEXT("con i tasti si passa al posto accanto e al ripiano sotto")); bAutoFuori = true; AutoFilaTempo = 0.f; break; }
		if (AutoFilaTempo < 1.2f) break;	// la camera ci mette 0,6 secondi a tornare
		Verifica(!bMenu && VistaMenu <= 0.f, TEXT("col tasto destro si esce e la camera torna"));
		Avanti();
		break;
	case 2:	// tre spine: si depositano ma non bastano
		if (AutoTempo < 0.5f) break;
		if (!bAutoVisto) { bAutoVisto = true; Tasca = TascaPena = 3; bAutoE = true; break; }
		if (AutoTempo > 0.92f) Scatta(TEXT("05_spine_nell_imbuto"));
		if (AutoTempo < 1.9f) break;
		if (AutoFila == 0) { AutoFila = 1; Verifica(Tasca == 0 && TascaPena == 0 && Monete == 3 && Contate == 3, FString::Printf(TEXT("tre spine versate: %lld da spendere, %lld tolte alla pena"), Monete, Contate)); bAutoE = true; break; }
		if (AutoFila == 1 && AutoTempo > 2.2f) { AutoFila = 2; Verifica(Monete == 3 && Cannucce == 0, TEXT("tre non bastano: niente cannuccia")); bAutoFuori = true; }
		if (AutoTempo < 3.2f) break;
		Avanti();
		break;
	case 3:	// due spine perfette valgono quattro monete ma due per la pena; poi si compra col pulsante
		if (!bAutoVisto) { bAutoVisto = true; Tasca = 4; TascaPena = 2; bAutoE = true; break; }
		if (AutoTempo > 2.2f && AutoFila == 0) { AutoFila = 1; Verifica(Monete == 7 && Contate == 5, FString::Printf(TEXT("il premio vale solo per comprare: %lld da spendere, %lld tolte alla pena"), Monete, Contate)); Tocca(-1); break; }
		if (AutoTempo > 2.5f && AutoFila == 1) { AutoFila = 2; AutoFilaTempo = 0.f; AutoAlzata = 9.f; bAutoGiu = true; break; }
		if (AutoFila == 2) { bAutoGiu = false; AutoFila = 3; }
		if (M->GrandezzaUscita > 0.f) { AutoAlzata = FMath::Min(AutoAlzata, M->GrandezzaUscita); AutoStorta = M->GrandezzaUscita; }
		if (AutoFila > 2 && AutoFila < 27 && (AutoFilaTempo += Dt) > 0.14f) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("compra_%02d"), AutoFila++)); }
		if (AutoTempo < 7.2f) break;
		Verifica(Cannucce == 1 && Monete == 2 && bComprato && M->Ferma(), FString::Printf(TEXT("comprata la prima cannuccia: %d in tasca, %lld spine avanzate"), Cannucce, Monete));
		Verifica(AutoAlzata < 0.85f && FMath::IsNearlyEqual(AutoStorta, 1.f, 0.001f), FString::Printf(TEXT("esce piccola (%.2f) e arriva in mano a grandezza vera (%.2f)"), AutoAlzata, AutoStorta));
		Avanti();
		break;
	case 4:	// dieci pressioni di fila
		if (AutoFila < 10) { ++AutoFila; bAutoE = AutoFila % 2 == 0; AutoTempo = 0.f; break; }
		if (AutoFila == 10 && AutoTempo > 0.3f) { AutoFila = 11; Verifica(Cannucce == 1 && Monete == 2, TEXT("premendo a ripetizione non cambia niente")); bAutoFuori = true; }
		if (AutoTempo < 1.3f) break;
		AutoVistaPrima = FVector::Dist2D(GetActorLocation(), M->GetActorLocation());
		Avanti();
		break;
	case 5:	// ci si cammina contro
		AutoAvanti = AutoTempo < 1.5f ? 1 : 0;
		if (AutoTempo < 1.8f) break;
		{
			const FVector L = M->GetActorTransform().InverseTransformPosition(GetActorLocation());
			Verifica(L.Y > 60.f && FVector::Dist2D(GetActorLocation(), M->GetActorLocation()) < AutoVistaPrima, FString::Printf(TEXT("ci si va a sbattere e non si attraversa: fermi a %.0f cm dal centro"), L.Y));
			Entra(C);
			Avanti();
		}
		break;
	case 6:	// si beve e la cannuccia si rompe
		if (AutoTempo > 1.f && !bAutoVisto) { bAutoVisto = true; AcquaMeta = 0.5f; PulisciPerProva(); }
		if (!bAutoVisto) break;
		if (Paglia == EPaglia::Fuori && PagliaPronta() && !bPreme && AutoFila == 0 && AutoTempo > 2.4f) { AutoFila = 1; Foto(TEXT("04_barra_piena")); Verifica(Durata() > 0.99f, TEXT("la barra parte piena")); }
		if (AutoFila >= 1) Beve();
		if (Paglia == EPaglia::Beve && Bevuto() > 0.5f && AutoFila == 1) { AutoFila = 2; Foto(TEXT("05_barra_a_meta")); Verifica(Durata() < 0.6f && Durata() > 0.3f, FString::Printf(TEXT("bevendo la barra scende: %.0f%%"), 100.f * Durata())); }
		if (AutoFila == 2 && Cannucce == 0) { AutoFila = 3; AutoFilaTempo = 0.f; }
		if (AutoFila >= 3 && AutoFila < 8 && (AutoFilaTempo += Dt) > 0.09f) { AutoFilaTempo = 0.f; Foto(FString::Printf(TEXT("rotta_%d"), AutoFila++)); }
		if (AutoFila >= 8 && Paglia == EPaglia::Tasca && InTasca <= 0.f)
		{
			Verifica(Cannucce == 0 && Bevute == 1 && AcquaMeta > 0.7f && !Cannuccia->IsVisible(), FString::Printf(TEXT("si beve una volta e la cannuccia si rompe (acqua %.2f)"), AcquaMeta));
			Avanti();
		}
		if (AutoTempo > 14.f) { Verifica(false, TEXT("la prima bevuta non finisce")); AutoPasso = 90; }
		break;
	case 7:	// un altro rametto pulito, senza cannuccia
		if (AutoTempo > 0.8f && !bAutoVisto) { bAutoVisto = true; PulisciPerProva(); }
		bAutoGiu = AutoTempo > 2.f && AutoTempo < 2.5f;
		if (AutoTempo > 2.3f) Scatta(TEXT("06_senza_cannuccia"));
		if (AutoTempo < 3.f) break;
		Verifica(bLavora && Paglia == EPaglia::Tasca && Bevute == 1 && !bPreme && Cactus->DaBere(Zona), TEXT("senza cannuccia non si beve, e l'acqua resta nel rametto"));
		Esci();
		Vai(M);
		Avanti();
		break;
	case 8:	// la confezione, fino a riempire la tasca
		if (AutoTempo < 1.2f) break;
		if (AutoFila == 0) { AutoFila = 1; Monete = 42; bAutoE = true; break; }
		if (AutoFila == 1 && AutoTempo > 2.4f) { AutoFila = 2; bAutoE = true; break; }
		if (AutoFila == 2 && AutoTempo > 2.8f) { AutoFila = 3; Verifica(Cannucce == 5 && Monete == 32, FString::Printf(TEXT("confezione: %d cannucce, restano %lld spine"), Cannucce, Monete)); }
		if (AutoFila == 3 && AutoTempo > 5.2f) { AutoFila = 4; Foto(TEXT("07_confezione")); bAutoE = true; break; }
		if (AutoFila == 4 && AutoTempo > 8.4f) { AutoFila = 5; bAutoE = true; break; }
		if (AutoTempo < 10.f) break;
		Verifica(Cannucce == 10 && Monete == 22 && M->Ferma(), FString::Printf(TEXT("con dieci la tasca e' piena e non si spende altro: %d cannucce, %lld spine"), Cannucce, Monete));
		ChiudiMenu();
		Entra(C);
		Avanti();
		break;
	case 9:	// si torna al rametto pulito e si beve
		if (AutoTempo > 1.f && Cactus.IsValid() && !Cactus->DaBere(Zona) && !bAutoVisto) { bAutoVisto = true; for (int32 I = 0; I < Cactus->Zone.Num(); ++I) if (Cactus->DaBere(I)) VaiAZona(I); }
		Beve();
		if (Bevute == 2 && Paglia == EPaglia::Tasca) { Verifica(Cannucce == 9, FString::Printf(TEXT("si beve dal rametto lasciato prima: restano %d cannucce"), Cannucce)); Foto(TEXT("08_fine")); Avanti(); AutoPasso = 90; }
		if (AutoTempo > 14.f) { Verifica(false, TEXT("la seconda bevuta non finisce")); AutoPasso = 90; }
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
