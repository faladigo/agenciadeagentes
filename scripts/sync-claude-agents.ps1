param(
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path,
    [string]$Destination = (Join-Path $HOME ".claude\agents"),
    [switch]$BuildGuide = $true
)

$ErrorActionPreference = "Stop"

$agentFolders = @(
    "academic",
    "design",
    "engineering",
    "game-development",
    "marketing",
    "paid-media",
    "sales",
    "product",
    "project-management",
    "testing",
    "support",
    "spatial-computing",
    "specialized"
)

function Add-ClaudeToUserPath {
    $claudeBin = Join-Path $HOME ".local\bin"
    $claudeExe = Join-Path $claudeBin "claude.exe"
    if (-not (Test-Path $claudeExe)) {
        return
    }

    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $parts = @()
    if (-not [string]::IsNullOrWhiteSpace($userPath)) {
        $parts = $userPath -split ";"
    }

    if ($parts -notcontains $claudeBin) {
        $newPath = if ([string]::IsNullOrWhiteSpace($userPath)) {
            $claudeBin
        } else {
            "$userPath;$claudeBin"
        }
        [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
    }

    if (($env:Path -split ";") -notcontains $claudeBin) {
        $env:Path += ";$claudeBin"
    }
}

New-Item -ItemType Directory -Force -Path $Destination | Out-Null
Add-ClaudeToUserPath

$copied = 0

foreach ($folder in $agentFolders) {
    $sourceFolder = Join-Path $RepoRoot $folder
    if (-not (Test-Path $sourceFolder)) {
        continue
    }

    Get-ChildItem -Path $sourceFolder -Filter *.md -File -Recurse |
        ForEach-Object {
            $firstLine = Get-Content -Path $_.FullName -TotalCount 1 -Encoding UTF8
            if ($firstLine -eq "---") {
                Copy-Item -Path $_.FullName -Destination $Destination -Force
                $copied++
            }
        }
}

if ($BuildGuide) {
    $guideScript = Join-Path $PSScriptRoot "build-agency-guide.ps1"
    if (Test-Path $guideScript) {
        & $guideScript | Out-Host
    }
}

$installedCount = (Get-ChildItem -Path $Destination -File | Measure-Object).Count
Write-Host "claude_agents_destination=$Destination"
Write-Host "copied_this_run=$copied"
Write-Host "installed_total=$installedCount"
