#pragma once
#include "Components/MeshComponent.h"
#include "GFurComponent.generated.h"
UCLASS(meta=(BlueprintSpawnableComponent)) class GFUR_API UGFurComponent : public UMeshComponent
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category=Fur) class USkeletalMesh* SkeletalGrowMesh = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category=Fur) UObject* FurSplines = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category=Fur) int32 LayerCount = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category=Fur) float FurLength = 0;
	UFUNCTION(BlueprintCallable, Category=Fur) void RegenerateFur() {}
};
