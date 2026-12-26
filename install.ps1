$ErrorActionPreference = "Stop"
$Dest = Join-Path $HOME ".local\bin"
New-Item -ItemType Directory -Force -Path $Dest | Out-Null
Invoke-WebRequest -Uri "[https://raw.githubusercontent.com/$](https://raw.githubusercontent.com/$){GH_REPO}/main/ace" -OutFile (Join-Path $Dest "ace")
Write-Host "✓ Installed ACE to $Dest\ace"
Write-Host "Run with: python $Dest\ace"
