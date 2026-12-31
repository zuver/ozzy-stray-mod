using UnrealBuildTool;
public class OzzyMake : ModuleRules
{
	public OzzyMake(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs; bEnableUndefinedIdentifierWarnings = false; PublicIncludePaths.Add(ModuleDirectory);
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "Hk_project", "GFur", "UnrealEd", "BlueprintGraph", "Kismet", "KismetCompiler", "AnimGraph", "AnimGraphRuntime" });
	}
}
