' say-display.bas: how a program answers on its display (the LCD backpack), for a variant whose picked sign is
' the LCD. Added by Software/Programming/robobasic/maker.py (proposal 0080, step E1). The first line shows the
' step, the second the last reading.
'@declare
'@routines
' say_begin: the LCD started, cleared
say_begin:
	LCDINIT
	PRINT &HFE,&H01
	RETURN

' say_step: "STEP <SayStep>" on the first line (every step)
say_step:
	PRINT &HFE,&H01
	PRINT "STEP "
	PRINT FORMAT(SayStep,DEC)
	RETURN

' say_reading: "Read <SayVal>" on the second line
say_reading:
	PRINT &HFE,&HC0
	PRINT "Read "
	PRINT FORMAT(SayVal,DEC)
	PRINT "   "
	RETURN
