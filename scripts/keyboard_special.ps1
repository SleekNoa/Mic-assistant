param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("enter", "esc", "tab", "backspace", "delete", "insert", "home", "end", "pageup", "pagedown", "up", "down", "left", "right", "space")]
    [string]$Key,
    
    [int]$Pause = 0
)

Add-Type -MemberDefinition @"
    [DllImport("user32.dll")]
    public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, uint dwExtraInfo);
"@ -Name "KeyboardControl" -Namespace "Win32"

if ($Pause -gt 0) {
    Start-Sleep -Milliseconds $Pause
}

# Virtual key codes for special keys
$vkCodes = @{
    "enter" = 0x0D; "esc" = 0x1B; "tab" = 0x09
    "backspace" = 0x08; "delete" = 0x2E; "insert" = 0x2D
    "home" = 0x24; "end" = 0x23; "pageup" = 0x21; "pagedown" = 0x22
    "up" = 0x26; "down" = 0x28; "left" = 0x25; "right" = 0x27
    "space" = 0x20
}

$vk = $vkCodes[$Key.ToLower()]
[Win32.KeyboardControl]::keybd_event($vk, 0, 0, 0) | Out-Null
[Win32.KeyboardControl]::keybd_event($vk, 0, 2, 0) | Out-Null
Write-Host "Pressed special key: $Key"