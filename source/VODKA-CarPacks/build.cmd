@echo off
rem Builds VODKA-CarPacks.dll with MSVC (Visual Studio 2022 or its Build Tools, "Desktop development with C++").
setlocal
set "VS=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools"
if not exist "%VS%" for /f "usebackq delims=" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -property installationPath`) do set "VS=%%i"
call "%VS%\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
cd /d "%~dp0"
if not exist out mkdir out
set "D=libdeflate\lib"
cl /nologo /O2 /MT /W3 /std:c11 /D_CRT_SECURE_NO_WARNINGS /Ilibdeflate /I%D% /Isrc /LD src\carpacks.c src\pack_zlib.c %D%\utils.c %D%\zlib_compress.c %D%\zlib_decompress.c %D%\deflate_decompress.c %D%\adler32.c %D%\x86\cpu_features.c /Foout\ /Fe:out\VODKA-CarPacks.dll /link /Brepro psapi.lib
