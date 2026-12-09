param([Parameter(ValueFromRemainingArguments = $true)][string[]]$AppArgs)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$python = Join-Path $projectRoot 'local/vendor/decompdecomp/.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Install the pinned decompdecomp environment first; see docs/decompilacion.md.'
}

$settings = @{
    DECOMP_HOME = Join-Path $projectRoot 'local/decomp'
    DECOMPNET_TOOLCHAINS = Join-Path $projectRoot 'local/tools/decompdecomp'
    PYTHONUTF8 = '1'
    PATH = (Split-Path $python -Parent) + ';' + $env:PATH
}
$previous = @{}
try {
    foreach ($name in $settings.Keys) {
        $previous[$name] = [Environment]::GetEnvironmentVariable($name, 'Process')
        [Environment]::SetEnvironmentVariable($name, $settings[$name], 'Process')
    }
    & $python -m decompnet.app.cli @AppArgs
    if ($LASTEXITCODE -ne 0) { throw "decompdecomp exited with code $LASTEXITCODE" }
}
finally {
    foreach ($name in $previous.Keys) {
        [Environment]::SetEnvironmentVariable($name, $previous[$name], 'Process')
    }
}
