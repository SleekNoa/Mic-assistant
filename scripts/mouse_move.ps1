param(
    [Parameter(Mandatory=$true)]
    [int]$X,
    
    [Parameter(Mandatory=$true)]
    [int]$Y,
    
    [int]$Pause = 0
)

Add-Type -TypeDefinition @"
    using System;
    using System.Runtime.InteropServices;
    public class MouseControl {
        [DllImport("user32.dll")]
        public static extern bool SetCursorPos(int X, int Y);
    }
"@

if ($Pause -gt 0) {
    Start-Sleep -Milliseconds $Pause
}

[MouseControl]::SetCursorPos($X, $Y) | Out-Null
Write-Host "Mouse moved to X:$X, Y:$Y"