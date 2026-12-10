' Speed-Test.bas: how fast the servos really move at each SPEED (Mission/Checks.md, "Speed test").
' roboBASIC's manual gives SPEED 1-15 but no rate; the software guessed SPEED 15 = the servos' top speed
' (300 deg/s) scaling down in a straight line, and the zero-point film of 2026-12-10 showed the real robot
' about 4-6 times slower than that. This films one move, both arms forward 90 and back (mv_cal_arm_swing,
' which takes the SPEED set here), at SPEED 3, 6, 10 and 15: count the frames each swing takes.
' LYING ON ITS BACK throughout, like the power test, so the arms lift only their own weight. Film it from
' the side at 60 fps if you can, once on the battery and once on the bench supply (a separate take each):
' if the two differ, the supply is slowing the servos.
' Each step is announced: "STEP n" on the LCD, a beep pattern and "N <n>" on ETX, and the battery reading
' ("V <raw>") follows each swing. Before the swings it waits for any IR remote key (or a byte over Bluetooth).
' Starts and ends folded (sit_down_pose), every servo off at the end. Dart launcher off.
'
' GENERATED: Speed-Test.bas = this template + the library moves it uses
' (Simulation/moves/gen_bas.py --into). Edit the template, then regenerate.
' Not yet compiled or run on the robot.
' Moves: the project's own (design_moves.py, Decision 0027).
'================================================

DIM StepNo AS BYTE
DIM T10 AS BYTE
DIM U1 AS BYTE
DIM K AS BYTE
DIM A AS BYTE
DIM Cmd AS BYTE
DIM V AS BYTE
DIM D AS BYTE

CONST HOLD = 3000	' ms held still before and after each swing

PTP SETON
PTP ALLON
DIR G6A,1,0,0,1,0,0
DIR G6B,1,1,1,1,1,1
DIR G6C,0,0,0,0,0,0
DIR G6D,0,1,1,0,1,0

'@CHECK_BEGIN: from here to '@CHECK_END is the check itself; make_probe.py copies it into
' Get-It-Working.bas, its labels prefixed, as the "&" command (RoboNova proposal 0116)
speed_test_start:
TEMPO 230
LCDINIT
PRINT &HFE,&H01
PRINT "Speed test"
PRINT &HFE,&HC0
PRINT "Lay me on back"
MUSIC "CEG"
DELAY 2000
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
GOSUB mv_sit_down_pose			' folded: knees folded, arms by its sides
StepNo = 0

'---- 1. Legs straight, arms by its sides (still on its back) -----------
GOSUB wait_key
GOSUB step_mark				' 1: the standard pose, lying down
GOSUB mv_standard_pose
DELAY HOLD

'---- 2-5. The arm swing at SPEED 3, 6, 10, 15: SIDE view --------------
GOSUB step_mark				' 2: arms swing at SPEED 3
SPEED 3
GOSUB mv_cal_arm_swing
GOSUB hold_read
GOSUB step_mark				' 3: arms swing at SPEED 6
SPEED 6
GOSUB mv_cal_arm_swing
GOSUB hold_read
GOSUB step_mark				' 4: arms swing at SPEED 10
SPEED 10
GOSUB mv_cal_arm_swing
GOSUB hold_read
GOSUB step_mark				' 5: arms swing at SPEED 15
SPEED 15
GOSUB mv_cal_arm_swing
GOSUB hold_read

'---- Folded again, servos off ------------------------------------------
GOSUB step_mark				' 6: folded, then every servo off
GOSUB mv_sit_down_pose
DELAY 1000
MOTOROFF G24
GOSUB hold_read

PRINT &HFE,&H01
PRINT "Done: switch off"
MUSIC "FEDC"
GOTO check_end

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

' any IR remote key, or any byte over Bluetooth
wait_key:
	PRINT &HFE,&HC0
	PRINT "Key to start    "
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
	MOVE G6A, 101,  77, 140,  97,  99,
	MOVE G6D,  99,  77, 140,  97, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' sit_down_pose: project; simulated; balance check OK +46 mm
mv_sit_down_pose:
	SPEED 6
	MOVE G6A, 101,  82,  78, 172,  99,
	MOVE G6D,  99,  82,  78, 172, 101,
	MOVE G6B, 125,  24,  70,,,
	MOVE G6C, 125,  24,  70,,,
	WAIT
	RETURN
'================================================
' cal_arm_swing: calibration; simulated; balance check OK +30 mm
mv_cal_arm_swing:
	MOVE G6B, 190,,,,,
	MOVE G6C, 190,,,,,
	WAIT
	DELAY 1000
	MOVE G6B, 100,,,,,
	MOVE G6C, 100,,,,,
	WAIT
	DELAY 1000
	RETURN
