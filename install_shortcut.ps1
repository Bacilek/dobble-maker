# Vytvoří na ploše zástupce "Dobble Maker" (spustí start.bat) s ikonkou.
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) { $py = "python" }
& $py (Join-Path $root "make_icon.py")
$desktop = [Environment]::GetFolderPath("Desktop")
$lnk = Join-Path $desktop "Dobble Maker.lnk"
$sh = New-Object -ComObject WScript.Shell
$s = $sh.CreateShortcut($lnk)
$s.TargetPath = Join-Path $root "start.bat"
$s.WorkingDirectory = $root
$s.IconLocation = Join-Path $root "app\static\icon.ico"
$s.WindowStyle = 7
$s.Description = "Generátor karet Dobble"
$s.Save()
Write-Host "Zástupce vytvořen: $lnk"
