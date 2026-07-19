@REM Maven Wrapper startup script for Windows
@REM Download Maven if not present

set MAVEN_VERSION=3.9.6
set MAVEN_ZIP=maven-%MAVEN_VERSION%-bin.zip
set MAVEN_URL=https://archive.apache.org/dist/maven/maven-3/%MAVEN_VERSION%/%MAVEN_ZIP%

echo Checking for Maven...
where mvn >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo Maven found in PATH
    mvn %*
    exit /b %ERRORLEVEL%
)

echo Maven not found. Please install Maven or add it to PATH.
echo.
echo To install Maven manually:
echo 1. Download from: https://maven.apache.org/download.cgi
echo 2. Extract to a folder (e.g., C:\apache-maven)
echo 3. Add C:\apache-maven\bin to your PATH
echo.
echo Or use Maven Wrapper by running:
echo   mvnw.cmd clean compile
exit /b 1