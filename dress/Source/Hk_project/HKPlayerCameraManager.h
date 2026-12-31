#pragma once
#include "Camera/PlayerCameraManager.h"
#include "HKPlayerCameraManager.generated.h"
UCLASS(Blueprintable) class HK_PROJECT_API AHKPlayerCameraManager : public APlayerCameraManager
{
	GENERATED_BODY()
public:
	AHKPlayerCameraManager();
	UPROPERTY(VisibleAnywhere, Category=Stray) class USphereComponent* m_collisionSphere;
	UPROPERTY(EditAnywhere, Category=Stray) FVector m_maxDriftVelocity = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, Category=Stray) FVector m_driftDeceleration = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, Category=Stray) float m_maxDriftingAngularVelocity = -1;
};
