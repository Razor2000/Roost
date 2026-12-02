# Getting RoboBASIC running on Windows 10 / 11

Two community fixes, collected from David Buckley's RoboNova pages. Neither one
comes with files to download: they are procedures. These notes and
`register_robobasic_ocx.bat` are written from those pages.

Sources:
- https://davidbuckley.net/DB/RoboNova/RoboNova_files/Windows10-problems.htm
- https://davidbuckley.net/DB/RoboNova/RoboNova_files/RoboBasic-on-Windows10_MadCorgi.htm

## What's on your CDs

- `CD2\software\robobasicv25e\setup.exe` is roboBASIC v2.5 (rbv2.exe 2.05.0036, roboScript 2.05.0026).
  It's a newer build than the one on CD1 (2.05.0017 / 2.05.0016), so use CD2.
- It installs to `C:\Program Files (x86)\roboBASIC v2` and includes **roboBASIC, roboScript
  and roboRemocon**, plus every control in the list below. MSINET.ocx isn't needed for v2.5.
- The installer doesn't register `cmcs21.ocx` (it's not in the installer's self-registration
  list), so run the .bat after installing.
- It also installs `TVicHW32.sys`, a 32-bit hardware-port driver that can't load on 64-bit
  Windows. Serial programming goes through mscomm32.ocx, so it shouldn't be needed. If
  roboBASIC complains about TVicHW32, tell Claude.
- Template programs for roboBASIC (.bas) and roboScript (.rsf) are in `CD1\Template Program for ...`.

## Symptom

RoboBASIC starts, but most toolbar icons are grey and/or the source code pane is blank.
In compatibility mode you may instead get "ActiveX control not registered" or
"MSINET.ocx not installed" errors.

## roboBASIC v2.72 (the version this robot needs): `register_robobasic272_ocx.bat`

Your controller has **firmware 2.7**, so use roboBASIC v2.72. It installs to
`C:\Program Files (x86)\roboBASIC v2.72` and copies its controls into `SysWOW64`. Checked on this
PC (2026-11-09):
- **`cmcs21.ocx`** (the code editor) is copied but **never registered**.
- **`rbv2.ocx`** sits in the v2.72 folder. v2.5 used the same registry entry, so **uninstalling
  v2.5 unregistered it**.
- Everything else was registered.

**Result on this PC (2026-11-09):** after running the script, `rbv2.ocx` and all the other
controls were registered and **v2.72's code window works**. `cmcs21.ocx` still didn't register,
but v2.72 works without it, so it can be ignored. (The script now prints regsvr32's error code
for any control that fails.)

After installing v2.72 (or uninstalling v2.5), right-click `register_robobasic272_ocx.bat` and
choose **Run as administrator**. It looks for each control in the v2.72 folder, then in
`SysWOW64`, and reports OK, FAILED or MISSING for each one. If anything is MISSING, run the v2.72
installer again, choose **Repair**, then run the script again.

`register_robobasic_ocx.bat` below is the same fix for v2.5 (now uninstalled).

## Fix 1: register the ActiveX controls (MadCorgi)

RoboBASIC (v2.5 on the original CD, v2.8 from Hitec support) is a 32-bit Visual Basic
program. It needs these controls in `C:\Windows\SysWOW64` and registered:

- mscomm32.ocx (serial port)
- COMCT332.ocx
- MSCOMCTL.ocx
- COMDLG32.ocx
- MSINET.ocx
- cmcs21.ocx

Steps:
1. Install roboBASIC from `CD2\software\robobasicv25e\setup.exe`.
2. Right-click `register_robobasic_ocx.bat` and choose **Run as administrator**.
   It registers the Microsoft controls in SysWOW64 and roboBASIC's own controls in its
   install folder, using the 32-bit `regsvr32`, and reports any that are missing.
3. Don't set compatibility mode. MadCorgi found it made things worse.

The original write-up says the code pane appeared after this.

## Fix 2: run it once after starting in Safe Mode (Juergen Werner)

1. Run RoboBASIC once normally (icons are grey). Close it.
2. Restart Windows in Safe Mode: Settings > System > Recovery > Advanced startup >
   Restart now > Troubleshoot > Advanced options > Startup Settings > Restart > 4.
3. Run RoboBASIC in Safe Mode. It should work.
4. Restart normally. RoboBASIC should now run with everything enabled.

Juergen tested this on three notebooks, and David Buckley confirmed it on Windows 10.
MadCorgi's fix worked for MadCorgi but not for everyone, so if one fix doesn't work,
try the other.

## Serial connection reminders

- Use a USB-to-RS232 adapter with an FTDI chip. Prolific PL2303 clones are often
  blocked by Windows 11.
- Set the adapter to COM1-COM4 in Device Manager > Ports > Properties > Port Settings >
  Advanced.

## Original fix scripts (`original-fixes\`, for reference)

From [sc-robonova-archive](https://github.com/sherckuith/sc-robonova-archive). **Don't run them
as they are:** `register_robobasic_ocx.bat` already covers the same ground for v2.5 on 64-bit
Windows.
- `vista-7\robobasic_64bit_OS_init(windows vista,7).bat`: minirobot.co.kr's fix. It
  **unregisters** each OCX (`regsvr32 /u`) before re-registering, and includes `cmcs21.ocx` and
  `MSINET.ocx`. If the .bat here doesn't fix the grey icons, an unregister-then-register pass is
  the next thing to try.
- `vista-7\...32bit...bat`: the same for 32-bit Windows.
- `win7\Fix.bat`: written for roboBASIC v2.72. It uses `system32` paths, which are wrong for
  64-bit Windows.
