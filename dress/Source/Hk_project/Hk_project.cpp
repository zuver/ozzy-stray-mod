#include "HKPlayerCameraManager.h"
#include "HKCheatManager.h"
#include "Components/SphereComponent.h"
#include "Modules/ModuleManager.h"
AHKPlayerCameraManager::AHKPlayerCameraManager() { m_collisionSphere = CreateDefaultSubobject<USphereComponent>(TEXT("collision")); m_collisionSphere->SetupAttachment(RootComponent); }
IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, Hk_project, "Hk_project");
