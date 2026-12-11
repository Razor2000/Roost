' Zero-Check.bas: the zero-point check (Mission/Checks.md, "Zero-point check").
' Shows whether the zero points set in roboBASIC (Getting-Started step 18) are right, on film:
' the standard pose from the FRONT and the SIDE, then every servo at 100 (the zero-point pose).
' Wrong zero points show as a robot that leans, feet not flat, or left and right not matching.
' Each standing step also sends the leg servos' own position readings, "J <ch> <pos>", over
' Bluetooth: a servo pushed away from where it was sent is fighting a load or a bad zero.
' Each step is announced: "STEP n" on the LCD, a beep pattern and "N <n>" on ETX. Before each
' part it waits for any IR remote key (or any byte over Bluetooth).
' Starts and ends in the factory crouch (knees folded, arms by its sides), every servo off at the
' end. On the battery, dart launcher off, a hand near the switch. Hold it from behind in step 3.
'
' GENERATED: Zero-Check.bas = this template + the library moves it uses
' (Simulation/moves/gen_bas.py --into). Edit the template, then regenerate.
' Not yet compiled or run on the robot.
' Moves: the project's own (design_moves.py, Decision 0027).
' Each library move sets its own SPEED (mv_standard_pose 8, mv_sit_down_pose 6, mv_cal_zero 6), so a
' SPEED line before one has no effect: the steps have none.
'================================================

DIM StepNo AS BYTE
DIM T10 AS BYTE
DIM U1 AS BYTE
DIM K AS BYTE
DIM I AS BYTE
DIM A AS BYTE
DIM Cmd AS BYTE
DIM V AS BYTE
DIM D AS BYTE
DIM Ch AS BYTE

CONST HOLD = 3000	' ms held still before and after each step

PTP SETON
PTP ALLON
DIR G6A,1,0,0,1,0,0
DIR G6B,1,1,1,1,1,1
DIR G6C,0,0,0,0,0,0
DIR G6D,0,1,1,0,1,0

'@CHECK_BEGIN: from here to '@CHECK_END is the check itself; make_probe.py copies it into
' Get-It-Working.bas, its labels prefixed, as the "&" command (RoboNova proposal 0116)
zero_check_start:
TEMPO 230
LCDINIT
PRINT &HFE,&H01
PRINT "Zero check"
PRINT &HFE,&HC0
PRINT "Crouch me"
MUSIC "CEG"
FOR K = 1 TO 5
	MUSIC "C"
	DELAY 1000
NEXT K
GETMOTORSET G24,1,1,1,1,1,0,1,1,1,1,0,0,1,1,1,1,0,0,1,1,1,1,1,0
DELAY 500
SPEED 3
MOTOR G6A
MOTOR G6B
MOTOR G6D
MOTOR 12
MOTOR 13
MOTOR 14
MOTOR 15
DELAY 500
GOSUB mv_sit_down_pose			' the crouch: knees folded, arms by its sides
StepNo = 0

'---- 1. Standard pose, FRONT view ---------------------------------------
GOSUB wait_key
GOSUB step_mark				' 1: stand, front view: feet flat, legs about 8 mm apart, level
GOSUB mv_standard_pose
GOSUB hold_long
GOSUB legs_send

'---- 2. Standard pose, SIDE view ----------------------------------------
GOSUB wait_key
GOSUB step_mark				' 2: stand, side view: upright, not leaning forward or back
GOSUB hold_long
GOSUB legs_send

'---- 3. Every servo at 100: the zero-point pose (HOLD IT from behind) --
GOSUB wait_key
GOSUB step_mark				' 3: every servo at 100, front view: arms level, left = right
GOSUB mv_cal_zero
GOSUB hold_long
GOSUB step_mark				' 4: back to standard
GOSUB mv_standard_pose
GOSUB hold_read

'---- Back to the crouch, servos off -----------------------------------
GOSUB wait_key
GOSUB step_mark				' 5: crouch, then every servo off
GOSUB mv_sit_down_pose
DELAY 1000
MOTOROFF G24
GOSUB hold_read

PRINT &HFE,&H01
PRINT "Done: switch off"
MUSIC "FEDC"
GOTO check_end

'================================================
' the leg servos' own readings, "J <ch> <pos>" for ch 0-4 and 18-22
legs_send:
	FOR Ch = 0 TO 4
		GOSUB joint_send
	NEXT Ch
	FOR Ch = 18 TO 22
		GOSUB joint_send
	NEXT Ch
	RETURN

joint_send:
	V = MOTORIN(Ch)
	ETX 4800, 74				' J <ch> <pos>
	ETX 4800, 32
	A = V
	V = Ch
	GOSUB send_num
	ETX 4800, 32
	V = A
	GOSUB send_num
	GOSUB send_eol
	RETURN

'================================================
' "STEP n": LCD, beeps (tens long and low, units short and high), and "N <n>" on ETX
step_mark:
	StepNo = StepNo + 1
	PRINT &HFE,&H01
	PRINT "STEP "
	PRINT FORMAT(StepNo,DEC)
	ETX 4800, 78				' N <n>
	ETX 4800, 32
	V = StepNo
	GOSUB send_num
	GOSUB send_eol
	T10 = StepNo / 10
	U1 = StepNo MOD 10
	IF T10 > 0 THEN
		FOR K = 1 TO T10
			MUSIC "C"			' tens: low C
		NEXT K
	ENDIF
	DELAY 300
	IF U1 > 0 THEN
		FOR K = 1 TO U1
			MUSIC "G"			' units: higher G
		NEXT K
	ENDIF
	DELAY 500
	RETURN

' held still about 4 s, then the battery reading (10 s until the zero-point film of 2026-12-10: mostly waiting)
hold_long:
	DELAY HOLD
	DELAY 1000
	GOSUB batt_send
	RETURN

' held still, then the battery reading
hold_read:
	DELAY HOLD
	GOSUB batt_send
	RETURN

' the robot's own battery reading: "V <raw>" on ETX and the LCD's second line
batt_send:
	V = AD(6)
	PRINT &HFE,&HC0
	PRINT "Batt "
	PRINT FORMAT(V,DEC)
	PRINT "   "
	ETX 4800, 86				' V <raw>
	ETX 4800, 32
	GOSUB send_num
	GOSUB send_eol
	RETURN

' One operation per line (roboBASIC works left to right, no brackets).
send_num:					' V (0-255) as decimal digits
	IF V > 99 THEN
		D = V / 100
		D = D + 48
		ETX 4800, D
	ENDIF
	IF V > 9 THEN
		D = V / 10
		D = D MOD 10
		D = D + 48
		ETX 4800, D
	ENDIF
	D = V MOD 10
	D = D + 48
	ETX 4800, D
	RETURN

send_eol:
	ETX 4800, 13
	ETX 4800, 10
	RETURN

'@CHECK_END
'================================================
' Only in this program (Get-It-Working.bas has its own over the link): the end, and the wait for a key
check_end:					' it waits to be switched off
	GOTO check_end

' read and reset the meter, then any IR remote key, or any byte over Bluetooth
wait_key:
	PRINT &HFE,&HC0
	PRINT "Meter, then key "
	MUSIC "CEG"
wait_loop:
	A = REMOCON(1)
	IF A > 0 THEN RETURN
	ERX 4800, Cmd, wait_loop
	RETURN

'================================================
' Library moves (generated below this line: don't edit them here)
'================================================
' standard_pose: project; simulated; balance check OK +50 mm
mv_standard_pose:
	SPEED 8
	MOVE G6A, 100,  78, 140,  96, 100,
	MOVE G6D, 100,  78, 140,  96, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' sit_down_pose: project; simulated; balance check OK +47 mm
mv_sit_down_pose:
	SPEED 6
	MOVE G6A, 100,  85,  77, 170, 100,
	MOVE G6D, 100,  85,  77, 170, 100,
	MOVE G6B, 125,  24,  70,,,
	MOVE G6C, 125,  24,  70,,,
	WAIT
	RETURN
'================================================
' cal_zero: calibration; simulated; balance check OK +36 mm
mv_cal_zero:
	SPEED 6
	MOVE G6A, 100, 100, 100, 100, 100,
	MOVE G6D, 100, 100, 100, 100, 100,
	MOVE G6B, 100, 100, 100, 100,,
	MOVE G6C, 100, 100, 100, 100,,
	WAIT
	DELAY 1000
	RETURN
