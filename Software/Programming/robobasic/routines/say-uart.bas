' say-uart.bas: how a program answers over a live link (a UART: the Bluetooth module on ERX/ETX).
' Added by Software/Programming/robobasic/maker.py for a variant that answers live (proposal 0080, step E1).
' {baud} comes from the port, never a template. The lines are the letters dialect's (Software/Links/dialects/letters.md).
'@declare
DIM SayD AS BYTE
'@routines
' say_begin: nothing to set up for the link
say_begin:
	RETURN

' say_step: "N <SayStep>" (every step, marked or not)
say_step:
	ETX {baud}, 78
	ETX {baud}, 32
	SayVal = SayStep
	GOSUB say_num
	GOSUB say_eol
	RETURN

' say_reading: "<SayTag> <SayVal>": SayTag a letter's code (84 is T, the tilt sensor's)
say_reading:
	ETX {baud}, SayTag
	ETX {baud}, 32
	GOSUB say_num
	GOSUB say_eol
	RETURN

' One operation per line (roboBASIC works left to right, no brackets).
say_num:					' SayVal (0-255) as decimal digits
	IF SayVal > 99 THEN
		SayD = SayVal / 100
		SayD = SayD + 48
		ETX {baud}, SayD
	ENDIF
	IF SayVal > 9 THEN
		SayD = SayVal / 10
		SayD = SayD MOD 10
		SayD = SayD + 48
		ETX {baud}, SayD
	ENDIF
	SayD = SayVal MOD 10
	SayD = SayD + 48
	ETX {baud}, SayD
	RETURN

say_eol:
	ETX {baud}, 13
	ETX {baud}, 10
	RETURN
