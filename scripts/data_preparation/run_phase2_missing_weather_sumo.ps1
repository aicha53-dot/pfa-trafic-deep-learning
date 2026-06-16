$ErrorActionPreference = "Stop"

$RootDir = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$RunsDir = Join-Path $RootDir "data\raw\sumo_runs"
$RunDirs = Get-ChildItem -LiteralPath $RunsDir -Directory -Filter "phase2_*_*_*" | Sort-Object Name

function Invoke-LoggedCommand {
    param (
        [Parameter(Mandatory = $true)]
        [string]$Command,
        [Parameter(Mandatory = $true)]
        [string]$LogFile
    )

    cmd /c "$Command >> `"$LogFile`" 2>&1"
    return $LASTEXITCODE
}

if ($RunDirs.Count -ne 12) {
    throw "Expected 12 Phase 2 non-clear weather run directories, found $($RunDirs.Count). Run 00_prepare_phase2_weather_sumo_runs.py first."
}

foreach ($RunDir in $RunDirs) {
    if ($RunDir.Name -notmatch "^phase2_(\d{2})_([^_]+)_([^_]+)$") {
        throw "Unexpected Phase 2 directory name: $($RunDir.Name)"
    }

    $Hour = $Matches[1]
    $Scenario = $Matches[2]
    $Weather = $Matches[3]
    $ExpectedCsv = Join-Path $RunDir.FullName "edgeData_${Scenario}_${Hour}_${Weather}.csv"
    $ExpectedXml = Join-Path $RunDir.FullName "edgeData_${Scenario}_${Hour}_${Weather}.xml"
    $LogFile = Join-Path $RunDir.FullName "phase2_weather_run.log"

    if ((Test-Path -LiteralPath $ExpectedCsv) -and ((Get-Item -LiteralPath $ExpectedCsv).Length -gt 0)) {
        Write-Host "SKIP $($RunDir.Name) - CSV already exists"
        continue
    }

    Write-Host "RUN  $($RunDir.Name)"
    Push-Location $RunDir.FullName
    try {
        if (Test-Path -LiteralPath $ExpectedXml) {
            "=== $($RunDir.Name) csv-from-existing-xml $(Get-Date -Format s) ===" | Out-File -LiteralPath $LogFile -Encoding utf8
            $ExitCode = Invoke-LoggedCommand -Command "python xml_to_csv.py" -LogFile $LogFile
            if (($ExitCode -eq 0) -and (Test-Path -LiteralPath $ExpectedCsv) -and ((Get-Item -LiteralPath $ExpectedCsv).Length -gt 0)) {
                Write-Host "DONE $($RunDir.Name) - CSV created from existing XML"
                continue
            }
            "Existing XML conversion failed or produced no CSV; rebuilding run." | Out-File -LiteralPath $LogFile -Append -Encoding utf8
        }

        "=== $($RunDir.Name) build $(Get-Date -Format s) ===" | Out-File -LiteralPath $LogFile -Encoding utf8
        $ExitCode = Invoke-LoggedCommand -Command "build.bat" -LogFile $LogFile
        if ($ExitCode -ne 0) {
            throw "build.bat failed with exit code $ExitCode"
        }

        "=== $($RunDir.Name) sumo $(Get-Date -Format s) ===" | Out-File -LiteralPath $LogFile -Append -Encoding utf8
        $ExitCode = Invoke-LoggedCommand -Command "run.bat" -LogFile $LogFile
        if ($ExitCode -ne 0) {
            throw "run.bat failed with exit code $ExitCode"
        }

        "=== $($RunDir.Name) csv $(Get-Date -Format s) ===" | Out-File -LiteralPath $LogFile -Append -Encoding utf8
        $ExitCode = Invoke-LoggedCommand -Command "python xml_to_csv.py" -LogFile $LogFile
        if ($ExitCode -ne 0) {
            throw "xml_to_csv.py failed with exit code $ExitCode"
        }

        if (-not (Test-Path -LiteralPath $ExpectedCsv)) {
            throw "Expected CSV was not created: $ExpectedCsv"
        }
        if ((Get-Item -LiteralPath $ExpectedCsv).Length -le 0) {
            throw "Expected CSV is empty: $ExpectedCsv"
        }

        Write-Host "DONE $($RunDir.Name)"
    }
    finally {
        Pop-Location
    }
}

Write-Host "Phase 2 weather SUMO run execution finished."
