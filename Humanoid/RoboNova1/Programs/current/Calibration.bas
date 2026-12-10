' Calibration.bas: the filmed calibration routine (Mission/Calibration.md).
' Film the robot beside a tape measure while this runs; the video answers the project's open
' questions: joint mapping, body sizes, step length and turn angle, speed, touch, sensor.
' Every step is announced: "STEP n" on the LCD, a beep pattern (low beeps = tens, higher
' beeps = units: step 23 = 2 low, 3 high) and, if Bluetooth is connected, a line "N <n>" on ETX. Then it holds
' still so the frames are sharp. Between sections it waits for any IR remote key (or any
' byte over Bluetooth) while you move the camera or the robot.
' Take the dart launcher off first. Keep a hand near the switch.
'
' GENERATED: Calibration.bas = this template + the library moves it uses
' (Simulation/moves/gen_bas.py --into). Edit the template, then regenerate.
' Not yet compiled or run on the robot.
' Moves: the project's own (design_moves.py, Decision 0027).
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
DIM P6 AS BYTE
DIM P12 AS BYTE

CONST DIST_PORT = 3	' distance sensor's AD port (this robot: chest sonar on AD3)
CONST HOLD = 3000	' ms held still after each step, for the camera

PTP SETON
PTP ALLON
DIR G6A,1,0,0,1,0,0
DIR G6B,1,1,1,1,1,1
DIR G6C,0,0,0,0,0,0
DIR G6D,0,1,1,0,1,0

calibration_start:
TEMPO 230
LCDINIT
PRINT &HFE,&H01
PRINT "Calibration"
PRINT &HFE,&HC0
PRINT "Hold me upright"
MUSIC "CEG"
FOR K = 1 TO 5
	MUSIC "C"
	DELAY 1000
NEXT K
GETMOTORSET G24,1,1,1,1,1,0,1,1,1,1,0,0,1,1,1,1,0,0,1,1,1,1,1,0
DELAY 500
SPEED 5
MOTOR G6A
MOTOR G6B
MOTOR G6D
MOTOR 12
MOTOR 13
MOTOR 14
MOTOR 15
DELAY 500
GOSUB mv_standard_pose
StepNo = 0

'---- 1. Joint mapping: SIDE view, camera at robot height ------------
GOSUB wait_key
GOSUB step_mark				' 1: standard pose (knee about 40 deg?)
DELAY HOLD
DELAY HOLD
GOSUB step_mark				' 2: every servo at 100 (HOLD IT from behind)
GOSUB mv_cal_zero
DELAY HOLD
GOSUB step_mark				' 3: back to standard
GOSUB mv_standard_pose
DELAY HOLD

'---- 2. Which way each arm servo turns: FRONT view -------------------
GOSUB wait_key
GOSUB step_mark				' 4: ch 6, 7, 8, 9, 12, 13, 14, 15 in turn
GOSUB mv_cal_wiggle_arms
DELAY HOLD

'---- 3. Which way each leg servo turns: LIFT IT BY THE CHEST ---------
GOSUB wait_key
GOSUB step_mark				' 5: ch 0-4, then 18-22 in turn
GOSUB mv_cal_wiggle_legs
DELAY HOLD
GOSUB wait_key				' put it down

'---- 4. Body sizes: SIDE then FRONT, against the grid -----------------
GOSUB step_mark				' 6: arms up
GOSUB mv_hans_up
DELAY HOLD
GOSUB step_mark				' 7: sitting (dart OFF)
GOSUB mv_sit_down_pose
DELAY HOLD
GOSUB step_mark				' 8: standard
SPEED 5
GOSUB mv_standard_pose
DELAY HOLD

'---- 5. Steps and turns: OVERHEAD camera, tape measure along the lane --
GOSUB wait_key				' heels on the lane's start line
FOR I = 1 TO 10
	GOSUB step_mark			' 9-18: forward_walk
	GOSUB mv_forward_walk
	DELAY HOLD
NEXT I
GOSUB wait_key
FOR I = 1 TO 10
	GOSUB step_mark			' 19-28: backward_walk
	GOSUB mv_backward_walk
	DELAY HOLD
NEXT I
GOSUB wait_key
FOR I = 1 TO 5
	GOSUB step_mark			' 29-33: left_shift
	GOSUB mv_left_shift
	DELAY HOLD
NEXT I
FOR I = 1 TO 5
	GOSUB step_mark			' 34-38: right_shift
	GOSUB mv_right_shift
	DELAY HOLD
NEXT I
GOSUB wait_key				' on the taped cross
FOR I = 1 TO 10
	GOSUB step_mark			' 39-48: left_turn
	GOSUB mv_left_turn
	DELAY HOLD
NEXT I
GOSUB wait_key				' back on the cross
FOR I = 1 TO 10
	GOSUB step_mark			' 49-58: right_turn (flagged by the balance check: catcher ready)
	GOSUB mv_right_turn
	DELAY HOLD
NEXT I

'---- 6. Speed: SIDE view, 60 fps if you can ---------------------------
GOSUB wait_key
' mv_cal_arm_swing takes the SPEED set here (the bow, used until 2026-12-10, sets its own SPEED 8, so all
' three bows ran at 8)
GOSUB step_mark				' 59: arms swing at SPEED 3
SPEED 3
GOSUB mv_cal_arm_swing
DELAY HOLD
GOSUB step_mark				' 60: arms swing at SPEED 8
SPEED 8
GOSUB mv_cal_arm_swing
DELAY HOLD
GOSUB step_mark				' 61: arms swing at SPEED 15
SPEED 15
GOSUB mv_cal_arm_swing
DELAY HOLD

'---- 7. Touch: arms forward; push a hand with a kitchen scale ---------
GOSUB wait_key
GOSUB step_mark				' 62: 30 s of servo readings (LCD, and "P <ch6> <ch12>" lines)
SPEED 3
GOSUB mv_cal_arms_forward
FOR I = 1 TO 60
	P6 = MOTORIN(6)
	P12 = MOTORIN(12)
	PRINT &HFE,&HC0
	PRINT "L"
	PRINT FORMAT(P6,DEC)
	PRINT " R"
	PRINT FORMAT(P12,DEC)
	PRINT "   "
	ETX 4800, 80			' P <ch6> <ch12>
	ETX 4800, 32
	V = P6
	GOSUB send_num
	ETX 4800, 32
	V = P12
	GOSUB send_num
	GOSUB send_eol
	DELAY 500
NEXT I
SPEED 3
GOSUB mv_standard_pose

'---- 8. Distance sensor: hold a board at 20, 40, 60 ... cm ------------
GOSUB wait_key
GOSUB step_mark				' 63: 40 s of readings (LCD, and "A 0 <raw>" lines)
FOR I = 1 TO 40
	V = AD(DIST_PORT)
	PRINT &HFE,&HC0
	PRINT "Sensor "
	PRINT FORMAT(V,DEC)
	PRINT "   "
	ETX 4800, 65			' A 0 <raw>
	ETX 4800, 32
	ETX 4800, 48
	ETX 4800, 32
	GOSUB send_num
	GOSUB send_eol
	DELAY 1000
NEXT I

PRINT &HFE,&H01
PRINT "Calibration done"
MUSIC "CDEFG"
done_wait:
	GOTO done_wait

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

' wait for any IR remote key, or any byte over Bluetooth
wait_key:
	PRINT &HFE,&HC0
	PRINT "Key: next part "
	MUSIC "CEG"
wait_loop:
	A = REMOCON(1)
	IF A > 0 THEN RETURN
	ERX 4800, Cmd, wait_loop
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
' hans_up: project; simulated; balance check OK +48 mm
mv_hans_up:
	SPEED 5
	MOVE G6A, 101,  69, 155,  89,  99,
	MOVE G6D,  99,  69, 155,  89, 101,
	MOVE G6B, 100, 180, 100,,,
	MOVE G6C, 100, 180, 100,,,
	WAIT
	DELAY 1000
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
' backward_walk: project; simulated; balance check OK +13 mm
mv_backward_walk:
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
	MOVE G6D,  90, 133,  85,  95, 110,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  86, 124, 104,  92,
	MOVE G6D,  92,  98, 134,  82, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A,  93,  58, 137, 118, 107,
	MOVE G6D, 107,  84, 123, 107,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  93,  71, 109, 134, 107,
	MOVE G6D, 107,  84, 123, 107,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  92, 132,  82, 100, 108,
	MOVE G6D, 107,  84, 123, 107,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  93,  98, 130,  86, 107,
	MOVE G6D, 107,  84, 123, 107,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 108,  83, 124, 107,  92,
	MOVE G6D,  92,  58, 138, 118, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 108,  83, 124, 107,  92,
	MOVE G6D,  91,  71, 110, 134, 109,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  83, 124, 107,  92,
	MOVE G6D,  90, 110,  77, 127, 110,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  83, 124, 107,  92,
	MOVE G6D,  92,  83, 124, 107, 108,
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
' left_shift: project; simulated; balance check OK +12 mm
mv_left_shift:
	SPEED 6
	MOVE G6A, 101,  88, 120, 106,  99,
	MOVE G6D,  99,  88, 120, 106, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  93,  87, 123, 105, 107,
	MOVE G6D, 107,  87, 123, 105,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  93, 102,  97, 116, 107,
	MOVE G6D, 107,  87, 123, 105,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  85, 111,  81, 122, 115,
	MOVE G6D, 107,  87, 123, 105,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  87,  83, 130, 102, 113,
	MOVE G6D, 107,  87, 123, 105,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 109,  86, 125, 104,  91,
	MOVE G6D,  85,  80, 134, 100, 115,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 109,  86, 125, 104,  91,
	MOVE G6D,  83,  97, 106, 112, 117,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 109,  86, 125, 104,  91,
	MOVE G6D,  89, 113,  77, 123, 111,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 109,  86, 125, 104,  91,
	MOVE G6D,  91,  86, 125, 104, 109,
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
' right_shift: project; simulated; balance check OK +11 mm
mv_right_shift:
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
	MOVE G6D,  83, 110,  83, 121, 117,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  86, 124, 104,  92,
	MOVE G6D,  86,  81, 132, 101, 114,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A,  86,  82, 131, 101, 114,
	MOVE G6D, 108,  86, 123, 104,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  85,  98, 104, 113, 115,
	MOVE G6D, 108,  86, 123, 104,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  91, 114,  76, 124, 109,
	MOVE G6D, 108,  86, 123, 104,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  92,  86, 123, 104, 108,
	MOVE G6D, 108,  86, 123, 104,  92,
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
'================================================
' cal_arms_forward: calibration; simulated; balance check OK +27 mm
mv_cal_arms_forward:
	SPEED 3
	MOVE G6B, 190,  30, 100,,,
	MOVE G6C, 190,  30, 100,,,
	WAIT
	RETURN
'================================================
' cal_wiggle_arms: calibration; simulated; balance check OK +45 mm
mv_cal_wiggle_arms:
	SPEED 3
	MOVE G6B, 120,,,,,
	WAIT
	DELAY 1000
	MOVE G6B, 100,,,,,
	WAIT
	DELAY 500
	MOVE G6B,,  42,,,,
	WAIT
	DELAY 1000
	MOVE G6B,,  22,,,,
	WAIT
	DELAY 500
	MOVE G6B,,, 100,,,
	WAIT
	DELAY 1000
	MOVE G6B,,,  80,,,
	WAIT
	DELAY 500
	MOVE G6B,,,, 120,,
	WAIT
	DELAY 1000
	MOVE G6B,,,, 100,,
	WAIT
	DELAY 500
	MOVE G6C, 120,,,,,
	WAIT
	DELAY 1000
	MOVE G6C, 100,,,,,
	WAIT
	DELAY 500
	MOVE G6C,,  42,,,,
	WAIT
	DELAY 1000
	MOVE G6C,,  22,,,,
	WAIT
	DELAY 500
	MOVE G6C,,, 100,,,
	WAIT
	DELAY 1000
	MOVE G6C,,,  80,,,
	WAIT
	DELAY 500
	MOVE G6C,,,, 120,,
	WAIT
	DELAY 1000
	MOVE G6C,,,, 100,,
	WAIT
	DELAY 500
	RETURN
'================================================
' cal_wiggle_legs: calibration; needs review; balance check TIPS -9 mm
mv_cal_wiggle_legs:
	SPEED 3
	MOVE G6A, 121,,,,,
	WAIT
	DELAY 1000
	MOVE G6A, 101,,,,,
	WAIT
	DELAY 500
	MOVE G6A,,  97,,,,
	WAIT
	DELAY 1000
	MOVE G6A,,  77,,,,
	WAIT
	DELAY 500
	MOVE G6A,,, 160,,,
	WAIT
	DELAY 1000
	MOVE G6A,,, 140,,,
	WAIT
	DELAY 500
	MOVE G6A,,,, 117,,
	WAIT
	DELAY 1000
	MOVE G6A,,,,  97,,
	WAIT
	DELAY 500
	MOVE G6A,,,,, 119,
	WAIT
	DELAY 1000
	MOVE G6A,,,,,  99,
	WAIT
	DELAY 500
	MOVE G6D, 119,,,,,
	WAIT
	DELAY 1000
	MOVE G6D,  99,,,,,
	WAIT
	DELAY 500
	MOVE G6D,,  97,,,,
	WAIT
	DELAY 1000
	MOVE G6D,,  77,,,,
	WAIT
	DELAY 500
	MOVE G6D,,, 160,,,
	WAIT
	DELAY 1000
	MOVE G6D,,, 140,,,
	WAIT
	DELAY 500
	MOVE G6D,,,, 117,,
	WAIT
	DELAY 1000
	MOVE G6D,,,,  97,,
	WAIT
	DELAY 500
	MOVE G6D,,,,, 121,
	WAIT
	DELAY 1000
	MOVE G6D,,,,, 101,
	WAIT
	DELAY 500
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
