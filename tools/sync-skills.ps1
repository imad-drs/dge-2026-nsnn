# Copies the skills from .claude/skills to the folders other tools read.
# Run from the repo root:  powershell -ExecutionPolicy Bypass -File tools\sync-skills.ps1
$root = Split-Path -Parent $PSScriptRoot
$src  = Join-Path $root ".claude\skills"
$targets = @(".agent\skills")   # Antigravity workspace skills. Add other folders here if your tool uses one.
foreach ($t in $targets) {
  $dst = Join-Path $root $t
  New-Item -ItemType Directory -Force -Path $dst | Out-Null
  Copy-Item -Recurse -Force (Join-Path $src "*") $dst
  Write-Host "Skills copied to $dst"
}
