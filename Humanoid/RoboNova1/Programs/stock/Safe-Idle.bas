'================================================
' Safe idle program for a RoboNova-1 (MR-C3024)
'
' Upload this to "reset" the robot: it replaces whatever program is on the
' controller with one that does nothing. All servos stay switched off (limp),
' so the robot can't jump or walk when it's powered on.
'
' Afterwards, upload the CD1 "Overall Tempate Program" (or your own) when
' you're ready for the robot to move.
'================================================

MOTOROFF G24        ' all 24 servo channels off

idle:
	DELAY 1000
	GOTO idle
