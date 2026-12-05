param([string]$GameData, [switch]$PrepareOnly)
$ErrorActionPreference = 'Stop'
try {
    $root = Split-Path -Parent $PSScriptRoot
    $manifest = Join-Path $root 'beta-assets/manifest.json'
    $marker = Join-Path $root '.beta-assets-ready'
    $ready = (Test-Path -LiteralPath $marker) -and ((Get-Content -LiteralPath $marker -Raw).Trim() -eq (Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash.ToLowerInvariant())
    if (-not $ready -or $GameData) {
        if (-not $GameData) {
            Add-Type -AssemblyName System.Windows.Forms
            $dialog = New-Object System.Windows.Forms.FolderBrowserDialog
            $dialog.Description = 'Select your classic GTA III installation / Seleziona la cartella di GTA III classico'
            $dialog.ShowNewFolderButton = $false
            if ($dialog.ShowDialog() -ne 'OK') { exit 2 }
            $GameData = $dialog.SelectedPath
            $dialog.Dispose()
        }
        Add-Type -Path (Join-Path $PSScriptRoot 'AssetInstaller.cs') -ReferencedAssemblies System.Web.Extensions,System.IO.Compression
        [BetaAssetInstaller]::Install($root, $GameData)
        # A fresh release contains no personal INI. Preserve existing settings on a rerun.
        $ini = Join-Path $root 're3betamod.ini'
        if (-not (Test-Path -LiteralPath $ini)) {
            [IO.File]::WriteAllText($ini, "[Game]`r`nDataPath=$GameData`r`n", [Text.Encoding]::Default)
        }
    }
    if (-not $PrepareOnly) { Start-Process -FilePath (Join-Path $root 're3.exe') -WorkingDirectory $root }
} catch {
    Write-Host ('Installation failed / Installazione fallita: ' + $_.Exception.Message) -ForegroundColor Red
    exit 1
}
