param(
    [Parameter(Mandatory=$true)]
    [int]$X,
    
    [Parameter(Mandatory=$true)]
    [int]$Y,
    
    [ValidateSet("Left", "Right", "Middle")]
    [string]$Button = "Left",
    
    [int]$Clicks = 1,
    
    [int]$Delay = 100,
    
    [int]$Pause = 0
)

Add-Type -MemberDefinition @"
    [DllImport("user32.dll")]
    public static extern bool SetCursorPos(int X, int Y);
    [DllImport("user32.dll")]
    public static extern void mouse_event(uint dwFlags, uint dx, uint dy, uint cButtons, uint dwExtraInfo);
"@ -Name "MouseControl" -Namespace "Win32"

if ($Pause -gt 0) {
    Start-Sleep -Milliseconds $Pause
}

# Move to position
[Win32.MouseControl]::SetCursorPos($X, $Y) | Out-Null

# Map button to flag
$MOUSEEVENTF_LEFTDOWN = 0x0002
$MOUSEEVENTF_LEFTUP = 0x0004
$MOUSEEVENTF_RIGHTDOWN = 0x0008
$MOUSEEVENTF_RIGHTUP = 0x0010
$MOUSEEVENTF_MIDDLEDOWN = 0x0020
$MOUSEEVENTF_MIDDLEUP = 0x0040

switch ($Button) {
    "Left" { $down = $MOUSEEVENTF_LEFTDOWN; $up = $MOUSEEVENTF_LEFTUP }
    "Right" { $down = $MOUSEEVENTF_RIGHTDOWN; $up = $MOUSEEVENTF_RIGHTUP }
    "Middle" { $down = $MOUSEEVENTF_MIDDLEDOWN; $up = $MOUSEEVENTF_MIDDLEUP }
}

for ($i = 0; $i -lt $Clicks; $i++) {
    [Win32.MouseControl]::mouse_event($down, 0, 0, 0, 0) | Out-Null
    Start-Sleep -Milliseconds 50
    [Win32.MouseControl]::mouse_event($up, 0, 0, 0, 0) | Out-Null
    if ($i -lt $Clicks - 1) {
        Start-Sleep -Milliseconds $Delay
    }
}

Write-Host "Mouse $Button click at X:$X, Y:$Y ($Clicks clicks)"