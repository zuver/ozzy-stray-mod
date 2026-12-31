# Puts Ozzy into Stray, or takes him out again (-Remove). Reads Stray's own files, never changes them, and does not use the internet.
param([string]$Stray, [switch]$Remove)
$ErrorActionPreference = 'Stop'; $here = Split-Path -Parent $MyInvocation.MyCommand.Path; $paks = 'Hk_project\Content\Paks'; $main = 'Hk_project-WindowsNoEditor.pak'; $mine = 'OzzyCat_P.pak', 'OzzyCat_Stray_P.pak'

function Find-Stray {
    $roots = @()
    foreach ($k in 'HKCU:\Software\Valve\Steam', 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam') {
        $s = Get-ItemProperty $k -ErrorAction SilentlyContinue; foreach ($p in $s.SteamPath, $s.InstallPath) { if ($p) { $roots += $p } }
    }
    foreach ($r in @($roots)) { $v = Join-Path $r 'steamapps\libraryfolders.vdf'; if (Test-Path $v) { foreach ($m in [regex]::Matches((Get-Content $v -Raw -Encoding UTF8), '"path"\s+"([^"]+)"')) { $roots += $m.Groups[1].Value.Replace('\\', '\') } } }
    foreach ($r in $roots) { Join-Path $r 'steamapps\common\Stray' }
    $epic = Join-Path $env:ProgramData 'Epic\EpicGamesLauncher\Data\Manifests'
    if (Test-Path $epic) { foreach ($f in Get-ChildItem $epic -Filter *.item) { try { (Get-Content $f.FullName -Raw -Encoding UTF8 | ConvertFrom-Json).InstallLocation } catch { } } }
    Get-ItemProperty 'HKLM:\SOFTWARE\WOW6432Node\GOG.com\Games\*' -ErrorAction SilentlyContinue | ForEach-Object { $_.path }
}
function Test-Stray($p) { $p -and (Test-Path -LiteralPath (Join-Path (Join-Path $p $paks) $main) -ErrorAction SilentlyContinue) }

try {
    if (-not $Stray) { $Stray = Find-Stray | Where-Object { Test-Stray $_ } | Select-Object -First 1 }
    while (-not (Test-Stray $Stray)) {
        Write-Host 'Stray was not found. In Steam: right-click Stray, Manage, Browse local files, then copy the folder from the address bar.'
        $Stray = (Read-Host 'Paste the folder here (or press Enter to stop)').Trim().Trim('"'); if (-not $Stray) { exit 1 }
    }
    Write-Host "Stray: $Stray"
    if (Get-Process -Name 'Stray', 'Stray-Win64-Shipping' -ErrorAction SilentlyContinue) { throw 'Stray is running. Please close it and try again.' }
    $archive = Join-Path (Join-Path $Stray $paks) $main; $mods = Join-Path (Join-Path $Stray $paks) '~mods'

    if ($Remove) {
        foreach ($n in $mine) { $p = Join-Path $mods $n; if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p; Write-Host "Removed $n" } }
        Write-Host 'Ozzy is out. Stray has its own cat again.'; exit 0
    }

    $own = Join-Path $here $mine[0]; if (-not (Test-Path -LiteralPath $own)) { throw "$($mine[0]) is missing. Please unzip the whole download first." }
    $cp = New-Object System.CodeDom.Compiler.CompilerParameters; $cp.CompilerOptions = '/unsafe /optimize'; $cp.GenerateInMemory = $true; [void]$cp.ReferencedAssemblies.Add('System.dll')
    Add-Type -Path (Join-Path $here 'Kraken.cs'), (Join-Path $here 'Pak.cs') -CompilerParameters $cp
    $made = [IO.Path]::GetTempFileName()
    try {
        $n = [OzzyMod.Pak]::Make($archive, (Join-Path $here 'changes.bin'), $made); Write-Host "Made $n files from your copy of Stray"
        if (-not (Test-Path -LiteralPath $mods)) { [void](New-Item -ItemType Directory -Path $mods) }
        Copy-Item -LiteralPath $own -Destination (Join-Path $mods $mine[0]) -Force; Copy-Item -LiteralPath $made -Destination (Join-Path $mods $mine[1]) -Force
    } finally { Remove-Item -LiteralPath $made -ErrorAction SilentlyContinue }
    Write-Host 'Done. Start Stray and play as Ozzy.'; exit 0
} catch {
    $e = $_.Exception; while ($e.InnerException) { $e = $e.InnerException }
    Write-Host ''; Write-Host $e.Message -ForegroundColor Yellow; exit 1
}
