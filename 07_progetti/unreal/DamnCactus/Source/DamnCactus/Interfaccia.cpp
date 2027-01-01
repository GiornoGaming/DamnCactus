#include "Interfaccia.h"
#include "Detenuto.h"
#include "ParametriSpina.h"
#include "Scaffale.h"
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
			const FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle("BoldCondensed", FMath::Max(6, FMath::RoundToInt(Corpo * 1.1f * U)));
			const FVector2D D(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F));
			P.X -= D.X * Allinea;
			const FVector2f S(1.5f * U, 1.5f * U);
			FSlateDrawElement::MakeText(E, L, G.ToPaintGeometry(FVector2f(D), FSlateLayoutTransform(FVector2f(P) + S)), T, F, ESlateDrawEffect::None, FLinearColor(0, 0, 0, 0.6f * C.A));
			FSlateDrawElement::MakeText(E, L + 1, G.ToPaintGeometry(FVector2f(D), FSlateLayoutTransform(FVector2f(P))), T, F, ESlateDrawEffect::None, C);
		}
	};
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

	// lo scaffale: contatore, acqua, barra, aiuti. Le schermate intere stanno piu' sotto
	FScaffale X(Fuori, G, Livello, *D, Memoria);
	const bool bIntera = D->bMenu || D->bBottega || D->bInventario || D->VistaMenu > 0.f;
	if (!bIntera && D->Sveglio()) X.Gioco();
	++Livello;
	if (FVector2D Qui; !bIntera && D->PuntoOggetto(Qui)) X.Oggetto(Qui * Pix);
	++Livello;

	// il cerchio, sulla spina scelta
	const FSpina* S = D->Scelta();
	FVector2D C;
	if (!D->bInventario && D->Gesti() && S && D->Inquadrata() && D->PuntoSpina(*S, C))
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
	if (D->bMano && !D->bPreme && !D->bInventario && PC->GetMousePosition(MX, MY))	// sul cactus il cerchio basta: e' lui che si sposta
	{
		N.Arco(FVector2D(MX, MY) * Pix, 4 * U, 0.f, 1.f, 3 * U, Panna); ++Livello;
	}
	else if (!bIntera && !D->Gesti() && D->Sveglio())
	{
		if (D->bRaccoglie)
		{
			N.Arco(Dim * 0.5, 20 * U, 0.f, 1.f, 5 * U, Notte.CopyWithNewOpacity(0.55f)); ++Livello;
			N.Arco(Dim * 0.5, 20 * U, 0.f, D->FaseRaccolta, 4 * U, Oro); ++Livello;
		}
		N.Arco(Dim * 0.5, 3 * U, 0.f, 1.f, 2.5f * U, Panna.CopyWithNewOpacity(D->CactusVicino() ? 1.f : 0.4f)); ++Livello;
		X.Inviti(); ++Livello;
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
	if (!bIntera) X.Volanti(Pix);
	if (D->bMenu) X.Macchinetta(); else if (D->bBottega) X.Bottega(); else if (D->bInventario) X.Inventario();
	++Livello;
	if (!D->bInventario) X.Avviso();
	if ((D->bMenu && D->VistaMenu > 0.8f) || D->bBottega || D->bInventario) X.Freccia();
	++Livello;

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

#if !UE_BUILD_SHIPPING
	// i trucchi: come il pannello dei numeri, ma si legge da piu' lontano. Finisce sopra il riquadro dell'acqua, che si deve vedere
	if (D->bTrucchi)
	{
		const FVector2D O(36 * U, 76 * U);
		const float Riga = 36.f;
		N.Riquadro(O, FVector2D(470, 84 + ADetenuto::QuantiTrucchi * Riga) * U, Scuro.CopyWithNewOpacity(0.82f)); ++Livello;
		N.Testo(TEXT("Trucchi"), O + FVector2D(18, 12) * U, 20, Arancio);
		N.Testo(TEXT("Frecce: scegli.  Invio o destra: fai.  F6: chiudi"), O + FVector2D(18, 45) * U, 13, Panna, 0.f, false);
		for (int32 I = 0; I < ADetenuto::QuantiTrucchi; ++I)
		{
			const bool bQui = I == D->VoceTrucchi;
			const float Y = 76.f + I * Riga;
			if (bQui) N.Riquadro(O + FVector2D(8, Y - 3) * U, FVector2D(454, Riga - 2) * U, Oro.CopyWithNewOpacity(0.16f));
			N.Testo(D->NomeTrucco(I), O + FVector2D(18, Y) * U, 17, bQui ? Oro : Panna);
			N.Testo(D->ValeTrucco(I), O + FVector2D(452, Y) * U, 17, bQui ? Oro : Panna, 1.f);
		}
		Livello += 2;
	}
	// una volta usati si vede sempre, in ogni schermata, nella striscia sotto il riquadro dell'acqua
	if (D->TrucchiUsati())
	{
		N.Riquadro(FVector2D(80, 861) * U, FVector2D(132, 25) * U, Scuro.CopyWithNewOpacity(0.7f)); ++Livello;
		N.Testo(TEXT("TRUCCHI USATI"), FVector2D(146, 862) * U, 13, Arancio, 0.5f);
		Livello += 2;
	}
#endif

	// svenuto: gli occhi si chiudono sopra tutto, e al buio si legge che cosa si e' perso
	if (const float Chiuse = D->Palpebre(); Chiuse > 0.f)
	{
		N.Palpebre(Dim, Chiuse);
		const float Si = FMath::Clamp((D->Svenuto - 1.7f) / 0.4f, 0.f, 1.f) * FMath::Clamp((4.7f - D->Svenuto) / 0.4f, 0.f, 1.f);
		if (Si > 0.f)
		{
			++Livello;
			X.Svenuto(Si);
			++Livello;
		}
	}
	return Livello;
}
