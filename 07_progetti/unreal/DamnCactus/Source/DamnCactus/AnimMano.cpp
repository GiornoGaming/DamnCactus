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
		TempoInizio = A;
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
	Clip = M->Clip; Prima = M->Prima; Tempo = M->Tempo; TempoInizio = M->TempoInizio; bInerzia = M->bInerzia; Curva = M->Curva; Guarda = M->Guarda; Torsione = M->Torsione; TempoPrima = M->TempoPrima; Peso = FMath::SmoothStep(0.f, 1.f, M->Peso);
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
		if (!bInerzia) FAnimationRuntime::BlendTwoPosesTogetherInPlace(Dati, DatiVecchia, Peso);
		else
		{
			FPoseContext Inizio(this);
			FAnimationPoseData DatiInizio(Inizio);
			Clip->GetAnimationPose(DatiInizio, FAnimExtractContext(static_cast<double>(FMath::Clamp(TempoInizio, 0.f, Clip->GetPlayLength()))));
			const float K = 1.f - Peso;
			for (const FCompactPoseBoneIndex I : Fuori.Pose.ForEachBoneIndex())
			{
				FQuat D = Vecchia.Pose[I].GetRotation() * Inizio.Pose[I].GetRotation().Inverse();
				D.EnforceShortestArcWith(FQuat::Identity);
				FTransform& T = Fuori.Pose[I];
				T.SetRotation((FQuat::Slerp(FQuat::Identity, D, K) * T.GetRotation()).GetNormalized());
				T.AddToTranslation((Vecchia.Pose[I].GetTranslation() - Inizio.Pose[I].GetTranslation()) * K);
			}
		}
	}
	if (FMath::Abs(Curva) > 1.e-6f || (FMath::Abs(Guarda) > 0.01f && Torsione.Num() > 0)) Piega(Fuori);
	return true;
}

/** Prima la torsione verso chi guarda, poi il corpo intero si piega sul cerchio della strada. Il modello guarda +Y; la destra e' -X */
void FAnimManoProxy::Piega(FPoseContext& Fuori) const
{
	FCompactPose& Posa = Fuori.Pose;
	const FBoneContainer& B = Posa.GetBoneContainer();
	TArray<FTransform> C;
	C.SetNum(Posa.GetNumBones());
	TMap<int32, float> Pesi;
	if (FMath::Abs(Guarda) > 0.01f) for (const TPair<FName, float>& T : Torsione)
	{
		const int32 M = B.GetPoseBoneIndexForBoneName(T.Key);
		if (M == INDEX_NONE) continue;
		const FCompactPoseBoneIndex I = B.MakeCompactPoseIndex(FMeshPoseBoneIndex(M));
		if (I.IsValid()) Pesi.Add(I.GetInt(), T.Value);
	}
	for (const FCompactPoseBoneIndex I : Posa.ForEachBoneIndex())
	{
		const FCompactPoseBoneIndex Pa = B.GetParentBoneIndex(I);
		FTransform& T = C[I.GetInt()];
		T = Pa.IsValid() ? Posa[I] * C[Pa.GetInt()] : Posa[I];
		if (const float* W = Pesi.Find(I.GetInt())) T.SetRotation(FQuat(FVector::UpVector, FMath::DegreesToRadians(Guarda * *W)) * T.GetRotation());
	}
	if (FMath::Abs(Curva) > 1.e-6f) for (FTransform& T : C)
	{
		const FVector P = T.GetTranslation(), Centro(-1.0 / Curva, 0., 0.);
		const FQuat Q(FVector::UpVector, Curva * P.Y);
		T.SetTranslation(Centro + Q.RotateVector(FVector(P.X, 0., P.Z) - Centro));
		T.SetRotation(Q * T.GetRotation());
	}
	for (const FCompactPoseBoneIndex I : Posa.ForEachBoneIndex())
	{
		const FCompactPoseBoneIndex Pa = B.GetParentBoneIndex(I);
		Posa[I] = Pa.IsValid() ? C[I.GetInt()].GetRelativeTransform(C[Pa.GetInt()]) : C[I.GetInt()];
		Posa[I].NormalizeRotation();
	}
}
