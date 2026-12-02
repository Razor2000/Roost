' Power-Test.bas: the bench power test (Mission/Power-Test.md).
' Run the robot from the bench supply through the watt meter and film the meter. Each test is
' announced like the calibration's steps: "STEP n" on the LCD, a beep pattern (low beeps = tens,
' higher beeps = units) and, if Bluetooth is connected, a line "N <n>" on ETX. Before each test
' it waits for any IR remote key (or any byte over Bluetooth): read the meter's peak current and
' lowest voltage, reset them, then press the key. After each test it sends the robot's own
' battery reading, "V <raw>" (volts = 10 x raw / 256), shown on the LCD too.
' Fits in 50 x 50 cm: no walking, every move is on the spot (forward and back with the feet
' still: a bow and the shoulder rolls). Starts and ends in the factory crouch (sit_down_pose: knees folded, arms by its sides), and
' switches every servo off at the end. Take the dart launcher off first. Keep a hand near the
' switch, and the supply leads slack: the get-ups roll the robot over.
'
' GENERATED: Power-Test.bas = this template + the library moves it uses
' (Simulation/moves/gen_bas.py --into). Edit the template, then regenerate.
' The first version (with walks) compiled and ran on the robot on 2026-11-19; this one is not yet compiled.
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

CONST HOLD = 3000	' ms held still before and after each test: the meter's steady reading

PTP SETON
PTP ALLON
DIR G6A,1,0,0,1,0,0
DIR G6B,1,1,1,1,1,1
DIR G6C,0,0,0,0,0,0
DIR G6D,0,1,1,0,1,0

power_test_start:
TEMPO 230
LCDINIT
PRINT &HFE,&H01
PRINT "Power test"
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

'---- 1. Holding still -------------------------------------------------
GOSUB wait_key
GOSUB step_mark				' 1: crouched, held 10 s
GOSUB hold_long
GOSUB step_mark				' 2: stand up, held 10 s
SPEED 5
GOSUB mv_standard_pose
GOSUB hold_long

'---- 2. Sit and stand, three times -------------------------------------
GOSUB wait_key
FOR I = 1 TO 3
	GOSUB step_mark			' 3-5: sit down, stand up
	DELAY HOLD
	GOSUB mv_sit_down_pose
	DELAY 1000
	SPEED 5
	GOSUB mv_standard_pose
	GOSUB hold_read
NEXT I

'---- 3. Forward and back without a step: the feet never leave the floor ----
' (no walking: the walks' balance is off on the robot, 2026-11-19; walking is the calibration's)
GOSUB wait_key
GOSUB step_mark				' 6: bow forward, then back up
DELAY HOLD
SPEED 5
GOSUB mv_bow_pose
DELAY 1000
SPEED 5
GOSUB mv_standard_pose
GOSUB hold_read
GOSUB step_mark				' 7: shoulders rolled forward
DELAY HOLD
GOSUB mv_shoulder_shrug_fwd
GOSUB hold_read
GOSUB step_mark				' 8: shoulders rolled back
DELAY HOLD
GOSUB mv_shoulder_shrug_bck
GOSUB hold_read

'---- 4. Arms up and down: the arm servos' share --------------------------
GOSUB wait_key
GOSUB step_mark				' 9: arms up, then down
DELAY HOLD
GOSUB mv_hans_up
DELAY 1000
SPEED 5
GOSUB mv_standard_pose
GOSUB hold_read

'---- 5. Get-ups: the biggest load --------------------------------------
GOSUB wait_key				' lay it FACE DOWN, arms by its sides
GOSUB step_mark				' 10: get up from face down
DELAY HOLD
GOSUB mv_forward_standup
GOSUB hold_read
GOSUB wait_key				' lay it ON ITS BACK
GOSUB step_mark				' 11: get up from its back
DELAY HOLD
GOSUB mv_backward_standup
GOSUB hold_read

'---- 6. Back to the crouch, servos off ---------------------------------
GOSUB wait_key
GOSUB step_mark				' 12: crouch, then every servo off
GOSUB mv_sit_down_pose
DELAY 1000
MOTOROFF G24
GOSUB hold_read

PRINT &HFE,&H01
PRINT "Done: switch off"
MUSIC "FEDC"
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

' held still about 10 s, then the battery reading
hold_long:
	DELAY HOLD
	DELAY HOLD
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
' bow_pose: project; simulated; balance check OK +48 mm
mv_bow_pose:
	SPEED 8
	MOVE G6A, 101,  57, 112, 175,  98,
	MOVE G6D,  99,  57, 112, 175, 102,
	MOVE G6B, 140,  22,  90,,,
	MOVE G6C, 140,  22,  90,,,
	WAIT
	DELAY 1000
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
' forward_standup: project; needs review; balance check floor -14 mm; goes to the floor
mv_forward_standup:
	SPEED 8
	MOVE G6A, 100,  52, 185,  76, 100,
	MOVE G6D, 100,  52, 185,  76, 100,
	MOVE G6B, 190,  55,  10,,,
	MOVE G6C, 190,  55,  10,,,
	WAIT
	DELAY 300
	SPEED 5
	MOVE G6B, 190,  55, 100,,,
	MOVE G6C, 190,  55, 100,,,
	WAIT
	DELAY 500
	MOVE G6A, 100, 172,  15, 190, 100,
	MOVE G6D, 100, 172,  15, 190, 100,
	WAIT
	DELAY 500
	SPEED 3
	MOVE G6B, 115,  55, 100,,,
	MOVE G6C, 115,  55, 100,,,
	WAIT
	DELAY 500
	MOVE G6A, 100, 112,  80, 122, 100,
	MOVE G6D, 100, 112,  80, 122, 100,
	MOVE G6B, 140,  24,  70,,,
	MOVE G6C, 140,  24,  70,,,
	WAIT
	DELAY 500
	SPEED 4
	MOVE G6A, 101,  77, 140,  97,  99,
	MOVE G6D,  99,  77, 140,  97, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' backward_standup: project; needs review; balance check floor -14 mm; goes to the floor
mv_backward_standup:
	SPEED 8
	MOVE G6A, 100,  52, 185,  76, 100,
	MOVE G6D, 100,  52, 185,  76, 100,
	MOVE G6B, 100,  25, 100,,,
	MOVE G6C, 100,  25, 100,,,
	WAIT
	DELAY 100
	SPEED 5
	MOVE G6A, 100, 152,  45, 176, 100,
	MOVE G6D, 100, 152,  45, 176, 100,
	WAIT
	DELAY 300
	SPEED 11
	MOVE G6B,  10,  25, 100,,,
	MOVE G6C,  10,  25, 100,,,
	WAIT
	DELAY 300
	SPEED 6
	MOVE G6A, 100,  52, 185,  76, 100,
	MOVE G6D, 100,  52, 185,  76, 100,
	MOVE G6B,  10,  25, 100,,,
	MOVE G6C,  10,  25, 100,,,
	WAIT
	DELAY 500
	SPEED 3
	MOVE G6B,  70,  55, 100,,,
	MOVE G6C,  70,  55, 100,,,
	WAIT
	DELAY 500
	SPEED 8
	MOVE G6A, 100,  52, 185,  76, 100,
	MOVE G6D, 100,  52, 185,  76, 100,
	MOVE G6B, 190,  55,  10,,,
	MOVE G6C, 190,  55,  10,,,
	WAIT
	DELAY 300
	SPEED 5
	MOVE G6B, 190,  55, 100,,,
	MOVE G6C, 190,  55, 100,,,
	WAIT
	DELAY 500
	MOVE G6A, 100, 172,  15, 190, 100,
	MOVE G6D, 100, 172,  15, 190, 100,
	WAIT
	DELAY 500
	SPEED 3
	MOVE G6B, 115,  55, 100,,,
	MOVE G6C, 115,  55, 100,,,
	WAIT
	DELAY 500
	MOVE G6A, 100, 112,  80, 122, 100,
	MOVE G6D, 100, 112,  80, 122, 100,
	MOVE G6B, 140,  24,  70,,,
	MOVE G6C, 140,  24,  70,,,
	WAIT
	DELAY 500
	SPEED 4
	MOVE G6A, 101,  77, 140,  97,  99,
	MOVE G6D,  99,  77, 140,  97, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' shoulder_shrug_fwd: project; simulated; balance check OK +38 mm
mv_shoulder_shrug_fwd:
	SPEED 8
	MOVE G6B, 130,  35,  80,,,
	MOVE G6C, 130,  35,  80,,,
	WAIT
	MOVE G6B, 115,  45,  80,,,
	MOVE G6C, 115,  45,  80,,,
	WAIT
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6B, 130,  35,  80,,,
	MOVE G6C, 130,  35,  80,,,
	WAIT
	MOVE G6B, 115,  45,  80,,,
	MOVE G6C, 115,  45,  80,,,
	WAIT
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6B, 130,  35,  80,,,
	MOVE G6C, 130,  35,  80,,,
	WAIT
	MOVE G6B, 115,  45,  80,,,
	MOVE G6C, 115,  45,  80,,,
	WAIT
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6B, 130,  35,  80,,,
	MOVE G6C, 130,  35,  80,,,
	WAIT
	MOVE G6B, 115,  45,  80,,,
	MOVE G6C, 115,  45,  80,,,
	WAIT
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 101,  77, 140,  97,  99,
	MOVE G6D,  99,  77, 140,  97, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
'================================================
' shoulder_shrug_bck: project; simulated; balance check OK +39 mm
mv_shoulder_shrug_bck:
	SPEED 8
	MOVE G6B,  75,  35,  80,,,
	MOVE G6C,  75,  35,  80,,,
	WAIT
	MOVE G6B,  90,  45,  80,,,
	MOVE G6C,  90,  45,  80,,,
	WAIT
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6B,  75,  35,  80,,,
	MOVE G6C,  75,  35,  80,,,
	WAIT
	MOVE G6B,  90,  45,  80,,,
	MOVE G6C,  90,  45,  80,,,
	WAIT
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6B,  75,  35,  80,,,
	MOVE G6C,  75,  35,  80,,,
	WAIT
	MOVE G6B,  90,  45,  80,,,
	MOVE G6C,  90,  45,  80,,,
	WAIT
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6B,  75,  35,  80,,,
	MOVE G6C,  75,  35,  80,,,
	WAIT
	MOVE G6B,  90,  45,  80,,,
	MOVE G6C,  90,  45,  80,,,
	WAIT
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	MOVE G6A, 101,  77, 140,  97,  99,
	MOVE G6D,  99,  77, 140,  97, 101,
	MOVE G6B, 100,  22,  80,,,
	MOVE G6C, 100,  22,  80,,,
	WAIT
	RETURN
