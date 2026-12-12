# VietRetail AI - freeze research snapshot.
# Compatible with Windows PowerShell 5.1 and PowerShell 7.
# ASCII-only source avoids UTF-8-without-BOM parsing issues on Windows PowerShell.
# This script does not modify the original notebooks or M5 data.

$ErrorActionPreference = 'Stop'
$Project = 'D:\DoAnThucTe'
$Snapshot = Join-Path $Project 'releases\vietretail_research_v1_20261202'

$Important = @(
    'notebooks\data_exploration.ipynb',
    'reports\audit\data_exploration_reproduced.ipynb',
    'reports\audit\reproducibility_results.csv'
)

# Validate mandatory inputs BEFORE making a release directory.
foreach ($rel in $Important) {
    $sourcePath = Join-Path $Project $rel
    if (-not (Test-Path -LiteralPath $sourcePath -PathType Leaf)) {
        throw "Required file not found: $sourcePath"
    }
}

# Refuse to overwrite a previous snapshot.
if (Test-Path -LiteralPath $Snapshot) {
    throw "Release folder already exists; no files were overwritten: $Snapshot"
}

New-Item -Path $Snapshot -ItemType Directory | Out-Null

foreach ($rel in $Important) {
    $sourcePath = Join-Path $Project $rel
    $destPath = Join-Path $Snapshot $rel
    $parent = Split-Path -Path $destPath -Parent
    New-Item -Path $parent -ItemType Directory -Force | Out-Null
    Copy-Item -LiteralPath $sourcePath -Destination $destPath -ErrorAction Stop
}

# Optional report outputs: preserve them if they exist.
$OptionalPaths = @(
    'reports\docs',
    'reports\tables',
    'reports\figures',
    'reports\audit\reference_metrics.json',
    'reports\audit\data_quality_final_report.md'
)

$OptionalStatus = foreach ($rel in $OptionalPaths) {
    $sourcePath = Join-Path $Project $rel
    if (Test-Path -LiteralPath $sourcePath) {
        $destPath = Join-Path $Snapshot $rel
        New-Item -Path (Split-Path -Path $destPath -Parent) -ItemType Directory -Force | Out-Null
        Copy-Item -LiteralPath $sourcePath -Destination $destPath -Recurse -ErrorAction Stop
        [PSCustomObject]@{ Path = $rel; Status = 'COPIED' }
    }
    else {
        [PSCustomObject]@{ Path = $rel; Status = 'NOT_FOUND' }
    }
}

$OptionalStatus | Export-Csv -LiteralPath (Join-Path $Snapshot 'snapshot_optional_status.csv') -NoTypeInformation -Encoding UTF8

# Save exact installed packages for Python 3.12.
$environmentPath = Join-Path $Snapshot 'requirements_environment.txt'
$pythonPackages = & py -3.12 -m pip freeze
if ($LASTEXITCODE -ne 0) {
    throw "Could not export packages using Python 3.12. Exit code: $LASTEXITCODE"
}
$pythonPackages | Set-Content -LiteralPath $environmentPath -Encoding UTF8

# Save file hashes; exclude manifest itself from hash calculation.
$manifestPath = Join-Path $Snapshot 'sha256_manifest.csv'
Get-ChildItem -LiteralPath $Snapshot -File -Recurse |
    Where-Object { $_.FullName -ne $manifestPath } |
    Sort-Object -Property FullName |
    ForEach-Object {
        $relativePath = $_.FullName.Substring($Snapshot.Length + 1)
        [PSCustomObject]@{
            RelativePath = $relativePath
            SHA256 = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
            SizeBytes = $_.Length
        }
    } | Export-Csv -LiteralPath $manifestPath -NoTypeInformation -Encoding UTF8

Write-Host 'SUCCESS: Research snapshot created.'
Write-Host "Folder: $Snapshot"
Write-Host 'The source M5 data and source notebooks were not modified.'
Write-Host "Optional file report: $(Join-Path $Snapshot 'snapshot_optional_status.csv')"
Write-Host "SHA-256 manifest: $manifestPath"
