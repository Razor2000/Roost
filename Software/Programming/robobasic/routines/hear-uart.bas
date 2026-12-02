' hear-uart.bas: commands over a live link (a UART): one letter at a time, Cmd = 0 if none is waiting.
' Added by Software/Programming/robobasic/maker.py (proposal 0080, step E1); {baud} comes from the port.
'@declare
'@routines
hear_uart:
	ERX {baud}, Cmd, hear_uart_none
	RETURN
hear_uart_none:
	Cmd = 0
	RETURN
