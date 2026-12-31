using UnrealBuildTool;
public class Hk_projectEditorTarget : TargetRules
{
	public Hk_projectEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor; DefaultBuildSettings = BuildSettingsVersion.V2;
		WindowsPlatform.Compiler = WindowsCompiler.VisualStudio2022; WindowsPlatform.CompilerVersion = "14.38.33130";
		ExtraModuleNames.AddRange(new string[] { "GFur", "Hk_project", "OzzyMake" });
	}
}
