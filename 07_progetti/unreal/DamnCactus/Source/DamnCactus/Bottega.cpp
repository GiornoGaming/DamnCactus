// Il venditore: si paga in acqua, solo dalla riserva. Vende i contenitori per le spine e i recipienti per l'acqua, uno dopo l'altro. E la riserva stessa.
// Regole in 00_design/GDD.md, "Raccolta e capienza" e "Acqua e riserva". Il corpo tiene un litro.
#include "Animale.h"
#include "Detenuto.h"
#include "Raccolta.h"
#include "Scaffale.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

namespace
{
	/** "la borraccia", "il secchio" */
	FString Con(const FRecipiente& R, bool bGrande = false) { return (R.bLei ? bGrande ? TEXT("La ") : TEXT("la ") : bGrande ? TEXT("Il ") : TEXT("il ")) + FString(R.Detto).ToLower(); }
	const FRecipiente& Suo(int32 I) { return Raccolta::Recipiente(I); }
}

// ---------------------------------------------------------------- la riserva

float ADetenuto::RiservaMassima() const { return Suo(Recipiente).Tiene; }

/** Quello che non sta nel corpo finisce nel recipiente, se c'e' */
void ADetenuto::Ingoia(float Quanto)
{
	const float Era = AcquaMeta, Riempie = Riserva;
	AcquaMeta = FMath::Min(1.f, Era + Quanto);
	Riserva = FMath::Max(Riserva, FMath::Min(RiservaMassima(), Riserva + Era + Quanto - AcquaMeta));
	if (Riempie < RiservaMassima() && Riserva >= RiservaMassima() && RiservaMassima() > 0.f) Dice(FString::Printf(TEXT("%s %s: il venditore si paga con quest'acqua"), Suo(Recipiente).Detto, Suo(Recipiente).bLei ? TEXT("piena") : TEXT("pieno")));
}

/** Tasto F: un sorso dalla riserva. Mai da sola, cosi' non si consuma cio' che si mette via */
void ADetenuto::BeviRiserva()
{
	if (Recipiente == 0) return;
	if (Riserva <= 0.f) { Dice(FString::Printf(TEXT("%s è %s: si riempie con l'acqua che bevi in più"), *Con(Suo(Recipiente), true), Suo(Recipiente).bLei ? TEXT("vuota") : TEXT("vuoto"))); Suona(TEXT("vuoto"), 0.4f); return; }
	const float Q = FMath::Min3(0.25f, Riserva, 1.f - AcquaMeta);
	if (Q < 0.02f) { Dice(TEXT("Non hai sete")); return; }
	Riserva -= Q;
	AcquaMeta += Q;
	Suona(TEXT("sorso"), 1.f);
}

// ---------------------------------------------------------------- la sua schermata: due file da quattro, sopra per le spine, sotto per l'acqua

void ADetenuto::ApriBottega()
{
	bBottega = true;
	Vicino = nullptr;
	VoceBottega = VoceCheServe();
	GetCharacterMovement()->StopMovementImmediately();
	Puntatore(true);
}

void ADetenuto::ChiudiBottega()
{
	bBottega = false;
	Puntatore(false);
}

float ADetenuto::CostoVoce(int32 I) const { return I < 4 ? Raccolta::Contenitore(I + 1).Litri : Suo(I - 3).Litri; }
bool ADetenuto::SuaVoce(int32 I) const { return I < 4 ? I + 1 <= Contenitore : I - 3 <= Recipiente; }
bool ADetenuto::TocchiVoce(int32 I) const { return I < 4 ? I == Contenitore : I > 4 && I - 3 == Recipiente + 1; }
bool ADetenuto::SiCompra() const { return TocchiVoce(VoceBottega) && Riserva + 0.001f >= CostoVoce(VoceBottega); }

int32 ADetenuto::VoceCheServe() const
{
	int32 V = INDEX_NONE;
	for (int32 I = 0; I < VociBottega; ++I) if (TocchiVoce(I) && (V == INDEX_NONE || CostoVoce(I) < CostoVoce(V))) V = I;
	return V == INDEX_NONE ? VociBottega - 1 : V;
}

FString ADetenuto::ConsiglioBottega() const
{
	const int32 I = VoceBottega;
	const bool bAcqua = I >= 4;
	const float Costo = CostoVoce(I);
	if (SuaVoce(I)) return bAcqua ? FString::Printf(TEXT("Ce l'hai già: tiene %s litri"), *Litri(Suo(I - 3).Tiene)) : FString::Printf(TEXT("Ce l'hai già: porta %s spine"), *Scaffale::Migliaia(Raccolta::Contenitore(I + 1).Tiene));
	if (I == 4) return TEXT("Questa non la vende lui: si compra alla macchinetta, con le spine");
	if (!TocchiVoce(I)) return TEXT("Prima serve: ") + (bAcqua ? Con(Suo(I - 4)) : FString(Raccolta::Contenitore(I).Detto).ToLower());
	if (SiCompra())
	{
		const FString R = Litri(Riserva - Costo);
		return R == TEXT("0") ? FString(TEXT("Poi non ti resta acqua da parte")) : R == TEXT("1") ? FString(TEXT("Poi ti resta 1 litro")) : FString::Printf(TEXT("Poi ti restano %s litri"), *R);
	}
	if (Recipiente == 0) return TEXT("Vuole acqua, e non sai dove metterla: la borraccia si compra alla macchinetta");
	if (Costo > RiservaMassima()) return FString::Printf(TEXT("%s tiene solo %s litri: prima serve %s"), *Con(Suo(Recipiente), true), *Litri(RiservaMassima()), *Con(Suo(Recipiente + 1)));
	return FString::Printf(TEXT("Ti mancano %s litri: bevi quando non hai sete, il di più finisce nella riserva"), *Litri(Costo - Riserva));
}

FString ADetenuto::Litri(float L) { FString S = FString::Printf(TEXT("%.1f"), FMath::Max(0.f, FMath::CeilToFloat(L * 10.f - 0.01f)) / 10.f + 0.f); S.RemoveFromEnd(TEXT(".0")); return S.Replace(TEXT("."), TEXT(",")); }

void ADetenuto::Bottega(float Dt)
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || !Mercante.IsValid() || AppenaPremuto(EKeys::RightMouseButton) || AppenaPremuto(EKeys::Q) || AppenaPremuto(EKeys::Escape)) { ChiudiBottega(); return; }
	// lui a sinistra, la merce a destra
	PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(), FRotator(-3.f, (Mercante->GetActorLocation() - GetActorLocation()).Rotation().Yaw + 17.f, 0.f), Dt, 5.f));
	// due file da quattro: A e D lungo la fila, W e S cambiano fila. Il clic sceglie; E, o il pulsante, compra
	int32 Voce = VoceBottega;
	if (AppenaPremuto(EKeys::A) || AppenaPremuto(EKeys::Left)) Voce = Voce / 4 * 4 + (Voce + 3) % 4;
	if (AppenaPremuto(EKeys::D) || AppenaPremuto(EKeys::Right)) Voce = Voce / 4 * 4 + (Voce + 1) % 4;
	if (AppenaPremuto(EKeys::W) || AppenaPremuto(EKeys::S) || AppenaPremuto(EKeys::Up) || AppenaPremuto(EKeys::Down)) Voce ^= 4;
	int32 L = 1, H = 1;
	FVector2D Q;
	PC->GetViewportSize(L, H);
	const double Largo = Scaffale::Alto * L / FMath::Max(1, H);
	bool bPulsante = false;
	if (AppenaPremuto(EKeys::LeftMouseButton) && Cursore(Q))
	{
		const FVector2D P(Q.X * Largo, Q.Y * Scaffale::Alto);
		for (int32 I = 0; I < VociBottega; ++I) if (Scaffale::Merce(I, Largo).IsInside(P)) Voce = I;
		bPulsante = Scaffale::Compra(Largo).IsInside(P);
	}
	if (Voce != VoceBottega) { VoceBottega = Voce; Suona(TEXT("scegli"), 0.5f); }
	if (!AppenaPremuto(EKeys::E) && !bPulsante) return;
	if (!SiCompra()) { Suona(TEXT("presto"), 0.6f, 0.8f); return; }	// il perche' e' gia' scritto
	Riserva = FMath::Max(0.f, Riserva - CostoVoce(Voce));
	Mercante->Incontra();	// fruga sotto il mantello e porge
	Suona(TEXT("sorso"), 0.9f, 0.8f);
	Suona(TEXT("pulito"), 0.7f, 0.8f);
	if (Voce < 4) { Contenitore = Voce + 1; Dice(FString::Printf(TEXT("%s: adesso porti fino a %s spine"), Raccolta::Contenitore(Contenitore).Detto, *Scaffale::Migliaia(Capienza()))); }
	else { Recipiente = Voce - 3; Dice(FString::Printf(TEXT("%s: adesso tieni da parte fino a %s litri"), Suo(Recipiente).Detto, *Litri(RiservaMassima()))); }
	VoceBottega = VoceCheServe();
}
