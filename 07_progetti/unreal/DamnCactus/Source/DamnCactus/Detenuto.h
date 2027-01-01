// Il giocatore: cammina, sceglie un cactus, toglie le spine con "tieni premuto e rilascia".
// Struttura del template in prima persona di Unreal, riscritta senza i suoi file (che non si possono ridistribuire).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "CactusProva.h"
#include "Detenuto.generated.h"

class UCameraComponent;
class UAudioComponent;
class USoundBase;
class USkeletalMeshComponent;
class UAnimMano;
class UAnimSequence;

enum class EEsito : uint8 { Nessuno, Presto, Giusto, Perfetto, Tardi };

/** Le clip della mano (05_animazioni/clip/mano, scritte da anima_raccolta.py) */
enum class EGesto : uint8 { Attesa, Prendi, Tira, Strappa, Getta, Puntura, Regge, Infila,
	PinzRegge, PinzStringe,		// con le pinzette in mano (presa_pinzette.py)
	Riposo, Passo, Moneta, Tamburella, Quanti };	// da Riposo in poi: quando si passeggia (riposo.py)

/** La cannuccia: in tasca, in mano, mentre si beve, mentre esce dal cactus */
enum class EPaglia : uint8 { Tasca, Fuori, Beve, Sfila };

/** Scritta che sale e sparisce */
struct FScritta
{
	FString Testo;
	FVector2D Punto = FVector2D::ZeroVector;	// pixel della finestra
	FLinearColor Colore = FLinearColor::White;
	float Eta = 0.f;
	float Corpo = 25.f;
};

/** L'oggetto scelto alla macchinetta: si compra, e' chiuso, mancano spine, non serve */
enum class EStatoMerce : uint8 { Compra, Chiuso, Manca, Pieno };

/** Lampo a raggi attorno al cerchio: oro = perfetta, verde = giusta, rosso = puntura */
struct FScoppio
{
	FVector2D Punto = FVector2D::ZeroVector;
	FLinearColor Colore = FLinearColor::White;
	float Forza = 1.f;
	float Eta = 0.f;
};

/** Spina tolta che vola via e cade nella sabbia */
USTRUCT()
struct FSpinaInVolo
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh = nullptr;
	FVector Vel = FVector::ZeroVector;
	FRotator Giro = FRotator::ZeroRotator;
	bool bFerma = false;
	// solo le spine tolte: quanto vale e per quante conta (zero = un pezzo rotto, che non si raccoglie)
	int32 Valore = 0, Conta = 0;
	bool bPresa = false;			// sta andando nella mano
	float Eta = 0.f;
	FVector Da = FVector::ZeroVector;
};

/** Goccia d'acqua che schizza dal rametto */
USTRUCT()
struct FGoccia
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh = nullptr;
	FVector Vel = FVector::ZeroVector;
	float Grande = 0.01f, Eta = 0.f;
};

UCLASS()
class ADetenuto : public ACharacter
{
	GENERATED_BODY()

public:
	ADetenuto();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void CalcCamera(float Dt, struct FMinimalViewInfo& Vista) override;

	// Letto dall'interfaccia
	bool bLavora = false;			// la camera e' (o sta andando) su una zona del cactus
	bool bMano = false;				// si tolgono le spine dalla propria mano
	bool bPreme = false;			// il cerchio si sta riempiendo
	bool bPannello = false;
	int32 VocePannello = 0;
	// Trucchi.cpp: il menu per provare (F6). Nella versione da distribuire non c'e'
#if !UE_BUILD_SHIPPING
	static constexpr int32 QuantiTrucchi = 12;
	bool bTrucchi = false;
	int32 VoceTrucchi = 0;
	bool bSeteFerma = false;
	FString NomeTrucco(int32 I) const;
	FString ValeTrucco(int32 I) const;
	bool TrucchiUsati() const;		// da quando si e' aperto il gioco
#else
	static constexpr bool bTrucchi = false, bSeteFerma = false;
#endif
	float Riempito = 0.f;
	float Miscela = 0.f;			// 0 = cammina, 1 = camera sulla zona
	float Dolore = 0.f;
	float Lampo = 0.f;
	EEsito UltimoEsito = EEsito::Nessuno;
	int32 Perfetti = 0;				// la serie: sale con le perfette, scende se sbagli
	int64 Contate = 0;				// spine della pena, gia' depositate
	int64 Tasca = 0, TascaPena = 0;	// spine non ancora depositate: quanto valgono, e quante sono
	int64 Monete = 0;				// depositate e ancora da spendere
	// Raccolta.cpp: le spine cadono a terra e contano solo quando si raccolgono; addosso ce ne sta un tanto
	int32 Contenitore = 0;			// 0 = tasche, poi gilet, marsupio, zaino, zaino grande
	int32 Capienza() const;
	int32 Spazio() const { return FMath::Max<int64>(0, Capienza() - TascaPena); }
	int64 ATerra(bool bValore) const;
	bool bRaccoglie = false;		// si sta tenendo premuto
	float FaseRaccolta = 0.f;		// da 0 a 1, una manciata
	float PienoEta = 99.f;			// secondi da quando si e' provato a raccogliere col contenitore pieno
	bool bLontane = false;			// si guardano spine a terra, ma troppo in la'
	int32 DaRaccogliere() const { return Mirate.Num(); }
	int32 LivelloRaccolta() const;
	int32 MiglioreRaccolta() const;	// quello che sta nella barra: il migliore, anche finito se non ce n'e' altri; 0 = mai comprato niente
	// Bottega.cpp: la riserva d'acqua, in litri, e la schermata del venditore
	int32 Recipiente = 0;			// 0 = niente, poi borraccia, secchio, tanica, cisterna
	float Riserva = 0.f;
	float RiservaMassima() const;
	bool bBottega = false;
	int32 VoceBottega = 0;			// da 0 a 3 per portare le spine, da 4 a 7 per tenere l'acqua
	static constexpr int32 VociBottega = 8;
	FString ConsiglioBottega() const;
	bool SiCompra() const;
	int32 VoceCheServe() const;		// quella su cui si apre: la prima che ci si puo' permettere, se no la meno cara
	float CostoVoce(int32 I) const;
	bool SuaVoce(int32 I) const;	// gia' comprata
	bool TocchiVoce(int32 I) const;	// la prossima della sua fila, e la vende lui
	static FString Litri(float L);
	int32 Cannucce = 0;				// compresa quella in mano
	bool bComprato = false;			// la prima costa meno e si vende da sola
	static constexpr int32 MaxCannucce = 10;
	int32 Prezzo() const;
	int32 Confezione() const;
	bool TascaPiena() const;
	bool MacchinaVicina() const { return Macchina.IsValid(); }
	// La barra in basso: cinque posti, tasti da 1 a 5, riempiti nell'ordine in cui si compra (Pinzette.cpp)
	static constexpr int32 Posti = 5;
	TArray<FString> Barra;
	int32 InUso = 0;				// il posto in mano, da 1 a 5; 0 = mani nude
	int32 Quanti(const FString& Oggetto) const;
	float DurataDi(const FString& Oggetto) const;	// da 0 a 1, di quello aperto
	UPROPERTY() TMap<FString, TObjectPtr<class UTexture2D>> Figurine;
	static constexpr int32 MaxPinzette = 4;			// quelle in uso e tre ricambi
	int32 Pinzette = 0;
	bool bPinzComprate = false;
	bool bPinz = false;				// la mano le sta tenendo
	bool VuolePinzette() const { return VuolePinz(); }
	bool bMenu = false;				// si sta scegliendo in vetrina
	float VistaMenu = 0.f;			// 1 = la camera e' davanti alla vetrina
	EStatoMerce StatoVetrina(FString& Riga) const;	// e una riga che lo dice
	FString InVetrina() const;
	// Inventario.cpp
	bool bInventario = false;
	FString Indicato, Portato;		// l'oggetto sotto il puntatore, e quello che si sta trascinando
	int32 PostoSopra = INDEX_NONE;	// il posto della barra sotto il puntatore
	FString NelPosto(int32 I) const { return Barra.IsValidIndex(I) ? Barra[I] : FString(); }	// la barra puo' avere buchi
	int32 PostoDi(const FString& O) const { return O.IsEmpty() ? INDEX_NONE : Barra.Find(O); }
	bool Possiede(const FString& O) const;
	float Durata() const;			// quanto resta all'oggetto in mano, da 0 a 1
	bool PuntoOggetto(FVector2D& Fuori) const;	// dov'e' sullo schermo l'oggetto in mano
	int32 NumPresto = 0, NumGiuste = 0, NumPerfette = 0, NumTardi = 0;
	float SecondiLavoro = 0.f;
	TArray<FScritta> Scritte;
	TArray<FScoppio> Scoppi;
	FString Avviso;
	float AvvisoEta = 99.f;

	float Acqua = 1.f;				// la sete: 1 = piena, 0 = gola secca (quella che si vede; AcquaMeta e' quella vera)
	int32 Bevute = 0;
	EPaglia Paglia = EPaglia::Tasca;
	bool PagliaPronta() const;
	// Sete.cpp: sotto Assetato l'affanno, a zero si trema e la vista va e viene, poi si sviene
	static constexpr float Assetato = 0.25f;
	float Affanno = 0.f;			// da 0 a 1: respiro e colori spenti
	float Tremore = 0.f;			// da 0 a 1: la mano, e con lei il cerchio
	float Annebbia = 0.f;			// da 0 a 1: i bordi neri che vanno e vengono
	float Svenuto = -1.f;			// secondi da quando e' caduto; negativo = sveglio
	int64 PersoSvenendo = 0;
	int32 Svenimenti = 0;
	bool Sveglio() const { return Svenuto < 0.f; }
	float RestaDaSveglio() const;	// 1 = appena a secco, 0 = sviene
	float Palpebre() const;

	float Cura = 0.f;				// 1 = la mano e' alzata davanti agli occhi mentre esplori

	/** Il cursore sceglie le spine: al cactus, o sulla propria mano (anche camminando) */
	bool Gesti() const { return bLavora || bMano; }
	bool Inquadrata() const { return bLavora ? Miscela > 0.9f && Attesa <= 0.f : Cura > 0.8f; }
	const FSpina* Scelta() const;
	bool PuntoSpina(const FSpina& S, FVector2D& Fuori) const;
	int32 Punture() const { return NellaMano.Num(); }
	ACactusProva* CactusVicino() const { return Vicino.Get(); }
	bool MercanteVicino() const { return Mercante.IsValid(); }
	ACactusProva* CactusAttivo() const { return Cactus.Get(); }
	int32 ZonaAttiva() const { return Zona; }
	float Ritmo() const;
	int32 Premio() const;						// x1, x2, x3...
	float ZonaOra(const FSpina& S) const;		// larghezza della zona buona, punture comprese
	bool Cursore(FVector2D& Parte) const;		// da 0 a 1 sulla finestra

private:
	UPROPERTY() TObjectPtr<UCameraComponent> Camera;
	UPROPERTY() TObjectPtr<USceneComponent> Mano;		// l'origine e' il punto in cui le dita pinzano
	UPROPERTY() TObjectPtr<USkeletalMeshComponent> Pelle;	// la mano vera, con manetta
	UPROPERTY() TObjectPtr<UAnimMano> Anima;
	UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Clip;		// nell'ordine di EGesto
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Maglie;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> FraLeDita;	// la spina appena strappata, finche' non viene gettata
	UPROPERTY() TObjectPtr<UAudioComponent> Tensione;
	UPROPERTY() TMap<FName, TObjectPtr<USoundBase>> Suoni;
	UPROPERTY() TArray<FSpina> NellaMano;
	UPROPERTY() TArray<FSpinaInVolo> InVolo;
	TArray<FTransform> PostiMano;	// rispetto all'osso hand_r
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> MatPelle;
	float Graffi[6] = {}, GraffiVisti[6] = {};	// uno per posto: 1 = appena fatto, poi guarisce piano
	FVector2D Scansata = FVector2D::ZeroVector;	// gradi: la mano gira attorno alla pinza solo per non entrare nel cactus o nella sabbia
	float DaGirare = 0.f;		// quanto manca al polso per arrivarci: con le pinzette si stringe solo a polso girato
	float Resta = 0.f, Scivola = 0.f;	// centimetri che girando non si tolgono, e quanto le dita scivolano sulla spina per toglierli
	float Compenetra = 0.f;			// centimetri: quanto la mano e' dentro qualcosa, adesso
	FRotator SguardoPrima = FRotator::ZeroRotator;
	FVector2D Trascina = FVector2D::ZeroVector;	// la mano resta un poco indietro quando giri la vista
	EGesto Gesto = EGesto::Attesa;
	float TempoGesto = 0.f;
	FVector DoveGesto = FVector::ZeroVector, VersoGesto = FVector::ForwardVector;	// dov'era la mano quando la spina e' uscita
	TWeakObjectPtr<ACactusProva> Teso;	// il cactus con la buccia ancora in movimento
	FVector TesoDove = FVector::ZeroVector, TesoVerso = FVector::UpVector;
	float Rimbalzo = 0.f;
	FVector Catena[4], CatenaPrima[4];	// i punti della catena, nel mondo
	FVector AttaccoCatena = FVector::ZeroVector;	// rispetto all'osso hand_r
	bool bCatena = false;
	FVector CorpoPrima = FVector::ZeroVector, VelPrima = FVector::ZeroVector;
	float PassoCatena = 0.f;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Cannuccia;
	UPROPERTY() TArray<FGoccia> Gocce;
	float AcquaMeta = 1.f, Bevuta = 0.f, TempoPaglia = 0.f, DentroPaglia = 0.f;
	// La mano a spasso: riposo, passo e, da fermi, un giochetto ogni tanto. La moneta entra ed esce dalla tasca, fuori dallo schermo
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Moneta;
	EGesto Cambio = EGesto::Quanti;	// il gesto che comincia appena la mano e' fuori dallo schermo
	EGesto UltimoGioco = EGesto::Quanti;
	float Scesa = 0.f, Fermo = 0.f, Aspetta = 6.f, Strada = 0.f;
	float DaParte = 0.f;			// 1 = davanti alla macchinetta la mano si leva di mezzo
	float InTasca = 0.f;			// 1 = la mano e' scesa fuori dallo schermo, a prendere o posare la cannuccia
	int32 Sorsi = 0;
	float AcquaPrima = 1.f;			// al fotogramma prima: serve a dire una volta sola che hai sete
	float GiroTempo = 0.f, GiroOnda1 = 0.f, GiroOnda2 = 0.f, GiroSinghiozzo = 0.f, GiroMezzo = 0.1f;	// il cerchio irregolare a gola secca
	float TempoSecco = 0.f, Fiato = 0.f, Battito = 0.f;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Pinz;		// il tallone; i bracci sono figli
	UPROPERTY() TObjectPtr<UStaticMeshComponent> PinzBraccio[2];
	UPROPERTY() TObjectPtr<UStaticMeshComponent> FraLeDita2;	// la seconda spina, presa insieme alla prima
	int32 ValoreDita[2] = {}, ValePresa[2] = {};	// quanto valgono le due fra le dita, e quelle appena tolte
	// la raccolta da terra: sacchetto, setaccio e rastrello hanno i numeri 1, 2 e 3 (Raccolta.h)
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> ArneseVisto;
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Mirate, Accese;
	int32 Scorta[4] = {};
	float UsiArnese[4] = {};
	bool bArneseComprato[4] = {};
	static constexpr int32 MaxArnesi = 4;		// quello in uso e tre ricambi
	int32 ArneseOra = 0, Manciate = 0;
	int64 Raccolte = 0;
	bool bAfferrato = false;
	float Chino = 0.f, Sporge = 0.f, ArneseSu = 0.f;
	FVector Bersaglio0 = FVector::ZeroVector, ArneseDove = FVector::ZeroVector;
	FVector2D CursorePrima = FVector2D::ZeroVector;
	int32 Seconda = INDEX_NONE;		// l'altra spina presa dallo stesso gesto
	float UsiPinz = 0.f;			// gesti che restano a quelle in mano
	float Morsa = 0.f;			// 0 = bracci aperti, 1 = chiusi sulla spina
	float DopoPinz = 99.f;			// da quanto e' finito l'ultimo gesto
	bool bPinzPuntura = false, bPinzRotte = false;
	TArray<FVector4> ChiusaPinz;	// come ManoChiusa, con le pinzette, rispetto alle punte
	int32 UsiRimasti = 1;
	int32 Merce = 0;				// il posto scelto in vetrina
	bool bRotta = false;			// si e' appena rotta: la mano torna in tasca prima di prenderne un'altra
	bool bBucata = false;
	TWeakObjectPtr<ACactusProva> Cactus, Vicino;
	TWeakObjectPtr<class AAnimale> Mercante;
	TWeakObjectPtr<class AMacchinetta> Macchina;
	int32 Zona = 0;
	int32 Indice = INDEX_NONE;		// spina scelta (nel cactus, o nella mano se bMano)
	float Attesa = 0.f;				// solo mentre la camera cambia ramo o mano
	bool bInCoda = false;			// clic arrivato durante lo spostamento
	float ManoLibera = 0.f;			// 0 = sta sulla spina, 1 = tirata indietro
	float Molla = 0.f;				// la spina lasciata troppo presto che vibra
	int32 IndiceMolla = INDEX_NONE;
	float Tempo = 0.f;
	float Botta = 0.f;				// colpo di camera: + perfetta, - puntura
	FTransform Posto = FTransform::Identity;	// dove sta la camera sulla zona
	FVector2D Occhiata = FVector2D::ZeroVector;
	// La camera gira attorno al rametto: Vista = da che parte guarda (gradi: attorno, in altezza), Mira = il punto che tiene al centro.
	// "Meta" e' dove vuole arrivare, scelta spina per spina perche' la mano ci arrivi dritta
	FVector2D Vista = FVector2D::ZeroVector, VistaMeta = FVector2D::ZeroVector, VistaVel = FVector2D::ZeroVector;
	FVector Mira = FVector::ZeroVector, MiraMeta = FVector::ZeroVector, MiraVel = FVector::ZeroVector;
	// A mouse fermo la mano passa da sola alla spina dopo: giu' lungo la costa, poi la costa accanto
	bool bDaSola = false, bVerticale = false;	// bVerticale = la spina dopo e' sulla stessa costa: la camera non gira di lato
	FVector2D Fermo0 = FVector2D::ZeroVector, Fermo1 = FVector2D::ZeroVector;	// dov'era il mouse, e dove lo si e' messo
	FVector2D UltimaSul = FVector2D::ZeroVector;
	int32 UltimaStriscia = INDEX_NONE;
	float VersoX = 1.f, VersoY = -1.f;
	int32 VistaPer = INDEX_NONE;	// la spina per cui e' stata scelta
	TArray<FVector4> ManoChiusa;	// i punti della mano mentre tira, rispetto alla pinza
	TSharedPtr<class SWidget> Interfaccia;

	void FaiMano();
	void Cammina(float Dt);
	void Passi();
	void Puntatore(bool bLibero);
	void ScansaSpine(float Dt);
	void Guarisci(float Dt);
	float Terra() const;
	FVector2D Scansa(const FQuat& Sguardo, const FVector& Pinzata, const FQuat& Giro);
	void PuntiMano(TArray<FVector4>& Punti) const;
	float Dentro(const TArray<FVector4>& Punti, const FQuat& Q, const FVector& Pinzata, bool bSabbia = true) const;
	FVector2D Veduta(const FSpina& S, float* Tocca = nullptr) const;
	FVector MiraDi(const FSpina& S) const;
	FVector MiraCalma(const FSpina& S, const FVector2D& Da) const;
	void CentraMouse();
	void Lavora(float Dt);
	void Entra(ACactusProva* C);
	void Esci();
	void VaiAZona(int32 Z);
	void CambiaMano(bool bApri);
	void Rilascia();
	void Riuscita(FSpina& S, bool bPerfetta);
	void Strappata(FSpina& S);
	void MuoviCamera(float Dt);
	void MuoviMano(float Dt);
	void MuoviCatena(float Dt);
	void Recita(float Dt);
	void Inizia(EGesto G, float Sfuma);
	bool HaMoneta() const { return Gesto == EGesto::Moneta; }
	void Zonzo(float Dt);
	void Gioca(EGesto G);
	void MuoviMoneta();
	void Getta();
	void MuoviVolanti(float Dt);
	// Cannuccia.cpp
	void FaiCannuccia();
	FTransform PosaPaglia(const FSpina& S, float Dentro, const FVector2D& Da) const;
	FVector2D VedutaPaglia(const FSpina& S, float* Mano0 = nullptr, float* Storta = nullptr) const;
	FVector Bocca() const;
	void Chinata(FVector& Dove, FQuat& Guarda) const;
	bool ManoPaglia(const FTransform& Occhio, FVector& Dove, FQuat& Giro, float& Veloce) const;
	void Infila(float Dt);
	void LasciaPaglia();
	void Bevi(float Dt);
	void Prossimo(int32 Passo);
	void Pulito();
	void PulisciPerProva();
	void MuoviPaglia(float Dt);
	float Bevuto() const;
	// Sete.cpp
	class AMacchinetta* MacchinaPiuVicina() const;
	float Caduta() const;
	void MuoviSete(float Dt);
	void Imbroglia(float Dura);	// a inizio gesto: sceglie a caso come andra' storto
	float Inceppo(float Dt);	// quanto corre il cerchio adesso: 1 = regolare
	void Sviene();
	void Rinviene(float Dt);
	void AutoSete(float Dt);
	// Pinzette.cpp: la barra e le pinzette
	void FaiPinzette();
	void Tasti();
	void ScegliPosto(int32 N);
	void NellaBarra(const FString& Oggetto);
	bool VuolePinz() const;
	bool PinzPronta() const;
	bool MuoviPinzette(float Dt, bool bPaglia);
	void RecitaPinz(float Dt);
	void ManoPinz(const FTransform& Occhio, FVector& Dove, FQuat& Giro, float& Veloce) const;
	FVector Perno() const;
	FQuat GiroBase() const;
	void Abbina();
	int32 Compagna(int32 Prima) const;		// la spina da raccogliere insieme, o INDEX_NONE
	FVector PresaPinz() const;				// dove stringeranno le punte, contando anche la seconda spina
	void PosaDue(FSpina& S, float Estratta, const FVector& Trema);
	void LasciaSeconda();
	void StaccaSeconda();
	void ConsumaPinz(bool bPerfetta);
	void CadonoPinz();
	void AutoPinzette(float Dt);
	// Raccolta.cpp
	void FaiArnesi();
	void PostoRaccolta();
	void MiraTerra();
	void AccendiMirate();
	bool Raccogli(float Dt);
	void Afferra();
	void FineRaccolta();
	void DicePieno();
	FVector DoveFinisce() const;
	FVector PuntoGuardato() const;
	bool VolaInMano(FSpinaInVolo& V, float Dt);
	void ManoRaccolta(const FTransform& Occhio, FVector& Dove, FQuat& Giro, float& Veloce) const;
	bool ManoRaccoglie() const { return bRaccoglie && !bPinz && LivelloRaccolta() == 0; }
	void MuoviArnese(float Dt);
	void Chinati(FVector& Dove, FQuat& Guarda, float Dt);
	void Spargi(int32 N, const FVector& Dove, float Raggio);
	void AutoRaccolta(float Dt);
	// Bottega.cpp
	void Ingoia(float Quanto);
	void BeviRiserva();
	void ApriBottega();
	void ChiudiBottega();
	void Bottega(float Dt);
	// Inventario.cpp
	void ApriInventario();
	void ChiudiInventario();
	void MuoviInventario();
	void MettiNelPosto(const FString& O, int32 N);
	void TogliDallaBarra(const FString& O);
	void RiordinaBarra(bool bInMano);
	void AutoInterfaccia(float Dt);
	TSet<FString> FuoriBarra;		// tolti dalla barra da chi gioca: ricomprandoli non ci tornano da soli
	bool bDallaBarra = false;
	// Commercio.cpp
	int32 PrezzoDi(const FString& Oggetto) const;
	bool PienoDi(const FString& Oggetto) const;
	void InTascaSpine(int32 Valore);
	int64 PerdiSpine(int32 Quanto);
	void ApriMenu();
	void ChiudiMenu();
	void Menu(float Dt);
	void ScegliMerce(int32 I);
	bool InVendita(int32 I) const;
	void Compra();
	void Spezza();
	void AutoMacchina(float Dt);
	void Schizza(const FVector& Da, const FVector& N, int32 Quante);
	void MuoviGocce(float Dt);
	void Pannello();
#if !UE_BUILD_SHIPPING
	void Trucchi();
	void Bara(int32 I);
	void AutoTrucchi(float Dt);
#endif
	void SceglieSpina();
	bool VaDaSola(TArray<FSpina>& E, const FVector2D* Q, const FVector2D& Schermo);
	int32 Successiva(const TArray<FSpina>& E);
	void Colora(const FSpina& S, bool bScelta) const;
	void Suona(FName Nome, float Volume = 1.f, float Tono = 1.f);
	void Dice(const FString& T) { Avviso = T; AvvisoEta = 0.f; }
	TArray<FSpina>* Elenco();
	bool Bersaglio(const FSpina& S) const;
	bool Premuto(const FKey& K) const;
	bool AppenaPremuto(const FKey& K) const;

	// Prova automatica (-ProvaAuto): usa le stesse funzioni del giocatore, fa le foto e scrive l'esito
	bool bAuto = false, bAutoGiu = false, bAutoGiuPrima = false;
	bool bAutoPinz = false;			// -ProvaPinzette (Pinzette.cpp)
	bool bAutoSete = false;			// -ProvaSete (Sete.cpp)
	bool bAutoInterfaccia = false;	// -ProvaInterfaccia (Inventario.cpp)
	FKey AutoTasto;
	bool bAutoRaccolta = false;		// -ProvaRaccolta (Raccolta.cpp)
	bool bAutoTrucchi = false;		// -ProvaTrucchi (Trucchi.cpp)
	int32 AutoTolte = 0;
	float AutoUsi = 0.f, AutoMonete = 0.f;
	bool bAutoMacchina = false, bAutoE = false, bAutoFuori = false;	// -ProvaMacchinetta: deposito, acquisto, rottura (Commercio.cpp)
	int32 AutoPasso = 0, AutoColpo = 0, AutoErrori = 0;
	float AutoTempo = 0.f;
	int32 AutoPunta = 0, AutoFila = 0, AutoAvanti = 0, AutoQuadro = 0;
	float AutoAlzata = 0.f, AutoDentro = 0.f, AutoPassaggio = 0.f;	// compenetrazione a camera ferma, e mentre gira
	float AutoGiro = 0.f, AutoIndietro = 0.f, AutoSvelta = 0.f, AutoVistaPrima = 0.f;	// la passata da sinistra a destra: gradi all'indietro e gradi al secondo
	int32 AutoSole = 0, AutoCambi = 0, AutoStorte = 0;	// spine prese a mouse fermo, e quante volte si e' cambiata costa
	float AutoLato = 0.f, AutoLatoTot = 0.f;	// gradi di lato della camera restando sulla stessa costa, e in tutto
	float AutoBasso = 999.f;		// il punto piu' basso toccato da mano e catena mentre lavora
	float AutoFilaTempo = 0.f;
	float AutoCorsa = 0.f, AutoArrivo = 0.f, AutoDaFare = 0.f, AutoStrada = 0.f, AutoCampoMin = 999.f, AutoCampoMax = 0.f, AutoScorre = 0.f, AutoResta = 0.f;	// la camera al cactus: gradi al secondo, secondi per arrivare, gradi in tutto nella passata
	FQuat AutoSguardo = FQuat::Identity;
	int32 AutoGioco = 0;
	float AutoDt = 0.016f;
	bool bAutoOzio = false;	// -ProvaOzio: solo la mano che non lavora, dal passo 8 in poi
	FVector2D AutoCursore = FVector2D(0.5, 0.5);
	bool bAutoFoto = false, bAutoVisto = false;
	void AutoVedute();
	void AutoCannuccia();
	void AutoBeve(float Dt);
	int32 AutoSorso = 0;
	uint8 AutoFoto = 0;
	float AutoPronta = 0.f;
	float AutoAcqua = 0.f, AutoStorta = 0.f, AutoLontana = 0.f, AutoTocca = 0.f;
	TArray<FString> AutoRighe;
	void Auto(float Dt);
	void Foto(const FString& Nome) const;
	void Verifica(bool bOk, const FString& Cosa);
	FString CartellaProve() const;
};
