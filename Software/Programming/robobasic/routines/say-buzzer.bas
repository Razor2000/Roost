' say-buzzer.bas: how a program answers by beeps (the board's buzzer), for a variant whose picked sign is beeps.
' Added by Software/Programming/robobasic/maker.py (proposal 0080, step E1). A step is counted only where the
' template marks it (SayCount = 1: three beeps take about a second, the maintainer 2026-11-27); a reading has
' nowhere to go by beeps, so say_reading says nothing. The pitches ({tens}, {units}) are PROVISIONAL until
' they're picked from a recording at the robot (step F1): tens low and long, units high and short.
'@declare
DIM SayT AS BYTE
DIM SayU AS BYTE
DIM SayK AS BYTE
'@routines
' say_begin: nothing to set up for the buzzer
say_begin:
	RETURN

' say_step: SayStep's tens as low beeps, then its units as high ones, only if SayCount = 1
say_step:
	IF SayCount = 0 THEN RETURN
	SayT = SayStep / 10
	SayU = SayStep MOD 10
	IF SayT > 0 THEN
		FOR SayK = 1 TO SayT
			MUSIC "{tens}"
		NEXT SayK
	ENDIF
	DELAY 300
	IF SayU > 0 THEN
		FOR SayK = 1 TO SayU
			MUSIC "{units}"
		NEXT SayK
	ENDIF
	DELAY 500
	RETURN

' say_reading: a number can't be beeped: left out (the program's header says so)
say_reading:
	RETURN
