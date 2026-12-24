#include "AnimMano.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"
#include "AnimationRuntime.h"

void UAnimMano::Mostra(UAnimSequence* Nuova, float A, float Sfuma)
{
	if (Nuova != Clip)
	{
		Prima = Clip;
		TempoPrima = Tempo;
		Clip = Nuova;
		Durata = Sfuma;
		Peso = Prima && Sfuma > 0.f ? 0.f : 1.f;
	}
	Tempo = A;
}

void FAnimManoProxy::PreUpdate(UAnimInstance* I, float Dt)
{
	FAnimInstanceProxy::PreUpdate(I, Dt);
	const UAnimMano* M = CastChecked<UAnimMano>(I);
	Clip = M->Clip; Prima = M->Prima; Tempo = M->Tempo; TempoPrima = M->TempoPrima; Peso = FMath::SmoothStep(0.f, 1.f, M->Peso);
}

bool FAnimManoProxy::Evaluate(FPoseContext& Fuori)
{
	if (!Clip) { Fuori.ResetToRefPose(); return true; }
	FAnimationPoseData Dati(Fuori);
	Clip->GetAnimationPose(Dati, FAnimExtractContext(static_cast<double>(FMath::Clamp(Tempo, 0.f, Clip->GetPlayLength()))));
	if (Prima && Peso < 1.f)
	{
		FPoseContext Vecchia(this);
		FAnimationPoseData DatiVecchia(Vecchia);
		Prima->GetAnimationPose(DatiVecchia, FAnimExtractContext(static_cast<double>(FMath::Clamp(TempoPrima, 0.f, Prima->GetPlayLength()))));
		FAnimationRuntime::BlendTwoPosesTogetherInPlace(Dati, DatiVecchia, Peso);
	}
	return true;
}
