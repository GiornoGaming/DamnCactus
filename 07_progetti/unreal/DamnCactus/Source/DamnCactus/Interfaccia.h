// Tutto quello che si vede sopra il gioco: cerchio, contatore, scritte, pannello dei numeri.
#pragma once

#include "CoreMinimal.h"
#include "Widgets/SLeafWidget.h"

class ADetenuto;

class SInterfaccia : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SInterfaccia) : _Detenuto(nullptr) {}
		SLATE_ARGUMENT(ADetenuto*, Detenuto)
	SLATE_END_ARGS()

	void Construct(const FArguments& Args);
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1.f, 1.f); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Taglio, FSlateWindowElementList& Fuori, int32 Livello, const FWidgetStyle& Stile, bool bAttivo) const override;

private:
	TWeakObjectPtr<ADetenuto> Detenuto;
	mutable TMap<FString, TSharedPtr<FSlateBrush>> Figure;	// le figurine della barra; le texture le tiene ADetenuto
};
