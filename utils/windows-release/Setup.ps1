param([string]$GameData, [switch]$PrepareOnly, [switch]$Repair, [switch]$NonInteractive)
$ErrorActionPreference = 'Stop'
function Read-GameDataPreference([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return $null }
    $section = ''
    foreach ($line in [IO.File]::ReadAllLines($Path, [Text.Encoding]::Default)) {
        if ($line -match '^\s*\[([^]]+)\]') { $section = $Matches[1] }
        elseif ($section -eq 'Game' -and $line -match '^\s*DataPath\s*=\s*(.*?)\s*$') { return $Matches[1] }
    }
    return $null
}
function Save-GameDataPreference([string]$Path, [string]$Value) {
    $lines = New-Object 'System.Collections.Generic.List[string]'
    if (Test-Path -LiteralPath $Path) { $lines.AddRange([IO.File]::ReadAllLines($Path, [Text.Encoding]::Default)) }
    $inGame = $false; $hasGame = $false; $written = $false
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match '^\s*\[([^]]+)\]') {
            if ($inGame -and -not $written) { $lines.Insert($i, "DataPath=$Value"); $written = $true; $i++ }
            $inGame = $Matches[1] -eq 'Game'; $hasGame = $hasGame -or $inGame
        } elseif ($inGame -and $lines[$i] -match '^\s*DataPath\s*=') {
            if (-not $written) { $lines[$i] = "DataPath=$Value"; $written = $true }
            else { $lines.RemoveAt($i); $i-- }
        }
    }
    if (-not $hasGame) { $lines.Add(''); $lines.Add('[Game]') }
    if (-not $written) { $lines.Add("DataPath=$Value") }
    # UTF-16 BOM preserves non-ASCII paths with the engine's Windows INI API.
    [IO.File]::WriteAllLines($Path, $lines.ToArray(), [Text.Encoding]::Unicode)
}
try {
    $root = Split-Path -Parent $PSScriptRoot
    $manifest = Join-Path $root 'beta-assets/manifest.json'
    $marker = Join-Path $root '.beta-assets-ready'
    $ini = Join-Path $root 're3betamod.ini'
    Add-Type -Path (Join-Path $PSScriptRoot 'AssetInstaller.cs') -ReferencedAssemblies System.Web.Extensions,System.IO.Compression
    $explicitSource = -not [string]::IsNullOrWhiteSpace($GameData)
    if (-not $explicitSource) {
        $candidates = @((Read-GameDataPreference $ini))
        $parent = Split-Path -Parent $root
        $candidates += @((Join-Path $parent 'gta3pcdata'), (Join-Path $parent 'gta3pc'), (Join-Path $parent 'gta3'), (Join-Path $parent 're3'))
        foreach ($candidate in $candidates) {
            if ([string]::IsNullOrWhiteSpace($candidate)) { continue }
            try { $GameData = [BetaAssetInstaller]::ResolveGameData($candidate); break } catch { $GameData = $null }
        }
    }
    if (-not $GameData) {
        if ($NonInteractive) { throw 'No source data found. Supply -GameData with a classic GTA III or unmodified re3 data folder.' }
        Add-Type -AssemblyName System.Windows.Forms
        $dialog = New-Object System.Windows.Forms.FolderBrowserDialog
        $dialog.Description = 'Select classic GTA III or unmodified re3 data (models, data and anim). GTA3.exe is not required.'
        $dialog.ShowNewFolderButton = $false
        if ($dialog.ShowDialog() -ne 'OK') { $dialog.Dispose(); exit 2 }
        $GameData = $dialog.SelectedPath; $dialog.Dispose()
    }
    $GameData = [BetaAssetInstaller]::ResolveGameData($GameData)
    $ready = (Test-Path -LiteralPath $marker) -and ((Get-Content -LiteralPath $marker -Raw).Trim() -eq (Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash.ToLowerInvariant())
    foreach ($required in @('models/re3beta/beta.img', 'models/re3beta/beta.dir', 'models/re3beta/claudebeta.img', 'features/templates/data/default.ide.bin')) {
        if (-not (Test-Path -LiteralPath (Join-Path $root $required))) { $ready = $false }
    }
    if (-not $ready -or $explicitSource -or $Repair) {
        [BetaAssetInstaller]::Install($root, $GameData)
    }
    Save-GameDataPreference $ini $GameData
    if (-not $PrepareOnly) { Start-Process -FilePath (Join-Path $root 're3.exe') -WorkingDirectory $root }
} catch {
    Write-Host ('Installation failed: ' + $_.Exception.Message) -ForegroundColor Red
    Write-Host 'Use -GameData "C:\path to clean re3 or GTA III" to change source, -Repair to rebuild, or -PrepareOnly to install without starting the game.'
    exit 1
}
