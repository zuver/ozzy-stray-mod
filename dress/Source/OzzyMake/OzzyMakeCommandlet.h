#pragma once
#include "Commandlets/Commandlet.h"
#include "OzzyMakeCommandlet.generated.h"
UCLASS() class UOzzyMakeCommandlet : public UCommandlet { GENERATED_BODY() public: virtual int32 Main(const FString& Params) override; };
