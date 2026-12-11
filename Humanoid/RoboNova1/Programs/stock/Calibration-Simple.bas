' Calibration-Simple.bas: the simple calibration check (Mission/Checks.md).
' The short form of Calibration.bas (the advanced check, 63 steps): the stance, the zero-point
' pose, and three each of a forward walk, a left turn and a right turn, filmed from above. Enough
' to see whether walking and turning work and roughly how far they go, in about 5 minutes.
' Each step is announced: "STEP n" on the LCD, a beep pattern and "N <n>" on ETX. Before each
' part it waits for any IR remote key (or any byte over Bluetooth).
' Starts and ends in the factory crouch (knees folded, arms by its sides), every servo off at the
' end. On the battery (the bench leads would tug it), dart launcher off, a hand near the switch.
'
' GENERATED: Calibration-Simple.bas = this template + the library moves it uses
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
simple_cal_start:
TEMPO 230
LCDINIT
PRINT &HFE,&H01
PRINT "Simple calib."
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

'---- 1. The stance: SIDE view --------------------------------------------
GOSUB wait_key
GOSUB step_mark				' 1: stand, held
GOSUB mv_standard_pose
GOSUB hold_long
GOSUB step_mark				' 2: every servo at 100 (HOLD IT from behind)
GOSUB mv_cal_zero
GOSUB hold_read
GOSUB step_mark				' 3: back to standard
GOSUB mv_standard_pose
GOSUB hold_read

'---- 2. Walks: OVERHEAD, heels on the start line -------------------------
GOSUB wait_key
FOR I = 1 TO 3
	GOSUB step_mark			' 4-6: forward_walk
	DELAY HOLD
	GOSUB mv_forward_walk
	GOSUB hold_read
NEXT I

'---- 3. Turns: OVERHEAD, on the taped cross ------------------------------
GOSUB wait_key
FOR I = 1 TO 3
	GOSUB step_mark			' 7-9: left_turn
	DELAY HOLD
	GOSUB mv_left_turn
	GOSUB hold_read
NEXT I
GOSUB wait_key				' back on the cross
FOR I = 1 TO 3
	GOSUB step_mark			' 10-12: right_turn (flagged by the balance check: catcher ready)
	DELAY HOLD
	GOSUB mv_right_turn
	GOSUB hold_read
NEXT I

'---- Back to the crouch, servos off -----------------------------------
GOSUB wait_key
GOSUB step_mark				' 13: crouch, then every servo off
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
' forward_walk: project; simulated; balance check OK +13 mm
mv_forward_walk:
	SPEED 6
	MOVE G6A, 101,  88, 120, 106,  99,
	MOVE G6D,  99,  88, 120, 106, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  86, 124, 104,  92,
	MOVE G6D,  92,  86, 124, 104, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 108,  86, 124, 104,  92,
	MOVE G6D,  91, 101,  98, 115, 109,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  86, 124, 104,  92,
	MOVE G6D,  90,  75,  91, 148, 110,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  86, 124, 104,  92,
	MOVE G6D,  92,  54, 142, 118, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A,  93,  99, 146,  69, 107,
	MOVE G6D, 107,  90, 123, 101,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  92, 120, 115,  79, 107,
	MOVE G6D, 107,  90, 123, 101,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  92,  82,  86, 146, 108,
	MOVE G6D, 107,  90, 123, 101,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  93,  62, 134, 118, 107,
	MOVE G6D, 107,  90, 123, 101,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 108,  90, 124, 100,  92,
	MOVE G6D,  92,  98, 148,  68, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 108,  90, 124, 100,  92,
	MOVE G6D,  91, 119, 116,  78, 109,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  90, 124, 100,  92,
	MOVE G6D,  90, 119,  77, 118, 110,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  90, 124, 100,  92,
	MOVE G6D,  92,  90, 124, 100, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 101,  88, 120, 106,  99,
	MOVE G6D,  99,  88, 120, 106, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 101,  77, 140,  97,  99,
	MOVE G6D,  99,  77, 140,  97, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' left_turn: project; needs review; balance check OK +11 mm
mv_left_turn:
	SPEED 6
	MOVE G6A, 101,  88, 120, 106,  99,
	MOVE G6D,  99,  88, 120, 106, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 107,  86, 123, 105,  93,
	MOVE G6D,  93,  86, 123, 105, 107,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 107,  86, 123, 105,  93,
	MOVE G6D,  92, 101,  97, 116, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 107,  86, 123, 105,  93,
	MOVE G6D,  91,  88,  83, 143, 109,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 107,  86, 123, 105,  93,
	MOVE G6D,  93,  67, 131, 116, 107,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A,  94,  99, 132,  83, 106,
	MOVE G6D, 106,  90, 122, 102,  94,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  93, 118, 104,  92, 107,
	MOVE G6D, 106,  90, 122, 102,  94,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  93, 138, 105,  71, 107,
	MOVE G6D, 106,  90, 122, 102,  94,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  94,  92, 169,  53, 106,
	MOVE G6D, 106,  90, 122, 102,  94,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 101, 100, 127,  87,  99,
	MOVE G6D,  99,  69, 128, 118, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 4
	MOVE G6A, 101, 100, 127,  87,  99,
	MOVE G6D,  99,  69, 127, 118, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 101,  77, 140,  97,  99,
	MOVE G6D,  99,  77, 140,  97, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' right_turn: project; needs review; balance check OK +11 mm
mv_right_turn:
	SPEED 6
	MOVE G6A, 101,  88, 120, 106,  99,
	MOVE G6D,  99,  88, 120, 106, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  94,  87, 122, 105, 106,
	MOVE G6D, 106,  87, 122, 105,  94,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  94, 102,  96, 116, 106,
	MOVE G6D, 106,  87, 122, 105,  94,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  93,  88,  82, 144, 107,
	MOVE G6D, 106,  87, 122, 105,  94,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  94,  67, 130, 117, 106,
	MOVE G6D, 106,  87, 122, 105,  94,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 107,  89, 123, 102,  93,
	MOVE G6D,  93,  99, 133,  82, 107,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 107,  89, 123, 102,  93,
	MOVE G6D,  92, 117, 105,  91, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 107,  89, 123, 102,  93,
	MOVE G6D,  91, 138,  99,  77, 109,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 107,  89, 123, 102,  93,
	MOVE G6D,  93,  96, 155,  62, 107,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 101,  71, 126, 117,  99,
	MOVE G6D,  99,  99, 125,  90, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 4
	MOVE G6A, 101,  71, 126, 117,  99,
	MOVE G6D,  99,  99, 125,  90, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 101,  77, 140,  97,  99,
	MOVE G6D,  99,  77, 140,  97, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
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
