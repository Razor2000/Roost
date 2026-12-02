@echo off
rem Registers the 32-bit ActiveX controls roboBASIC v2.72 needs on 64-bit Windows 10/11.
rem Install roboBASIC v2.72 first (Install\Software\roboBASIC_v272E(20080509)\setup.exe),
rem then right-click this file and choose "Run as administrator".
rem
rem Why it's needed (checked on this PC, 2026-11-09):
rem  - cmcs21.ocx (the code editor) is copied to SysWOW64 but never registered.
rem  - rbv2.ocx (roboBASIC's own control) lives in the v2.72 folder. v2.5 used the same
rem    registry entry, so uninstalling v2.5 unregistered it.
rem Each control is looked for in the roboBASIC v2.72 folder first, then in SysWOW64.

net session >nul 2>&1
if errorlevel 1 (
    echo This needs to run as administrator. Right-click the file and choose "Run as administrator".
    pause
    exit /b 1
)

set "REG=%SystemRoot%\SysWOW64\regsvr32.exe"
set "SYS=%SystemRoot%\SysWOW64"
set "APP=%ProgramFiles(x86)%\roboBASIC v2.72"
if not exist "%APP%\rbv2.exe" (
    echo roboBASIC v2.72 isn't installed in "%APP%".
    echo Install it first, or edit APP in this file to point at its folder.
    pause
    exit /b 1
)

echo --- roboBASIC's own controls
for %%F in (rbv2.ocx cmcs21.ocx tabdock.ocx servoknob.ocx mrServoSlide.ocx mrservoslide2.ocx) do call :find_reg %%F

echo --- Microsoft controls
for %%F in (mscomm32.ocx comct232.ocx comct332.ocx comdlg32.ocx mscomct2.ocx mscomctl.ocx msflxgrd.ocx) do call :find_reg %%F

echo.
echo Done. Start roboBASIC v2.72 normally (no compatibility mode).
echo If anything says MISSING, run the v2.72 installer again and choose Repair, then run this again.
pause
exit /b 0

:find_reg
if exist "%APP%\%1" (call :reg "%APP%\%1" & exit /b 0)
if exist "%SYS%\%1" (call :reg "%SYS%\%1" & exit /b 0)
echo    MISSING %1
exit /b 0

:reg
"%REG%" /s %1
set "RC=%errorlevel%"
if "%RC%"=="0" (echo    OK      %~1) else (echo    FAILED  %~1   [regsvr32 code %RC%: 3 = won't load, 4 = not a control, 5 = registration refused])
exit /b 0
