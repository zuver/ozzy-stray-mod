// builds the piece that dresses the player's cat while Stray runs, and the two small blueprints that start it: they stand in for two of
// Stray's (one for the levels, one for the start menu) and carry the same settings
#include "OzzyMakeCommandlet.h"
#include "Graph.h"
#include "GFurComponent.h"
#include "HKCheatManager.h"
#include "HKPlayerCameraManager.h"
#include "AnimationGraph.h"
#include "AnimGraphNode_ComponentToLocalSpace.h"
#include "AnimGraphNode_LinkedInputPose.h"
#include "AnimGraphNode_LocalToComponentSpace.h"
#include "AnimGraphNode_ModifyBone.h"
#include "AnimGraphNode_Root.h"
#include "Animation/AnimBlueprint.h"
#include "Animation/AnimBlueprintGeneratedClass.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/SCS_Node.h"
#include "Engine/SimpleConstructionScript.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Kismet2/CompilerResultsLog.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Modules/ModuleManager.h"
#include "UObject/Package.h"
IMPLEMENT_MODULE(FDefaultModuleImpl, OzzyMake);
DEFINE_LOG_CATEGORY(LogOzzy); int32 FGraph::Bad = 0;
#define SYS UKismetSystemLibrary::StaticClass()
static bool Save(UObject* O) { UPackage* P = O->GetOutermost(); P->MarkPackageDirty(); return UPackage::SavePackage(P, O, RF_Public | RF_Standalone, *FPackageName::LongPackageNameToFilename(P->GetName(), FPackageName::GetAssetPackageExtension())); }
static void Var(UBlueprint* BP, const TCHAR* N, FName Cat, UObject* Sub = nullptr) { FEdGraphPinType T; T.PinCategory = Cat; T.PinSubCategoryObject = Sub; FBlueprintEditorUtils::AddMemberVariable(BP, N, T); }
#define CAT TEXT("/Game/Character/Cat/")
template<class T> static T* StandIn(const TCHAR* Path, const TCHAR* From)      // only the name counts: the download has the real one
{
	const FString Full = FString(CAT) + Path; T* O = DuplicateObject<T>(LoadObject<T>(nullptr, From), CreatePackage(*Full), *FPackageName::GetShortName(Full)); O->SetFlags(RF_Public | RF_Standalone); Save(O); return O;
}
static bool Compile(UBlueprint* BP) { FCompilerResultsLog R; R.bSilentMode = true; FKismetEditorUtilities::CompileBlueprint(BP, EBlueprintCompileOptions::None, &R); for (auto& m : R.Messages) if (m->GetSeverity() < EMessageSeverity::Info) UE_LOG(LogOzzy, Warning, TEXT("%s: %s"), *BP->GetName(), *m->ToText().ToString()); return !R.NumErrors; }
static bool Joints(const FString& File)      // his back is shorter and his ears sit further forward: moves those joints after all of Stray's own animation
{
	auto* BP = CastChecked<UAnimBlueprint>(FKismetEditorUtilities::CreateBlueprint(UAnimInstance::StaticClass(), CreatePackage(CAT TEXT("Ozzy/ABP_Ozzy")), TEXT("ABP_Ozzy"), BPTYPE_Normal, UAnimBlueprint::StaticClass(), UAnimBlueprintGeneratedClass::StaticClass()));
	BP->TargetSkeleton = LoadObject<USkeleton>(nullptr, CAT TEXT("Mesh/SKL_Cat")); if (!BP->TargetSkeleton) return false; if (auto* C = Cast<UAnimBlueprintGeneratedClass>(BP->GeneratedClass)) C->TargetSkeleton = BP->TargetSkeleton; BP->bUseMultiThreadedAnimationUpdate = true;
	FGraph g; g.BP = BP; for (UEdGraph* G : BP->FunctionGraphs) if (G->GetFName() == UEdGraphSchema_K2::GN_AnimGraph) g.G = G; TArray<UAnimGraphNode_Root*> Root; g.G->GetNodesOfClass(Root); UEdGraphPin* Last = nullptr;
	auto Pose = [](UEdGraphNode* N, EEdGraphPinDirection W) -> UEdGraphPin* { for (UEdGraphPin* P : N->Pins) if (P->Direction == W && P->PinType.PinCategory == UEdGraphSchema_K2::PC_Struct && P->PinType.PinSubCategoryObject.IsValid() && P->PinType.PinSubCategoryObject->GetName().Contains(TEXT("PoseLink"))) return P; return nullptr; };
	auto Next = [&](UEdGraphNode* N) { if (Last) g.Link(Last, Pose(N, EGPD_Input)); Last = Pose(N, EGPD_Output); };
	Next(g.Add<UAnimGraphNode_LinkedInputPose>([](auto*) {})); Next(g.Add<UAnimGraphNode_LocalToComponentSpace>([](auto*) {})); TArray<FString> L; FFileHelper::LoadFileToStringArray(L, *File); int32 Count = 0;
	for (auto& l : L)
	{
		TArray<FString> W; if (l.ParseIntoArrayWS(W) != 4) continue; ++Count; const FVector V(FCString::Atof(*W[1]), FCString::Atof(*W[2]), FCString::Atof(*W[3]));
		auto* N = g.Add<UAnimGraphNode_ModifyBone>([&](auto* K) { K->Node.BoneToModify.BoneName = *W[0]; K->Node.Translation = V; K->Node.TranslationMode = BMM_Additive; K->Node.TranslationSpace = BCS_ParentBoneSpace; });
		if (UEdGraphPin* T = N->FindPin(TEXT("Translation"))) { T->DefaultValue = FString::Printf(TEXT("%f,%f,%f"), V.X, V.Y, V.Z); } else g.Fail(TEXT("no Translation")); Next(N);
	}
	Next(g.Add<UAnimGraphNode_ComponentToLocalSpace>([](auto*) {})); g.Link(Last, Pose(Root[0], EGPD_Input)); const bool Ok = Compile(BP) && Save(BP); UE_LOG(LogOzzy, Warning, TEXT("OZZY joints %d"), Count); return Ok && Count == 17;
}
static UBlueprint* Blueprint(UClass* Parent, const TCHAR* Path) { return FKismetEditorUtilities::CreateBlueprint(Parent, CreatePackage(Path), *FPackageName::GetShortName(Path), BPTYPE_Normal, UBlueprint::StaticClass(), UBlueprintGeneratedClass::StaticClass()); }
static UBlueprint* Starter(UClass* Parent, const TCHAR* Path, UClass* Worker)      // one of Stray's small blueprints, made anew: all it does more is start our own
{
	UBlueprint* BP = Blueprint(Parent, Path); FGraph g = FGraph::Event(BP, AActor::StaticClass(), TEXT("ReceiveBeginPlay")); UClass* PLAY = UGameplayStatics::StaticClass();
	UEdGraphPin* T = g.Call(UKismetMathLibrary::StaticClass(), TEXT("MakeTransform")); UEdGraphPin* A = g.Call(PLAY, TEXT("BeginDeferredActorSpawnFromClass"), { { TEXT("ActorClass"), Worker }, { TEXT("SpawnTransform"), T }, { TEXT("CollisionHandlingOverride"), TEXT("AlwaysSpawn") } }); g.Call(PLAY, TEXT("FinishSpawningActor"), { { TEXT("Actor"), A }, { TEXT("SpawnTransform"), T } });
	return Compile(BP) ? BP : nullptr;
}
int32 UOzzyMakeCommandlet::Main(const FString& Params)
{
	FString Bones; FParse::Value(*Params, TEXT("bones="), Bones); bool Ok = Joints(Bones);
	UClass* PLAY = UGameplayStatics::StaticClass(); UClass* PRIM = UPrimitiveComponent::StaticClass(); UClass* FURC = UGFurComponent::StaticClass(); UClass* SKIN = USkinnedMeshComponent::StaticClass(); UClass* BODY = USkeletalMeshComponent::StaticClass(); UClass* MAT = UMaterialInstanceDynamic::StaticClass();
	auto* Body = StandIn<USkeletalMesh>(TEXT("Mesh/SKM_Ozz"), TEXT("/Engine/EngineMeshes/SkeletalCube")); auto* Fur = StandIn<USkeletalMesh>(TEXT("Mesh/Ozz_Furmesh"), TEXT("/Engine/EngineMeshes/SkeletalCube"));
	auto* Coat = StandIn<UTexture2D>(TEXT("Ozzy/T_OzzyFur"), TEXT("/Engine/EngineResources/WhiteSquareTexture")); auto* Growth = StandIn<UTexture2D>(TEXT("Ozzy/T_OzzyFurGrowth"), TEXT("/Engine/EngineResources/WhiteSquareTexture"));
	const TArray<FString> Looks = { TEXT("Body"), TEXT("Head"), TEXT("Eye"), TEXT("Fringe"), TEXT("Hair") };      // in the order of the model's material slots, which are empty
	UBlueprint* Actor = Blueprint(AActor::StaticClass(), CAT TEXT("BP/Bp_Cat_Cinematic")); { auto* C = Actor->SimpleConstructionScript; auto* S = C->CreateNode(BODY, TEXT("SKM_Cat")); C->AddNode(S); S->AddChildNode(C->CreateNode(FURC, TEXT("GFur"))); } Ok &= Compile(Actor) && Save(Actor); UClass* ACTOR = Actor->GeneratedClass;

	UBlueprint* BP = Blueprint(AActor::StaticClass(), CAT TEXT("Ozzy/BP_Ozzy"));
	for (const TCHAR* n : { TEXT("Play"), TEXT("Film") }) { Var(BP, *(FString(n) + TEXT("From")), UEdGraphSchema_K2::PC_Object, UMaterialInterface::StaticClass()); Var(BP, *(FString(n) + TEXT("Skin")), UEdGraphSchema_K2::PC_Object, MAT); }
	for (auto& n : Looks) Var(BP, *n, UEdGraphSchema_K2::PC_Object, UMaterialInterface::StaticClass());
	auto Name = [&](FGraph& g, UEdGraphPin* O) { return g.Call(SYS, TEXT("GetObjectName"), { { TEXT("Object"), O } }); };
	auto Differ = [&](FGraph& g, UEdGraphPin* A, const FVal& B) { return g.Call(UKismetMathLibrary::StaticClass(), TEXT("NotEqual_ObjectObject"), { { TEXT("A"), A }, { TEXT("B"), B } }); };
	auto Valid = [&](FGraph& g, UEdGraphPin* O) { return g.Call(SYS, TEXT("IsValid"), { { TEXT("Object"), O } }); };
	auto Look = [&](FGraph& g, UEdGraphPin* C, int32 i) { return g.Call(PRIM, TEXT("GetMaterial"), { { TEXT("self"), C }, { TEXT("ElementIndex"), i } }); };
	auto Wear = [&](FGraph& g, UEdGraphPin* C, int32 i, const FVal& M) { g.Call(PRIM, TEXT("SetMaterial"), { { TEXT("self"), C }, { TEXT("ElementIndex"), i }, { TEXT("Material"), M } }); };
	auto Dress = [&](FGraph& g, UEdGraphPin* S, UEdGraphPin* F, const FString& Who)
	{
		g.If(Differ(g, g.Get(SKIN, TEXT("SkeletalMesh"), S), FVal(Body)), [&] {
			g.Call(SKIN, TEXT("SetSkeletalMesh"), { { TEXT("self"), S }, { TEXT("NewMesh"), FVal(Body) }, { TEXT("bReinitPose"), false } }); g.Set(FURC, TEXT("SkeletalGrowMesh"), FVal(Fur), F); g.Call(FURC, TEXT("RegenerateFur"), { { TEXT("self"), F } });
		});
		for (int32 i = 0; i < Looks.Num(); ++i) g.If(Differ(g, Look(g, S, i), g.Get(nullptr, *Looks[i])), [&] { Wear(g, S, i, g.Get(nullptr, *Looks[i])); });
		const FString From = Who + TEXT("From"), Skin = Who + TEXT("Skin");
		g.If(Differ(g, Look(g, F, 0), g.Get(nullptr, *Skin)), [&] {      // Stray puts its own fur on again when the backpack comes on or off, and all through a cutscene
			g.If(Differ(g, Look(g, F, 0), g.Get(nullptr, *From)), [&] {
				g.Set(nullptr, *From, Look(g, F, 0)); g.Set(nullptr, *Skin, g.Call(UKismetMaterialLibrary::StaticClass(), TEXT("CreateDynamicMaterialInstance"), { { TEXT("Parent"), g.Get(nullptr, *From) } }));
				g.Call(MAT, TEXT("SetTextureParameterValue"), { { TEXT("self"), g.Get(nullptr, *Skin) }, { TEXT("ParameterName"), TEXT("Base Texture") }, { TEXT("Value"), FVal(Coat) } }); g.Call(MAT, TEXT("SetTextureParameterValue"), { { TEXT("self"), g.Get(nullptr, *Skin) }, { TEXT("ParameterName"), TEXT("Fur Blend Mask") }, { TEXT("Value"), FVal(Growth) } });
			});
			Wear(g, F, 0, g.Get(nullptr, *Skin));
		});
	};
	{
		FGraph g = FGraph::Function(BP, TEXT("Dress")); UEdGraphPin* Me = g.Call(PLAY, TEXT("GetPlayerPawn")); auto Part = [&](UClass* C) { return g.Call(AActor::StaticClass(), TEXT("GetComponentByClass"), { { TEXT("self"), Me }, { TEXT("ComponentClass"), C } }); };
		g.If(Valid(g, Me), [&] { g.As(Part(FURC), FURC, [&](UEdGraphPin* F) { g.As(Part(BODY), BODY, [&](UEdGraphPin* S) { Dress(g, S, F, TEXT("Play")); }); }); });
		g.Each(g.Call(PLAY, TEXT("GetAllActorsOfClass"), { { TEXT("ActorClass"), ACTOR } }, TEXT("OutActors")), [&](UEdGraphPin* A) { g.As(A, ACTOR, [&](UEdGraphPin* C) {
			UEdGraphPin* S = g.Get(ACTOR, TEXT("SKM_Cat"), C); UEdGraphPin* F = g.Get(ACTOR, TEXT("GFur"), C); UEdGraphPin* N = Name(g, Look(g, F, 0)); UClass* STR = UKismetStringLibrary::StaticClass();
			auto Has = [&](const TCHAR* T) { return g.Call(STR, TEXT("StartsWith"), { { TEXT("SourceString"), N }, { TEXT("InPrefix"), T } }); };      // in the cutscenes all cats are of one kind: the others are told by their own fur
			g.If(g.Call(UKismetMathLibrary::StaticClass(), TEXT("BooleanOR"), { { TEXT("A"), Has(TEXT("M_Fur_2sidedshading")) }, { TEXT("B"), Has(TEXT("MaterialInstanceDynamic")) } }), [&] { Dress(g, S, F, TEXT("Film")); });
		}); });
	}
	Compile(BP);
	{
		FGraph g = FGraph::Event(BP, AActor::StaticClass(), TEXT("ReceiveBeginPlay")); UEdGraphPin* Mac = g.Call(UKismetStringLibrary::StaticClass(), TEXT("EqualEqual_StrStr"), { { TEXT("A"), g.Call(PLAY, TEXT("GetPlatformName")) }, { TEXT("B"), TEXT("Mac") } });
		for (auto& n : Looks)      // Windows and Mac need other shaders: each loads only its own materials
		{
			auto Path = [&](const TCHAR* Dir) { return FString::Printf(CAT TEXT("%s/MI_Ozzy%s.MI_Ozzy%s"), Dir, *n, *n); };
			UEdGraphPin* P = g.Call(SYS, TEXT("MakeSoftObjectPath"), { { TEXT("PathString"), g.Call(UKismetMathLibrary::StaticClass(), TEXT("SelectString"), { { TEXT("A"), Path(TEXT("ForMacOS")) }, { TEXT("B"), Path(TEXT("Material")) }, { TEXT("bPickA"), Mac } }) } });
			g.As(g.Call(SYS, TEXT("LoadAsset_Blocking"), { { TEXT("Asset"), g.Call(SYS, TEXT("Conv_SoftObjPathToSoftObjRef"), { { TEXT("SoftObjectPath"), P } }) } }), UMaterialInterface::StaticClass(), [&](UEdGraphPin* M) { g.Set(nullptr, *n, M); });
		}
		auto* Self = g.Add<UK2Node_Self>([](auto*) {});
		g.Call(SYS, TEXT("K2_SetTimer"), { { TEXT("Object"), Self->FindPin(UEdGraphSchema_K2::PN_Self) }, { TEXT("FunctionName"), TEXT("Dress") }, { TEXT("Time"), .015f }, { TEXT("bLooping"), true } });
	}
	Ok &= Compile(BP) && Save(BP);
	UBlueprint* Cam = Starter(AHKPlayerCameraManager::StaticClass(), TEXT("/Game/Technical/BP_HKPlayerCameraManager"), BP->GeneratedClass); UBlueprint* Menu = Starter(APlayerController::StaticClass(), TEXT("/Game/Technical/BP_MenuPlayerController"), BP->GeneratedClass); if (!Cam || !Menu) return 1;
	auto* D = Cast<AHKPlayerCameraManager>(Cam->GeneratedClass->GetDefaultObject()); D->m_maxDriftVelocity = FVector(175); D->m_driftDeceleration = FVector(300); D->m_maxDriftingAngularVelocity = 0; Cast<APlayerController>(Menu->GeneratedClass->GetDefaultObject())->CheatClass = UHKCheatManager::StaticClass();
	Ok &= Save(Cam) && Save(Menu) && !FGraph::Bad; UE_LOG(LogOzzy, Warning, TEXT("OZZY %s, graph faults %d"), Ok ? TEXT("MADE") : TEXT("FAILED"), FGraph::Bad); return Ok ? 0 : 1;
}
