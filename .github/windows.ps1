param($App)
$ErrorActionPreference = "Continue"
$ProgressPreference = "SilentlyContinue"
mkdir shots -Force | Out-Null
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
function Shot($name) {
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
  $file = "$PWD\shots\$name.png"
  $bmp.Save($file)
  "BEGIN $name"
  [Convert]::ToBase64String([IO.File]::ReadAllBytes($file)) -split "(.{4000})" | Where-Object { $_ }
  "END $name"
}
Get-ChildItem fonts\*.ttf | ForEach-Object {
  Copy-Item $_ C:\Windows\Fonts
  $n = $_.BaseName -replace "HushMono-", "Hush Mono "
  New-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts" -Name "$n (TrueType)" -Value $_.Name -Force | Out-Null
}
Add-Type -Namespace W -Name G -MemberDefinition '[DllImport("gdi32.dll")] public static extern int AddFontResource(string f); [DllImport("user32.dll")] public static extern int SendMessageTimeout(int h,int m,int w,int l,int f,int t,out int r);'
Get-ChildItem C:\Windows\Fonts\HushMono* | ForEach-Object { [W.G]::AddFontResource($_.FullName) }
$r = 0; [W.G]::SendMessageTimeout(0xffff, 0x1D, 0, 0, 2, 2000, [ref]$r) | Out-Null
$fake = "$PWD\fake-keys.txt"

if ($App -eq "terminal") {
$rel = Invoke-RestMethod https://api.github.com/repos/microsoft/terminal/releases/latest
$asset = $rel.assets | Where-Object name -Like "*x64.zip" | Select-Object -First 1
"terminal $($rel.tag_name)"
Invoke-WebRequest $asset.browser_download_url -OutFile wt.zip
Expand-Archive wt.zip wt
$wt = (Get-ChildItem wt -Recurse -Filter WindowsTerminal.exe | Select-Object -First 1).FullName
$dir = Split-Path $wt
New-Item "$dir\.portable" -ItemType File -Force | Out-Null
mkdir "$dir\settings" -Force | Out-Null
foreach ($mode in "default", "calt") {
  $font = if ($mode -eq "calt") { '{ "face": "Hush Mono", "size": 11, "features": { "calt": 1 } }' } else { '{ "face": "Hush Mono", "size": 11 }' }
  $cmd = 'powershell.exe -NoLogo -NoProfile -NoExit -Command \"Get-Content ' + ($fake -replace '\\', '\\\\') + "; Write-Host 'password=' -NoNewline -ForegroundColor Green; Write-Host 'hunter2' -ForegroundColor Red" + '\"'
  @"
{ "defaultProfile": "{11111111-1111-1111-1111-111111111111}", "warning.confirmCloseAllTabs": false,
  "profiles": { "list": [ { "guid": "{11111111-1111-1111-1111-111111111111}", "name": "t", "commandline": "$cmd", "font": $font } ] } }
"@ | Set-Content "$dir\settings\settings.json"
  $p = Start-Process $wt -PassThru -ArgumentList "--maximized"
  Start-Sleep 12
  [System.Windows.Forms.SendKeys]::SendWait('$env:API_KEY="typed-1234"')
  Start-Sleep 2
  Shot "wt-$mode"
  Get-Process WindowsTerminal | Where-Object Path -eq $wt | Stop-Process -Force
  Start-Sleep 2
}

} else {
Invoke-WebRequest "https://update.code.visualstudio.com/latest/win32-x64-archive/stable" -OutFile code.zip
Expand-Archive code.zip code
mkdir data\User -Force | Out-Null
@'
{ "editor.fontFamily": "Hush Mono", "terminal.integrated.fontFamily": "Hush Mono",
  "terminal.integrated.fontLigatures.enabled": true, "terminal.integrated.gpuAcceleration": "off",
  "security.workspace.trust.enabled": false, "workbench.startupEditor": "none", "telemetry.telemetryLevel": "off", "update.mode": "none",
  "workbench.secondarySideBar.defaultVisibility": "hidden", "terminal.integrated.defaultProfile.windows": "PowerShell" }
'@ | Set-Content data\User\settings.json
Start-Process code\Code.exe -ArgumentList "--user-data-dir `"$PWD\data`" --disable-workspace-trust --skip-welcome --skip-release-notes --new-window `"$PWD`" `"$fake`""
Start-Sleep 25
[System.Windows.Forms.SendKeys]::SendWait('^``')
Start-Sleep 10
[System.Windows.Forms.SendKeys]::SendWait('type fake-keys.txt{ENTER}')
Start-Sleep 3
[System.Windows.Forms.SendKeys]::SendWait('$env:API_KEY="typed-1234"')
Start-Sleep 3
Shot "vscode"
[System.Windows.Forms.SendKeys]::SendWait('{ESC}')
[System.Windows.Forms.SendKeys]::SendWait("Set-PSReadLineOption -Colors @{{}Variable='White';Operator='White';String='White'{}}{ENTER}")
Start-Sleep 2
[System.Windows.Forms.SendKeys]::SendWait('$env:API_KEY="typed-1234"')
Start-Sleep 3
Shot "vscode-plain"
}
