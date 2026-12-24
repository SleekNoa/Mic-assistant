param(
    [Parameter(Mandatory=$true)]
    [string[]]$Keys,
    
    [int]$Pause = 0
)

Add-Type -MemberDefinition @"
    [DllImport("user32.dll")]
    public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, uint dwExtraInfo);
"@ -Name "KeyboardControl" -Namespace "Win32"

if ($Pause -gt 0) {
    Start-Sleep -Milliseconds $Pause
}

# Virtual key code mapping for modifiers and special keys
$vkCodes = @{
    "a" = 0x41; "b" = 0x42; "c" = 0x43; "d" = 0x44; "e" = 0x45
    "f" = 0x46; "g" = 0x47; "h" = 0x48; "i" = 0x49; "j" = 0x4A
    "k" = 0x4B; "l" = 0x4C; "m" = 0x4D; "n" = 0x4E; "o" = 0x4F
    "p" = 0x50; "q" = 0x51; "r" = 0x52; "s" = 0x53; "t" = 0x54
    "u" = 0x55; "v" = 0x56; "w" = 0x57; "x" = 0x58; "y" = 0x59; "z" = 0x5A
    "0" = 0x30; "1" = 0x31; "2" = 0x32; "3" = 0x33; "4" = 0x34
    "5" = 0x35; "6" = 0x36; "7" = 0x37; "8" = 0x38; "9" = 0x39
    "F1" = 0x70; "F2" = 0x71; "F3" = 0x72; "F4" = 0x73; "F5" = 0x74
    "F6" = 0x75; "F7" = 0x76; "F8" = 0x77; "F9" = 0x78; "F10" = 0x79; "F11" = 0x7A; "F12" = 0x7B
    "space" = 0x20; "enter" = 0x0D; "esc" = 0x1B; "tab" = 0x09
    "shift" = 0x10; "ctrl" = 0x11; "alt" = 0x12; "win" = 0x5B
    "up" = 0x26; "down" = 0x28; "left" = 0x25; "right" = 0x27
    "backspace" = 0x08; "delete" = 0x2E; "insert" = 0x2D
    "home" = 0x24; "end" = 0x23; "pageup" = 0x21; "pagedown" = 0x22
}

# Press all keys down in order
foreach ($key in $Keys) {
    $keyLower = $key.ToLower()
    if ($vkCodes.ContainsKey($keyLower)) {
        $vk = $vkCodes[$keyLower]
        [Win32.KeyboardControl]::keybd_event($vk, 0, 0, 0) | Out-Null
    }
}

# Release all keys in reverse order
for ($i = $Keys.Length - 1; $i -ge 0; $i--) {
    $keyLower = $Keys[$i].ToLower()
    if ($vkCodes.ContainsKey($keyLower)) {
        $vk = $vkCodes[$keyLower]
        [Win32.KeyboardControl]::keybd_event($vk, 0, 2, 0) | Out-Null
    }
}

Write-Host "Pressed hotkey: $($Keys -join '+')"