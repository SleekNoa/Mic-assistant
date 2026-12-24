Add-Type -MemberDefinition @"
    [DllImport("user32.dll")]
    public static extern bool GetCursorPos(out POINT lpPoint);
    [StructLayout(LayoutKind.Sequential)]
    public struct POINT {
        public int X;
        public int Y;
    }
"@ -Name "MouseControl" -Namespace "Win32"

$point = New-Object Win32.MouseControl+POINT
[Win32.MouseControl]::GetCursorPos([ref]$point) | Out-Null
Write-Host "Current mouse position: X:$($point.X), Y:$($point.Y)"