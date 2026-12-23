using UnrealBuildTool;

public class DamnCactusTarget : TargetRules
{
	public DamnCactusTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V8;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
		ExtraModuleNames.Add("DamnCactus");
	}
}
