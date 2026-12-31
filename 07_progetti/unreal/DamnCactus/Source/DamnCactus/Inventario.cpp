// L'inventario (tasto I): tutto quello che si puo' avere, ordinato come i ripiani della macchinetta, e la barra sotto. Si trascina, o si punta e si preme da 1 a 5.
// Il disegno e' in Scaffale.cpp. In fondo la prova di tutta l'interfaccia (-ProvaInterfaccia): fa le foto di ogni schermata e controlla che cosa succede.
#include "Animale.h"
#include "CactusProva.h"
#include "Detenuto.h"
#include "Macchinetta.h"
#include "ParametriSpina.h"
#include "Raccolta.h"
#include "Scaffale.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"

namespace
{
	const FString Pinze = TEXT("pinzette"), Borraccia = TEXT("borraccia");
	double Larghezza(const APlayerController* PC) { int32 W = 1, H = 1; PC->GetViewportSize(W, H); return Scaffale::Alto * W / FMath::Max(1, H); }
}

/** Anche finito: il posto resta, col ricambio da comprare */
bool ADetenuto::Possiede(const FString& O) const
{
	if (O == Borraccia) return Recipiente > 0;
	if (const int32 L = Raccolta::Quale(O)) return bArneseComprato[L] || Scorta[L] > 0;
	return Quanti(O) > 0 || (O == Pinze && bPinzComprate) || (O == TEXT("cannuccia") && bComprato);
}

void ADetenuto::ApriInventario()
{
	bInventario = true;
	Indicato.Reset(); Portato.Reset();
	PostoSopra = INDEX_NONE;
	GetCharacterMovement()->StopMovementImmediately();
	Puntatore(true);
	Suona(TEXT("scegli"), 0.5f);
}

void ADetenuto::ChiudiInventario()
{
	bInventario = false;
	Portato.Reset();
	Puntatore(Gesti());
}

/** Nel posto N, da 0. Chi c'era prende il posto lasciato libero, o torna nell'inventario */
void ADetenuto::MettiNelPosto(const FString& Cosa, int32 N)
{
	if (N < 0 || N >= Posti || !Possiede(Cosa) || Cosa == Borraccia) return;
	const int32 L = Raccolta::Quale(Cosa) ? MiglioreRaccolta() : 0;
	const FString O = L ? FString(Raccolta::Arnese(L).Nome) : Cosa;
	const bool bInMano = VuolePinz();
	Barra.SetNum(Posti);
	int32 Era = Barra.Find(O);
	if (L)
	{
		// gli attrezzi per raccogliere hanno un posto solo, e ci va sempre il migliore: e' quello che si usa (lo dice il cartellino)
		if (Era < 0) Era = Barra.IndexOfByPredicate([](const FString& X) { return Raccolta::Quale(X) > 0; });
		for (int32 I = 1; I < Raccolta::Arnesi; ++I) FuoriBarra.Remove(Raccolta::Arnese(I).Nome);
	}
	FuoriBarra.Remove(O);
	if (Era >= 0) Barra[Era] = Barra[N];
	else if (!Barra[N].IsEmpty()) FuoriBarra.Add(Barra[N]);
	Barra[N] = O;
	RiordinaBarra(bInMano);
	Suona(TEXT("scegli"), 0.8f, 1.1f);
}

void ADetenuto::TogliDallaBarra(const FString& O)
{
	const int32 I = PostoDi(O);
	if (I < 0) return;
	const bool bInMano = VuolePinz();
	Barra[I].Reset();
	FuoriBarra.Add(O);
	if (Raccolta::Quale(O)) for (int32 K = 1; K < Raccolta::Arnesi; ++K) FuoriBarra.Add(Raccolta::Arnese(K).Nome);
	RiordinaBarra(bInMano);
	Suona(TEXT("scegli"), 0.8f, 0.85f);
}

void ADetenuto::RiordinaBarra(bool bInMano)
{
	while (Barra.Num() && Barra.Last().IsEmpty()) Barra.Pop();
	InUso = bInMano ? Barra.Find(Pinze) + 1 : 0;	// le pinzette in mano restano in mano, dovunque vadano; via dalla barra, si posano
	VistaPer = INDEX_NONE;
}

void ADetenuto::MuoviInventario()
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || AppenaPremuto(EKeys::I) || AppenaPremuto(EKeys::RightMouseButton) || AppenaPremuto(EKeys::Escape)) { ChiudiInventario(); return; }
	const double Largo = Larghezza(PC);
	FVector2D Q(-1, -1);
	Cursore(Q);
	const FVector2D P(Q.X * Largo, Q.Y * Scaffale::Alto);
	FString Qui;
	PostoSopra = INDEX_NONE;
	for (int32 I = 0; I < Posti; ++I) if (Scaffale::PostoBarra(I, Largo).IsInside(P)) { PostoSopra = I; Qui = NelPosto(I); }
	for (const FPostoInventario& X : Scaffale::Inventario(Largo)) if (FBox2D(X.Dove.Min, X.Dove.Max + FVector2D(0, 60)).IsInside(P)) Qui = X.Oggetto;
	auto Mobile = [this](const FString& O) { return !O.IsEmpty() && O != Borraccia && Possiede(O); };
	if (Portato.IsEmpty() && Qui != Indicato)
	{
		Indicato = Qui;
		if (!Qui.IsEmpty()) Suona(TEXT("scegli"), 0.25f);
	}
	static const FKey K[Posti] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five };
	for (int32 I = 0; I < Posti; ++I) if (AppenaPremuto(K[I]) && Portato.IsEmpty() && Mobile(Indicato)) { if (PostoDi(Indicato) == I) TogliDallaBarra(Indicato); else MettiNelPosto(Indicato, I); return; }
	if (AppenaPremuto(EKeys::LeftMouseButton) && Mobile(Qui)) { Portato = Qui; bDallaBarra = PostoSopra >= 0; Suona(TEXT("scegli"), 0.5f); return; }
	if (Portato.IsEmpty() || Premuto(EKeys::LeftMouseButton)) return;
	if (PostoSopra >= 0) { if (NelPosto(PostoSopra) != Portato) MettiNelPosto(Portato, PostoSopra); }
	else if (bDallaBarra && Scaffale::Pannello(Largo).IsInside(P)) TogliDallaBarra(Portato);
	Portato.Reset();
}

// ---------------------------------------------------------------- prova automatica: tutte le schermate

void ADetenuto::AutoInterfaccia(float Dt)
{
	bAutoE = bAutoFuori = false;
	AutoTasto = EKeys::Invalid;
	APlayerController* PC = Cast<APlayerController>(GetController());
	const double Largo = Larghezza(PC);
	auto Avanti = [this]() { ++AutoPasso; AutoTempo = 0.f; AutoFila = 0; };
	auto Punta = [this, Largo](const FBox2D& B) { const FVector2D C(B.GetCenter().X, B.Min.Y + 60.0); AutoCursore = FVector2D(C.X / Largo, C.Y / Scaffale::Alto); };
	auto Scaffalato = [Largo](const TCHAR* O) { for (const FPostoInventario& X : Scaffale::Inventario(Largo)) if (FString(X.Oggetto) == O) return X.Dove; return FBox2D(ForceInit); };
	// un passo ogni tanto: le azioni stanno in fila, una per numero
	auto Tocca = [this](int32 N, float Quando) { if (AutoFila != N || AutoTempo < Quando) return false; ++AutoFila; return true; };
	AMacchinetta* M = MacchinaPiuVicina();
	AAnimale* A = nullptr;
	for (TActorIterator<AAnimale> It(GetWorld()); It; ++It) if (It->bVende) A = *It;
	ACactusProva* C = nullptr;
	for (TActorIterator<ACactusProva> It(GetWorld()); It; ++It) if (!C || It->GetDistanceTo(this) < C->GetDistanceTo(this)) C = *It;
	switch (AutoPasso)
	{
	case 0:
		if (AutoTempo < 5.f) break;
		if (!M || !A || !C) { Verifica(false, TEXT("mancano macchinetta, venditore o cactus")); AutoPasso = 90; break; }
		Verifica(Figurine.Num() >= 80, FString::Printf(TEXT("immagini caricate: %d"), Figurine.Num()));
		Monete = 162; Contate = 127; Contenitore = 2; Tasca = 1020; TascaPena = 840; Recipiente = 1; Riserva = 1.4f;
		Cannucce = 8; bComprato = true; UsiRimasti = 1; Pinzette = 3; bPinzComprate = true; UsiPinz = GetDefault<UParametriSpina>()->UsiPinzette * 0.45f;
		Scorta[1] = 1; Scorta[2] = 2; bArneseComprato[1] = bArneseComprato[2] = true; UsiArnese[1] = 30.f; UsiArnese[2] = 180.f;
		NellaBarra(TEXT("cannuccia")); NellaBarra(Pinze); PostoRaccolta();
		Avanti();
		break;
	case 1:	// a spasso
		if (Tocca(0, 1.f)) { Verifica(Barra.Num() == 3 && Barra[2] == TEXT("setaccio"), TEXT("la barra: cannuccia, pinzette, setaccio")); Foto(TEXT("01_cammina")); }
		if (Tocca(1, 1.5f)) { ScegliPosto(2); AcquaMeta = 0.18f; }
		if (Tocca(2, 4.f)) Foto(TEXT("02_sete"));
		if (Tocca(3, 4.3f)) { AcquaMeta = 0.f; TempoSecco = GetDefault<UParametriSpina>()->TempoSvenire * 0.4f; TascaPena = Tasca = 1200; }
		if (Tocca(4, 6.f)) Foto(TEXT("03_gola_secca"));
		if (Tocca(5, 6.3f)) { AcquaMeta = 0.7f; TascaPena = 840; AutoTasto = EKeys::I; }
		if (Tocca(6, 7.f)) { Verifica(bInventario && PC->bShowMouseCursor, TEXT("I apre l'inventario")); Punta(Scaffalato(TEXT("pinzette"))); }
		if (Tocca(7, 7.6f)) { Verifica(Indicato == Pinze, TEXT("puntando un oggetto si legge che cos'e'")); Foto(TEXT("04_inventario")); }
		if (Tocca(8, 8.f)) bAutoGiu = true;
		if (Tocca(9, 8.2f)) Punta(Scaffale::PostoBarra(4, Largo));
		if (Tocca(10, 8.6f)) { Verifica(Portato == Pinze, TEXT("si trascina")); Foto(TEXT("05_trascina")); }
		if (Tocca(11, 9.f)) bAutoGiu = false;
		if (Tocca(12, 9.3f)) { Verifica(PostoDi(Pinze) == 4 && NelPosto(1).IsEmpty() && InUso == 5 && Portato.IsEmpty(), TEXT("le pinzette vanno al posto 5 e restano in mano")); Punta(Scaffalato(TEXT("sacchetto"))); }
		if (Tocca(13, 9.6f)) { Foto(TEXT("05b_il_migliore")); AutoTasto = EKeys::Two; }
		if (Tocca(14, 9.9f)) { Verifica(PostoDi(TEXT("setaccio")) == 1 && PostoDi(TEXT("sacchetto")) < 0 && LivelloRaccolta() == 2, TEXT("mettendo il sacchetto al posto 2 ci va il setaccio: si raccoglie sempre con il migliore")); Punta(Scaffale::PostoBarra(0, Largo)); }
		if (Tocca(15, 10.2f)) bAutoGiu = true;
		if (Tocca(16, 10.4f)) Punta(Scaffalato(TEXT("motosega")));
		if (Tocca(17, 10.8f)) bAutoGiu = false;
		if (Tocca(18, 11.1f)) { Verifica(PostoDi(TEXT("cannuccia")) < 0 && Cannucce == 8, TEXT("trascinata via dalla barra, la cannuccia resta nell'inventario")); Foto(TEXT("06_non_ancora")); }
		if (Tocca(19, 11.4f)) { bAutoGiu = true; Verifica(Indicato == TEXT("motosega"), TEXT("anche cio' che manca si puo' leggere")); }
		if (Tocca(20, 11.6f)) { Verifica(Portato.IsEmpty(), TEXT("ma non si prende")); bAutoGiu = false; AutoTasto = EKeys::I; }
		if (Tocca(21, 12.f)) { Verifica(!bInventario && !PC->bShowMouseCursor, TEXT("I chiude, e il mouse torna a girare la vista")); NellaBarra(TEXT("cannuccia")); Verifica(PostoDi(TEXT("cannuccia")) < 0, TEXT("cio' che si e' tolto non torna da solo")); MettiNelPosto(TEXT("cannuccia"), 0); MettiNelPosto(TEXT("setaccio"), 2); MettiNelPosto(Pinze, 1); Verifica(Barra.Num() == 3 && LivelloRaccolta() == 2 && InUso == 2, TEXT("e si rimette tutto")); Entra(C); Avanti(); }
		break;
	case 2:	// al cactus
		if (Tocca(0, 2.5f)) { Perfetti = 7; Scritte.Add({ TEXT("PERFETTA +3"), FVector2D(700, 420), FLinearColor(0.45f, 1.f, 0.45f), 0.f, 26.f }); Dice(TEXT("Si è rotto il rastrello! Ora raccogli con il setaccio. Il ricambio costa 250 spine")); }
		if (Tocca(1, 2.8f)) Foto(TEXT("07_cactus"));
		if (Tocca(2, 3.1f)) AutoTasto = EKeys::I;
		if (Tocca(3, 3.6f)) { Verifica(bInventario && bLavora, TEXT("l'inventario si apre anche al cactus")); AutoTasto = EKeys::I; }
		if (Tocca(4, 4.1f)) { Verifica(!bInventario && bLavora && PC->bShowMouseCursor, TEXT("e chiudendo si torna a spinare")); }
		if (Tocca(5, 13.f)) { Foto(TEXT("08_cactus_dopo_9_secondi")); }
		if (Tocca(6, 13.4f))
		{
			Esci();
			const FVector P = M->Davanti(135.f), V = M->GetActorLocation() - P;
			SetActorLocation(FVector(P.X, P.Y, GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
			PC->SetControlRotation(FRotator(-17.f, V.Rotation().Yaw, 0.f));
			Monete = 100; Tasca = TascaPena = 62;
			Avanti();
		}
		break;
	case 3:	// alla macchinetta
		if (Tocca(0, 1.2f)) Foto(TEXT("09_davanti"));
		if (Tocca(1, 1.5f)) { AutoCursore = FVector2D(0.05, 0.4); bAutoE = true; }
		if (Tocca(2, 3.4f))
		{
			// cartellino e barra finiscono a 674 punti: niente di cio' che si compra ci deve stare sotto
			int32 W = 1, H = 1; PC->GetViewportSize(W, H);
			double Meno = 1e9, Piu = 0.0; bool bTutti = true;
			for (int32 I = -1; I < M->Merci.Num(); ++I) { FVector2D S; bTutti &= PC->ProjectWorldLocationToScreen(M->DaToccare(I), S, true); Meno = FMath::Min(Meno, S.X / W * Largo); Piu = FMath::Max(Piu, S.X / W * Largo); }
			Verifica(bMenu && bTutti && Meno > 760.0 && Piu < Largo - 120.0, FString::Printf(TEXT("la merce sta fra %.0f e %.0f punti su %.0f, il cartellino finisce a 674"), Meno, Piu, Largo));
			ScegliMerce(M->Merci.IndexOfByPredicate([](const FMerce& X) { return X.Oggetto == Pinze; }));
		}
		if (Tocca(3, 4.f)) { FString T; const bool bOk = StatoVetrina(T) == EStatoMerce::Compra; Verifica(bOk, TEXT("pinzette: ") + T); Foto(TEXT("10_compra")); }
		if (Tocca(4, 4.4f)) ScegliMerce(M->Merci.IndexOfByPredicate([](const FMerce& X) { return X.Oggetto == TEXT("pettine"); }));
		if (Tocca(5, 5.f)) { FString T; const bool bOk = StatoVetrina(T) == EStatoMerce::Chiuso; Verifica(bOk, TEXT("pettine: ") + T); Foto(TEXT("11_lucchetto")); }
		if (Tocca(6, 5.4f)) ScegliMerce(M->Merci.IndexOfByPredicate([](const FMerce& X) { return X.Oggetto == TEXT("rastrello"); }));
		if (Tocca(7, 6.f)) { FString T; const bool bOk = StatoVetrina(T) == EStatoMerce::Manca; Verifica(bOk, TEXT("rastrello: ") + T); Foto(TEXT("12_manca")); }
		if (Tocca(8, 6.4f)) ScegliMerce(M->Merci.IndexOfByPredicate([](const FMerce& X) { return X.Oggetto == Borraccia; }));
		if (Tocca(9, 7.f)) { FString T; const bool bOk = StatoVetrina(T) == EStatoMerce::Pieno; Verifica(bOk, TEXT("borraccia: ") + T); Foto(TEXT("13_gia_tua")); }
		if (Tocca(10, 7.3f)) bAutoFuori = true;
		if (Tocca(11, 8.4f))
		{
			const FVector V = A->GetActorLocation() + A->GetActorForwardVector() * 190.f;
			SetActorLocation(FVector(V.X, V.Y, GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
			PC->SetControlRotation((A->GetActorLocation() + FVector(0, 0, 130) - GetActorLocation() - FVector(0, 0, 60)).Rotation());
			Contenitore = 1; Recipiente = 1; Riserva = 1.5f;
			Avanti();
		}
		break;
	case 4:	// dal venditore
		if (Tocca(0, 1.f)) { Foto(TEXT("14_venditore")); bAutoE = true; }
		if (Tocca(1, 2.6f)) { Verifica(bBottega && VoceBottega == 5 && !SiCompra(), TEXT("il venditore propone il meno caro: il secchio, che costa 2 litri")); Foto(TEXT("15_non_basta")); }
		if (Tocca(2, 3.f)) { Contenitore = 0; Riserva = 2.f; Punta(Scaffale::Merce(0, Largo)); }
		if (Tocca(3, 3.3f)) bAutoGiu = true;
		if (Tocca(4, 3.5f)) { bAutoGiu = false; Verifica(VoceBottega == 0 && Contenitore == 0, TEXT("un clic sceglie e non compra")); }
		if (Tocca(5, 3.9f)) { Foto(TEXT("16_si_compra")); const FVector2D Q = Scaffale::Compra(Largo).GetCenter(); AutoCursore = FVector2D(Q.X / Largo, Q.Y / Scaffale::Alto); }
		if (Tocca(6, 4.3f)) bAutoGiu = true;
		if (Tocca(7, 4.5f)) { bAutoGiu = false; Verifica(Contenitore == 1 && FMath::IsNearlyEqual(Riserva, 1.f, 0.001f), TEXT("COMPRA compra: il gilet costa un litro")); }
		if (Tocca(8, 5.f)) Foto(TEXT("17_comprato"));
		// i recipienti: ognuno si paga con quello prima pieno
		if (Tocca(9, 5.3f)) { Verifica(VoceBottega == 5, TEXT("dopo il gilet propone il secchio")); bAutoE = true; }
		if (Tocca(10, 5.6f)) { Verifica(Recipiente == 1 && Riserva == 1.f, TEXT("con un litro il secchio non si compra")); Riserva = 2.f; bAutoE = true; }
		if (Tocca(11, 5.9f)) { Verifica(Recipiente == 2 && Riserva == 0.f && RiservaMassima() == 10.f, TEXT("il secchio costa una borraccia piena e tiene 10 litri")); Riserva = 10.f; VoceBottega = 7; bAutoE = true; }
		if (Tocca(12, 6.2f)) { Verifica(Recipiente == 2 && Riserva == 10.f, TEXT("la cisterna prima della tanica non si compra")); VoceBottega = 4; bAutoE = true; }
		if (Tocca(13, 6.5f)) { Verifica(Recipiente == 2 && Riserva == 10.f, TEXT("la borraccia non la vende lui")); Punta(Scaffale::Merce(6, Largo)); }
		if (Tocca(14, 6.8f)) bAutoGiu = true;
		if (Tocca(15, 7.f)) { bAutoGiu = false; Verifica(VoceBottega == 6 && SiCompra() && !ConsiglioBottega().Contains(TEXT("-0")), TEXT("col mouse si sceglie la tanica")); Foto(TEXT("17b_tanica")); }
		if (Tocca(16, 7.4f)) bAutoE = true;
		if (Tocca(17, 7.7f)) { Verifica(Recipiente == 3 && Riserva == 0.f && RiservaMassima() == 40.f, TEXT("la tanica costa un secchio pieno e tiene 40 litri")); Riserva = 40.f; VoceBottega = 7; bAutoE = true; }
		if (Tocca(18, 8.f)) { Verifica(Recipiente == 4 && Riserva == 0.f && RiservaMassima() == 200.f, TEXT("la cisterna costa una tanica piena e tiene 200 litri")); AcquaMeta = 1.f; Ingoia(500.f); Verifica(Riserva == 200.f, TEXT("la cisterna si riempie e si ferma a 200 litri")); }
		if (Tocca(19, 8.4f)) Foto(TEXT("17c_cisterna"));
		if (Tocca(20, 8.7f)) bAutoFuori = true;
		if (Tocca(21, 9.2f)) { Verifica(!bBottega && !bInventario, TEXT("fuori dalla bottega")); AutoTasto = EKeys::I; }
		if (Tocca(22, 9.6f)) Punta(Scaffalato(*Borraccia));
		if (Tocca(23, 10.1f)) { Verifica(bInventario && Indicato == Borraccia, TEXT("nell'inventario si legge della cisterna")); Foto(TEXT("17d_inventario_cisterna")); }
		if (Tocca(24, 10.4f)) bAutoFuori = true;
		if (Tocca(25, 10.9f)) Foto(TEXT("17e_cisterna_a_schermo"));
		if (Tocca(26, 11.3f)) { Verifica(!bBottega, TEXT("col tasto destro si esce")); Contenitore = 2; Tasca = TascaPena = 37; AcquaMeta = 0.f; Avanti(); }
		break;
	case 5:	// si sviene
		if (Tocca(0, 0.3f)) TempoSecco = GetDefault<UParametriSpina>()->TempoSvenire;
		if (Tocca(1, 3.3f)) { Verifica(!Sveglio() && PersoSvenendo == 37, TEXT("si sviene e si perde cio' che si ha addosso")); Foto(TEXT("18_svenuto")); }
		if (AutoTempo > 5.5f) { Avanti(); AutoPasso = 90; }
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
