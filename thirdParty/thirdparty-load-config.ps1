# Loads machine-local dependency paths from thirdparty-config.ps1 into the caller's scope.
# Usage from *-build.ps1 (after $Root is set):
#   . (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
#
# Copy thirdparty-config.example.ps1 to thirdparty-config.ps1 in this directory (gitignored).

if (-not $Root) {
    Write-Error 'thirdparty-load-config.ps1: $Root must be set before loading.'
}

$configPath = Join-Path $Root 'thirdParty\thirdparty-config.ps1'
if (-not (Test-Path -LiteralPath $configPath)) {
    Write-Error @"
Missing third-party config: $configPath
Copy thirdParty\thirdparty-config.example.ps1 to thirdParty\thirdparty-config.ps1 and set ThirdParty_* variables.
"@
}

. $configPath
