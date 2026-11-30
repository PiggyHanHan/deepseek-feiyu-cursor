#requires -Version 5.1
<#
    DeepSeek Feiyu cursor - installer

    Usage (PowerShell 7 preferred):
        pwsh -File .\install.ps1           # static cursor
        pwsh -File .\install.ps1 -Anim     # animated cursor
        powershell -ExecutionPolicy Bypass -File .\install.ps1

    Only touches HKCU\Control Panel\Cursors -> Arrow.
    The previous value is backed up next to the cursor files.
#>
param([switch]$Anim)

$ErrorActionPreference = 'Stop'

$here = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
$dest = Join-Path $env:USERPROFILE 'Cursors\DeepSeekFeiyu'
New-Item -ItemType Directory -Force -Path $dest | Out-Null

$staticFile = Join-Path $here 'feiyu.cur'
$animFile   = Join-Path $here 'feiyu-anim.ani'
foreach ($f in @($staticFile, $animFile)) {
    if (-not (Test-Path $f)) { throw "missing file: $f" }
    Copy-Item $f $dest -Force
}

$keyPath = 'HKCU:\Control Panel\Cursors'
$backup = Join-Path $dest 'backup-arrow.txt'

# remember the original value once
if (-not (Test-Path $backup)) {
    $old = [string](Get-ItemProperty -Path $keyPath -Name Arrow -ErrorAction SilentlyContinue).Arrow
    Set-Content -Path $backup -Value $old -Encoding ASCII
    Write-Host "[ok] previous pointer backed up: '$old'"
}

$target = if ($Anim) { Join-Path $dest 'feiyu-anim.ani' } else { Join-Path $dest 'feiyu.cur' }
Set-ItemProperty -Path $keyPath -Name Arrow -Value $target
Set-ItemProperty -Path $keyPath -Name '(default)' -Value 'DeepSeek Feiyu'
Set-ItemProperty -Path $keyPath -Name 'Scheme Source' -Value 0 -Type DWord

# SPI_SETCURSORS = 0x0057
Add-Type -Namespace CursorApi -Name Native -MemberDefinition @'
[DllImport("user32.dll", SetLastError = true)]
public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
'@
[void][CursorApi.Native]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0)

Write-Host "[ok] pointer set to: $target"
Write-Host "[tip] Nothing changed? Settings > Accessibility > Mouse pointer: size 1, default white/black scheme."
