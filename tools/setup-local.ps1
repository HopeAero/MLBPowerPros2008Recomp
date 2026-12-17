# One-step local setup and build of MLB Power Pros 2008 PC from this repository (Windows).
# Run it with SETUP-LOCAL.cmd, or from PowerShell in the repository folder:
#   powershell -ExecutionPolicy Bypass -File tools\setup-local.ps1
# It reuses an older working copy's local\ folder (disc files, tools, Wiicompiled clone, caches, saves)
# when it finds one, so nothing has to be downloaded or extracted again. Without one, pass your disc
# image and DolphinTool:
#   powershell -ExecutionPolicy Bypass -File tools\setup-local.ps1 -Image 'D:\Games\mlb.rvz' -DolphinTool 'C:\Dolphin\DolphinTool.exe'
param(
    [string]$OldCopy = (Join-Path $env:USERPROFILE 'MLBPowerPros2008Recomp'),
    # An extracted disc from an installed copy of the game (the Setup's <install>\Data folder).
    [string]$Disc = (Join-Path $env:USERPROFILE 'MLBPP2008-AR\Data'),
    [string]$Image,
    [string]$DolphinTool,
    [int]$Jobs = [Environment]::ProcessorCount
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$local = Join-Path $root 'local'
function Step([string]$text) { Write-Host ''; Write-Host "== $text" -ForegroundColor Cyan }
function Need([string]$command, [string]$what) {
    if (-not (Get-Command $command -ErrorAction SilentlyContinue)) { throw "$what is missing ($command not found). Install it and run this again." }
}

Need git 'Git'
Need dotnet '.NET 8 SDK'
if (-not $env:PY -and -not (Test-Path (Join-Path $env:USERPROFILE '.pyenv\pyenv-win\versions\3.12.0\python.exe'))) {
    Need python 'Python 3.12'
}
New-Item -ItemType Directory -Force $local, "$local\analysis" | Out-Null

# 1. Reuse the older copy's local folder: everything but its source tree, generated code and build
#    (those are made again here; the build keeps only its UserData: saves, Config.toml, players).
$oldLocal = Join-Path $OldCopy 'local'
if ((Test-Path $oldLocal) -and ((Resolve-Path $oldLocal).Path -ne (Resolve-Path $local).Path)) {
    Step "Copying disc files, tools and caches from $oldLocal (this can take a few minutes)"
    robocopy $oldLocal $local /E /NFL /NDL /NJH /NP /R:1 /W:1 /XD `
        (Join-Path $oldLocal 'wiicompiled-mlb') | Out-Host
    if ($LASTEXITCODE -ge 8) { throw "Copying from $oldLocal failed (robocopy $LASTEXITCODE)" }
    $oldUser = Join-Path $oldLocal 'wiicompiled-mlb\build\UserData'
    if (Test-Path $oldUser) {
        robocopy $oldUser (Join-Path $local 'wiicompiled-mlb\build\UserData') /E /NFL /NDL /NJH /NP /R:1 /W:1 `
            /XD (Join-Path $oldUser 'Logs') | Out-Host
        if ($LASTEXITCODE -ge 8) { throw "Copying saves from $oldUser failed (robocopy $LASTEXITCODE)" }
    }
    $global:LASTEXITCODE = 0
} else {
    Write-Host "No older copy at $OldCopy; setting up from scratch."
}

# 2. dtk and NKit (verified by SHA-256).
if (-not (Test-Path "$local\tools\dtk.exe")) {
    Step 'Downloading dtk and NKit'
    & (Join-Path $PSScriptRoot 'bootstrap.ps1')
}

# 3. The game's files from your disc image.
if (-not (Test-Path "$local\disc\DATA\sys\main.dol") -and (Test-Path (Join-Path $Disc 'sys\main.dol'))) {
    Step "Copying the game's files from $Disc"
    robocopy $Disc (Join-Path $local 'disc\DATA') /E /NFL /NDL /NJH /NP /R:1 /W:1 | Out-Host
    if ($LASTEXITCODE -ge 8) { throw "Copying from $Disc failed (robocopy $LASTEXITCODE)" }
    $global:LASTEXITCODE = 0
}
if (-not (Test-Path "$local\disc\DATA\sys\main.dol")) {
    if (-not $Image -or -not $DolphinTool) {
        throw 'No extracted disc in local\disc. Run again with -Image <your disc image> -DolphinTool <Dolphin folder>\DolphinTool.exe'
    }
    Step 'Extracting your disc image'
    & (Join-Path $PSScriptRoot 'phase0.ps1') -Image $Image -DolphinTool $DolphinTool
}

# 4. Wiicompiled at the pinned commit.
$lock = Get-Content -LiteralPath (Join-Path $root 'config\tools.lock.json') -Raw | ConvertFrom-Json
$vendor = Join-Path $local 'vendor\Wiicompiled'
if (-not (Test-Path "$vendor\.git")) {
    Step 'Cloning Wiicompiled'
    git clone -q $lock.wiicompiled.repository $vendor
    if ($LASTEXITCODE -ne 0) { throw 'git clone of Wiicompiled failed' }
}
cmd /c "git -C `"$vendor`" cat-file -e $($lock.wiicompiled.commit) 2>nul"
if ($LASTEXITCODE -ne 0) {
    git -C $vendor fetch -q origin
    if ($LASTEXITCODE -ne 0) { throw 'git fetch of Wiicompiled failed' }
}

# 5. Compilers: llvm-mingw (the version the build script expects), CMake and Ninja, from their
#    GitHub releases into local\tools.
function Get-Zip([string]$url, [string]$zip, [string]$into) {
    if (-not (Test-Path $zip)) {
        Write-Host "Downloading $url"
        $ProgressPreference = 'SilentlyContinue'
        Invoke-WebRequest -Uri $url -OutFile "$zip.download"
        Move-Item "$zip.download" $zip
    }
    Expand-Archive -LiteralPath $zip -DestinationPath $into -Force
}
$tools = Join-Path $local 'tools'
$llvm = Join-Path $tools 'llvm-mingw-20260616-ucrt-x86_64\bin\clang++.exe'
if (-not (Test-Path $llvm)) {
    Step 'Downloading llvm-mingw (about 190 MB)'
    $zip = Join-Path $tools 'llvm-mingw-20260616-ucrt-x86_64.zip'
    if (-not (Test-Path $zip)) {
        $ProgressPreference = 'SilentlyContinue'
        Invoke-WebRequest -Uri 'https://github.com/mstorsjo/llvm-mingw/releases/download/20260616/llvm-mingw-20260616-ucrt-x86_64.zip' -OutFile "$zip.download"
        # The build script names this zip by its SHA-256 (b9b68a4d...).
        if (-not (Get-FileHash "$zip.download" -Algorithm SHA256).Hash.ToLowerInvariant().StartsWith('b9b68a4d')) {
            Remove-Item "$zip.download"; throw 'The llvm-mingw download does not match the expected SHA-256.'
        }
        Move-Item "$zip.download" $zip
    }
    Expand-Archive -LiteralPath $zip -DestinationPath $tools -Force
}
if (-not (Get-ChildItem $tools -Directory -Filter 'cmake-*' -ErrorAction SilentlyContinue)) {
    Step 'Downloading CMake'
    Get-Zip 'https://github.com/Kitware/CMake/releases/download/v3.31.6/cmake-3.31.6-windows-x86_64.zip' `
        (Join-Path $tools 'cmake-3.31.6-windows-x86_64.zip') $tools
}
if (-not (Get-ChildItem $tools -Directory -Filter 'ninja-*' -ErrorAction SilentlyContinue)) {
    Step 'Downloading Ninja'
    Get-Zip 'https://github.com/ninja-build/ninja/releases/download/v1.12.1/ninja-win.zip' `
        (Join-Path $tools 'ninja-1.12.1.zip') (Join-Path $tools 'ninja-1.12.1')
}
$cmakeBin = Get-ChildItem (Join-Path $local 'tools') -Directory -Filter 'cmake-*' -ErrorAction SilentlyContinue |
    ForEach-Object { Join-Path $_.FullName 'bin' } | Where-Object { Test-Path (Join-Path $_ 'cmake.exe') } | Select-Object -First 1
$ninjaDir = Get-ChildItem (Join-Path $local 'tools') -Directory -Filter 'ninja-*' -ErrorAction SilentlyContinue |
    ForEach-Object { $_.FullName } | Where-Object { Test-Path (Join-Path $_ 'ninja.exe') } | Select-Object -First 1
if ($cmakeBin) { $env:PATH = "$cmakeBin;$env:PATH" }
if ($ninjaDir) { $env:PATH = "$ninjaDir;$env:PATH" }
Need cmake 'CMake'
Need ninja 'Ninja'

# 6. Patch, translate and compile.
Step 'Patching and translating the game (several minutes)'
& (Join-Path $PSScriptRoot 'wiicompiled-translate.ps1') -Fresh -Build -Threads $Jobs
Step 'Compiling'
$build = Join-Path $local 'wiicompiled-mlb\build'
if (Test-Path "$build\CMakeCache.txt") {
    # A cache from another folder would point CMake at the wrong source tree.
    $cache = Get-Content "$build\CMakeCache.txt" -Raw
    if ($cache -notmatch [regex]::Escape(($root -replace '\\', '/'))) { Remove-Item "$build\CMakeCache.txt", "$build\CMakeFiles" -Recurse -Force }
}
& (Join-Path $PSScriptRoot 'wiicompiled-build.ps1') -Jobs $Jobs

# 7. Settings: the disc folder of this copy, and Success Teams on (Marvin's face needs it).
$config = Join-Path $build 'UserData\Config.toml'
New-Item -ItemType Directory -Force (Split-Path $config) | Out-Null
$text = if (Test-Path $config) { Get-Content $config -Raw } else { '' }
$dvd = "dvd_root = '$local\disc\DATA'"
if ($text -match "(?m)^dvd_root\s*=.*$") { $text = $text -replace "(?m)^dvd_root\s*=.*$", $dvd }
elseif ($text -match "(?m)^\[paths\]") { $text = $text -replace "(?m)^\[paths\]\s*$", "[paths]`r`n$dvd" }
else { $text = "[paths]`r`n$dvd`r`n`r`n$text" }
if ($text -match "(?m)^success_teams\s*=.*$") { $text = $text -replace "(?m)^success_teams\s*=.*$", 'success_teams = true' }
elseif ($text -match "(?m)^\[exhibition\]") { $text = $text -replace "(?m)^\[exhibition\]\s*$", "[exhibition]`r`nsuccess_teams = true" }
else { $text = $text.TrimEnd() + "`r`n`r`n[exhibition]`r`nsuccess_teams = true`r`n" }
Set-Content -LiteralPath $config -Value $text -Encoding ascii

Step 'Done'
Write-Host "The game: $build\WiiCompiled.exe (PLAY.cmd in the repository folder starts it)." -ForegroundColor Green
