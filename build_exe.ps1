# Build a standalone Windows executable with PyInstaller.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $root
try {
    python -m pip install -r requirements.txt
    python scripts\make_icon.py
    $icon = Join-Path $root 'ui\app_icon.ico'
    python -m PyInstaller --noconfirm --clean --onefile --windowed `
        --name 'APEX画质配置工具' `
        --icon $icon `
        --add-data "$icon;ui" `
        --distpath $root `
        qt_app.py
    Write-Host "Done: $(Join-Path $root 'APEX画质配置工具.exe')"
} finally {
    Pop-Location
}
