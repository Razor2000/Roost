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
	MOVE G6A, 100,  78, 140,  96, 100,
	MOVE G6D, 100,  78, 140,  96, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' hans_up: project; simulated; balance check OK +48 mm
mv_hans_up:
	SPEED 5
	MOVE G6A, 100,  70, 155,  88, 100,
	MOVE G6D, 100,  70, 155,  88, 100,
	MOVE G6B, 100, 180, 100,,,
	MOVE G6C, 100, 180, 100,,,
	WAIT
	DELAY 1000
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
' forward_walk: project; simulated; balance check OK +15 mm
mv_forward_walk:
	SPEED 6
	MOVE G6A, 100,  89, 120, 105, 100,
	MOVE G6D, 100,  89, 120, 105, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  92,  87, 123, 104, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  92, 103,  97, 114, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  91,  77,  89, 148, 109,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  92,  56, 139, 118, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A,  92,  98, 150,  67, 108,
	MOVE G6D, 108,  91, 124,  99,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  92, 120, 118,  77, 108,
	MOVE G6D, 108,  91, 124,  99,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  91,  84,  85, 145, 109,
	MOVE G6D, 108,  91, 124,  99,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  92,  63, 133, 117, 108,
	MOVE G6D, 108,  91, 124,  99,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 108,  91, 124,  99,  92,
	MOVE G6D,  92,  98, 150,  66, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 108,  91, 124,  99,  92,
	MOVE G6D,  92, 120, 118,  77, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  91, 124,  99,  92,
	MOVE G6D,  91, 121,  77, 116, 109,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  91, 124,  99,  92,
	MOVE G6D,  92,  91, 124,  99, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 100,  89, 120, 105, 100,
	MOVE G6D, 100,  89, 120, 105, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 100,  78, 140,  96, 100,
	MOVE G6D, 100,  78, 140,  96, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' backward_walk: project; simulated; balance check OK +15 mm
mv_backward_walk:
	SPEED 6
	MOVE G6A, 100,  89, 120, 105, 100,
	MOVE G6D, 100,  89, 120, 105, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  92,  87, 123, 104, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  92, 103,  97, 114, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  91, 134,  86,  94, 109,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  92,  99, 134,  81, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A,  92,  60, 136, 118, 108,
	MOVE G6D, 108,  85, 123, 106,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  92,  72, 108, 133, 108,
	MOVE G6D, 108,  85, 123, 106,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  91, 133,  83,  98, 109,
	MOVE G6D, 108,  85, 123, 106,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  92,  98, 131,  85, 108,
	MOVE G6D, 108,  85, 123, 106,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 108,  85, 123, 106,  92,
	MOVE G6D,  92,  60, 136, 118, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 108,  85, 123, 106,  92,
	MOVE G6D,  92,  72, 108, 133, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  85, 123, 106,  92,
	MOVE G6D,  91, 111,  76, 126, 109,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  85, 123, 106,  92,
	MOVE G6D,  92,  85, 123, 106, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 100,  89, 120, 105, 100,
	MOVE G6D, 100,  89, 120, 105, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 100,  78, 140,  96, 100,
	MOVE G6D, 100,  78, 140,  96, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' left_shift: project; simulated; balance check OK +12 mm
mv_left_shift:
	SPEED 6
	MOVE G6A, 100,  89, 120, 105, 100,
	MOVE G6D, 100,  89, 120, 105, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  92,  87, 123, 104, 108,
	MOVE G6D, 108,  87, 123, 103,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  92, 103,  97, 114, 108,
	MOVE G6D, 108,  87, 123, 103,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  84, 112,  82, 120, 116,
	MOVE G6D, 108,  87, 123, 103,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  86,  83, 131, 100, 114,
	MOVE G6D, 108,  87, 123, 103,  92,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 109,  87, 124, 103,  91,
	MOVE G6D,  85,  82, 133,  99, 115,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 109,  87, 124, 103,  91,
	MOVE G6D,  84,  98, 105, 111, 116,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 109,  87, 124, 103,  91,
	MOVE G6D,  90, 115,  77, 122, 110,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 109,  87, 124, 103,  91,
	MOVE G6D,  91,  87, 124, 103, 109,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 100,  89, 120, 105, 100,
	MOVE G6D, 100,  89, 120, 105, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 100,  78, 140,  96, 100,
	MOVE G6D, 100,  78, 140,  96, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' right_shift: project; simulated; balance check OK +12 mm
mv_right_shift:
	SPEED 6
	MOVE G6A, 100,  89, 120, 105, 100,
	MOVE G6D, 100,  89, 120, 105, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  92,  87, 123, 104, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  92, 103,  97, 114, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  84, 112,  82, 120, 116,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 108,  87, 123, 103,  92,
	MOVE G6D,  86,  83, 131, 100, 114,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A,  85,  82, 133,  99, 115,
	MOVE G6D, 109,  87, 124, 103,  91,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  84,  98, 105, 111, 116,
	MOVE G6D, 109,  87, 124, 103,  91,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  90, 115,  77, 122, 110,
	MOVE G6D, 109,  87, 124, 103,  91,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  91,  87, 124, 103, 109,
	MOVE G6D, 109,  87, 124, 103,  91,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 100,  89, 120, 105, 100,
	MOVE G6D, 100,  89, 120, 105, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 100,  78, 140,  96, 100,
	MOVE G6D, 100,  78, 140,  96, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' left_turn: project; needs review; balance check OK +12 mm
mv_left_turn:
	SPEED 6
	MOVE G6A, 100,  89, 120, 105, 100,
	MOVE G6D, 100,  89, 120, 105, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 107,  88, 122, 104,  93,
	MOVE G6D,  93,  88, 122, 104, 107,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 107,  88, 122, 104,  93,
	MOVE G6D,  93, 103,  97, 115, 107,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 107,  88, 122, 104,  93,
	MOVE G6D,  92,  90,  82, 142, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 107,  88, 122, 104,  93,
	MOVE G6D,  93,  68, 129, 116, 107,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A,  93,  99, 134,  81, 107,
	MOVE G6D, 107,  90, 123, 101,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  93, 118, 106,  90, 107,
	MOVE G6D, 107,  90, 123, 101,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  92, 138, 106,  70, 108,
	MOVE G6D, 107,  90, 123, 101,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  93,  88, 176,  50, 107,
	MOVE G6D, 107,  90, 123, 101,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 100, 100, 128,  86, 100,
	MOVE G6D, 100,  71, 126, 117, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 4
	MOVE G6A, 100, 100, 128,  86, 100,
	MOVE G6D, 100,  70, 127, 117, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 100,  78, 140,  96, 100,
	MOVE G6D, 100,  78, 140,  96, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' right_turn: project; needs review; balance check OK +12 mm
mv_right_turn:
	SPEED 6
	MOVE G6A, 100,  89, 120, 105, 100,
	MOVE G6D, 100,  89, 120, 105, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  93,  88, 122, 104, 107,
	MOVE G6D, 107,  88, 122, 104,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A,  93, 103,  97, 115, 107,
	MOVE G6D, 107,  88, 122, 104,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  92,  90,  82, 142, 108,
	MOVE G6D, 107,  88, 122, 104,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A,  93,  68, 129, 116, 107,
	MOVE G6D, 107,  88, 122, 104,  93,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 107,  90, 123, 101,  93,
	MOVE G6D,  93,  99, 134,  81, 107,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	DELAY 300
	SPEED 8
	MOVE G6A, 107,  90, 123, 101,  93,
	MOVE G6D,  93, 118, 106,  90, 107,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 107,  90, 123, 101,  93,
	MOVE G6D,  92, 138, 101,  75, 108,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 107,  90, 123, 101,  93,
	MOVE G6D,  93,  96, 158,  60, 107,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 100,  73, 125, 116, 100,
	MOVE G6D, 100,  99, 126,  88, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 4
	MOVE G6A, 100,  73, 125, 116, 100,
	MOVE G6D, 100,  99, 126,  89, 100,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	SPEED 6
	MOVE G6A, 100,  78, 140,  96, 100,
	MOVE G6D, 100,  78, 140,  96, 100,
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
' cal_arms_forward: calibration; simulated; balance check OK +30 mm
mv_cal_arms_forward:
	SPEED 3
	MOVE G6B, 190,  30, 100,,,
	MOVE G6C, 190,  30, 100,,,
	WAIT
	RETURN
'================================================
' cal_arm_swing: calibration; simulated; balance check OK +29 mm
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
'================================================
' cal_wiggle_arms: calibration; simulated; balance check OK +47 mm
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
' cal_wiggle_legs: calibration; needs review; balance check TIPS -3 mm
mv_cal_wiggle_legs:
	SPEED 3
	MOVE G6A, 120,,,,,
	WAIT
	DELAY 1000
	MOVE G6A, 100,,,,,
	WAIT
	DELAY 500
	MOVE G6A,,  98,,,,
	WAIT
	DELAY 1000
	MOVE G6A,,  78,,,,
	WAIT
	DELAY 500
	MOVE G6A,,, 160,,,
	WAIT
	DELAY 1000
	MOVE G6A,,, 140,,,
	WAIT
	DELAY 500
	MOVE G6A,,,, 116,,
	WAIT
	DELAY 1000
	MOVE G6A,,,,  96,,
	WAIT
	DELAY 500
	MOVE G6A,,,,, 120,
	WAIT
	DELAY 1000
	MOVE G6A,,,,, 100,
	WAIT
	DELAY 500
	MOVE G6D, 120,,,,,
	WAIT
	DELAY 1000
	MOVE G6D, 100,,,,,
	WAIT
	DELAY 500
	MOVE G6D,,  98,,,,
	WAIT
	DELAY 1000
	MOVE G6D,,  78,,,,
	WAIT
	DELAY 500
	MOVE G6D,,, 160,,,
	WAIT
	DELAY 1000
	MOVE G6D,,, 140,,,
	WAIT
	DELAY 500
	MOVE G6D,,,, 116,,
	WAIT
	DELAY 1000
	MOVE G6D,,,,  96,,
	WAIT
	DELAY 500
	MOVE G6D,,,,, 120,
	WAIT
	DELAY 1000
	MOVE G6D,,,,, 100,
	WAIT
	DELAY 500
	RETURN
