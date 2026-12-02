' hear-ir.bas: commands from the IR remote: its key made the command's letter, from the robot's commands list
' (its commands.json, proposal 0080 step E2). Added by Software/Programming/robobasic/maker.py.
'@declare
DIM HearKey AS BYTE
'@routines
hear_ir:
	HearKey = REMOCON(1)
	Cmd = 0
{ir_keys}
	RETURN
