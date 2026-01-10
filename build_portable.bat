@echo off
echo ========================================
echo Building Beacon Portable Executable
echo ========================================
echo.

REM Clean previous builds
if exist "build" (
    echo Cleaning build directory...
    rmdir /s /q build
)
if exist "dist" (
    echo Cleaning dist directory...
    rmdir /s /q dist
)

echo.
echo Running PyInstaller...
pyinstaller beacon.spec

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ========================================
    echo Build FAILED!
    echo ========================================
    pause
    exit /b 1
)

echo.
echo Creating user documentation...
copy PORTABLE_README.txt dist\Beacon\ 2>nul

echo.
echo ========================================
echo Build SUCCESSFUL!
echo ========================================
echo.
echo Portable executable created in: dist\Beacon\
echo.
echo To distribute:
echo 1. Copy the entire "dist\Beacon" folder
echo 2. Users can run Beacon.exe directly
echo.
pause
