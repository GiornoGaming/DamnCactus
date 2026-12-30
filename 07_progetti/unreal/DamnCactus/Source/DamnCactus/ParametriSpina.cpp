#include "ParametriSpina.h"

const TArray<UParametriSpina::FVoce>& UParametriSpina::Voci()
{
	using P = UParametriSpina;
	static const TArray<FVoce> V = {
		{ TEXT("Tempo, spina piccola (s)"), &P::TempoPiccola, 0.05f, 0.2f, 5.f },
		{ TEXT("Tempo, spina media (s)"),   &P::TempoMedia,   0.05f, 0.2f, 5.f },
		{ TEXT("Tempo, spina grande (s)"),  &P::TempoGrande,  0.05f, 0.2f, 5.f },
		{ TEXT("Zona buona, piccola"),      &P::ZonaPiccola,  0.01f, 0.02f, 0.6f },
		{ TEXT("Zona buona, media"),        &P::ZonaMedia,    0.01f, 0.02f, 0.6f },
		{ TEXT("Zona buona, grande"),       &P::ZonaGrande,   0.01f, 0.02f, 0.6f },
		{ TEXT("Parte perfetta"),           &P::PartePerfetta, 0.05f, 0.05f, 1.f },
		{ TEXT("Accelera a ogni perfetto"), &P::RitmoPerPerfetto, 0.01f, 0.f, 0.5f },
		{ TEXT("Velocità massima"),        &P::RitmoMassimo, 0.1f, 1.f, 4.f },
		{ TEXT("Perfette per alzare il premio"), &P::PerfettePerPremio, 1.f, 1.f, 20.f },
		{ TEXT("Premio massimo (x)"),       &P::PremioMassimo, 1.f, 1.f, 20.f },
		{ TEXT("Spine perse se ti pungi"),  &P::PersePerPuntura, 5.f, 0.f, 200.f },
		{ TEXT("Zona più stretta per puntura"), &P::StringePerPuntura, 0.02f, 0.f, 0.3f },
		{ TEXT("Quanto dura l'acqua (s)"),  &P::DurataSete, 15.f, 30.f, 900.f },
		{ TEXT("Quanto dà un sorso"),      &P::Sorso, 0.05f, 0.05f, 1.f },
		{ TEXT("Acqua persa se ti pungi"), &P::AcquaPerPuntura, 0.01f, 0.f, 0.3f },
		{ TEXT("A secco, prima di svenire (s)"), &P::TempoSvenire, 5.f, 5.f, 600.f },
		{ TEXT("Acqua al risveglio"),     &P::AcquaRisveglio, 0.05f, 0.1f, 1.f },
		{ TEXT("Cerchio irregolare a secco"), &P::CerchioIrregolare, 0.1f, 0.f, 2.5f },
		{ TEXT("Tempo, cannuccia (s)"),     &P::TempoCannuccia, 0.1f, 0.4f, 5.f },
		{ TEXT("Zona buona, cannuccia"),    &P::ZonaCannuccia, 0.01f, 0.02f, 0.6f },
		{ TEXT("Prezzo, prima cannuccia"),  &P::PrezzoCannuccia, 1.f, 1.f, 100.f },
		{ TEXT("Prezzo, confezione"),       &P::PrezzoConfezione, 1.f, 1.f, 200.f },
		{ TEXT("Bevute per cannuccia"),     &P::UsiCannuccia, 1.f, 1.f, 50.f },
		{ TEXT("Prezzo, pinzette"),         &P::PrezzoPinzette, 5.f, 1.f, 1000.f },
		{ TEXT("Prezzo, ricambio pinzette"), &P::RicambioPinzette, 1.f, 1.f, 500.f },
		{ TEXT("Gesti per pinzette"),       &P::UsiPinzette, 10.f, 1.f, 1000.f },
		{ TEXT("Zona buona, pinzette (x)"), &P::ZonaPinzette, 0.1f, 1.f, 3.f },
		{ TEXT("Spine per gesto, pinzette"), &P::SpinePinzette, 1.f, 1.f, 2.f },
		{ TEXT("Spine nelle tasche"),       &P::CapienzaTasche, 10.f, 10.f, 1000.f },
		{ TEXT("Spine per manciata, mani"), &P::ManciataMani, 1.f, 1.f, 50.f },
		{ TEXT("Tempo di una manciata (s)"), &P::TempoRaccolta, 0.05f, 0.2f, 3.f },
		{ TEXT("Grandezza del cerchio"),    &P::RaggioCerchio, 2.f, 16.f, 160.f },
		{ TEXT("Cerchio luminoso (1 sì, 0 no)"), &P::CerchioLuminoso, 1.f, 0.f, 1.f },
		{ TEXT("Distanza della camera (cm)"), &P::DistanzaCamera, 2.f, 45.f, 160.f },
		{ TEXT("Movimento della camera"),   &P::MovimentoCamera, 0.05f, 0.f, 1.f },
		{ TEXT("Velocità della camera (gradi/s)"), &P::VelocitaCamera, 20.f, 40.f, 400.f },
		{ TEXT("Campo visivo (gradi)"),     &P::CampoVisivo, 2.f, 56.f, 110.f },
		{ TEXT("Zoomate"),                  &P::Zoomate, 0.1f, 0.f, 1.f },
		{ TEXT("Spina automatica (1 sì, 0 no)"), &P::SpinaAutomatica, 1.f, 0.f, 1.f },
	};
	return V;
}
