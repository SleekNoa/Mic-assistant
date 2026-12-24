param(
    [int]$X = 0,
    [int]$Y = 0,
    [int]$Width = 0,
    [int]$Height = 0,
    [string]$OutputPath = "screenshot.png",
    [int]$Pause = 0
)

Add-Type -AssemblyName System.Windows.Forms

if ($Pause -gt 0) {
    Start-Sleep -Milliseconds $Pause
}

# Get screen bounds if not specified
$screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
if ($Width -eq 0) { $Width = $screen.Width }
if ($Height -eq 0) { $Height = $screen.Height }

Add-Type -MemberDefinition @"
    [DllImport("gdi32.dll")]
    public static extern bool BitBlt(IntPtr hdcDest, int nXDest, int nYDest, int nWidth, int nHeight, IntPtr hdcSrc, int nXSrc, int nYSrc, uint dwRop);
    [DllImport("gdi32.dll")]
    public static extern IntPtr CreateCompatibleDC(IntPtr hdc);
    [DllImport("gdi32.dll")]
    public static extern IntPtr CreateCompatibleBitmap(IntPtr hdc, int nWidth, int nHeight);
    [DllImport("gdi32.dll")]
    public static extern IntPtr SelectObject(IntPtr hdc, IntPtr hgdiobj);
    [DllImport("gdi32.dll")]
    public static extern bool DeleteObject(IntPtr hObject);
    [DllImport("gdi32.dll")]
    public static extern bool DeleteDC(IntPtr hdc);
    [DllImport("user32.dll")]
    public static extern IntPtr GetDC(IntPtr hWnd);
    [DllImport("user32.dll")]
    public static extern IntPtr ReleaseDC(IntPtr hWnd, IntPtr hDC);
"@ -Name "ScreenCapture" -Namespace "Win32"

$hdcSrc = [Win32.ScreenCapture]::GetDC(0)
$hdcDest = [Win32.ScreenCapture]::CreateCompatibleDC($hdcSrc)
$hBitmap = [Win32.ScreenCapture]::CreateCompatibleBitmap($hdcSrc, $Width, $Height)
[Win32.ScreenCapture]::SelectObject($hdcDest, $hBitmap) | Out-Null

[Win32.ScreenCapture]::BitBlt($hdcDest, 0, 0, $Width, $Height, $hdcSrc, $X, $Y, 0x00CC0020) | Out-Null

# Save bitmap
$bitmap = [System.Drawing.Image]::FromHbitmap($hBitmap)
$bitmap.Save((Resolve-Path $OutputPath), [System.Drawing.Imaging.ImageFormat]::Png)

[Win32.ScreenCapture]::DeleteObject($hBitmap) | Out-Null
[Win32.ScreenCapture]::DeleteDC($hdcDest) | Out-Null
[Win32.ScreenCapture]::ReleaseDC(0, $hdcSrc) | Out-Null
$bitmap.Dispose()

Write-Host "Screenshot saved to $OutputPath (X:$X, Y:$Y, Width:$Width, Height:$Height)"