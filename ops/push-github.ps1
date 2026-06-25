# Push to GitHub bypassing global ghfast mirror rewrite.
# Prerequisite: local proxy/VPN running (default 127.0.0.1:10809).
param(
    [string]$Proxy = "http://127.0.0.1:18081"
)

$ErrorActionPreference = "Stop"
$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")

Set-Location $repoRoot

$cfg = Join-Path $env:TEMP "toolapi-git-push.cfg"
@"
[http]
	proxy = $Proxy
[https]
	proxy = $Proxy
"@ | Out-File -FilePath $cfg -Encoding ascii

$env:GIT_CONFIG_GLOBAL = $cfg
git remote set-url origin https://github.com/baohuiwb/toolapi.git

Write-Host "Testing GitHub via proxy $Proxy ..."
curl.exe -s -o NUL -w "github HTTP %{http_code}`n" --connect-timeout 8 -x $Proxy https://github.com
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Proxy not reachable. Start VPN/Clash first, then retry."
    Write-Host "  Clash default ports: 7890 (HTTP) or 7897"
    exit 1
}

Write-Host "Pushing main ..."
git push -u origin main
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "OK: https://github.com/baohuiwb/toolapi"
