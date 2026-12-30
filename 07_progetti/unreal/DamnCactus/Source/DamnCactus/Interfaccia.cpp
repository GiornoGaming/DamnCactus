#include "Interfaccia.h"
#include "Detenuto.h"
#include "ParametriSpina.h"
#include "Raccolta.h"
#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"

namespace
{
	const FLinearColor Arancio(1.f, 0.33f, 0.02f), Panna(1.f, 0.95f, 0.85f), Scuro(0.02f, 0.015f, 0.01f), Rosso(0.9f, 0.05f, 0.02f), Verde(0.45f, 1.f, 0.45f), Oro(1.f, 0.8f, 0.2f);
	// il cerchio: il blu del cielo e il bianco delle nuvole della scena chiave (01_concept/_bibbia), scelto dall'utente il 2026-12-28
	const FLinearColor Notte(0.006f, 0.014f, 0.045f), Cielo(0.030f, 0.210f, 1.f), Nuvola(0.70f, 0.82f, 1.f), Errore(0.55f, 0.012f, 0.012f);

	// il cerchio luminoso: brace, fiamma e bianco caldo del disegno dell'utente (2026-12-29); per bere gli stessi tre toni in azzurro
	const FLinearColor Brace(1.f, 0.19f, 0.01f), Fiamma(1.f, 0.52f, 0.14f), Caldo(1.f, 0.93f, 0.74f), Gelo(0.03f, 0.27f, 1.f), Acqua(0.22f, 0.60f, 1.f);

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
		/** Le palpebre: due fasce nere dall'alto e dal basso, col bordo morbido. Chiuse = 1 */
		void Palpebre(FVector2D Dim, float Chiuse)
		{
			const float Sfuma = 110.f * U, Alta = FMath::Max(0.f, (Dim.Y * 0.5f + Sfuma) * Chiuse - Sfuma), Resto = FMath::Min(Sfuma, (Dim.Y * 0.5f + Sfuma) * Chiuse);
			const FLinearColor C = FLinearColor::Black, Z = C.CopyWithNewOpacity(0.f);
			auto Fascia = [&](float Y, FLinearColor A, FLinearColor B)
			{
				TArray<FSlateGradientStop> S = { FSlateGradientStop(FVector2D::ZeroVector, A), FSlateGradientStop(FVector2D(Dim.X, Resto), B) };
				FSlateDrawElement::MakeGradient(E, L, G.ToPaintGeometry(FVector2f(Dim.X, Resto), FSlateLayoutTransform(FVector2f(0.f, Y))), S, Orient_Horizontal, ESlateDrawEffect::None);
			};
			if (Alta > 0.f) { Riquadro({ 0, 0 }, { Dim.X, Alta + 1.f }, C); Riquadro({ 0, Dim.Y - Alta - 1.f }, { Dim.X, Alta + 1.f }, C); }
			Fascia(Alta, C, Z);
			Fascia(Dim.Y - Alta - Resto, Z, C);
			++L;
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
		/** Fascia ad arco con i bordi sfumati: Mezza = mezza larghezza piena, Alone = quanto sfuma da ogni lato (e alle due punte).
		    Copre: 1 = vernice, 0 = luce che si somma a quello che c'e' dietro */
		void Fascia(FVector2D P, float R, float Da, float A, float Mezza, float Alone, FLinearColor C, float Copre = 1.f)
		{
			if (A - Da < 0.002f || C.A <= 0.f) return;
			const bool bGiro = A - Da > 0.999f;
			const float Punta = bGiro ? 0.f : Alone / (2.f * PI * FMath::Max(1.f, R));
			TArray<FVector2f> Largo, Lungo;	// scarto e forza: dal niente al pieno al niente
			const int32 Passi = 6;
			for (int32 I = 0; I <= Passi; ++I) { const float K = float(I) / Passi; Largo.Add({ -Mezza - Alone * (1.f - K), K * K }); Lungo.Add({ Da - Punta * (1.f - K), K * K }); }
			if (bGiro) { Lungo.Reset(); Lungo.Add({ Da, 1.f }); }
			const int32 Giri = FMath::Max(2, FMath::CeilToInt((A - Da) * 96.f));
			for (int32 I = 1; I < Giri; ++I) Lungo.Add({ FMath::Lerp(Da, A, float(I) / Giri), 1.f });
			if (bGiro) Lungo.Add({ A, 1.f });
			for (int32 I = Passi; I >= 0; --I) { const float K = float(I) / Passi; Largo.Add({ Mezza + Alone * (1.f - K), K * K }); if (!bGiro) Lungo.Add({ A + Punta * (1.f - K), K * K }); }

			TArray<FSlateVertex> V; TArray<SlateIndex> Tri;
			const FSlateRenderTransform& Giusta = G.GetAccumulatedRenderTransform();
			const int32 W = Largo.Num();
			for (const FVector2f& B : Lungo)
			{
				const float T = 2.f * PI * B.X, Sen = FMath::Sin(T), Cos = FMath::Cos(T);
				for (const FVector2f& D : Largo)
				{
					const float Q = FMath::Max(0.f, R + D.X), Forza = C.A * B.Y * D.Y;
					V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Giusta, FVector2f(P.X + Sen * Q, P.Y - Cos * Q), FVector2f::ZeroVector, FLinearColor(C.R * Forza, C.G * Forza, C.B * Forza, Forza * Copre).ToFColor(true)));
				}
			}
			for (int32 I = 0; I + 1 < Lungo.Num(); ++I) for (int32 J = 0; J + 1 < W; ++J)
			{
				const SlateIndex O = I * W + J;
				Tri.Append({ O, SlateIndex(O + 1), SlateIndex(O + W), SlateIndex(O + 1), SlateIndex(O + W + 1), SlateIndex(O + W) });
			}
			FSlateDrawElement::MakeCustomVerts(E, L, FSlateResourceHandle(), V, Tri, nullptr, 0, 0, ESlateDrawEffect::PreMultipliedAlpha);
			++L;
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
		/** Scritta al centro con un cartellino scuro dietro: si legge anche sopra la vetrina */
		void Cartellino(const FString& T, FVector2D P, float Corpo, FLinearColor C)
		{
			if (T.IsEmpty()) return;
			const FVector2D D(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, FCoreStyle::GetDefaultFontStyle("Bold", FMath::Max(6, FMath::RoundToInt(Corpo * U)))));
			Riquadro(FVector2D(P.X - D.X * 0.5 - 14 * U, P.Y - 3 * U), D + FVector2D(28, 6) * U, Scuro.CopyWithNewOpacity(0.80f * C.A));
			++L;
			Testo(T, P, Corpo, C, 0.5f);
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

	// a gola secca la vista si chiude dai bordi e si riapre, col respiro
	if (D->Annebbia > 0.01f) { N.Bordo(Dim, FMath::Lerp(160.f, 430.f, D->Annebbia) * U, FLinearColor::Black.CopyWithNewOpacity(0.92f * D->Annebbia)); ++Livello; }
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
	if (!D->bMenu) N.Testo(FString::Printf(TEXT("Da spendere: %s"), *Migliaia(D->Monete)), FVector2D(Dim.X - 36 * U, 100 * U), 16, Panna, 1.f);
	Livello += 2;
	if (D->Perfetti > 0 && !D->bBottega)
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

	// l'acqua: una goccia che si svuota. Batte quando hai sete
	{
		const bool bSete = D->Acqua < ADetenuto::Assetato, bSecco = D->RestaDaSveglio() < 1.f;
		const float Botta = P->AcquaPerPuntura > 0.f ? D->Dolore : 0.f;	// una puntura toglie acqua: la goccia sobbalza e si fa rossa
		const float Alta = 84.f * (1.f + 0.22f * Botta) * (bSete ? 1.f + 0.05f * FMath::Sin(FPlatformTime::Seconds() * 7.0) : 1.f);
		const FVector2D O(76.0 * U, Dim.Y - 64.0 * U);	// il fondo della goccia
		// mezza larghezza a una certa altezza (0 = fondo, 1 = punta): tonda sotto, a punta sopra
		auto Mezza = [](float H) { return H < 0.36f ? 0.36f * FMath::Sqrt(FMath::Max(0.f, 1.f - FMath::Square(1.f - H / 0.36f))) : 0.36f * FMath::Pow(FMath::Cos(HALF_PI * (H - 0.36f) / 0.64f), 1.35f); };
		auto Goccia = [&](float Piu, float Fino, FLinearColor C)
		{
			const float A = (Alta + 2.f * Piu) * U, Passo = 1.f;
			for (float Y = 0.f; Y < A * Fino; Y += Passo)
			{
				const float W = Mezza((Y + 0.5f) / A) * A;
				N.Riquadro(FVector2D(O.X - W, O.Y + Piu * U - Y - Passo), FVector2D(2.f * W, Passo + 0.5f), C);
			}
			++Livello;
		};
		Goccia(4.f + 3.f * Botta, 1.f, FMath::Lerp(bSete ? FLinearColor(1.f, 0.35f, 0.25f) : Nuvola, FLinearColor(1.f, 0.10f, 0.05f), FMath::Min(1.f, 1.6f * Botta)));
		Goccia(0.f, 1.f, Notte);
		Goccia(0.f, D->Acqua, Cielo);
		// il riflesso
		N.Riquadro(O + FVector2D(-17, -34) * U, FVector2D(5, 16) * U, Nuvola.CopyWithNewOpacity(D->Acqua > 0.42f ? 0.85f : 0.2f)); ++Livello;
		// a secco il giro attorno alla goccia si accorcia: finito quello si sviene
		if (bSecco)
		{
			const FVector2D Centro(O.X, O.Y - 36.0 * U);
			N.Arco(Centro, 58 * U, 0.f, 1.f, 9 * U, Notte.CopyWithNewOpacity(0.7f)); ++Livello;
			N.Arco(Centro, 58 * U, 1.f - D->RestaDaSveglio(), 1.f, 6 * U, FLinearColor(1.f, 0.16f, 0.08f)); ++Livello;
		}
		N.Testo(bSecco ? TEXT("Gola secca") : bSete ? TEXT("Hai sete") : TEXT("Acqua"), FVector2D(O.X, O.Y + (bSecco ? 26 : 10) * U), 14, bSete ? FLinearColor(1.f, 0.45f, 0.35f) : Panna, 0.5f);
		Livello += 2;
	}

	// una figurina, tutta colorata o spenta
	auto Figurina = [&](const FString& Nome, FVector2D O, float Lato, float Chiara)
	{
		const TObjectPtr<UTexture2D>* T = D->Figurine.Find(Nome);
		if (!T) return;
		TSharedPtr<FSlateBrush>& B = Figure.FindOrAdd(Nome);
		if (!B) { B = MakeShared<FSlateBrush>(); B->SetResourceObject(T->Get()); B->ImageSize = FVector2D(256, 256); B->DrawAs = ESlateBrushDrawType::Image; }
		FSlateDrawElement::MakeBox(Fuori, Livello, G.ToPaintGeometry(FVector2f(FVector2D(Lato, Lato) * U), FSlateLayoutTransform(FVector2f(O))), B.Get(), ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, Chiara));
		++Livello;
	};
	// accanto all'acqua: quante spine si hanno addosso e quante ce ne stanno; sotto, la borraccia
	if (!D->bMenu)
	{
		auto Riserva = [&](const FString& Nome, const FString& Scritta, float Piena, FLinearColor Col, FVector2D O, float Scossa)
		{
			O.X += 7.0 * U * Scossa * FMath::Sin(FPlatformTime::Seconds() * 40.0);
			N.Riquadro(O, FVector2D(206, 56) * U, Scuro.CopyWithNewOpacity(0.55f)); ++Livello;
			Figurina(Nome, O + FVector2D(5, 4) * U, 48.f, 1.f);
			N.Testo(Scritta, O + FVector2D(60, 5) * U, 15, Col);
			Livello += 2;
			N.Riquadro(O + FVector2D(60, 36) * U, FVector2D(136, 10) * U, Notte); ++Livello;
			N.Riquadro(O + FVector2D(60, 36) * U, FVector2D(136.0 * FMath::Clamp(Piena, 0.f, 1.f), 10) * U, Col); ++Livello;
		};
		const int32 Massimo = D->Capienza();
		const float Piena = float(D->TascaPena) / Massimo, Scossa = FMath::Max(0.f, 1.f - D->PienoEta / 0.4f);
		const FVector2D O(142.0 * U, Dim.Y - (D->bBorraccia ? 180.0 : 118.0) * U);
		Riserva(Raccolta::Contenitore(D->Contenitore).Nome, FString::Printf(TEXT("%s / %s"), *Migliaia(D->TascaPena), *Migliaia(Massimo)), Piena, Piena >= 1.f ? FLinearColor(1.f, 0.35f, 0.25f) : Piena > 0.8f ? Oro : Panna, O, Scossa);
		if (D->bBorraccia) Riserva(TEXT("borraccia"), FString::Printf(TEXT("%.1f / %.0f litri"), D->Riserva, D->RiservaMassima()).Replace(TEXT(".0"), TEXT("")).Replace(TEXT("."), TEXT(",")), D->Riserva / D->RiservaMassima(), Cielo, O + FVector2D(0, 62) * U, 0.f);
		FString Sopra;
		if (Piena >= 1.f) Sopra = TEXT("Pieno: versa alla macchinetta");
		else if (const int64 Terra = D->ATerra(false); Terra > 0) Sopra = FString::Printf(TEXT("A terra: %s"), *Migliaia(Terra));
		if (D->Tasca > D->TascaPena && Piena < 1.f) Sopra += FString::Printf(TEXT("%sAddosso valgono %s"), Sopra.IsEmpty() ? TEXT("") : TEXT("   "), *Migliaia(D->Tasca));
		N.Testo(Sopra, O - FVector2D(0, 26) * U, 14, Piena >= 1.f ? FLinearColor(1.f, 0.45f, 0.35f) : Panna);
		Livello += 2;
	}

	// la barra: cinque posti, tasti da 1 a 5, la durata sopra ogni oggetto
	if (!D->bMenu && !D->bBottega)
	{
		const float Lato = 70.f, Fra = 8.f, Tutta = ADetenuto::Posti * (Lato + Fra) - Fra;
		for (int32 I = 0; I < ADetenuto::Posti; ++I)
		{
			const FVector2D O(Dim.X * 0.5 + (I * (Lato + Fra) - Tutta * 0.5f) * U, Dim.Y - 126.0 * U);
			const bool bPieno = D->Barra.IsValidIndex(I), bInMano = D->InUso == I + 1 || (D->bRaccoglie && bPieno && Raccolta::Quale(D->Barra[I]) > 0);
			const int32 Quanti = bPieno ? D->Quanti(D->Barra[I]) : 0;
			if (bInMano) { N.Riquadro(O - FVector2D(3, 3) * U, FVector2D(Lato + 6, Lato + 6) * U, Fiamma); ++Livello; }
			N.Riquadro(O, FVector2D(Lato, Lato) * U, (bInMano ? FLinearColor(0.10f, 0.045f, 0.015f) : Scuro).CopyWithNewOpacity(bInMano ? 0.92f : bPieno ? 0.62f : 0.34f)); ++Livello;
			if (bPieno)
			{
				Figurina(D->Barra[I], O + FVector2D(5, 5) * U, Lato - 10.f, Quanti > 0 ? 1.f : 0.25f);
				// la durata di quello aperto; sotto un quinto lampeggia
				const float Resta = D->DurataDi(D->Barra[I]);
				const FVector2D L(Lato * U, 8.0 * U), Q = O - FVector2D(0, 15) * U;
				const bool bPoco = Quanti > 0 && Resta <= 0.2f && FMath::Fmod(FPlatformTime::Seconds() * 2.5, 1.0) > 0.5;
				N.Riquadro(Q - FVector2D(2, 2) * U, L + FVector2D(4, 4) * U, Nuvola.CopyWithNewOpacity(Quanti > 0 ? 0.85f : 0.3f)); ++Livello;
				N.Riquadro(Q, L, Notte); ++Livello;
				if (!bPoco) N.Riquadro(Q, FVector2D(L.X * Resta, L.Y), Resta > 0.5f ? Verde : Resta > 0.2f ? Oro : Rosso);
				++Livello;
				N.Testo(FString::Printf(TEXT("x%d"), Quanti), O + FVector2D(Lato - 6, Lato - 25) * U, 13, Quanti > 0 ? Panna : FLinearColor(1.f, 0.45f, 0.35f), 1.f);
			}
			N.Testo(FString::FromInt(I + 1), O + FVector2D(6, 3) * U, 12, Panna.CopyWithNewOpacity(bPieno ? 1.f : 0.45f));
			Livello += 2;
		}
	}

	// la durata, accanto all'oggetto in mano: come i punti vita
	FVector2D Qui;
	if (D->PuntoOggetto(Qui))
	{
		const float Resta = D->Durata();
		const FVector2D Lunga(120 * U, 13 * U), O(FMath::Clamp(Qui.X * Pix + 34 * U, 20.0 * U, Dim.X - 160.0 * U), FMath::Clamp(Qui.Y * Pix - 8 * U, 130.0 * U, Dim.Y - 150.0 * U));
		N.Riquadro(O - FVector2D(3, 3) * U, Lunga + FVector2D(6, 6) * U, Nuvola.CopyWithNewOpacity(0.85f)); ++Livello;
		N.Riquadro(O, Lunga, Notte); ++Livello;
		N.Riquadro(O, FVector2D(Lunga.X * Resta, Lunga.Y), Resta > 0.5f ? Verde : Resta > 0.2f ? Oro : Rosso); ++Livello;
		N.Testo(TEXT("Cannuccia"), O + FVector2D(0, -27 * U), 13, Panna);
		Livello += 2;
	}

	// il cerchio, sulla spina scelta
	const FSpina* S = D->Scelta();
	FVector2D C;
	if (D->Gesti() && S && D->Inquadrata() && D->PuntoSpina(*S, C))
	{
		C *= Pix;
		if (!D->bMano) C += FVector2D(FMath::Sin(FPlatformTime::Seconds() * 29.0), FMath::Sin(FPlatformTime::Seconds() * 35.0 + 1.0)) * (D->bPreme ? 2.6f : 1.2f) * D->Tremore * P->CerchioIrregolare * U;	// trema con la mano
		const float R = P->RaggioCerchio * U * (S->Taglia == 0 ? 0.8f : S->Taglia == 1 ? 1.f : 1.3f);
		const float Meta = D->ZonaOra(*S) * 0.5f, Perf = Meta * P->PartePerfetta;
		const float A = D->bPreme ? 1.f : 0.7f;
		const bool bDentro = D->bPreme && FMath::Abs(D->Riempito - S->Centro) <= Meta;
		const bool bOltre = D->bPreme && D->Riempito > S->Centro + Meta;
		if (P->CerchioLuminoso >= 0.5f)
		{
			// due fili sottili, la zona buona accesa in mezzo, la parte gia' percorsa piu' tenue, una tacca bianca per lancetta
			const bool bBere = S->bTolta;
			const FLinearColor Fondo = bOltre ? Errore : bBere ? Gelo : Brace, Medio = bOltre ? FLinearColor(1.f, 0.06f, 0.04f) : bBere ? Acqua : Fiamma, Vivo = bBere ? Nuvola : Caldo;
			const float Fino = FMath::Min(1.f, S->Centro + Meta), Largo = (bDentro ? 10.f : 8.f) * U, Respiro = bDentro ? 1.f : 0.72f;
			const float Fatto = FMath::Min(D->Riempito, bOltre ? 1.f : S->Centro - Meta);
			N.Fascia(C, R, 0.f, 1.f, 8.f * U, 8.f * U, Notte.CopyWithNewOpacity(0.22f * A));	// un velo scuro: senza, sulla sabbia chiara i fili spariscono
			N.Fascia(C, R, 0.f, 1.f, 8.f * U, 6.f * U, Fondo.CopyWithNewOpacity(0.08f * A), 0.8f);
			for (const float Q : { -9.f, 9.f })
			{
				N.Fascia(C, R + Q * U, 0.f, 1.f, 0.8f * U, 3.f * U, Fondo.CopyWithNewOpacity(0.20f * A), 0.6f);
				N.Fascia(C, R + Q * U, 0.f, 1.f, 0.7f * U, 1.1f * U, Medio.CopyWithNewOpacity(A));
			}
			if (D->bPreme)
			{
				// la strada fatta: chiara verso fuori, brace verso dentro
				N.Fascia(C, R + 3.f * U, 0.f, Fatto, 4.f * U, 6.f * U, Fondo.CopyWithNewOpacity(0.22f), 0.6f);
				N.Fascia(C, R + 4.5f * U, 0.f, Fatto, 3.2f * U, 2.f * U, FMath::Lerp(Medio, Vivo, bOltre ? 0.15f : 0.62f));
			}
			N.Fascia(C, R, S->Centro - Meta, Fino, Largo, (bDentro ? 13.f : 9.f) * U, Fondo.CopyWithNewOpacity(0.45f * Respiro * A), 0.6f);
			N.Fascia(C, R, S->Centro - Meta, Fino, Largo, 1.5f * U, FMath::Lerp(Medio, Vivo, 0.28f).CopyWithNewOpacity(FMath::Min(1.f, 1.35f * A)));
			N.Fascia(C, R, S->Centro - Perf, FMath::Min(1.f, S->Centro + Perf), Largo, 6.f * U, Medio.CopyWithNewOpacity(0.15f * Respiro * A), 0.2f);
			N.Fascia(C, R, S->Centro - Perf, FMath::Min(1.f, S->Centro + Perf), Largo, 1.5f * U, Vivo.CopyWithNewOpacity(FMath::Min(1.f, 1.35f * A)));
			if (D->bPreme)
			{
				const float T = D->Riempito, Giro = 2.f * PI * R;
				N.Fascia(C, R, T - 1.f * U / Giro, T + 1.f * U / Giro, 15.f * U, 4.f * U, Medio.CopyWithNewOpacity(0.20f), 0.4f);
				N.Fascia(C, R, T - 2.2f * U / Giro, T + 2.2f * U / Giro, 14.f * U, 1.2f * U, bOltre ? Medio : FLinearColor(1.f, 0.98f, 0.94f));
			}
		}
		else
		{
			// pista scura, zona buona, centro perfetto; la zona si gonfia un poco quando la lancetta c'e' dentro
			const float Zona = bDentro ? 15.f : 10.f;
			N.Arco(C, R, 0.f, 1.f, 15 * U, Notte.CopyWithNewOpacity(0.86f * A)); ++Livello;
			N.Arco(C, R + 8.f * U, 0.f, 1.f, 2.f * U, Nuvola.CopyWithNewOpacity(0.6f * A)); ++Livello;	// un filo chiaro: sul cactus in ombra la pista spariva
			N.Arco(C, R, S->Centro - Meta, FMath::Min(1.f, S->Centro + Meta), Zona * U, Cielo.CopyWithNewOpacity(FMath::Min(1.f, 1.3f * A))); ++Livello;
			N.Arco(C, R, S->Centro - Perf, FMath::Min(1.f, S->Centro + Perf), Zona * U, Nuvola.CopyWithNewOpacity(FMath::Min(1.f, 1.3f * A))); ++Livello;
			if (D->bPreme)
			{
				const FLinearColor Col = bOltre ? Errore : Nuvola;
				N.Arco(C, R, 0.f, FMath::Min(D->Riempito, bOltre ? 1.f : S->Centro - Meta), (bOltre ? 9.f : 4.f) * U, Col); ++Livello;
				// la lancetta e' una spina: larga fuori, a punta verso il centro
				const float T = 2.f * PI * D->Riempito;
				const FVector2D V(FMath::Sin(T), -FMath::Cos(T));
				auto Tratto = [&](float Da, float A2, float Spesso, FLinearColor Tinta)
				{
					TArray<FVector2f> Linea = { FVector2f(C + V * (R + Da * U)), FVector2f(C + V * (R + A2 * U)) };
					FSlateDrawElement::MakeLines(Fuori, Livello, G.ToPaintGeometry(), Linea, ESlateDrawEffect::None, Tinta, true, Spesso * U);
				};
				Tratto(15.f, -20.f, 9.f, Notte); ++Livello;
				Tratto(13.f, -4.f, 5.5f, Col); Tratto(-4.f, -12.f, 4.f, Col); Tratto(-12.f, -18.f, 2.2f, Col); ++Livello;
			}
		}
	}

	// puntatore
	float MX = 0.f, MY = 0.f;
	if (D->bMano && !D->bPreme && PC->GetMousePosition(MX, MY))	// sul cactus il cerchio basta: e' lui che si sposta
	{
		N.Arco(FVector2D(MX, MY) * Pix, 4 * U, 0.f, 1.f, 3 * U, Panna); ++Livello;
	}
	else if (D->bMenu)
	{
		// in vetrina il menu e' la macchinetta stessa: qui solo il puntatore e una riga di aiuto
		if (PC->GetMousePosition(MX, MY)) { N.Arco(FVector2D(MX, MY) * Pix, 9 * U, 0.f, 1.f, 5 * U, Notte.CopyWithNewOpacity(0.8f)); ++Livello; N.Arco(FVector2D(MX, MY) * Pix, 9 * U, 0.f, 1.f, 2.5f * U, Panna); ++Livello; }
		if (D->VistaMenu > 0.9f) { N.Cartellino(D->ConsiglioMenu(), FVector2D(Dim.X * 0.5, Dim.Y - 88 * U), 19, Oro); Livello += 2; }
	}
	else if (D->bBottega)
	{
		// il venditore: nero, e il colore e' solo della sua merce
		const FVector2D O(Dim.X - 720 * U, 150 * U);
		N.Riquadro(O, FVector2D(690, 640) * U, FLinearColor(0.006f, 0.006f, 0.007f, 0.93f)); ++Livello;
		N.Riquadro(O, FVector2D(5, 640) * U, Panna.CopyWithNewOpacity(0.8f)); ++Livello;
		N.Testo(TEXT("IL VENDITORE"), O + FVector2D(34, 24) * U, 30, Panna);
		N.Testo(TEXT("Si paga in acqua"), O + FVector2D(36, 70) * U, 14, Panna.CopyWithNewOpacity(0.7f), 0.f, false);
		N.Testo(D->bBorraccia ? FString::Printf(TEXT("Hai %.1f litri"), D->Riserva).Replace(TEXT(".0"), TEXT("")).Replace(TEXT("."), TEXT(",")) : FString(TEXT("Non hai una borraccia")), O + FVector2D(656, 34) * U, 20, D->bBorraccia ? Cielo : FLinearColor(1.f, 0.45f, 0.35f), 1.f);
		Livello += 2;
		for (int32 K = 1; K < Raccolta::Contenitori; ++K)
		{
			const FContenitore& X = Raccolta::Contenitore(K);
			const FBox2D Q = Raccolta::Riga(K - 1, Dim.X / U);
			const FVector2D A = Q.Min * U;
			const bool bMio = K <= D->Contenitore, bTocca = K == D->Contenitore + 1, bScelto = K == D->VoceBottega;
			const float Chiara = bMio ? 0.55f : bTocca ? 1.f : 0.35f;
			if (bScelto) { N.Riquadro(A - FVector2D(3, 3) * U, (Q.GetSize() + FVector2D(6, 6)) * U, Panna); ++Livello; }
			N.Riquadro(A, Q.GetSize() * U, bScelto ? FLinearColor(0.05f, 0.05f, 0.055f) : FLinearColor(0.02f, 0.02f, 0.022f)); ++Livello;
			Figurina(X.Nome, A + FVector2D(12, 8) * U, 86.f, Chiara);
			N.Testo(X.Detto, A + FVector2D(120, 18) * U, 23, Panna.CopyWithNewOpacity(Chiara));
			N.Testo(FString::Printf(TEXT("porta %s spine"), *Migliaia(X.Tiene)), A + FVector2D(121, 58) * U, 15, Panna.CopyWithNewOpacity(0.8f * Chiara), 0.f, false);
			N.Testo(bMio ? FString(K == D->Contenitore ? TEXT("addosso") : TEXT("superato")) : ADetenuto::Litri(X.Litri) + (X.Litri == 1.f ? TEXT(" litro") : TEXT(" litri")), A + FVector2D(608, 34) * U, bMio ? 16 : 23, (bMio ? Panna : D->Riserva + 0.001f >= X.Litri ? Cielo : FLinearColor(1.f, 0.45f, 0.35f)).CopyWithNewOpacity(FMath::Max(0.5f, Chiara)), 1.f);
			Livello += 2;
		}
		N.Testo(D->ConsiglioBottega(), O + FVector2D(345, 594) * U, 14, Oro, 0.5f);
		Livello += 2;
		if (PC->GetMousePosition(MX, MY)) { N.Arco(FVector2D(MX, MY) * Pix, 9 * U, 0.f, 1.f, 5 * U, Notte.CopyWithNewOpacity(0.8f)); ++Livello; N.Arco(FVector2D(MX, MY) * Pix, 9 * U, 0.f, 1.f, 2.5f * U, Panna); ++Livello; }
	}
	else if (!D->Gesti())
	{
		if (D->bRaccoglie)
		{
			N.Arco(Dim * 0.5, 20 * U, 0.f, 1.f, 5 * U, Notte.CopyWithNewOpacity(0.55f)); ++Livello;
			N.Arco(Dim * 0.5, 20 * U, 0.f, D->FaseRaccolta, 4 * U, Oro); ++Livello;
		}
		N.Arco(Dim * 0.5, 3 * U, 0.f, 1.f, 2.5f * U, Panna.CopyWithNewOpacity(D->CactusVicino() ? 1.f : 0.4f)); ++Livello;
		if (D->bRaccoglie) { if (D->DaRaccogliere() == 0 && D->FaseRaccolta <= 0.f) { N.Testo(D->bLontane ? TEXT("Vai verso le altre") : TEXT("Guarda le spine a terra"), Dim * 0.5 + FVector2D(0, 34 * U), 15, Panna, 0.5f); Livello += 2; } }
		else if (D->DaRaccogliere() > 0) { N.Testo(D->Spazio() > 0 ? FString::Printf(TEXT("Tieni premuto per raccogliere (%d)"), D->DaRaccogliere()) : FString(TEXT("Non ci sta altro: versa alla macchinetta")), Dim * 0.5 + FVector2D(0, 26 * U), 17, Panna, 0.5f); Livello += 2; }
		else if (D->MacchinaVicina()) { N.Testo(D->Tasca > 0 ? FString::Printf(TEXT("E   versa %s e scegli"), *Migliaia(D->Tasca)) : FString(TEXT("E   guarda la vetrina")), Dim * 0.5 + FVector2D(0, 26 * U), 19, Panna, 0.5f); Livello += 2; }
		else if (D->bLontane) { N.Testo(TEXT("Avvicinati per raccogliere"), Dim * 0.5 + FVector2D(0, 26 * U), 17, Panna, 0.5f); Livello += 2; }
		else if (D->CactusVicino() && D->Miscela < 0.05f) { N.Testo(D->CactusVicino()->RimasteTotali() > 0 ? D->VuolePinzette() ? TEXT("Clicca per spinare rametti e tronco") : TEXT("Clicca per spinare i rametti") : D->Cannucce > 0 ? TEXT("Clicca per bere") : TEXT("Pulito: per bere serve una cannuccia"), Dim * 0.5 + FVector2D(0, 26 * U), 17, Panna, 0.5f); Livello += 2; }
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
		const FLinearColor CA = Panna.CopyWithNewOpacity(FMath::Clamp(3.5f - D->AvvisoEta, 0.f, 1.f));
		if (D->bMenu) N.Cartellino(D->Avviso, FVector2D(Dim.X * 0.5, 22 * U), 20, CA); else if (D->bBottega) N.Cartellino(D->Avviso, FVector2D((Dim.X - 720 * U) * 0.5, 40 * U), 17, CA); else N.Testo(D->Avviso, FVector2D(Dim.X * 0.5, Dim.Y * 0.1 + 74 * U), 22, CA, 0.5f);
		Livello += 2;
	}

	// comandi
	FString Guida = TEXT("WASD cammina   Mouse guarda   Clic scegli il cactus, o raccogli da terra   1-5 attrezzi   F borraccia   R fa ricrescere le spine   Tab numeri");
	if (!D->Gesti() && D->Punture() > 0) Guida = TEXT("WASD cammina   Mouse guarda   Clic scegli il cactus   Q togli le spine dalla mano   Tab numeri");
	if (D->bMenu) Guida = TEXT("Clic o WASD scegli   E o COMPRA per comprare   Tasto destro esci");
	if (D->bBottega) Guida = TEXT("Clic o W / S scegli   E per comprare   Tasto destro esci");
	if (!D->bLavora && D->bMano) Guida = TEXT("Tieni premuto e rilascia   WASD cammina   Q abbassa la mano");
	if (D->bLavora)
	{
		Guida = D->bMano ? TEXT("Tieni premuto e rilascia   Q torna al cactus") : D->Paglia != EPaglia::Tasca ? TEXT("Tieni premuto e rilascia per infilare la cannuccia   A / D cambia rametto   Tasto destro esci   Tab numeri") : TEXT("Tieni premuto e rilascia   A / D cambia lato   1-5 attrezzi   Q la tua mano   Tasto destro esci   Tab numeri   T rametto pulito (prova)");
		if (const ACactusProva* K = D->CactusAttivo())
		{
			const int32 Restano = K->Rimaste(D->ZonaAttiva());
			N.Testo((K->SulTronco(D->ZonaAttiva()) ? FString::Printf(TEXT("Tronco, lato %d di %d   "), D->ZonaAttiva() - K->Rametti + 1, K->Zone.Num() - K->Rametti) : FString::Printf(TEXT("Rametto %d di %d   "), D->ZonaAttiva() + 1, K->Rametti)) + (Restano > 0 ? FString::Printf(TEXT("spine rimaste: %d"), Restano) : K->DaBere(D->ZonaAttiva()) ? FString(D->Cannucce > 0 ? TEXT("pulito: c'è acqua") : TEXT("pulito: serve una cannuccia")) : FString(TEXT("asciutto"))), FVector2D(36 * U, 28 * U), 17, Panna);
			Livello += 2;
		}
	}
	if (D->bMenu) N.Cartellino(Guida, FVector2D(Dim.X * 0.5, Dim.Y - 42 * U), 13, Panna); else N.Testo(Guida, FVector2D(Dim.X * 0.5, Dim.Y - 44 * U), 13, Panna.CopyWithNewOpacity(0.85f), 0.5f, false);
	Livello += 2;

	if (D->bPannello)
	{
		const TArray<UParametriSpina::FVoce>& V = UParametriSpina::Voci();
		const FVector2D O(36 * U, 76 * U);
		const float Riga = FMath::Min(24.f, 650.f / V.Num());	// le voci crescono: devono stare tutte nello schermo
		N.Riquadro(O, FVector2D(430 * U, (150 + V.Num() * Riga) * U), Scuro.CopyWithNewOpacity(0.82f)); ++Livello;
		N.Testo(TEXT("I numeri del gesto"), O + FVector2D(18, 12) * U, 17, Arancio);
		N.Testo(TEXT("Frecce: scegli e cambia.  Tab: chiudi e salva"), O + FVector2D(18, 42) * U, 11, Panna, 0.f, false);
		for (int32 I = 0; I < V.Num(); ++I)
		{
			const FLinearColor Col = I == D->VocePannello ? Oro : Panna;
			const float Y = 70.f + I * Riga;
			N.Testo(V[I].Nome, O + FVector2D(18, Y) * U, 13, Col, 0.f, I == D->VocePannello);
			N.Testo(FString::Printf(TEXT("%.2f"), P->*(V[I].Campo)), O + FVector2D(412, Y) * U, 13, Col, 1.f);
		}
		const int32 Tot = D->NumPresto + D->NumGiuste + D->NumPerfette + D->NumTardi;
		const float Min = D->SecondiLavoro / 60.f;
		const float Y = 82.f + V.Num() * Riga;
		N.Testo(FString::Printf(TEXT("Prese %d (perfette %d)   Presto %d   Punture %d"), D->NumGiuste + D->NumPerfette, D->NumPerfette, D->NumPresto, D->NumTardi), O + FVector2D(18, Y) * U, 13, Verde);
		N.Testo(FString::Printf(TEXT("Riuscite %d%%   Spine al minuto %.0f"), Tot ? 100 * (D->NumGiuste + D->NumPerfette) / Tot : 0, Min > 0.05f ? (D->NumGiuste + D->NumPerfette) / Min : 0.f), O + FVector2D(18, Y + 27) * U, 13, Verde);
		Livello += 2;
	}

	// svenuto: gli occhi si chiudono sopra tutto, e al buio si legge che cosa si e' perso
	if (const float Chiuse = D->Palpebre(); Chiuse > 0.f)
	{
		N.Palpebre(Dim, Chiuse);
		const float Si = FMath::Clamp((D->Svenuto - 1.7f) / 0.4f, 0.f, 1.f) * FMath::Clamp((4.7f - D->Svenuto) / 0.4f, 0.f, 1.f);
		if (Si > 0.f)
		{
			N.Testo(TEXT("Sei svenuto"), FVector2D(Dim.X * 0.5, Dim.Y * 0.5 - 62 * U), 44, Arancio.CopyWithNewOpacity(Si), 0.5f);
			Livello += 2;
			N.Testo(D->PersoSvenendo > 0 ? FString::Printf(TEXT("Hai perso le spine che avevi in tasca: %s"), *Migliaia(D->PersoSvenendo)) : FString(TEXT("In tasca non avevi spine: non hai perso niente")), FVector2D(Dim.X * 0.5, Dim.Y * 0.5 + 16 * U), 20, Panna.CopyWithNewOpacity(Si), 0.5f);
			Livello += 2;
		}
	}
	return Livello;
}
