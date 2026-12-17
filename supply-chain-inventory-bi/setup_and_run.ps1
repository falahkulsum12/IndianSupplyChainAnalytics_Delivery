param(
    [switch]$PreviewOnly
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$DataDir = Join-Path $Root "data"
$ExprFile = Join-Path $Root "IndianSupplyChainAnalytics.SemanticModel\definition\expressions.tmdl"
$PbipFile = Join-Path $Root "IndianSupplyChainAnalytics.pbip"
$HtmlPreview = Join-Path $Root "assets\live_dashboard_preview.html"

if (-not (Test-Path $DataDir)) {
    throw "Missing data directory: $DataDir"
}

if (Test-Path $ExprFile) {
    $escaped = $DataDir.Replace('"', '""')
    $content = Get-Content -Path $ExprFile -Raw -Encoding UTF8
    $updated = [regex]::Replace(
        $content,
        'expression DataFolderPath = ".*?"',
        "expression DataFolderPath = `"$escaped`""
    )
    [System.IO.File]::WriteAllText($ExprFile, $updated, (New-Object System.Text.UTF8Encoding $false))
    Write-Host "Configured DataFolderPath -> $DataDir" -ForegroundColor Green
}

if ($PreviewOnly) {
    Write-Host "Opening interactive HTML Control Tower..." -ForegroundColor Cyan
    Start-Process $HtmlPreview
    exit 0
}

$pbiCandidates = @(
    (Get-Command "PBIDesktopStore.exe" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue),
    (Get-Command "PBIDesktop.exe" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue),
    "$env:ProgramFiles\Microsoft Power BI Desktop\bin\PBIDesktop.exe",
    "$env:LOCALAPPDATA\Microsoft\WindowsApps\PBIDesktopStore.exe"
) | Where-Object { $_ -and (Test-Path $_) }

if ($pbiCandidates.Count -gt 0) {
    $exe = $pbiCandidates[0]
    Write-Host "Launching Power BI Desktop ($exe)..." -ForegroundColor Cyan
    Start-Process -FilePath $exe -ArgumentList "`"$PbipFile`""
} else {
    Write-Host "Power BI Desktop CLI not detected; trying default .pbip handler and opening HTML preview..." -ForegroundColor Yellow
    try { Start-Process $PbipFile } catch { Start-Process $HtmlPreview }
}
