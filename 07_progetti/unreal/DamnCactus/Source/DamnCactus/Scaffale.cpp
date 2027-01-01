#include "Scaffale.h"
#include "Detenuto.h"
#include "Macchinetta.h"
#include "ParametriSpina.h"
#include "Raccolta.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"

namespace
{
	FLinearColor Tinta(const TCHAR* Esa) { return FLinearColor::FromSRGBColor(FColor::FromHex(Esa)); }
	// gli stessi di 07_progetti/ui/stile_scaffale.json
	const FLinearColor Crema = Tinta(TEXT("f2e6cf")), Inchiostro = Tinta(TEXT("33241d")), Azzurro = Tinta(TEXT("72cbff")), AcquaScura = Tinta(TEXT("1b5f93")), NonBasta = Tinta(TEXT("a8321f")), Allarme = Tinta(TEXT("ff6a52")),
		Alta = Tinta(TEXT("7ddb5a")), Media = Tinta(TEXT("f2c53d")), Premio = Tinta(TEXT("ffd257")), Spento = Tinta(TEXT("8fb0aa")), Buono = Tinta(TEXT("3f6b2c")), Acciaio = Tinta(TEXT("1d1a18")), Vuoto = Tinta(TEXT("0d1f20"));

	struct FPezzoUi { const TCHAR* Nome; float W, H, Aria; const TCHAR* Famiglia; };
	const FPezzoUi Pezzi[] = {
#include "Pezzi.inl"
	};
	struct FTestoOggetto { const TCHAR* Oggetto; const TCHAR* Prima; const TCHAR* Seconda; };
	const FTestoOggetto TestiOggetti[] = {
#include "TestiOggetti.inl"
	};

	struct FGruppo { const TCHAR* Nome; int32 Riga; TArray<const TCHAR*> Cose; };
	const TArray<FGruppo>& Gruppi()
	{
		static const TArray<FGruppo> V = {
			{ TEXT("BERE"), 0, { TEXT("cannuccia"), TEXT("borraccia") } }, { TEXT("RACCOGLIERE"), 0, { TEXT("sacchetto"), TEXT("setaccio"), TEXT("rastrello") } },
			{ TEXT("SPINARE A MANO"), 1, { TEXT("pinzette"), TEXT("pettine"), TEXT("nastro"), TEXT("pinza"), TEXT("rullo"), TEXT("rasoio") } },
			{ TEXT("A MOTORE"), 2, { TEXT("epilatore"), TEXT("decespugliatore"), TEXT("aspiraspine") } }, { TEXT("TAGLIARE"), 2, { TEXT("coltellino"), TEXT("sega"), TEXT("motosega") } } };
		return V;
	}
	constexpr double InvX = -760.0, InvY = 54.0;	// l'inventario: rispetto al centro della finestra
	/** Passa su ogni gruppo e ogni posto con la sua posizione: la usano il disegno e il mouse */
	void Fila(double Largo, TFunctionRef<void(const FGruppo&, double X, double Y)> UnGruppo, TFunctionRef<void(const TCHAR*, FBox2D, int32)> UnPosto)
	{
		double X = 0.0;
		int32 Riga = -1;
		for (const FGruppo& R : Gruppi())
		{
			const double Y = InvY + 42.0 + R.Riga * 230.0;
			int32 N = 0, Quanti = 0;
			for (const FGruppo& A : Gruppi()) if (A.Riga == R.Riga) { ++N; Quanti += A.Cose.Num(); }
			const double Passo = (1432.0 - 46.0 * N - (N > 1 ? 10.0 : 0.0)) / Quanti;
			if (R.Riga != Riga) { Riga = R.Riga; X = Largo * 0.5 + InvX + 44.0; }
			UnGruppo(R, X, Y);
			X += 46.0;
			for (const TCHAR* C : R.Cose) { UnPosto(C, FBox2D(FVector2D(X, Y), FVector2D(X + Passo - 8.0, Y + 152.0)), Quanti == 5 ? 5 : N == 1 ? 6 : 33); X += Passo; }
			X += 10.0;
		}
	}
	FString Litri(float V) { return ADetenuto::Litri(V); }
	/** Per difetto: 3,96 litri non devono sembrare 4. Dai cento in su, senza decimali */
	FString Dentro(float V) { if (V >= 100.f) return FString::FromInt(FMath::FloorToInt(V + 0.001f)); FString T = FString::Printf(TEXT("%.1f"), FMath::FloorToFloat(V * 10.f + 0.01f) / 10.f); T.RemoveFromEnd(TEXT(".0")); return T.Replace(TEXT("."), TEXT(",")); }
}

// ---------------------------------------------------------------- dove stanno le cose

TArray<FPostoInventario> Scaffale::Inventario(double Largo)
{
	TArray<FPostoInventario> V;
	Fila(Largo, [](const FGruppo&, double, double) {}, [&V](const TCHAR* C, FBox2D B, int32 N) { V.Add({ C, B, N }); });
	return V;
}
FBox2D Scaffale::Pannello(double Largo) { const FVector2D P(Largo * 0.5 + InvX, InvY); return FBox2D(P, P + FVector2D(1520, 770)); }
FBox2D Scaffale::PostoBarra(int32 I, double Largo) { const FVector2D P(Largo * 0.5 - 340.0 + 14.0 + I * 131.0, 858.0); return FBox2D(P, P + FVector2D(126, 148)); }
FBox2D Scaffale::Merce(int32 K, double Largo) { const FVector2D P(Largo - 876.0 + (K % 4) * 185.0 + (K % 4 > 1 ? 4.0 : 0.0), 224.0 + (K / 4) * 270.0); return FBox2D(P, P + FVector2D(176, 222)); }
FBox2D Scaffale::Compra(double Largo) { const FVector2D P(Largo - 380.0, 912.0); return FBox2D(P, P + FVector2D(206, 62)); }
float Scaffale::Scosta(double Aspetto)
{
	// a 1920 di larghezza il bordo della macchinetta e' a 355 punti: servono 695 per il cartellino. Mai tanto da tagliare il pulsante
	const double Mezzo = 0.5 * Alto * Aspetto, Largo16 = Mezzo / 960.0;
	return float(FMath::Clamp(695.0 - (Mezzo - 605.0 * Largo16), 0.0, Mezzo - 580.0 * Largo16) / Mezzo);
}
bool Scaffale::Testi(const FString& O, FString& A, FString& B) { for (const FTestoOggetto& T : TestiOggetti) if (O == T.Oggetto) { A = T.Prima; B = T.Seconda; return true; } return false; }
FString Scaffale::Migliaia(int64 N) { FString T = FString::Printf(TEXT("%lld"), N); for (int32 I = T.Len() - 3; I > 0; I -= 3) T.InsertAt(I, TEXT(".")); return T; }
void Scaffale::Carica(TMap<FString, TObjectPtr<UTexture2D>>& Dove)
{
	auto Prendi = [&Dove](const FString& Chiave, const FString& Nome)
	{
		if (UTexture2D* T = LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/DamnCactus/Interfaccia/%s.%s"), *Nome, *Nome), nullptr, LOAD_NoWarn | LOAD_Quiet)) Dove.Add(Chiave, T);
		else UE_LOG(LogTemp, Error, TEXT("DamnCactus: manca l'immagine %s"), *Nome);
	};
	for (const FPezzoUi& P : Pezzi) Prendi(FString(TEXT("Ui_")) + P.Nome, FString(TEXT("T_Ui_")) + P.Nome);
	for (const FTestoOggetto& T : TestiOggetti) if (!Dove.Contains(T.Oggetto)) Prendi(T.Oggetto, FString(TEXT("T_Icona_")) + T.Oggetto);
}

// ---------------------------------------------------------------- la penna

FScaffale::FScaffale(FSlateWindowElementList& InE, const FGeometry& InG, int32& InL, const ADetenuto& InD, FMemoriaScaffale& InM) : E(InE), G(InG), L(InL), D(InD), M(InM)
{
	const FVector2D Dim(G.GetLocalSize());
	K = FMath::Max(1.0, Dim.Y) / Scaffale::Alto;
	Largo = Dim.X / K;
}

const FSlateBrush* FScaffale::Pennello(const FString& Nome)
{
	TSharedPtr<FSlateBrush>& B = M.Pennelli.FindOrAdd(Nome);
	if (!B)
	{
		const TObjectPtr<UTexture2D>* T = D.Figurine.Find(Nome);
		if (!T) return nullptr;
		B = MakeShared<FSlateBrush>();
		B->SetResourceObject(T->Get());
		B->ImageSize = FVector2D((*T)->GetSizeX(), (*T)->GetSizeY());
		B->DrawAs = ESlateBrushDrawType::Image;
	}
	return B.Get();
}

void FScaffale::Immagine(const FString& Nome, double X, double Y, double W, double H, FLinearColor C)
{
	const FSlateBrush* B = Pennello(Nome);
	if (!B) return;
	C.A *= Alfa;
	FSlateDrawElement::MakeBox(E, ++L, G.ToPaintGeometry(Misura(W, H), FSlateLayoutTransform(Punto(X, Y))), B, ESlateDrawEffect::None, C);
}

void FScaffale::Pezzo(const TCHAR* Nome, double X, double Y, float A)
{
	for (const FPezzoUi& P : Pezzi) if (FCString::Strcmp(P.Nome, Nome) == 0) { Immagine(FString(TEXT("Ui_")) + Nome, X - P.Aria, Y - P.Aria, P.W + 2.f * P.Aria, P.H + 2.f * P.Aria, FLinearColor(1, 1, 1, A)); return; }
}

void FScaffale::Striscia(const TCHAR* Famiglia, double X, double Y, double W)
{
	const FPezzoUi* Meglio = nullptr;
	for (const FPezzoUi& P : Pezzi) if (FCString::Strcmp(P.Famiglia, Famiglia) == 0 && (!Meglio || FMath::Abs(P.W - W) < FMath::Abs(Meglio->W - W))) Meglio = &P;
	if (!Meglio) return;
	const double Q = W / Meglio->W;
	Immagine(FString(TEXT("Ui_")) + Meglio->Nome, X - Meglio->Aria * Q, Y - Meglio->Aria, W + 2.0 * Meglio->Aria * Q, Meglio->H + 2.0 * Meglio->Aria);
}

void FScaffale::Figura(const FString& O_, double X, double Y, double Lato, float A, bool bSpenta) { Immagine(O_, X, Y, Lato, Lato, bSpenta ? FLinearColor(0, 0, 0, 0.42f * A) : FLinearColor(1, 1, 1, A)); }

void FScaffale::Riquadro(double X, double Y, double W, double H, FLinearColor C, double R, double Bordo, FLinearColor CB)
{
	C.A *= Alfa; CB.A *= Alfa;
	const float Rag = float(R * S * K), Fil = float(Bordo * S * K);
	// sfumando l'alfa cambia a ogni fotogramma: a gradini, o i pennelli non finiscono mai
	CB.A = FMath::RoundToFloat(CB.A * 20.f) / 20.f;
	const FString Chiave = FString::Printf(TEXT("#%d_%d_%s"), FMath::RoundToInt(Rag * 4.f), FMath::RoundToInt(Fil * 4.f), *CB.ToFColor(true).ToHex());
	TSharedPtr<FSlateBrush>& B = M.Pennelli.FindOrAdd(Chiave);
	if (!B) B = MakeShared<FSlateRoundedBoxBrush>(FLinearColor::White, FVector4(Rag, Rag, Rag, Rag), CB, Fil);
	FSlateDrawElement::MakeBox(E, ++L, G.ToPaintGeometry(Misura(W, H), FSlateLayoutTransform(Punto(X, Y))), B.Get(), ESlateDrawEffect::None, C);
}

FSlateFontInfo FScaffale::Carattere(double Px, double Contorno) const
{
	FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle("BoldCondensed", FMath::Max(4.f, float(Px * S * K * 0.75)));	// da punti di stampa a pixel
	if (Contorno > 0.0) F.OutlineSettings = FFontOutlineSettings(FMath::Max(1, FMath::RoundToInt(Contorno * S * K)), FLinearColor(0.012f, 0.007f, 0.006f, 0.95f * Alfa));
	return F;
}

double FScaffale::Lunga(const FString& T, double Px) const { return FVector2D(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, Carattere(Px))).X / (S * K); }

void FScaffale::Testo(const FString& T, double X, double Y, double Px, FLinearColor C, double Al, bool bOmbra, double Contorno)
{
	if (T.IsEmpty()) return;
	C.A *= Alfa;
	const FSlateFontInfo F = Carattere(Px, Contorno);
	const FVector2f Dm(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F));
	FVector2f P = Punto(X, Y);
	P.X -= Dm.X * float(Al);
	P.Y -= 0.0855f * float(Px * S * K);		// il carattere ha aria sopra e sotto: Y e' dove comincia la riga
	if (bOmbra)
	{
		const float Q = float(1.6 * S * K);
		++L;
		for (const FVector2f& V : { FVector2f(0.f, Q), FVector2f(Q, Q), FVector2f(-Q, Q) }) FSlateDrawElement::MakeText(E, L, G.ToPaintGeometry(Dm, FSlateLayoutTransform(P + V)), T, F, ESlateDrawEffect::None, FLinearColor(0, 0, 0, 0.42f * C.A));
	}
	FSlateDrawElement::MakeText(E, ++L, G.ToPaintGeometry(Dm, FSlateLayoutTransform(P)), T, F, ESlateDrawEffect::None, C);
}

void FScaffale::Girato(const FString& T, double CX, double CY, double Px, FLinearColor C)
{
	C.A *= Alfa;
	const FSlateFontInfo F = Carattere(Px);
	const FVector2f Dm(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F));
	FSlateDrawElement::MakeText(E, ++L, G.ToPaintGeometry(Dm, FSlateLayoutTransform(Punto(CX, CY) - Dm * 0.5f), FSlateRenderTransform(FQuat2D(-HALF_PI)), FVector2f(0.5f, 0.5f)), T, F, ESlateDrawEffect::None, C);
}

TArray<FString> FScaffale::ACapo(const FString& T, double Px, double Massimo) const
{
	TArray<FString> Parole, Righe;
	T.ParseIntoArray(Parole, TEXT(" "));
	for (const FString& P : Parole)
	{
		if (Righe.Num() && Lunga(Righe.Last() + TEXT(" ") + P, Px) <= Massimo) Righe.Last() += TEXT(" ") + P; else Righe.Add(P);
	}
	return Righe;
}

void FScaffale::Tacche(double X, double Y, double W, double H, float Q, int32 N, FLinearColor C)
{
	Riquadro(X, Y, W, H, Vuoto, 3);
	const int32 Accese = Q > 0.f ? FMath::Max(1, FMath::RoundToInt(Q * N)) : 0;
	const double A = (W - 4.0 - 2.0 * (N - 1)) / N;
	for (int32 I = 0; I < N; ++I) Riquadro(X + 2.0 + I * (A + 2.0), Y + 2.0, A, H - 4.0, I < Accese ? C : FLinearColor(1, 1, 1, 0.07f), 1);

	if (Accese > 0) for (int32 I = 0; I < Accese; ++I) Riquadro(X + 2.0 + I * (A + 2.0), Y + 2.0, A, 2.0, FLinearColor(1, 1, 1, 0.33f));
}

/** La durata: verde, gialla sotto la meta', rossa sotto un quinto, e li' lampeggia */
void FScaffale::Durata(double X, double Y, double W, double H, float Q, int32 N)
{
	const bool bLampo = Q > 0.f && Q <= 0.2f && FMath::Fmod(FPlatformTime::Seconds() * 2.5, 1.0) > 0.5;
	Tacche(X, Y, W, H, bLampo ? 0.f : Q, N, Q > 0.5f ? Alta : Q > 0.2f ? Media : Allarme);
}

double FScaffale::Tasto(double X, double Y, const FString& T, double Lato, float A)
{
	const double W = FMath::Max(Lato, Lunga(T, Lato * 0.7) + Lato * 0.44);
	const float Era = Alfa;
	Alfa *= A;
	Riquadro(X, Y + 3.0, W, Lato, Tinta(TEXT("7c6a50")), 6);
	Riquadro(X, Y, W, Lato, Tinta(TEXT("e9dcc1")), 6);
	Riquadro(X + 2.0, Y + 1.0, W - 4.0, Lato * 0.42, Tinta(TEXT("fbf3e2")).CopyWithNewOpacity(0.75f), 5);
	Testo(T, X + W * 0.5, Y + Lato * 0.15, Lato * 0.7, Inchiostro, 0.5);
	Alfa = Era;
	return W;
}

void FScaffale::Scelto(const FBox2D& B, double R, float Luce)
{
	const FVector2D Q = B.GetSize();
	if (Luce > 0.f) Immagine(TEXT("Ui_Alone"), B.Min.X, B.Min.Y, Q.X, Q.Y, FLinearColor(1, 1, 1, Luce));
	Riquadro(B.Min.X, B.Min.Y, Q.X, Q.Y, FLinearColor(1, 1, 1, 0), R, 4, Crema);
}

// ---------------------------------------------------------------- mentre si gioca

/** I rulli della macchinetta, in una cornice arancio: arancio e' la pena */
void FScaffale::Contatore()
{
	const double DX = Largo - Scaffale::MargineX, X = DX - 268.0, Y = Scaffale::MargineY;
	Pezzo(TEXT("Contatore"), X, Y);
	Riquadro(X + 11, Y + 11, 246, 50, Tinta(TEXT("1b1614")), 6);
	const FString N = FString::Printf(TEXT("%07lld"), FMath::Max<int64>(0, 1000000 - D.Contate));
	double Q = X + 14.0;
	for (int32 I = 0; I < N.Len(); ++I)
	{
		Immagine(TEXT("Ui_Rullo"), Q, Y + 13, 30, 46);
		Testo(N.Mid(I, 1), Q + 15, Y + 18, 38, Inchiostro, 0.5);
		Q += 32.0 + (I == 0 || I == 3 ? 8.0 : 0.0);
	}
	Pezzo(TEXT("TargaLiberta"), DX - 176, Y + 78);
	Testo(TEXT("ALLA LIBERTÀ"), DX - 88, Y + 83, 23, Inchiostro, 0.5);
	const FString Soldi = Scaffale::Migliaia(D.Monete);
	const double W = FMath::Max(236.0, 175.0 + Lunga(Soldi, 31));
	Striscia(TEXT("Spendere"), DX - W, Y + 118, W);
	Testo(TEXT("DA SPENDERE"), DX - W + 12, Y + 128, 23, Inchiostro);
	Testo(Soldi, DX - 38, Y + 123, 31, Inchiostro, 1.0);
	Immagine(TEXT("Ui_Spina"), DX - 32, Y + 124, 18, 30);
}

/** La goccia, quante spine si hanno addosso, la riserva */
void FScaffale::Acqua()
{
	const bool bSete = D.Acqua < ADetenuto::Assetato, bSecco = D.RestaDaSveglio() < 1.f;
	const double Ora = FPlatformTime::Seconds();
	const float Botta = GetDefault<UParametriSpina>()->AcquaPerPuntura > 0.f ? D.Dolore : 0.f;
	O = FVector2D(Scaffale::MargineX, 1026.0 - 174.0 * Scaffale::Piccola); S = Scaffale::Piccola;
	Pezzo(TEXT("Acqua"), 0, 0);
	Pezzo(TEXT("VanoGoccia"), 22, 14);
	{
		// batte quando hai sete, sobbalza quando ti pungi
		const double Q = (1.0 + 0.16 * Botta) * (bSete ? 1.0 + 0.035 * FMath::Sin(Ora * 7.0) : 1.0), H = 100.0 * Q, V = H / 122.0, X = 78.0 - 60.0 * V, Y = 70.0 - 71.0 * V;
		Immagine(bSete || Botta > 0.25f ? TEXT("Ui_GocciaSete") : TEXT("Ui_GocciaVuota"), X, Y, 120.0 * V, 142.0 * V);
		// l'acqua e' la goccia piena, tagliata alla sua altezza
		const double Cima = Y + (10.0 + 6.0 + 114.0 * (1.0 - D.Acqua)) * V, Fondo = Y + 142.0 * V;
		if (D.Acqua > 0.005f)
		{
			E.PushClip(FSlateClippingZone(G.ToPaintGeometry(Misura(120.0 * V, Fondo - Cima), FSlateLayoutTransform(Punto(X, Cima)))));
			Immagine(TEXT("Ui_GocciaPiena"), X, Y, 120.0 * V, 142.0 * V, bSete ? Tinta(TEXT("c6dcee")) : FLinearColor::White);
			E.PopClip();
			E.PushClip(FSlateClippingZone(G.ToPaintGeometry(Misura(120.0 * V, 2.5), FSlateLayoutTransform(Punto(X, Cima)))));
			Immagine(TEXT("Ui_GocciaPiena"), X, Y, 120.0 * V, 142.0 * V, FLinearColor(3.f, 1.7f, 1.f));
			E.PopClip();
		}
		Immagine(TEXT("Ui_GocciaLuce"), X, Y, 120.0 * V, 142.0 * V);
	}
	Pezzo(TEXT("TargaAcqua"), 22, 132);
	Testo(bSecco ? TEXT("A SECCO") : bSete ? TEXT("SETE") : TEXT("ACQUA"), 78, 137, 23, bSete ? NonBasta : Inchiostro, 0.5);
	// a secco: dodici lampadine che si spengono, finite quelle si sviene
	if (bSecco) for (int32 I = 0; I < 12; ++I)
	{
		const bool bAccesa = I < FMath::CeilToInt(12.f * D.RestaDaSveglio());
		const double X = 24.0 + I * 29.5;
		if (bAccesa) Immagine(TEXT("Ui_Luce"), X - 12, -29, 41, 41, Allarme);
		Riquadro(X, -17, 17, 17, bAccesa ? Allarme : Tinta(TEXT("2a1512")), 8.5, 3, Tinta(TEXT("1b2b2b")));
	}
	// addosso
	const int32 Massimo = D.Capienza();
	const float Piena = float(D.TascaPena) / FMath::Max(1, Massimo), Scossa = FMath::Max(0.f, 1.f - D.PienoEta / 0.4f);
	const double Via = 7.0 * Scossa * FMath::Sin(Ora * 40.0);
	const FLinearColor Col = Piena >= 1.f ? Allarme : Piena > 0.8f ? Media : Crema;
	auto Numero = [this](const FString& A, const FString& B, double X, double Y, FLinearColor C) { Testo(A, X, Y, 28, C, 0.0, true); Testo(B, X + Lunga(A, 28) + 5, Y + 5, 22, C.CopyWithNewOpacity(0.75f), 0.0, true); };
	Figura(Raccolta::Contenitore(D.Contenitore).Nome, 144 + Via, 14, 64);
	Numero(Scaffale::Migliaia(D.TascaPena), TEXT("/ ") + Scaffale::Migliaia(Massimo), 214 + Via, 18, Col);
	Tacche(214 + Via, 52, 134, 16, FMath::Clamp(Piena, 0.f, 1.f), 10, Col);
	// la riserva
	Figura(Raccolta::Recipiente(D.Recipiente).Nome, 144, 88, 64, 1.f, D.Recipiente == 0);
	if (D.Recipiente > 0)
	{
		Numero(Dentro(D.Riserva), FString::Printf(TEXT("/ %s l"), *Litri(D.RiservaMassima())), 214, 92, Azzurro);
		Tacche(214, 126, 134, 16, D.Riserva / D.RiservaMassima(), 10, Azzurro);
		Tasto(337, 89, TEXT("F"), 26);
	}
	else Testo(TEXT("niente riserva"), 214, 108, 24, Spento);
	O = FVector2D::ZeroVector; S = 1.0;
	// sopra: che cosa c'e' da raccogliere, e quanto vale quello che si ha
	double X = Scaffale::MargineX;
	auto Dico = [this, &X](const FString& T, FLinearColor C) { const double W = Lunga(T, 23) + 26.0; Striscia(TEXT("Cartellino"), X, 838.0 - (D.RestaDaSveglio() < 1.f ? 12.0 : 0.0), W); Testo(T, X + 13, 844.0 - (D.RestaDaSveglio() < 1.f ? 12.0 : 0.0), 23, C); X += W + 8.0; };
	if (Piena >= 1.f) Dico(TEXT("PIENO: VERSA ALLA MACCHINETTA"), NonBasta);
	else if (const int64 Terra = D.ATerra(false); Terra > 0) Dico(TEXT("A TERRA ") + Scaffale::Migliaia(Terra), Inchiostro);
	if (D.Tasca > D.TascaPena && Piena < 1.f) Dico(TEXT("ADDOSSO VALGONO ") + Scaffale::Migliaia(D.Tasca), Inchiostro);
}

void FScaffale::Barra(bool bInventario)
{
	Pezzo(TEXT("Barra"), 0, 0);
	for (int32 I = 0; I < ADetenuto::Posti; ++I)
	{
		const double X = 14.0 + I * 131.0;
		const FString Nome = D.NelPosto(I);
		const bool bPieno = !Nome.IsEmpty(), bInMano = !bInventario && (D.InUso == I + 1 || (D.bRaccoglie && bPieno && Raccolta::Quale(Nome) > 0));
		const int32 Quanti = bPieno ? D.Quanti(Nome) : 0;
		Pezzo(TEXT("Posto"), X, 12);
		const FBox2D B(FVector2D(X, 12), FVector2D(X + 126, 118));
		if (bInMano) Scelto(B, 8); else if (bInventario && D.bInventario && D.PostoSopra == I) Scelto(B, 8, 0.6f);
		if (bPieno)
		{
			Figura(Nome, X + 15, 14, 98, bInventario && D.Portato == Nome ? 0.25f : Quanti > 0 ? 1.f : 0.3f);
			Testo(FString::Printf(TEXT("×%d"), Quanti), X + 119, 90, 25, Quanti > 0 ? Crema : Allarme, 1.0, true);
		}
		Pezzo(TEXT("TargaPosto"), X + 2, 122);
		Testo(FString::FromInt(I + 1), X + 13, 129, 26, Inchiostro);
		if (bPieno) Durata(X + 34, 133, 80, 16, D.DurataDi(Nome), 8);
	}
}

void FScaffale::Aiuti(double X, double Y, const TArray<FAiuto>& Voci)
{
	for (const FAiuto& A : Voci)
	{
		double Q = X;
		for (const TCHAR* T : A.Tasti) Q += Tasto(Q, Y, T, 28) + 7.0;
		Testo(A.Cosa, Q + 5, Y + 3, 24, Crema, 0.0, true);
		Y += 38.0;
	}
}

void FScaffale::Gioco()
{
	Contatore();
	double Y = 226.0;
	const double DX = Largo - Scaffale::MargineX;
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	if (D.Punture() > 0)
	{
		Striscia(TEXT("Mano"), DX - 292, Y, 292);
		Testo(FString::Printf(TEXT("SPINE NELLA MANO %d"), D.Punture()), DX - 278, Y + 11, 25, NonBasta);
		Tasto(DX - 42, Y + 8, TEXT("Q"), 28);
		Y += 58.0;
	}
	if (D.Perfetti > 0)
	{
		Pezzo(TEXT("Premio"), DX - 264, Y);
		Testo(FString::Printf(TEXT("PREMIO ×%d"), D.Premio()), DX - 248, Y + 17, 34, Premio, 0.0, true);
		// quante ne mancano al prossimo gradino
		const int32 Salto = FMath::Clamp(P->Salto(), 1, 4), Piene = D.Premio() >= P->Tetto() ? Salto : D.Perfetti % P->Salto();
		for (int32 I = 0; I < Salto; ++I)
		{
			const double X = DX - 10.0 - 22.0 * (Salto - I);
			if (I < Piene) Immagine(TEXT("Ui_Luce"), X - 12, Y + 13, 41, 41, Premio);
			Riquadro(X, Y + 25, 17, 17, I < Piene ? Premio : Tinta(TEXT("152c2b")), 8.5, 3, Tinta(TEXT("0f2322")));
		}
	}

	// in alto a sinistra: a che punto e' il rametto, e i tasti
	double Alto = Scaffale::MargineY;
	FString Dove = TEXT("cammina");
	TArray<FAiuto> V;
	if (D.bPannello || D.bTrucchi) {}
	else if (D.bLavora || D.bMano)
	{
		if (const ACactusProva* C = D.bLavora && !D.bMano ? D.CactusAttivo() : nullptr)
		{
			const int32 Z = D.ZonaAttiva(), Restano = C->Rimaste(Z), Tutte = FMath::Max(1, C->Spine.FilterByPredicate([Z](const FSpina& X) { return X.Zona == Z && X.Taglia >= 0; }).Num());
			const FString A = C->SulTronco(Z) ? FString::Printf(TEXT("TRONCO, LATO %d DI %d"), Z - C->Rametti + 1, C->Zone.Num() - C->Rametti) : FString::Printf(TEXT("RAMETTO %d DI %d"), Z + 1, C->Rametti);
			const FString B = Restano > 0 ? FString::Printf(TEXT("restano %d"), Restano) : C->DaBere(Z) ? TEXT("pulito: si beve") : TEXT("asciutto");
			const double W = FMath::Max(300.0, Lunga(A, 26) + Lunga(B, 26) + 74.0);
			Striscia(TEXT("Zona"), Scaffale::MargineX, Alto, W);
			Testo(A, Scaffale::MargineX + 18, Alto + 9, 26, Inchiostro);
			Testo(B, Scaffale::MargineX + W - 18, Alto + 9, 26, Restano > 0 ? NonBasta : AcquaScura, 1.0);
			Tacche(Scaffale::MargineX + 18, Alto + 40, W - 36, 13, 1.f - float(Restano) / Tutte, 16, Tinta(TEXT("79c2ac")));
			Alto += 80.0;
		}
		const bool bPaglia = D.Paglia != EPaglia::Tasca;
		Dove = D.bMano ? TEXT("mano") : bPaglia ? TEXT("paglia") : TEXT("cactus");
		V.Add({ { TEXT("Clic") }, bPaglia && !D.bMano ? TEXT("tieni premuto e rilascia: infila") : TEXT("tieni premuto e rilascia") });
		if (!D.bMano) { V.Add({ { TEXT("A"), TEXT("D") }, TEXT("cambia lato") }); if (!bPaglia) V.Add({ { TEXT("1-5") }, TEXT("attrezzi") }); }
		V.Add({ { TEXT("Q") }, D.bMano ? D.bLavora ? TEXT("torna al cactus") : TEXT("abbassa la mano") : TEXT("la tua mano") });
		if (!D.bMano) V.Add({ { TEXT("Destro") }, TEXT("esci") });
	}
	else
	{
		V.Add({ { TEXT("WASD") }, TEXT("cammina") });
		V.Add({ { TEXT("Clic") }, TEXT("spina, o raccogli da terra") });
		if (D.Punture() > 0) V.Add({ { TEXT("Q") }, TEXT("togli le spine dalla mano") });
		V.Add({ { TEXT("1-5") }, TEXT("attrezzi") });
		if (D.Recipiente > 0) V.Add({ { TEXT("F") }, TEXT("bevi dalla riserva") });
		V.Add({ { TEXT("I") }, TEXT("inventario") });
		V.Add({ { TEXT("R") }, TEXT("le spine ricrescono (prova)") });
		V.Add({ { TEXT("Tab") }, TEXT("numeri (prova)") });
#if !UE_BUILD_SHIPPING
		V.Add({ { TEXT("F6") }, TEXT("trucchi (prova)") });
#endif
	}
	// i tasti si vedono quando cambia cio' che si sta facendo, poi lasciano libero lo schermo
	const double Ora = FPlatformTime::Seconds();
	if (Dove != M.Contesto) { M.Contesto = Dove; M.Da = Ora; }
	Alfa = float(FMath::Clamp(9.0 - (Ora - M.Da), 0.0, 1.0));
	if (Alfa > 0.f && V.Num()) Aiuti(Scaffale::MargineX, Alto, V);
	Alfa = 1.f;

	Acqua();
	O = FVector2D(Largo * 0.5 - 340.0 * Scaffale::Piccola, 1026.0 - 168.0 * Scaffale::Piccola); S = Scaffale::Piccola;
	Barra(false);
	O = FVector2D::ZeroVector; S = 1.0;
}

void FScaffale::Invito(const TCHAR* T, const FString& Cosa)
{
	const FString Tast(T);
	const double KW = Tast.IsEmpty() ? 0.0 : FMath::Max(34.0, Lunga(Tast, 24) + 15.0) + 14.0, W = KW + Lunga(Cosa, 28) + 32.0, X = Largo * 0.5 - W * 0.5, Y = 588.0;
	Striscia(TEXT("Invito"), X, Y, W);
	if (KW > 0.0) Tasto(X + 13, Y + 9, Tast, 34);
	Testo(Cosa, X + 15.0 + KW, Y + 13, 28, Crema, 0.0, true);
}

void FScaffale::Inviti()
{
	if (D.bRaccoglie) { if (D.DaRaccogliere() == 0 && D.FaseRaccolta <= 0.f) Invito(TEXT(""), D.bLontane ? TEXT("Vai verso le altre") : TEXT("Guarda le spine a terra")); }
	else if (D.DaRaccogliere() > 0) { if (D.Spazio() > 0) Invito(TEXT("Clic"), FString::Printf(TEXT("tieni premuto per raccogliere (%d)"), D.DaRaccogliere())); else Invito(TEXT(""), TEXT("Non ci sta altro: versa alla macchinetta")); }
	else if (D.MacchinaVicina()) Invito(TEXT("E"), D.Tasca > 0 ? FString::Printf(TEXT("versa %s e scegli"), *Scaffale::Migliaia(D.Tasca)) : FString(TEXT("guarda la vetrina")));
	else if (D.bLontane) Invito(TEXT(""), TEXT("Avvicinati per raccogliere"));
	else if (D.CactusVicino() && D.Miscela < 0.05f)
	{
		if (D.CactusVicino()->RimasteTotali() > 0) Invito(TEXT("Clic"), D.VuolePinzette() ? TEXT("spina rametti e tronco") : TEXT("spina i rametti"));
		else if (D.Cannucce > 0) Invito(TEXT("Clic"), TEXT("bevi")); else Invito(TEXT(""), TEXT("Pulito: per bere serve una cannuccia"));
	}
	else if (D.MercanteVicino()) Invito(TEXT("E"), TEXT("compra"));
}

void FScaffale::Oggetto(FVector2D P)
{
	const double X = FMath::Clamp(P.X / K + 40.0, 24.0, Largo - 190.0), Y = FMath::Clamp(P.Y / K - 30.0, 330.0, 800.0);
	Striscia(TEXT("Cartellino"), X, Y, 150);
	Testo(TEXT("CANNUCCIA"), X + 75, Y + 6, 23, Inchiostro, 0.5);
	Durata(X + 4, Y + 40, 142, 17, D.Durata(), 10);
}

void FScaffale::Volanti(double Pix)
{
	for (const FScritta& T : D.Scritte)
	{
		const double Q = T.Eta / 1.1, Px = T.Corpo * 1.75;
		Testo(T.Testo, FMath::Clamp(T.Punto.X * Pix / K, 240.0, Largo - 240.0), FMath::Max(150.0, T.Punto.Y * Pix / K - 120.0 - T.Corpo * 1.2 - 72.0 * Q), Px, T.Colore.CopyWithNewOpacity(float(1.0 - Q * Q)), 0.5, false, 3.2 * float(1.0 - Q * Q * 0.8));
	}
}

void FScaffale::Avviso()
{
	if (D.AvvisoEta >= 3.5f || D.Avviso.IsEmpty()) return;
	Alfa = FMath::Clamp(3.5f - D.AvvisoEta, 0.f, 1.f);
	const bool bMerce = D.bMenu || D.bBottega;
	// davanti alla merce sta a sinistra, sopra il cartellino; in gioco in alto al centro
	const double Px = bMerce ? 27.0 : 32.0, Massimo = bMerce ? 500.0 : 1040.0, CX = bMerce ? (D.bMenu ? 385.0 : FMath::Max(330.0, (Largo - 920.0) * 0.5)) : Largo * 0.5;
	const TArray<FString> R = ACapo(D.Avviso, Px, Massimo);
	double W = 0.0;
	for (const FString& T : R) W = FMath::Max(W, Lunga(T, Px));
	W = FMath::Max(W + 92.0, 300.0);
	const double H = R.Num() > 1 ? 104.0 : 64.0, Y = bMerce ? (D.bMenu ? 637.0 - H : 1026.0 - H) : 150.0;
	Striscia(R.Num() > 1 ? TEXT("Avviso2") : TEXT("Avviso"), CX - W * 0.5, Y, W);
	for (int32 I = 0; I < FMath::Min(2, R.Num()); ++I) Testo(R[I], CX, Y + H * 0.5 - Px * 0.5 + (R.Num() > 1 ? (I - 0.5) * Px * 1.2 : 0.0), Px, Inchiostro, 0.5);
	Alfa = 1.f;
}

// ---------------------------------------------------------------- la macchinetta: il cartellino, e la barra

void FScaffale::Macchinetta()
{
	Alfa = FMath::Clamp((D.VistaMenu - 0.8f) / 0.2f, 0.f, 1.f);
	if (Alfa <= 0.f) { Alfa = 1.f; return; }
	Aiuti(Scaffale::MargineX, Scaffale::MargineY, { { { TEXT("WASD") }, TEXT("o clic: scegli") }, { { TEXT("E") }, TEXT("o COMPRA: compra") }, { { TEXT("Destro") }, TEXT("esci") } });
	const FString Nome = D.InVetrina();
	FString A, B;
	if (Scaffale::Testi(Nome, A, B))
	{
		const double X = Scaffale::MargineX, Y = 657.0;
		Pezzo(TEXT("Cartello"), X, Y);
		Testo(Nome.ToUpper(), X + 34, Y + 22, 38, Inchiostro);
		Testo(A, X + 34, Y + 72, 28, Inchiostro);
		Testo(B, X + 34, Y + 106, 28, Inchiostro);
		Riquadro(X + 34, Y + 148, 510, 2, Inchiostro.CopyWithNewOpacity(0.33f));
		FString Stato;
		const EStatoMerce Q = D.StatoVetrina(Stato);
		if (Q == EStatoMerce::Compra) Tasto(X + 34, Y + 160, TEXT("E"), 30);
		else if (Q == EStatoMerce::Chiuso) Immagine(TEXT("Ui_Lucchetto"), X + 34, Y + 156, 28, 34, NonBasta);	// chiaro sul crema sparisce
		else if (Q == EStatoMerce::Manca) Immagine(TEXT("Ui_Spina"), X + 38, Y + 160, 18, 30);
		Testo(Stato, X + (Q == EStatoMerce::Pieno ? 34 : 76), Y + 163, 26, Q == EStatoMerce::Compra ? Buono : Q == EStatoMerce::Pieno ? Inchiostro : NonBasta);
	}
	O = FVector2D(Scaffale::MargineX, 1026.0 - 168.0 * Scaffale::Piccola); S = Scaffale::Piccola;
	Barra(false);
	O = FVector2D::ZeroVector; S = 1.0;
	Alfa = 1.f;
}

// ---------------------------------------------------------------- l'inventario

void FScaffale::Inventario()
{
	const double C = Largo * 0.5, X0 = C + InvX;
	FSlateDrawElement::MakePostProcessBlur(E, ++L, G.ToPaintGeometry(), FVector4f(25.f, 6.f, G.GetLocalSize().X, G.GetLocalSize().Y), 4);
	Riquadro(0, 0, Largo, 1080, FLinearColor(0.002f, 0.006f, 0.006f, 0.68f));
	Pezzo(TEXT("Cornice"), X0, InvY);
	Pezzo(TEXT("Fondo"), X0 + 26, InvY + 26);
	for (int32 R = 0; R < 3; ++R) { Riquadro(X0 + 38, InvY + 258 + R * 230, 1444, 2, Tinta(TEXT("6f9c96"))); Riquadro(X0 + 38, InvY + 260 + R * 230, 1444, 6, Tinta(TEXT("0b1d1d"))); }
	const TArray<FPostoInventario> Posti = Scaffale::Inventario(Largo);
	auto Come = [this](const FString& N) { return N == TEXT("borraccia") ? FString(Raccolta::Recipiente(D.Recipiente).Nome) : N; };	// quel posto mostra il recipiente che si ha
	Fila(Largo, [this](const FGruppo& R, double X, double Y) { Pezzo(TEXT("Gruppo"), X, Y); Girato(R.Nome, X + 19, Y + 106, 23, Inchiostro); }, [](const TCHAR*, FBox2D, int32) {});
	for (const FPostoInventario& P : Posti)
	{
		const FString Nome(P.Oggetto);
		const FString Vista = Come(Nome);
		const bool bHo = D.Possiede(Nome), bSopra = D.Indicato == Nome;
		const FVector2D A = P.Dove.Min;
		const double W = P.Dove.GetSize().X, Mezzo = A.X + W * 0.5;
		const FString Coda = FString::FromInt(P.Quanti);
		Pezzo(*(TEXT("Vano") + Coda), A.X, A.Y);
		if (bSopra) Scelto(P.Dove, 8, bHo ? 0.8f : 0.f);
		Figura(Vista, Mezzo - 69, A.Y + 7, 138, D.Portato == Nome ? 0.25f : 1.f, !bHo);
		if (!bHo) { Testo(Nome.ToUpper(), Mezzo, A.Y + 172, 21, Spento, 0.5); continue; }
		Pezzo(*(TEXT("Targa") + Coda), A.X + 4, A.Y + 158);
		Testo(Vista.ToUpper(), Mezzo, A.Y + 163, 22, Inchiostro, 0.5);
		if (Nome == TEXT("borraccia")) { Testo(FString::Printf(TEXT("%s di %s litri"), *Dentro(D.Riserva), *Litri(D.RiservaMassima())), Mezzo, A.Y + 187, 20, AcquaScura, 0.5); Tasto(A.X + 8, A.Y + 8, TEXT("F"), 30); }
		else
		{
			const int32 N = D.Quanti(Nome);
			Durata(Mezzo - 48, A.Y + 190, 96, 14, D.DurataDi(Nome), 10);
			Testo(FString::Printf(TEXT("×%d"), N), A.X + W - 10, A.Y + 120, 28, N > 0 ? Crema : Allarme, 1.0, true);
			if (const int32 I = D.PostoDi(Nome); I >= 0) Tasto(A.X + 8, A.Y + 8, FString::FromInt(I + 1), 30);
		}
	}
	O = FVector2D(C - 340.0, 846.0);
	Barra(true);
	O = FVector2D::ZeroVector;

	// a sinistra: che cos'e'
	Pezzo(TEXT("Scheda"), X0, 858);
	FString A, B;
	if (Scaffale::Testi(Come(D.Indicato), A, B))
	{
		const bool bHo = D.Possiede(D.Indicato);
		const int32 Suo = Raccolta::Quale(D.Indicato), Usa = D.MiglioreRaccolta();	// per raccogliere si usa sempre il migliore
		const FString Migliore = FString::Printf(TEXT("Si usa il migliore: il %s"), *FString(Raccolta::Arnese(Usa).Etichetta).ToLower());
		Testo(Come(D.Indicato).ToUpper(), X0 + 196, 870, 32, Inchiostro, 0.5);
		Testo(A, X0 + 196, 908, 21, Inchiostro, 0.5);
		Testo(B, X0 + 196, 934, 21, Inchiostro, 0.5);
		Testo(!bHo ? TEXT("Si compra alla macchinetta") : Suo > 0 && Suo != Usa ? *Migliore : D.Indicato == TEXT("borraccia") ? TEXT("Non occupa posti nella barra") : D.PostoDi(D.Indicato) >= 0 ? TEXT("Trascinalo via per liberare il posto") : TEXT("Trascina sulla barra, o premi 1-5"), X0 + 196, 967, 21, bHo ? NonBasta : AcquaScura, 0.5);
	}
	else { Testo(TEXT("INVENTARIO"), X0 + 196, 882, 34, Inchiostro, 0.5); Testo(TEXT("Punta un oggetto per sapere cosa fa."), X0 + 196, 926, 22, Inchiostro, 0.5); Testo(TEXT("Trascinalo sulla barra, o premi 1-5"), X0 + 196, 957, 21, NonBasta, 0.5); }
	// a destra: quante spine addosso
	const FContenitore& T = Raccolta::Contenitore(D.Contenitore);
	Pezzo(TEXT("Scheda"), C + 368, 858);
	Figura(T.Nome, C + 384, 872, 112);
	Testo(TEXT("ADDOSSO"), C + 510, 882, 23, NonBasta);
	Testo(FString::Printf(TEXT("%s / %s"), *Scaffale::Migliaia(D.TascaPena), *Scaffale::Migliaia(D.Capienza())), C + 510, 910, 34, Inchiostro);
	Testo(FString::Printf(TEXT("spine: %s"), *FString(T.Detto).ToLower()), C + 510, 952, 22, Inchiostro);
	const double W = Tasto(X0 + 1360, 1022, TEXT("I"), 32);
	Testo(TEXT("chiudi"), X0 + 1372 + W, 1027, 24, Crema, 0.0, true);
	if (!D.Portato.IsEmpty()) if (FVector2D Q; D.Cursore(Q)) Figura(D.Portato, Q.X * Largo - 60, Q.Y * 1080.0 - 66, 120);
}

// ---------------------------------------------------------------- il venditore

void FScaffale::Bottega()
{
	const double X = Largo - 920.0, Y = 60.0;
	Aiuti(Scaffale::MargineX, Scaffale::MargineY, { { { TEXT("WASD") }, TEXT("o clic: scegli") }, { { TEXT("E") }, TEXT("o COMPRA: compra") }, { { TEXT("Destro") }, TEXT("esci") } });
	Pezzo(TEXT("Nero"), X, Y);
	Pezzo(TEXT("NeroTitolo"), X + 44, Y + 28);
	Testo(TEXT("IL VENDITORE"), X + 244, Y + 38, 42, Inchiostro, 0.5);
	Testo(TEXT("SI PAGA IN ACQUA"), X + 244, Y + 84, 23, AcquaScura, 0.5);
	Figura(Raccolta::Recipiente(D.Recipiente).Nome, X + 468, Y + 24, 96, D.Recipiente > 0 ? 1.f : 0.3f);
	if (D.Recipiente > 0)
	{
		const FString H = Dentro(D.Riserva);
		Testo(H, X + 572, Y + 32, 44, Azzurro);
		Testo(FString::Printf(TEXT("/ %s l"), *Litri(D.RiservaMassima())), X + 582 + Lunga(H, 44), Y + 46, 26, Azzurro.CopyWithNewOpacity(0.75f));
		Tacche(X + 572, Y + 86, 208, 22, D.Riserva / D.RiservaMassima(), 20, Azzurro);
	}
	else { Testo(TEXT("Non hai una"), X + 572, Y + 44, 28, Allarme); Testo(TEXT("borraccia"), X + 572, Y + 76, 28, Allarme); }
	Testo(TEXT("PORTARE LE SPINE"), X + 44, Y + 134, 24, Crema);
	Testo(TEXT("TENERE L'ACQUA"), X + 44, Y + 404, 24, Crema);
	const FLinearColor Verde = Tinta(TEXT("4c6b3a"));
	for (int32 I = 0; I < ADetenuto::VociBottega; ++I)
	{
		const bool bAcqua = I >= 4, bMio = D.SuaVoce(I), bSua = bAcqua ? I - 3 == D.Recipiente : I + 1 == D.Contenitore, bAltrove = I == 4 && !bMio, bChiuso = !bMio && !bAltrove && !D.TocchiVoce(I);
		const FContenitore& C = Raccolta::Contenitore(I + 1);
		const FRecipiente& R = Raccolta::Recipiente(I - 3);
		const FVector2D A = Scaffale::Merce(I, Largo).Min;
		Pezzo(TEXT("NeroMerce"), A.X, A.Y);
		if (I == D.VoceBottega) Scelto(FBox2D(A, A + FVector2D(176, 136)), 10, 0.45f);
		Figura(bAcqua ? R.Nome : C.Nome, A.X + 26, A.Y + 6, 124, bChiuso ? 0.45f : bMio && !bSua ? 0.6f : 1.f);
		if (bChiuso) Immagine(TEXT("Ui_Lucchetto"), A.X + 138, A.Y + 8, 30, 36);
		Pezzo(TEXT("NeroNome"), A.X, A.Y + 142);
		Testo(FString(bAcqua ? R.Detto : C.Detto).ToUpper(), A.X + 11, A.Y + 148, 25, Inchiostro);
		if (bMio) Testo(!bSua ? bAcqua && R.bLei ? TEXT("SUPERATA") : TEXT("SUPERATO") : bAcqua ? TEXT("IN USO") : TEXT("ADDOSSO"), A.X + 11, A.Y + 187, 22, Verde);
		else if (bAltrove) Testo(TEXT("alla macchinetta"), A.X + 11, A.Y + 188, 21, NonBasta);
		else
		{
			Testo(bAcqua ? FString::Printf(TEXT("%s litri"), *Litri(R.Tiene)) : Scaffale::Migliaia(C.Tiene) + TEXT(" spine"), A.X + 11, A.Y + 189, 19, Inchiostro);
			Testo(Litri(D.CostoVoce(I)) + TEXT(" l"), A.X + 166, A.Y + 180, 29, D.Riserva + 0.001f >= D.CostoVoce(I) && !bChiuso ? AcquaScura : NonBasta, 1.0);
		}
	}
	Testo(TEXT("CHIAMARE"), X + 44, Y + 688, 24, Crema);
	Testo(TEXT("TENERE LONTANO"), X + 418, Y + 688, 24, Crema);
	for (int32 I = 0; I < 4; ++I) { const double Q = X + 44 + I * 185 + (I > 1 ? 4 : 0); Pezzo(TEXT("NeroPiccolo"), Q, Y + 718); Testo(TEXT("?"), Q + 88, Y + 744, 40, Tinta(TEXT("7d7a74")), 0.5); }
	// in fondo: la merce scelta e il pulsante
	Pezzo(TEXT("Acciaio"), X + 44, Y + 836);
	const bool bSi = D.SiCompra();
	Testo(FString(D.VoceBottega < 4 ? Raccolta::Contenitore(D.VoceBottega + 1).Detto : Raccolta::Recipiente(D.VoceBottega - 3).Detto).ToUpper(), X + 84, Y + 848, 30, Acciaio);
	const TArray<FString> R = ACapo(D.ConsiglioBottega(), 21, bSi ? 400 : 640);
	for (int32 I = 0; I < FMath::Min(2, R.Num()); ++I) Testo(R[I], X + 84, Y + (R.Num() > 1 ? 879 : 888) + I * 23, 21, Acciaio);
	if (bSi) { Tasto(X + 498, Y + 866, TEXT("E"), 32); Immagine(TEXT("Ui_Compra"), X + 532, Y + 844, 222, 82); Testo(TEXT("COMPRA"), X + 643, Y + 864, 38, Inchiostro, 0.5); }
}

void FScaffale::Svenuto(float Si)
{
	Alfa = Si;
	const double X = Largo * 0.5;
	Pezzo(TEXT("Svenuto"), X - 400, 420);
	Testo(TEXT("SEI SVENUTO"), X, 452, 74, Inchiostro, 0.5);
	Testo(D.PersoSvenendo > 0 ? FString::Printf(TEXT("Hai perso le spine che avevi addosso: %s"), *Scaffale::Migliaia(D.PersoSvenendo)) : FString(TEXT("Addosso non avevi spine: non hai perso niente")), X, 548, 34, D.PersoSvenendo > 0 ? NonBasta : Inchiostro, 0.5);
	Alfa = 1.f;
}

void FScaffale::Freccia() { if (FVector2D Q; D.Cursore(Q)) Immagine(TEXT("Ui_Freccia"), Q.X * Largo - 4, Q.Y * 1080.0 - 3, 40, 50); }
