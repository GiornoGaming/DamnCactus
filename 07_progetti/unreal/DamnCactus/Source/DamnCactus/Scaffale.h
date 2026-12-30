// L'interfaccia "lo scaffale": smalto petrolio, targhette crema con le viti, un solo carattere. Scelta dall'utente il 2026-12-30, vale per ogni schermata.
// I pezzi sono immagini (03_texture/interfaccia/pezzi, fatte da 07_progetti/ui/gioco/pezzi_gioco.py); qui si compongono. Misure in punti su 1080 di altezza.
#pragma once

#include "CoreMinimal.h"
#include "Layout/Geometry.h"

class ADetenuto;
class UTexture2D;
class FSlateWindowElementList;
struct FSlateBrush;
struct FSlateFontInfo;

/** Un posto dell'inventario: uno per ogni oggetto che si puo' avere */
struct FPostoInventario
{
	const TCHAR* Oggetto;
	FBox2D Dove = FBox2D(ForceInit);	// il vano
	int32 Quanti = 5;					// quanti posti ha la sua fila: decide quale vano e quale targhetta
};

namespace Scaffale
{
	constexpr double Alto = 1080.0, MargineX = 96.0, MargineY = 54.0, Piccola = 0.85;
	/** Dove stanno le cose che si toccano col mouse. Largo = larghezza della finestra, in punti su 1080 di altezza */
	TArray<FPostoInventario> Inventario(double Largo);
	FBox2D PostoBarra(int32 I, double Largo);		// nell'inventario
	FBox2D Pannello(double Largo);
	FBox2D Merce(int32 K, double Largo);			// dal venditore, K da 0
	FBox2D Compra(double Largo);
	/** Di quanto si sposta a destra l'immagine davanti alla vetrina, perche' cartellino e barra stiano a sinistra: da 0 a 1, dove 1 e' mezza finestra */
	float Scosta(double Aspetto);
	bool Testi(const FString& Oggetto, FString& Prima, FString& Seconda);
	void Carica(TMap<FString, TObjectPtr<UTexture2D>>& Dove);
	FString Migliaia(int64 N);
}

/** Quello che resta da un fotogramma all'altro */
struct FMemoriaScaffale
{
	TMap<FString, TSharedPtr<FSlateBrush>> Pennelli;
	FString Contesto;		// per gli aiuti: quando cambia si rivedono i tasti
	double Da = 0.0;
};

/** Una riga di aiuto: i tasti, e che cosa fanno */
struct FAiuto { TArray<const TCHAR*> Tasti; const TCHAR* Cosa; };

class FScaffale
{
public:
	FScaffale(FSlateWindowElementList& InE, const FGeometry& InG, int32& InL, const ADetenuto& InD, FMemoriaScaffale& InM);

	void Gioco();			// contatore, da spendere, premio, zona, acqua, barra, aiuti
	void Inviti();			// al centro: che cosa si puo' fare qui
	void Oggetto(FVector2D Punto);	// la durata accanto alla cannuccia
	void Volanti(double Pix);
	void Avviso();
	void Macchinetta();
	void Inventario();
	void Bottega();
	void Svenuto(float Si);
	void Freccia();

	double Largo;			// la finestra, in punti su 1080

private:
	FSlateWindowElementList& E;
	const FGeometry& G;
	int32& L;
	const ADetenuto& D;
	FMemoriaScaffale& M;
	double K;				// da punti a finestra
	FVector2D O = FVector2D::ZeroVector;	// origine e scala del gruppo che si sta disegnando
	double S = 1.0;
	float Alfa = 1.f;

	FVector2f Punto(double X, double Y) const { return FVector2f((O + FVector2D(X, Y) * S) * K); }
	FVector2f Misura(double X, double Y) const { return FVector2f(FVector2D(X, Y) * S * K); }
	const FSlateBrush* Pennello(const FString& Nome);
	FSlateFontInfo Carattere(double Px, double Contorno = 0.0) const;
	double Lunga(const FString& T, double Px) const;
	void Immagine(const FString& Nome, double X, double Y, double W, double H, FLinearColor C = FLinearColor::White);
	void Pezzo(const TCHAR* Nome, double X, double Y, float A = 1.f);
	void Striscia(const TCHAR* Famiglia, double X, double Y, double W);
	void Figura(const FString& Oggetto, double X, double Y, double Lato, float A = 1.f, bool bSpenta = false);
	void Riquadro(double X, double Y, double W, double H, FLinearColor C, double R = 0.0, double Bordo = 0.0, FLinearColor CB = FLinearColor::Transparent);
	/** Al: 0 sinistra, 0.5 centro, 1 destra */
	void Testo(const FString& T, double X, double Y, double Px, FLinearColor C, double Al = 0.0, bool bOmbra = false, double Contorno = 0.0);
	void Girato(const FString& T, double CX, double CY, double Px, FLinearColor C);
	TArray<FString> ACapo(const FString& T, double Px, double Massimo) const;
	void Tacche(double X, double Y, double W, double H, float Q, int32 N, FLinearColor C);
	void Durata(double X, double Y, double W, double H, float Q, int32 N);
	double Tasto(double X, double Y, const FString& T, double Lato, float A = 1.f);
	void Contatore();
	void Acqua();
	void Barra(bool bInventario);
	void Aiuti(double X, double Y, const TArray<FAiuto>& Voci);
	void Invito(const TCHAR* T, const FString& Cosa);
	void Scelto(const FBox2D& B, double R, float Luce = 1.f);
};
