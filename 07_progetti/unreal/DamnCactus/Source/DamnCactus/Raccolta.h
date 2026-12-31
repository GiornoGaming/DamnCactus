// Le spine a terra: con che cosa si raccolgono (mani, sacchetto, setaccio, rastrello) e dove si mettono (tasche, gilet, marsupio, zaini).
// Regole in 00_design/GDD.md, "Raccolta e capienza".
#pragma once

#include "CoreMinimal.h"
#include "Montato.h"

/** Un modo di raccogliere. Il numero 0 sono le mani nude; gli altri si comprano alla macchinetta e si consumano */
struct FArnese
{
	const TCHAR* Nome;		// come nei file e nella barra
	const TCHAR* Etichetta;	// sulla targhetta della macchinetta
	int32 Presa;			// spine per manciata
	float Raggio;			// centimetri attorno a quella guardata
	float Arriva;			// centimetri: fin dove si arriva, da in piedi
	float Dura;				// secondi per manciata, rispetto a quella a mani nude
	float China;			// centimetri: quanto ci si abbassa
	int32 Prezzo, Ricambio;	// spine
	float Usi;				// manciate prima che si rompa
};

/** Un contenitore: si compra dal venditore, in acqua, uno dopo l'altro. Non si vede addosso: solo nell'interfaccia */
struct FContenitore
{
	const TCHAR* Nome;		// il file della figurina
	const TCHAR* Detto;
	int32 Tiene;			// spine
	float Litri;
};

/** Dove si tiene l'acqua messa via. Lo 0 e' niente. La borraccia si compra alla macchinetta, gli altri dal venditore: ognuno si paga con quello prima pieno */
struct FRecipiente
{
	const TCHAR* Nome;		// il file della figurina
	const TCHAR* Detto;
	float Tiene;			// litri
	float Litri;			// quanto ne vuole il venditore
	bool bLei;				// la borraccia, il secchio
};

namespace Raccolta
{
	constexpr int32 Arnesi = 4, Contenitori = 5, Recipienti = 5;
	const FArnese& Arnese(int32 L);
	const FContenitore& Contenitore(int32 I);
	const FRecipiente& Recipiente(int32 I);
	/** 1, 2 o 3 se quel nome e' un attrezzo per raccogliere, altrimenti 0 */
	int32 Quale(const FString& Nome);
	/** Il modello e come sta quando lo si usa, a grandezza vera: l'origine e' il punto che lavora sulla sabbia */
	FPezzoMontato InMano(int32 L);
}
