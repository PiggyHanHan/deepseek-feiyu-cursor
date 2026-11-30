#requires -Version 5.1
<#
    DeepSeek Feiyu cursor - uninstaller

    Usage:
        pwsh -File .\uninstall.ps1
        powershell -ExecutionPolicy Bypass -File .\uninstall.ps1

    Restores the Arrow value saved by install.ps1.
#>

$ErrorActionPreference = 'Stop'

$dest = Join-Path $env:USERPROFILE 'Cursors\DeepSeekFeiyu'
$keyPath = 'HKCU:\Control Panel\Cursors'
$backup = Join-Path $dest 'backup-arrow.txt'

if (Test-Path $backup) {
    $old = (Get-Content $backup -Raw).Trim()
    if ($old) {
        Set-ItemProperty -Path $keyPath -Name Arrow -Value $old
        Write-Host "[ok] Arrow restored to: $old"
    } else {
        Remove-ItemProperty -Path $keyPath -Name Arrow -ErrorAction SilentlyContinue
        Write-Host "[ok] Arrow reset to system default"
    }
} else {
    Remove-ItemProperty -Path $keyPath -Name Arrow -ErrorAction SilentlyContinue
    Write-Host "[ok] no backup found, Arrow reset to system default"
}

Set-ItemProperty -Path $keyPath -Name '(default)' -Value 'Windows Default'

Add-Type -Namespace CursorApi -Name Native -MemberDefinition @'
[DllImport("user32.dll", SetLastError = true)]
public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
'@
[void][CursorApi.Native]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0)

Write-Host "[ok] done"
