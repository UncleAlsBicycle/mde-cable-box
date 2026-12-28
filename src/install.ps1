# Copies Cable Box to your user folder and puts its shortcuts on the desktop.
param([string]$To = (Join-Path $env:USERPROFILE 'MDE Cable Box'),
      [string]$Desktop = [Environment]::GetFolderPath('Desktop'))
$ErrorActionPreference = 'Stop'
$edition = 'tv'
$mark = Join-Path $PSScriptRoot 'edition.txt'
if (Test-Path $mark) { $edition = (Get-Content $mark -Raw).Trim() }
$runtime = Join-Path $PSScriptRoot 'runtime'
if (-not (Test-Path $runtime) -and -not (Get-Command py -ErrorAction SilentlyContinue)) {
    Write-Host 'This copy has no runtime folder. Download the full zip and extract all of it, then run this again.'
    exit 1
}
if (-not (Test-Path "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe") -and
    -not (Test-Path "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe")) {
    Write-Host 'Cable Box needs Microsoft Edge. Install it, then run this again.'
    exit 1
}
New-Item -ItemType Directory -Force $To | Out-Null
try {
    foreach ($f in 'cablebox.py', 'qr.py', 'icon.py', 'mdns.py', 'tv.js', 'tv.html', 'remote.html', 'Start Cable Box.bat') {
        Copy-Item (Join-Path $PSScriptRoot $f) $To -Force
    }
    if (Test-Path $runtime) { Copy-Item $runtime $To -Recurse -Force }
} catch {
    Write-Host "Could not copy the files. If Cable Box is running, close it and try again.`n$_"
    exit 1
}
function Add-Shortcut($name, $arguments, $style, $about) {
    $s = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $Desktop "$name.lnk"))
    $s.TargetPath = Join-Path $To 'Start Cable Box.bat'
    $s.Arguments = $arguments
    $s.WorkingDirectory = $To
    $s.WindowStyle = $style      # 1 = normal status window, 7 = minimized
    $s.IconLocation = "$env:SystemRoot\System32\imageres.dll,186"
    $s.Description = $about
    $s.Save()
    Write-Host "  $name"
}
Write-Host "Installed to $To`nNew on your desktop:"
if ($edition -eq 'wireless') {
    Add-Shortcut 'MDE Cable Box' '' 7 'MDE.tv Cable Box for a wireless display'
} else {
    Add-Shortcut 'MDE Cable Box (TV browser)' '--hidden' 1 'MDE.tv Cable Box for the browser on your TV'
    Add-Shortcut 'MDE Cable Box (sign in and theme)' '--windowed' 7 'Sign in to MDE.tv or change your theme'
}
