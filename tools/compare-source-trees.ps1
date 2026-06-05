# Compare two source trees by relative path and file hash.
# Fast alternative to "git diff --no-index" on large trees.

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Left,

    [Parameter(Mandatory = $true)]
    [string]$Right,

    [string]$OutputDir,

    [string[]]$ExcludeDirNames = @(
        '.git',
        '.svn',
        '.hg',
        'build',
        'out',
        'bin',
        'obj',
        '.vs',
        'CMakeFiles',
        'thirdparty',
        'thirdparty-source'
    ),

    [string[]]$ExcludeFilePatterns = @(
        '*.zip',
        '*.7z',
        '*.tar',
        '*.tar.gz',
        '*.obj',
        '*.lib',
        '*.dll',
        '*.exe',
        '*.pdb',
        '*.ilk',
        '*.exp',
        '*.idb',
        '*.pch'
    ),

    [string[]]$ExcludePathPatterns = @(
        'osg-*-build-*',
        'osg-*-plugin-*'
    ),

    [switch]$GenerateDiffs,

    [int]$MaxDiffFiles = 200
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Resolve-TreeRoot {
    param([string]$Path)
    $resolved = Resolve-Path -LiteralPath $Path
    return $resolved.Path.TrimEnd('\')
}

function Test-ExcludedPath {
    param(
        [string]$RelativePath,
        [string[]]$DirNames,
        [string[]]$FilePatterns,
        [string[]]$PathPatterns
    )

    $segments = $RelativePath -split '[\\/]'
    foreach ($segment in $segments) {
        foreach ($name in $DirNames) {
            if ($segment -ieq $name) {
                return $true
            }
        }
    }

    $leaf = [System.IO.Path]::GetFileName($RelativePath)
    foreach ($pattern in $FilePatterns) {
        if ($leaf -like $pattern) {
            return $true
        }
    }

    foreach ($pattern in $PathPatterns) {
        if ($RelativePath -like $pattern) {
            return $true
        }
    }

    return $false
}

function Get-TreeFileMap {
    param(
        [string]$Root,
        [string[]]$DirNames,
        [string[]]$FilePatterns,
        [string[]]$PathPatterns
    )

    $map = @{}
    $rootLength = $Root.Length

    Get-ChildItem -LiteralPath $Root -Recurse -File -Force | ForEach-Object {
        $relative = $_.FullName.Substring($rootLength).TrimStart('\')
        if (Test-ExcludedPath -RelativePath $relative -DirNames $DirNames -FilePatterns $FilePatterns -PathPatterns $PathPatterns) {
            return
        }

        $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
        $map[$relative] = [pscustomobject]@{
            RelativePath = $relative
            FullPath     = $_.FullName
            Length       = $_.Length
            Hash         = $hash
        }
    }

    return $map
}

function Test-TextFile {
    param([string]$Path)

    $ext = [System.IO.Path]::GetExtension($Path).ToLowerInvariant()
    $textExtensions = @(
        '.c', '.cc', '.cpp', '.cxx', '.h', '.hpp', '.hh', '.hxx',
        '.cmake', '.txt', '.md', '.json', '.xml', '.yml', '.yaml',
        '.inl', '.inc', '.py', '.sh', '.bat', '.ps1', '.rc', '.def',
        '.glsl', '.vert', '.frag', '.geom', '.tcs', '.tes', '.cs'
    )
    if ($textExtensions -contains $ext) {
        return $true
    }

    if ($ext -eq '') {
        $leaf = [System.IO.Path]::GetFileName($Path)
        return $leaf -in @('CMakeLists', 'Makefile', 'AUTHORS', 'ChangeLog', 'LICENSE', 'README')
    }

    return $false
}

$leftRoot = Resolve-TreeRoot -Path $Left
$rightRoot = Resolve-TreeRoot -Path $Right

if (-not $OutputDir) {
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $OutputDir = Join-Path (Split-Path -Parent $leftRoot) "..\build\source-compare-$stamp"
}

$OutputDir = (Resolve-Path -LiteralPath (New-Item -ItemType Directory -Force -Path $OutputDir)).Path

Write-Host "Comparing source trees..."
Write-Host "  Left : $leftRoot"
Write-Host "  Right: $rightRoot"
Write-Host "  Out  : $OutputDir"

$leftMap = Get-TreeFileMap -Root $leftRoot -DirNames $ExcludeDirNames -FilePatterns $ExcludeFilePatterns -PathPatterns $ExcludePathPatterns
$rightMap = Get-TreeFileMap -Root $rightRoot -DirNames $ExcludeDirNames -FilePatterns $ExcludeFilePatterns -PathPatterns $ExcludePathPatterns

$leftKeys = [System.Collections.Generic.HashSet[string]]::new([string[]]$leftMap.Keys)
$rightKeys = [System.Collections.Generic.HashSet[string]]::new([string[]]$rightMap.Keys)

$onlyLeft = @()
$onlyRight = @()
$modified = @()
$identical = 0

foreach ($key in $leftMap.Keys) {
    if (-not $rightMap.ContainsKey($key)) {
        $onlyLeft += $key
        continue
    }

    if ($leftMap[$key].Hash -eq $rightMap[$key].Hash) {
        $identical++
    }
    else {
        $modified += [pscustomobject]@{
            RelativePath = $key
            LeftLength   = $leftMap[$key].Length
            RightLength  = $rightMap[$key].Length
            LeftHash     = $leftMap[$key].Hash
            RightHash    = $rightMap[$key].Hash
        }
    }
}

foreach ($key in $rightMap.Keys) {
    if (-not $leftMap.ContainsKey($key)) {
        $onlyRight += $key
    }
}

$onlyLeft = @($onlyLeft | Sort-Object)
$onlyRight = @($onlyRight | Sort-Object)
$modified = @($modified | Sort-Object RelativePath)

$summaryPath = Join-Path $OutputDir 'summary.txt'
$onlyLeftPath = Join-Path $OutputDir 'only-left.txt'
$onlyRightPath = Join-Path $OutputDir 'only-right.txt'
$modifiedPath = Join-Path $OutputDir 'modified.txt'
$modifiedCsvPath = Join-Path $OutputDir 'modified.csv'

$summary = @(
    "Source tree comparison"
    "Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
    ""
    "Left (baseline):  $leftRoot"
    "Right (modified): $rightRoot"
    ""
    "Excluded directory names: $($ExcludeDirNames -join ', ')"
    "Excluded file patterns:   $($ExcludeFilePatterns -join ', ')"
    "Excluded path patterns:   $($ExcludePathPatterns -join ', ')"
    ""
    "Left file count:      $($leftMap.Keys.Count)"
    "Right file count:     $($rightMap.Keys.Count)"
    "Identical files:      $identical"
    "Modified files:       $($modified.Count)"
    "Only in left:         $($onlyLeft.Count)"
    "Only in right:        $($onlyRight.Count)"
)

$summary | Set-Content -LiteralPath $summaryPath -Encoding UTF8
$onlyLeft | Set-Content -LiteralPath $onlyLeftPath -Encoding UTF8
$onlyRight | Set-Content -LiteralPath $onlyRightPath -Encoding UTF8
$modified | ForEach-Object { $_.RelativePath } | Set-Content -LiteralPath $modifiedPath -Encoding UTF8
$modified | Export-Csv -LiteralPath $modifiedCsvPath -NoTypeInformation -Encoding UTF8

Write-Host ""
Write-Host "Summary:"
$summary | ForEach-Object { Write-Host $_ }

if ($GenerateDiffs -and $modified.Count -gt 0) {
    $diffDir = Join-Path $OutputDir 'diffs'
    New-Item -ItemType Directory -Force -Path $diffDir | Out-Null

    $diffCount = 0
    foreach ($item in $modified) {
        if ($diffCount -ge $MaxDiffFiles) {
            break
        }

        $leftFile = $leftMap[$item.RelativePath].FullPath
        $rightFile = $rightMap[$item.RelativePath].FullPath
        if (-not (Test-TextFile -Path $leftFile) -or -not (Test-TextFile -Path $rightFile)) {
            continue
        }

        $safeName = ($item.RelativePath -replace '[\\/:*?"<>|]', '__')
        $diffOut = Join-Path $diffDir "$safeName.diff"

        $diffText = & git -C $leftRoot -c core.safecrlf=false diff --no-index --unified=3 -- $leftFile $rightFile 2>&1
        if ($LASTEXITCODE -gt 1) {
            continue
        }
        $diffText | Set-Content -LiteralPath $diffOut -Encoding UTF8

        $diffCount++
    }

    Write-Host ""
    Write-Host "Generated $diffCount unified diff file(s) under: $diffDir"
}

Write-Host ""
Write-Host "Report written to: $OutputDir"
