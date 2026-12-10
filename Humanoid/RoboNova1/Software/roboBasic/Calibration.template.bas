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
'@LIBRARY_MOVES@
