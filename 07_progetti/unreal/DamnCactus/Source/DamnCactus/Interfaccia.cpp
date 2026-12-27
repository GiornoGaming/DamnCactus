#include "Interfaccia.h"
#include "Detenuto.h"
#include "ParametriSpina.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"

namespace
{
	const FLinearColor Arancio(1.f, 0.33f, 0.02f), Panna(1.f, 0.95f, 0.85f), Scuro(0.02f, 0.015f, 0.01f), Rosso(0.9f, 0.05f, 0.02f), Verde(0.45f, 1.f, 0.45f), Oro(1.f, 0.8f, 0.2f);

	/** Penna: disegna nelle coordinate della finestra, con misure pensate per 900 punti di altezza */
	struct FPenna
	{
		FSlateWindowElementList& E;
		const FGeometry& G;
		int32& L;
		float U;

		void Riquadro(FVector2D P, FVector2D D, FLinearColor C)
		{
			FSlateDrawElement::MakeBox(E, L, G.ToPaintGeometry(FVector2f(D), FSlateLayoutTransform(FVector2f(P))), FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, C);
		}
		/** Bordo sfumato tutt'attorno */
		void Bordo(FVector2D Dim, float Spesso, FLinearColor C)
		{
			const FLinearColor Z = C.CopyWithNewOpacity(0.f);
			auto Lato = [&](FVector2D P, FVector2D D, FLinearColor A, FLinearColor B, EOrientation O)
			{
				TArray<FSlateGradientStop> S = { FSlateGradientStop(FVector2D::ZeroVector, A), FSlateGradientStop(D, B) };
				FSlateDrawElement::MakeGradient(E, L, G.ToPaintGeometry(FVector2f(D), FSlateLayoutTransform(FVector2f(P))), S, O, ESlateDrawEffect::None);
			};
			Lato({ 0, 0 }, { Spesso, Dim.Y }, C, Z, Orient_Vertical);
			Lato({ Dim.X - Spesso, 0 }, { Spesso, Dim.Y }, Z, C, Orient_Vertical);
			Lato({ 0, 0 }, { Dim.X, Spesso }, C, Z, Orient_Horizontal);
			Lato({ 0, Dim.Y - Spesso }, { Dim.X, Spesso }, Z, C, Orient_Horizontal);
		}
		/** Arco dalle ore 12 in senso orario; Da e A in parti di giro */
		void Arco(FVector2D P, float R, float Da, float A, float Spesso, FLinearColor C)
		{
			if (A - Da < 0.002f) return;
			TArray<FVector2f> V;
			const int32 N = FMath::Max(3, FMath::CeilToInt((A - Da) * 90.f));
			for (int32 I = 0; I <= N; ++I)
			{
				const float T = 2.f * PI * FMath::Lerp(Da, A, float(I) / N);
				V.Add(FVector2f(P.X + FMath::Sin(T) * R, P.Y - FMath::Cos(T) * R));
			}
			FSlateDrawElement::MakeLines(E, L, G.ToPaintGeometry(), V, ESlateDrawEffect::None, C, true, Spesso);
		}
		/** Allineamento: 0 sinistra, 0.5 centro, 1 destra */
		void Testo(const FString& T, FVector2D P, float Corpo, FLinearColor C, float Allinea = 0.f, bool bForte = true)
		{
			const FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle(bForte ? "Bold" : "Regular", FMath::Max(6, FMath::RoundToInt(Corpo * U)));
			const FVector2D D(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F));
			P.X -= D.X * Allinea;
			const FVector2f S(1.5f * U, 1.5f * U);
			FSlateDrawElement::MakeText(E, L, G.ToPaintGeometry(FVector2f(D), FSlateLayoutTransform(FVector2f(P) + S)), T, F, ESlateDrawEffect::None, FLinearColor(0, 0, 0, 0.6f * C.A));
			FSlateDrawElement::MakeText(E, L + 1, G.ToPaintGeometry(FVector2f(D), FSlateLayoutTransform(FVector2f(P))), T, F, ESlateDrawEffect::None, C);
		}
	};

	FString Migliaia(int64 N)
	{
		FString S = FString::Printf(TEXT("%lld"), N);
		for (int32 I = S.Len() - 3; I > 0; I -= 3) S.InsertAt(I, TEXT("."));
		return S;
	}
}

void SInterfaccia::Construct(const FArguments& Args)
{
	Detenuto = Args._Detenuto;
	ForceVolatile(true);	// si ridisegna a ogni fotogramma
	SetVisibility(EVisibility::HitTestInvisible);
}

int32 SInterfaccia::OnPaint(const FPaintArgs&, const FGeometry& G, const FSlateRect&, FSlateWindowElementList& Fuori, int32 Livello, const FWidgetStyle&, bool) const
{
	const ADetenuto* D = Detenuto.Get();
	const APlayerController* PC = D ? Cast<APlayerController>(D->GetController()) : nullptr;
	if (!PC) return Livello;
	const UParametriSpina* P = GetDefault<UParametriSpina>();
	const FVector2D Dim(G.GetLocalSize());
	int32 VL = 1, VA = 1;
	PC->GetViewportSize(VL, VA);
	const float Pix = Dim.Y / FMath::Max(1, VA);	// da pixel del gioco a punti dell'interfaccia
	FPenna N{ Fuori, G, Livello, float(Dim.Y / 900.f) };
	const float U = N.U;

	if (D->Dolore > 0.f) N.Riquadro(FVector2D::ZeroVector, Dim, Rosso.CopyWithNewOpacity(0.5f * D->Dolore * D->Dolore));
	++Livello;
	// bordo rosso finche' hai spine nella mano, che pulsa; bordo d'oro quando il premio e' alto
	const float Batte = 0.75f + 0.25f * FMath::Sin(FPlatformTime::Seconds() * 6.0);
	if (D->Punture() > 0) N.Bordo(Dim, 130 * U, Rosso.CopyWithNewOpacity(FMath::Min(0.85f, 0.16f + 0.13f * D->Punture()) * Batte));
	else if (D->bLavora && D->Premio() > 1) N.Bordo(Dim, 90 * U, Oro.CopyWithNewOpacity(0.1f * D->Premio()));
	++Livello;

	// la pena
	N.Testo(Migliaia(FMath::Max<int64>(0, 1000000 - D->Contate)), FVector2D(Dim.X - 36 * U, 24 * U), 34, Arancio, 1.f);
	Livello += 2;
	N.Testo(TEXT("spine alla libertà"), FVector2D(Dim.X - 36 * U, 76 * U), 13, Panna, 1.f, false);
	Livello += 2;
	N.Testo(FString::Printf(TEXT("Tolte: %s"), *Migliaia(D->Contate)), FVector2D(Dim.X - 36 * U, 100 * U), 16, Panna, 1.f);
	Livello += 2;
	if (D->Perfetti > 0)
	{
		N.Testo(FString::Printf(TEXT("PREMIO x%d"), D->Premio()), FVector2D(Dim.X - 36 * U, 180 * U), 26 + 3 * D->Premio(), Oro, 1.f);
		Livello += 2;
		// quante ne mancano al prossimo gradino
		const int32 Salto = P->Salto();
		const int32 Piene = D->Premio() >= P->Tetto() ? Salto : D->Perfetti % Salto;
		for (int32 I = 0; I < Salto; ++I)
		{
			N.Riquadro(FVector2D(Dim.X - (36 + 26 * (Salto - I)) * U, 168 * U), FVector2D(22, 7) * U, I < Piene ? Oro : Scuro.CopyWithNewOpacity(0.5f));
		}
		++Livello;
	}
	if (D->Punture() > 0)
	{
		N.Testo(FString::Printf(TEXT("Spine nella mano: %d   (Q)"), D->Punture()), FVector2D(Dim.X - 36 * U, 128 * U), 18, FLinearColor(1.f, 0.3f, 0.2f), 1.f);
		Livello += 2;
	}

	// il cerchio, sulla spina scelta
	const FSpina* S = D->Scelta();
	FVector2D C;
	if (D->Gesti() && S && D->Inquadrata() && D->PuntoSpina(*S, C))
	{
		C *= Pix;
		const float R = P->RaggioCerchio * U * (S->Taglia == 0 ? 0.8f : S->Taglia == 1 ? 1.f : 1.3f);
		const float Meta = D->ZonaOra(*S) * 0.5f, Perf = Meta * P->PartePerfetta;
		const float A = D->bPreme ? 1.f : 0.45f;
		const bool bDentro = D->bPreme && FMath::Abs(D->Riempito - S->Centro) <= Meta;
		const bool bOltre = D->bPreme && D->Riempito > S->Centro + Meta;
		N.Arco(C, R, 0.f, 1.f, 15 * U, Scuro.CopyWithNewOpacity(0.55f * A)); ++Livello;
		N.Arco(C, R, S->Centro - Meta, FMath::Min(1.f, S->Centro + Meta), 11 * U, FLinearColor(0.55f, 0.85f, 0.5f, 0.95f * A)); ++Livello;
		N.Arco(C, R, S->Centro - Perf, FMath::Min(1.f, S->Centro + Perf), 11 * U, FLinearColor(1.f, 1.f, 0.85f, A)); ++Livello;
		if (D->bPreme)
		{
			const FLinearColor Col = bOltre ? Rosso : bDentro ? FLinearColor::White : Arancio;
			N.Arco(C, R, 0.f, D->Riempito, 6 * U, Col); ++Livello;
			const float T = 2.f * PI * D->Riempito;		// la lancetta
			const FVector2D V(FMath::Sin(T), -FMath::Cos(T));
			TArray<FVector2f> Linea = { FVector2f(C + V * (R - 12 * U)), FVector2f(C + V * (R + 12 * U)) };
			FSlateDrawElement::MakeLines(Fuori, Livello, G.ToPaintGeometry(), Linea, ESlateDrawEffect::None, FLinearColor::White, true, 4 * U); ++Livello;
		}
	}

	// puntatore
	float MX = 0.f, MY = 0.f;
	if (D->Gesti() && !D->bPreme && PC->GetMousePosition(MX, MY))
	{
		N.Arco(FVector2D(MX, MY) * Pix, 4 * U, 0.f, 1.f, 3 * U, Panna); ++Livello;
	}
	else if (!D->Gesti())
	{
		N.Arco(Dim * 0.5, 3 * U, 0.f, 1.f, 2.5f * U, Panna.CopyWithNewOpacity(D->CactusVicino() ? 1.f : 0.4f)); ++Livello;
		if (D->CactusVicino() && D->Miscela < 0.05f) { N.Testo(TEXT("Clicca per spinare i rametti"), Dim * 0.5 + FVector2D(0, 26 * U), 17, Panna, 0.5f); Livello += 2; }
		else if (D->MercanteVicino()) { N.Testo(TEXT("E per comprare"), Dim * 0.5 + FVector2D(0, 26 * U), 17, Panna, 0.5f); Livello += 2; }
	}

	for (const FScoppio& B : D->Scoppi)
	{
		const float K = B.Eta / 0.55f, Fuga = 1.f - FMath::Square(1.f - K);
		const FLinearColor Col = B.Colore.CopyWithNewOpacity(1.f - K);
		const FVector2D O = B.Punto * Pix;
		N.Arco(O, (55.f + 110.f * B.Forza * Fuga) * U, 0.f, 1.f, 9 * U * (1.f - K) + 1.f, Col);
		const int32 Raggi = 8 + FMath::RoundToInt(6 * B.Forza);
		for (int32 I = 0; I < Raggi; ++I)
		{
			const float T = 2.f * PI * I / Raggi + B.Forza;
			const FVector2D V(FMath::Sin(T), -FMath::Cos(T));
			TArray<FVector2f> Linea = { FVector2f(O + V * (60.f + 120.f * B.Forza * Fuga) * U), FVector2f(O + V * (80.f + 190.f * B.Forza * Fuga) * U) };
			FSlateDrawElement::MakeLines(Fuori, Livello, G.ToPaintGeometry(), Linea, ESlateDrawEffect::None, Col, true, 5 * U);
		}
		++Livello;
	}
	for (const FScritta& T : D->Scritte)
	{
		const float K = T.Eta / 1.1f;
		N.Testo(T.Testo, FVector2D(FMath::Clamp(T.Punto.X * Pix, 200.0 * U, Dim.X - 200.0 * U), FMath::Max(150.0 * U, T.Punto.Y * Pix + (-100.f - T.Corpo - 60.f * K) * U)), T.Corpo, T.Colore.CopyWithNewOpacity(1.f - K * K), 0.5f);
		Livello += 2;
	}
	if (D->AvvisoEta < 3.5f)
	{
		N.Testo(D->Avviso, FVector2D(Dim.X * 0.5, Dim.Y * 0.1), 22, Panna.CopyWithNewOpacity(FMath::Clamp(3.5f - D->AvvisoEta, 0.f, 1.f)), 0.5f);
		Livello += 2;
	}

	// comandi
	FString Guida = TEXT("WASD cammina   Mouse guarda   Clic scegli il cactus   R fa ricrescere le spine   Tab numeri");
	if (!D->Gesti() && D->Punture() > 0) Guida = TEXT("WASD cammina   Mouse guarda   Clic scegli il cactus   Q togli le spine dalla mano   Tab numeri");
	if (!D->bLavora && D->bMano) Guida = TEXT("Tieni premuto e rilascia   WASD cammina   Q abbassa la mano");
	if (D->bLavora)
	{
		Guida = D->bMano ? TEXT("Tieni premuto e rilascia   Q torna al cactus") : TEXT("Tieni premuto e rilascia   A / D cambia rametto   Q la tua mano   Tasto destro esci   Tab numeri");
		if (const ACactusProva* K = D->CactusAttivo())
		{
			N.Testo(FString::Printf(TEXT("Rametto %d di %d   spine rimaste: %d"), D->ZonaAttiva() + 1, K->Zone.Num(), K->Rimaste(D->ZonaAttiva())), FVector2D(36 * U, 28 * U), 17, Panna);
			Livello += 2;
		}
	}
	N.Testo(Guida, FVector2D(Dim.X * 0.5, Dim.Y - 44 * U), 13, Panna.CopyWithNewOpacity(0.85f), 0.5f, false);
	Livello += 2;

	if (D->bPannello)
	{
		const TArray<UParametriSpina::FVoce>& V = UParametriSpina::Voci();
		const FVector2D O(36 * U, 76 * U);
		N.Riquadro(O, FVector2D(430 * U, (150 + V.Num() * 27) * U), Scuro.CopyWithNewOpacity(0.82f)); ++Livello;
		N.Testo(TEXT("I numeri del gesto"), O + FVector2D(18, 12) * U, 17, Arancio);
		N.Testo(TEXT("Frecce: scegli e cambia.  Tab: chiudi e salva"), O + FVector2D(18, 42) * U, 11, Panna, 0.f, false);
		for (int32 I = 0; I < V.Num(); ++I)
		{
			const FLinearColor Col = I == D->VocePannello ? Oro : Panna;
			const float Y = 70.f + I * 27.f;
			N.Testo(V[I].Nome, O + FVector2D(18, Y) * U, 13, Col, 0.f, I == D->VocePannello);
			N.Testo(FString::Printf(TEXT("%.2f"), P->*(V[I].Campo)), O + FVector2D(412, Y) * U, 13, Col, 1.f);
		}
		const int32 Tot = D->NumPresto + D->NumGiuste + D->NumPerfette + D->NumTardi;
		const float Min = D->SecondiLavoro / 60.f;
		const float Y = 82.f + V.Num() * 27.f;
		N.Testo(FString::Printf(TEXT("Prese %d (perfette %d)   Presto %d   Punture %d"), D->NumGiuste + D->NumPerfette, D->NumPerfette, D->NumPresto, D->NumTardi), O + FVector2D(18, Y) * U, 13, Verde);
		N.Testo(FString::Printf(TEXT("Riuscite %d%%   Spine al minuto %.0f"), Tot ? 100 * (D->NumGiuste + D->NumPerfette) / Tot : 0, Min > 0.05f ? (D->NumGiuste + D->NumPerfette) / Min : 0.f), O + FVector2D(18, Y + 27) * U, 13, Verde);
		Livello += 2;
	}
	return Livello;
}
