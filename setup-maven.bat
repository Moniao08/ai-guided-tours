@echo off
echo ========================================
echo   Maven Installer for Windows
echo ========================================
echo.

set MAVEN_VERSION=3.9.6
set MAVEN_ZIP=maven-%MAVEN_VERSION%-bin.zip
set MAVEN_URL=https://archive.apache.org/dist/maven/maven-3/%MAVEN_VERSION%/%MAVEN_ZIP%

echo This script will download and install Apache Maven %MAVEN_VERSION%
echo.

set /p INSTALL_DIR="Enter installation directory (default: C:\apache-maven): "
if "%INSTALL_DIR%"=="" set INSTALL_DIR=C:\apache-maven

echo.
echo Downloading Maven...
powershell -Command "Invoke-WebRequest -Uri '%MAVEN_URL%' -OutFile '%TEMP%\%MAVEN_ZIP%'"

echo.
echo Extracting...
powershell -Command "Expand-Archive -Path '%TEMP%\%MAVEN_ZIP%' -DestinationPath '%INSTALL_DIR%' -Force"

echo.
echo Adding to PATH...
setx PATH "%PATH%;%INSTALL_DIR%\bin" /M

echo.
echo ========================================
echo   Maven installed successfully!
echo ========================================
echo.
echo Please restart your terminal and run:
echo   mvn clean compile
echo.
pause