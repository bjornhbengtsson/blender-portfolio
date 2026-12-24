# Find Blender 5 and run install.py with it. Windows.
#   .\install.ps1 [-Blender PATH] [install.py options]
[CmdletBinding(PositionalBinding = $false)]   # or --dry-run would be taken as the path
param(
    [string]$Blender = $env:BLENDER,
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$Options = @()
)
$ErrorActionPreference = 'Stop'

if (-not $Blender) {
    $found = Get-ChildItem -Path "$env:ProgramFiles\Blender Foundation\Blender 5.*\blender.exe" -ErrorAction SilentlyContinue |
        Sort-Object { [version]($_.Directory.Name -replace '[^\d.]', '') } |
        Select-Object -Last 1 -ExpandProperty FullName
    if (-not $found) {
        $steam = "${env:ProgramFiles(x86)}\Steam\steamapps\common\Blender\blender.exe"
        if (Test-Path -LiteralPath $steam) { $found = $steam }
    }
    if (-not $found) {
        $found = Get-Command blender -CommandType Application -ErrorAction SilentlyContinue |
            Select-Object -First 1 -ExpandProperty Source
    }
    $Blender = $found
}
if ($Blender -and (Test-Path -LiteralPath $Blender -PathType Container)) {
    $Blender = Join-Path $Blender 'blender.exe'
}
if (-not $Blender -or -not (Test-Path -LiteralPath $Blender -PathType Leaf)) {
    [Console]::Error.WriteLine('Blender not found. Pass its path: .\install.ps1 -Blender "C:\path\to\blender.exe"')
    exit 1
}

Write-Host "Using $Blender"
& $Blender -b --python-exit-code 1 -P (Join-Path $PSScriptRoot 'install.py') -- @Options
exit $LASTEXITCODE
