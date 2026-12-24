param(
    [Parameter(Mandatory=$true)]
    [string]$Text,
    
    [int]$Pause = 0
)

Add-Type -AssemblyName System.Windows.Forms

if ($Pause -gt 0) {
    Start-Sleep -Milliseconds $Pause
}

# Send keys using SendKeys
[System.Windows.Forms.SendKeys]::SendWait($Text)
Write-Host "Typed: $Text"