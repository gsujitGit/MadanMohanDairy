$ErrorActionPreference = "Stop"
$destination = "C:\MadanMohanDairyWebsite"
New-Item -ItemType Directory -Path $destination -Force | Out-Null
Get-ChildItem -LiteralPath $PSScriptRoot -Force | Where-Object { $_.Name -notin @(".git", "node_modules", ".wrangler", "data", "__pycache__") } | Copy-Item -Destination $destination -Recurse -Force
Write-Host "Website copied to $destination. Run: python $destination\server.py"
