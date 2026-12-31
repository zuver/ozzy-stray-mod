// a small writer for blueprint graphs: each call adds nodes after the last one
#pragma once
#include "CoreMinimal.h"
#include "EdGraphSchema_K2.h"
#include "K2Node_CallFunction.h"
#include "K2Node_CallArrayFunction.h"
#include "K2Node_DynamicCast.h"
#include "K2Node_Event.h"
#include "K2Node_ExecutionSequence.h"
#include "K2Node_FunctionEntry.h"
#include "K2Node_GetArrayItem.h"
#include "K2Node_IfThenElse.h"
#include "K2Node_Self.h"
#include "K2Node_VariableGet.h"
#include "K2Node_VariableSet.h"
#include "Kismet/KismetArrayLibrary.h"
#include "Kismet/KismetMathLibrary.h"
#include "Kismet/KismetStringLibrary.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
DECLARE_LOG_CATEGORY_EXTERN(LogOzzy, Log, All);
struct FVal
{
	UEdGraphPin* P = nullptr; FString S; UObject* O = nullptr;
	FVal(UEdGraphPin* In) : P(In) {} FVal(const TCHAR* In) : S(In) {} FVal(const FString& In) : S(In) {} FVal(int32 In) : S(FString::FromInt(In)) {} FVal(float In) : S(FString::SanitizeFloat(In)) {} FVal(bool In) : S(In ? TEXT("true") : TEXT("false")) {} FVal(UObject* In) : O(In) {} FVal(UClass* In) : O(In) {}
};
struct FArg { const TCHAR* Key; FVal Value; FArg(const TCHAR* K, const FVal& V) : Key(K), Value(V) {} };
typedef TArray<FArg> FArgs;
struct FGraph
{
	UBlueprint* BP; UEdGraph* G; UEdGraphPin* X = nullptr; int32 Loops = 0; static int32 Bad;
	template<class T> T* Add(TFunctionRef<void(T*)> Setup) { T* N = NewObject<T>(G); N->CreateNewGuid(); G->AddNode(N, false, false); Setup(N); N->PostPlacedNewNode(); N->AllocateDefaultPins(); return N; }
	void Fail(const FString& Why) { ++Bad; UE_LOG(LogOzzy, Error, TEXT("GRAPH %s: %s"), *G->GetName(), *Why); }
	void Link(UEdGraphPin* A, UEdGraphPin* B) { if (!A || !B || !G->GetSchema()->TryCreateConnection(A, B)) Fail(FString::Printf(TEXT("cannot join %s and %s of %s"), A ? *A->GetName() : TEXT("-"), B ? *B->GetName() : TEXT("-"), B ? *B->GetOwningNode()->GetName() : TEXT("-"))); }
	void Put(UEdGraphNode* N, const TCHAR* Pin, const FVal& V)
	{
		UEdGraphPin* P = N->FindPin(Pin, EGPD_Input); if (!P) { Fail(FString::Printf(TEXT("no input %s on %s"), Pin, *N->GetName())); return; }
		if (V.P) Link(V.P, P); else if (V.O) { P->DefaultObject = V.O; N->PinDefaultValueChanged(P); } else { P->DefaultValue = V.S; N->PinDefaultValueChanged(P); }
	}
	void Then(UEdGraphNode* N) { UEdGraphPin* I = N->FindPin(UEdGraphSchema_K2::PN_Execute); if (I) { Link(X, I); X = N->FindPin(UEdGraphSchema_K2::PN_Then); } }
	UEdGraphPin* Call(UClass* C, const TCHAR* F, const FArgs& A = {}, const TCHAR* Out = TEXT("ReturnValue"))
	{
		UFunction* Fn = C->FindFunctionByName(F); if (!Fn) { Fail(FString::Printf(TEXT("no function %s"), F)); return nullptr; }
		UK2Node_CallFunction* N = Fn->HasMetaData(TEXT("ArrayParm")) ? (UK2Node_CallFunction*)Add<UK2Node_CallArrayFunction>([&](auto* K) { K->SetFromFunction(Fn); }) : Add<UK2Node_CallFunction>([&](auto* K) { K->SetFromFunction(Fn); });
		for (auto& a : A) Put(N, a.Key, a.Value); Then(N); return N->FindPin(Out);
	}
	UEdGraphPin* Get(UClass* Owner, const TCHAR* Var, UEdGraphPin* Of = nullptr)
	{
		auto* N = Add<UK2Node_VariableGet>([&](auto* K) { if (Owner) K->VariableReference.SetExternalMember(Var, Owner); else K->VariableReference.SetSelfMember(Var); });
		if (Of) Link(Of, N->FindPin(UEdGraphSchema_K2::PN_Self)); return N->FindPin(Var);
	}
	void Set(UClass* Owner, const TCHAR* Var, const FVal& V, UEdGraphPin* Of = nullptr)
	{
		auto* N = Add<UK2Node_VariableSet>([&](auto* K) { if (Owner) K->VariableReference.SetExternalMember(Var, Owner); else K->VariableReference.SetSelfMember(Var); });
		if (Of) Link(Of, N->FindPin(UEdGraphSchema_K2::PN_Self)); Put(N, Var, V); Then(N);
	}
	void If(UEdGraphPin* C, TFunctionRef<void()> Yes)      // goes on afterwards either way
	{
		auto* B = Add<UK2Node_IfThenElse>([](auto*) {}); Link(C, B->GetConditionPin()); Link(X, B->GetExecPin()); X = B->GetThenPin(); Yes(); Ends.Add(X); X = B->GetElsePin(); Join();
	}
	TArray<UEdGraphPin*> Ends;
	void Join() { UEdGraphPin* E = Ends.Pop(); auto* N = Add<UK2Node_ExecutionSequence>([](auto*) {}); UEdGraphPin* I = N->GetExecPin(); Link(X, I); if (E) Link(E, I); X = N->GetThenPinGivenIndex(0); }
	void As(UEdGraphPin* Obj, UClass* C, TFunctionRef<void(UEdGraphPin*)> Yes)
	{
		auto* D = Add<UK2Node_DynamicCast>([&](auto* K) { K->TargetType = C; K->SetPurity(false); }); Link(Obj, D->GetCastSourcePin()); Link(X, D->GetExecPin()); X = D->GetValidCastPin(); Yes(D->GetCastResultPin()); Ends.Add(X); X = D->GetInvalidCastPin(); Join();
	}
	void Each(UEdGraphPin* Array, TFunctionRef<void(UEdGraphPin*)> Body)
	{
		const FString V = FString::Printf(TEXT("i_%s_%d"), *G->GetName(), Loops++); FEdGraphPinType T; T.PinCategory = UEdGraphSchema_K2::PC_Int; FBlueprintEditorUtils::AddMemberVariable(BP, *V, T);
		Set(nullptr, *V, 0); UClass* M = UKismetMathLibrary::StaticClass(); UEdGraphPin* L = Call(UKismetArrayLibrary::StaticClass(), TEXT("Array_Length"), { { TEXT("TargetArray"), Array } });
		auto* B = Add<UK2Node_IfThenElse>([](auto*) {}); Link(Call(M, TEXT("Less_IntInt"), { { TEXT("A"), Get(nullptr, *V) }, { TEXT("B"), L } }), B->GetConditionPin()); Link(X, B->GetExecPin()); X = B->GetThenPin();
		auto* I = Add<UK2Node_GetArrayItem>([](auto*) {}); Link(Array, I->GetTargetArrayPin()); Link(Get(nullptr, *V), I->GetIndexPin()); Body(I->GetResultPin());
		Set(nullptr, *V, Call(M, TEXT("Add_IntInt"), { { TEXT("A"), Get(nullptr, *V) }, { TEXT("B"), 1 } })); Link(X, B->GetExecPin()); X = B->GetElsePin();
	}
	static FGraph Function(UBlueprint* BP, const TCHAR* Name)
	{
		FGraph R; R.BP = BP; R.G = FBlueprintEditorUtils::CreateNewGraph(BP, Name, UEdGraph::StaticClass(), UEdGraphSchema_K2::StaticClass()); FBlueprintEditorUtils::AddFunctionGraph<UClass>(BP, R.G, true, nullptr);
		TArray<UK2Node_FunctionEntry*> E; R.G->GetNodesOfClass(E); R.X = E[0]->FindPin(UEdGraphSchema_K2::PN_Then); return R;
	}
	static FGraph Event(UBlueprint* BP, UClass* C, const TCHAR* Name)
	{
		FGraph R; R.BP = BP; R.G = FBlueprintEditorUtils::FindEventGraph(BP); auto* E = R.Add<UK2Node_Event>([&](auto* K) { K->EventReference.SetExternalMember(Name, C); K->bOverrideFunction = true; }); R.X = E->FindPin(UEdGraphSchema_K2::PN_Then); return R;
	}
};
