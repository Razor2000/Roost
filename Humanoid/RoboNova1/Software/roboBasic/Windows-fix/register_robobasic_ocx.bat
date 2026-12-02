@echo off
rem Registers the 32-bit ActiveX controls RoboBASIC v2.5 needs on 64-bit Windows 10/11.
rem Install roboBASIC first (CD2\software\robobasicv25e\setup.exe is the newer build),
rem then right-click this file and choose "Run as administrator".
rem
rem Note: the installer never registers cmcs21.ocx (it's missing from its SelfReg table),
rem which is a likely cause of the grey icons / blank code pane.

net session >nul 2>&1
if errorlevel 1 (
    echo This needs to run as administrator. Right-click the file and choose "Run as administrator".
    pause
    exit /b 1
)

set "REG=%SystemRoot%\SysWOW64\regsvr32.exe"
set "SYS=%SystemRoot%\SysWOW64"
set "APP=%ProgramFiles(x86)%\roboBASIC v2"
if not exist "%APP%\rbv2.exe" (
    echo roboBASIC isn't installed in "%APP%".
    echo Install it from the CD first, or edit APP in this file to point at its folder.
    pause
    exit /b 1
)

echo --- Microsoft controls (installed into %SYS%)
for %%F in (mscomm32.ocx comct232.ocx comct332.ocx comdlg32.ocx mscomct2.ocx mscomctl.ocx msflxgrd.ocx) do call :reg "%SYS%\%%F"

echo --- roboBASIC's own controls (in %APP%)
for %%F in (cmcs21.ocx rbv2.ocx tabdock.ocx servoknob.ocx mrServoSlide.ocx mrservoslide2.ocx) do call :reg "%APP%\%%F"

echo.
echo Done. Start roboBASIC normally (no compatibility mode).
pause
exit /b 0

:reg
if exist %1 (
    "%REG%" /s %1
    if errorlevel 1 (echo    FAILED  %~nx1) else (echo    OK      %~nx1)
) else (
    echo    MISSING %~1
)
exit /b 0
