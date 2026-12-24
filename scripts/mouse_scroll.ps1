param(
    [Parameter(Mandatory=$true)]
    [int]$Amount,
    
    [ValidateSet("Up", "Down", "Left", "Right")]
    [string]$Direction = "Down",
    
    [int]$Pause = 0
)

Add-Type -MemberDefinition @"
    [DllImport("user32.dll")]
    public static extern void mouse_event(uint dwFlags, uint dx, uint dy, uint dwData, uint dwExtraInfo);
"@ -Name "MouseControl" -Namespace "Win32"

if ($Pause -gt 0) {
    Start-Sleep -Milliseconds $Pause
}

$MOUSEEVENTF_WHEEL = 0x0800
$MOUSEEVENTF_HWHEEL = 0x01000

switch ($Direction) {
    "Up" { $flags = $MOUSEEVENTF_WHEEL; $data = $Amount * 120 }
    "Down" { $flags = $MOUSEEVENTF_WHEEL; $data = $Amount * -120 }
    "Left" { $flags = $MOUSEEVENTF_HWHEEL; $data = $Amount * 120 }
    "Right" { $flags = $MOUSEEVENTF_HWHEEL; $data = $Amount * -120 }
}

[Win32.MouseControl]::mouse_event($flags, 0, 0, $data, 0) | Out-Null
Write-Host "Mouse scroll $Direction by $Amount units"