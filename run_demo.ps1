param([switch]$NoOpen)
$ErrorActionPreference = 'Stop'

$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCommand) {
    $pythonCommand = Get-Command python3 -ErrorAction SilentlyContinue
}
if (-not $pythonCommand) {
    throw 'Python 3.10+ is required. Please install Python and ensure it is in PATH.'
}
$pythonExecutable = $pythonCommand.Source

$runLabel = 'demo_' + (Get-Date -Format 'yyyyMMdd_HHmmss_fff')
$outputPath = Join-Path $PSScriptRoot ('runs\' + $runLabel)
$pipelinePath = Join-Path $PSScriptRoot 'feedback-review\scripts\feedback_pipeline.py'
& $pythonExecutable -X utf8 $pipelinePath demo --out $outputPath
if ($LASTEXITCODE -ne 0) {
    throw 'The demo failed. Read the error above and keep the previous results.'
}
Write-Host ''
Write-Host 'Saved AI analysis was revalidated. A new output folder was created.'
Write-Host $outputPath
if (-not $NoOpen) {
    $viewerPath = Join-Path $outputPath '可视化报告.html'
    if (Test-Path -LiteralPath $viewerPath) {
        Invoke-Item -LiteralPath $viewerPath
    } else {
        Invoke-Item -LiteralPath $outputPath
    }
}
