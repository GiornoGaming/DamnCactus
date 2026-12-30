// Il venditore: si paga in acqua, solo dalla riserva. Vende i contenitori per le spine, uno dopo l'altro. E la riserva stessa: la borraccia.
// Regole in 00_design/GDD.md, "Raccolta e capienza" e "Acqua e riserva". Il corpo tiene un litro.
#include "Animale.h"
#include "Detenuto.h"
#include "Raccolta.h"
#include "Scaffale.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

// ---------------------------------------------------------------- la riserva

/** Quello che non sta nel corpo finisce nella borraccia, se c'e' */
void ADetenuto::Ingoia(float Quanto)
{
	const float Era = AcquaMeta, Riempie = Riserva;
	AcquaMeta = FMath::Min(1.f, Era + Quanto);
	Riserva = FMath::Max(Riserva, FMath::Min(RiservaMassima(), Riserva + Era + Quanto - AcquaMeta));
	if (Riempie < RiservaMassima() && Riserva >= RiservaMassima() && RiservaMassima() > 0.f) Dice(TEXT("Borraccia piena: il venditore si paga con questa"));
}

/** Tasto F: un sorso dalla borraccia. Mai da sola, cosi' non si consuma cio' che si mette via */
void ADetenuto::BeviRiserva()
{
	if (!bBorraccia) return;
	if (Riserva <= 0.f) { Dice(TEXT("La borraccia è vuota: si riempie con l'acqua che bevi in più")); Suona(TEXT("vuoto"), 0.4f); return; }
	const float Q = FMath::Min3(0.25f, Riserva, 1.f - AcquaMeta);
	if (Q < 0.02f) { Dice(TEXT("Non hai sete")); return; }
	Riserva -= Q;
	AcquaMeta += Q;
	Suona(TEXT("sorso"), 1.f);
}

// ---------------------------------------------------------------- la sua schermata

void ADetenuto::ApriBottega()
{
	bBottega = true;
	Vicino = nullptr;
	VoceBottega = FMath::Min(Contenitore + 1, Raccolta::Contenitori - 1);
	GetCharacterMovement()->StopMovementImmediately();
	Puntatore(true);
}

void ADetenuto::ChiudiBottega()
{
	bBottega = false;
	Puntatore(false);
}

bool ADetenuto::SiCompra() const { return VoceBottega == Contenitore + 1 && Riserva + 0.001f >= Raccolta::Contenitore(VoceBottega).Litri; }

FString ADetenuto::ConsiglioBottega() const
{
	const int32 I = VoceBottega;
	const FContenitore& C = Raccolta::Contenitore(I);
	if (I <= Contenitore) return TEXT("Ce l'hai già");
	if (I > Contenitore + 1) return FString::Printf(TEXT("Prima serve: %s"), *FString(Raccolta::Contenitore(I - 1).Detto).ToLower());
	if (SiCompra())
	{
		const FString R = Litri(Riserva - C.Litri);
		return R == TEXT("0") ? FString(TEXT("Poi la borraccia resta vuota")) : R == TEXT("1") ? FString(TEXT("Poi ti resta 1 litro")) : FString::Printf(TEXT("Poi ti restano %s litri"), *R);
	}
	if (!bBorraccia) return TEXT("Vuole acqua, e non sai dove metterla: la borraccia si compra alla macchinetta");
	if (C.Litri > RiservaMassima()) return TEXT("La borraccia non basta: servirà un recipiente più grande");
	return FString::Printf(TEXT("Ti mancano %s litri: bevi quando non hai sete, il di più finisce nella borraccia"), *Litri(C.Litri - Riserva));
}

FString ADetenuto::Litri(float L) { FString S = FString::Printf(TEXT("%.1f"), FMath::CeilToFloat(L * 10.f - 0.01f) / 10.f); S.RemoveFromEnd(TEXT(".0")); return S.Replace(TEXT("."), TEXT(",")); }

void ADetenuto::Bottega(float Dt)
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC || !Mercante.IsValid() || AppenaPremuto(EKeys::RightMouseButton) || AppenaPremuto(EKeys::Q) || AppenaPremuto(EKeys::Escape)) { ChiudiBottega(); return; }
	// lui a sinistra, la merce a destra
	PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(), FRotator(-3.f, (Mercante->GetActorLocation() - GetActorLocation()).Rotation().Yaw + 17.f, 0.f), Dt, 5.f));
	// due file da due: A e D cambiano colonna, W e S fila. Il clic sceglie; E, o il pulsante, compra
	const int32 N = Raccolta::Contenitori - 1;
	int32 Voce = VoceBottega - 1;
	if (AppenaPremuto(EKeys::A) || AppenaPremuto(EKeys::D) || AppenaPremuto(EKeys::Left) || AppenaPremuto(EKeys::Right)) Voce ^= 1;
	if (AppenaPremuto(EKeys::W) || AppenaPremuto(EKeys::S) || AppenaPremuto(EKeys::Up) || AppenaPremuto(EKeys::Down)) Voce ^= 2;
	int32 L = 1, H = 1;
	FVector2D Q;
	PC->GetViewportSize(L, H);
	const double Largo = Scaffale::Alto * L / FMath::Max(1, H);
	bool bPulsante = false;
	if (AppenaPremuto(EKeys::LeftMouseButton) && Cursore(Q))
	{
		const FVector2D P(Q.X * Largo, Q.Y * Scaffale::Alto);
		for (int32 I = 0; I < N; ++I) if (Scaffale::Merce(I, Largo).IsInside(P)) Voce = I;
		bPulsante = Scaffale::Compra(Largo).IsInside(P);
	}
	if (Voce + 1 != VoceBottega) { VoceBottega = Voce + 1; Suona(TEXT("scegli"), 0.5f); }
	if (!AppenaPremuto(EKeys::E) && !bPulsante) return;
	const FContenitore& C = Raccolta::Contenitore(VoceBottega);
	if (!SiCompra()) { Suona(TEXT("presto"), 0.6f, 0.8f); return; }	// il perche' e' gia' scritto
	Riserva = FMath::Max(0.f, Riserva - C.Litri);
	Contenitore = VoceBottega;
	Mercante->Incontra();	// fruga sotto il mantello e porge
	Suona(TEXT("sorso"), 0.9f, 0.8f);
	Suona(TEXT("pulito"), 0.7f, 0.8f);
	Dice(FString::Printf(TEXT("%s: adesso porti fino a %d spine"), C.Detto, C.Tiene));
	VoceBottega = FMath::Min(Contenitore + 1, N);
}
